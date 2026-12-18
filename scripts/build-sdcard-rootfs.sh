#!/bin/bash
# Builds a non-destructive microSD Arch Linux ARM ext4 rootfs image for
# Motorola Moto G Power 2026 (XT2617V / vegas) using unprivileged user namespaces
# (zero sudo required, preserves real root/alarm UIDs and permissions).
set -euo pipefail

BASE=$HOME/vegas-arch-linux
TARBALL="$BASE/rootfs/ArchLinuxARM-aarch64-latest.tar.gz"
ROOT="$BASE/rootfs/root"
STOCK="$BASE/stock"
OUT="$BASE/out"
TOOLS="$BASE/build-tools/bin"
export LD_LIBRARY_PATH="$BASE/build-tools/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

KREL=$(cat "$BASE/kernel/out/include/config/kernel.release")
echo "=== Building Arch Linux ARM microSD rootfs for kernel: $KREL ==="
mkdir -p "$OUT"

# Generate dedicated SSH keypair for USB-C SSH access (10.55.0.1)
if [ ! -f "$OUT/archvegas_ed25519" ]; then
  ssh-keygen -t ed25519 -N "" -C "archvegas-usb" -f "$OUT/archvegas_ed25519" >/dev/null
fi
PUBKEY=$(cat "$OUT/archvegas_ed25519.pub")

unshare --map-auto -r bash -euo pipefail <<INNER
R="$ROOT"
S="$STOCK"
KREL="$KREL"
TOOLS="$TOOLS"
OUT="$OUT"

rm -rf "\$R"
mkdir -p "\$R"
echo "1. Extracting ArchLinuxARM-aarch64-latest.tar.gz..."
tar -xpf "$TARBALL" -C "\$R" --warning=no-unknown-keyword

echo "2. Installing 399 stock vegas vendor kernel modules..."
M="\$R/usr/lib/modules/\$KREL/archvegas"
mkdir -p "\$M/first-stage" "\$M/second-stage" "\$M/extra"
cp "\$S"/vr/lib/modules/*.ko "\$M/first-stage/"
cp "\$S"/vendor_dlkm_a.d/lib/modules/*.ko "\$M/second-stage/"
cp "\$S"/vr/lib/modules/modules.{dep,softdep} "\$M/first-stage/"
cp "\$S"/vendor_dlkm_a.d/lib/modules/modules.{dep,softdep} "\$M/second-stage/"
sed 's|.*/||' "\$S/vr/lib/modules/modules.load" > "\$M/first-stage.list"
# Skip cellular modem & camera HAL modules in v1; keep display, touch, GPU, Wi-Fi, BT, audio, USB, MMC, UFS
sed 's|.*/||' "\$S/vendor_dlkm_a.d/lib/modules/modules.load" \
  | grep -vE '^(ccci_|ccmni|c2k_|mddp|md_cooling|mtk_md_power|camera_|imgsensor|cam_qos|main[0-9]?af|sub[0-9]?af|flashlight)' \
  > "\$M/second-stage.list"
if [ -f "$BASE/kernel/out/drivers/bluetooth/hci_vhci.ko" ]; then
  cp "$BASE/kernel/out/drivers/bluetooth/hci_vhci.ko" "\$M/extra/hci_vhci.ko"
fi

echo "3. Installing stock vegas firmware..."
mkdir -p "\$R/usr/lib/firmware" "\$R/vendor"
cp -a "\$S"/vendor.keep/firmware/. "\$R/usr/lib/firmware/"
ln -sfn /usr/lib/firmware "\$R/vendor/firmware"
if [ -d "\$S/vendor.keep/etc" ]; then
  mkdir -p "\$R/vendor/etc"
  cp -a "\$S"/vendor.keep/etc/. "\$R/vendor/etc/"
fi

echo "4. Installing vegas module loader, USB-C gadget, and boot-loop breaker..."
install -Dm755 /dev/stdin "\$R/usr/local/sbin/vegas-load-modules" <<'EOF'
#!/bin/sh
d=/usr/lib/modules/\$(uname -r)/archvegas
SEEN=" "
modname() { n=\${1##*/}; n=\${n%.ko}; echo "\$n" | tr - _; }
find_ko() { for s in second-stage first-stage; do [ -f "\$d/\$s/\$1" ] && { echo "\$d/\$s/\$1"; return; }; done; }
load() {
  local m=\$1 x p f
  case "\$SEEN" in *" \$m "*) return 0 ;; esac
  SEEN="\$SEEN\$m "
  grep -q "^\$(modname "\$m") " /proc/modules && return 0
  for p in \$(cat "\$d"/*/modules.softdep 2>/dev/null | grep "^softdep \$(modname "\$m") pre:" | sed 's/.*pre://'); do load "\${p%.ko}.ko"; done
  for x in \$(cat "\$d"/*/modules.dep 2>/dev/null | grep -m1 "/\$m:" | cut -d: -f2); do load "\${x##*/}"; done
  f=\$(find_ko "\$m"); [ -n "\$f" ] || { echo "missing: \$m"; return 1; }
  insmod "\$f" 2>/run/vegas-insmod.err || { echo "failed: \$m: \$(cat /run/vegas-insmod.err)"; return 1; }
}
for stage in first-stage second-stage; do
  [ -f "\$d/\$stage.list" ] || continue
  while read -r m; do [ -n "\$m" ] && load "\${m##*/}"; done < "\$d/\$stage.list"
done
echo "vegas-load-modules: \$(wc -l < /proc/modules) modules loaded"
EOF

install -Dm755 /dev/stdin "\$R/usr/local/sbin/vegas-usb-gadget" <<'EOF'
#!/bin/sh
g=/sys/kernel/config/usb_gadget/g1
mountpoint -q /sys/kernel/config || mount -t configfs none /sys/kernel/config
if [ ! -d "\$g" ]; then
  mkdir -p "\$g/strings/0x409" "\$g/configs/c.1" "\$g/functions/ncm.usb0"
  echo 0x18d1 > "\$g/idVendor"; echo 0x4e23 > "\$g/idProduct"
  echo archvegas > "\$g/strings/0x409/serialnumber"
  echo "Arch Moto G Power 2026" > "\$g/strings/0x409/product"
  ln -s "\$g/functions/ncm.usb0" "\$g/configs/c.1/"
fi
n=0; while [ -z "\$(ls /sys/class/udc 2>/dev/null)" ] && [ \$n -lt 30 ]; do sleep 1; n=\$((n + 1)); done
[ -n "\$(cat "\$g/UDC" 2>/dev/null)" ] || ls /sys/class/udc | head -n 1 > "\$g/UDC"
EOF

install -Dm644 /dev/stdin "\$R/etc/systemd/system/vegas-modules.service" <<'EOF'
[Unit]
Description=Load stock Moto G Power 2026 (vegas) vendor kernel modules
DefaultDependencies=no
After=systemd-udevd.service
Before=sysinit.target
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/local/sbin/vegas-load-modules
[Install]
WantedBy=sysinit.target
EOF

install -Dm644 /dev/stdin "\$R/etc/systemd/system/vegas-usb-gadget.service" <<'EOF'
[Unit]
Description=USB-C NCM network gadget (10.55.0.1)
After=vegas-modules.service
Before=systemd-networkd.service
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/local/sbin/vegas-usb-gadget
[Install]
WantedBy=multi-user.target
EOF

install -Dm644 /dev/stdin "\$R/etc/systemd/system/vegas-boot-ok.service" <<'EOF'
[Unit]
Description=Disarm archvegas boot-loop breaker after clean boot
After=multi-user.target
[Service]
Type=oneshot
ExecStartPre=/usr/bin/sleep 90
ExecStart=/usr/bin/rm -f /var/lib/archvegas/boot-pending
[Install]
WantedBy=multi-user.target
EOF

install -Dm644 /dev/stdin "\$R/etc/systemd/network/50-usb0.network" <<'EOF'
[Match]
Name=usb0
[Network]
Address=10.55.0.1/24
DHCPServer=yes
[DHCPServer]
PoolOffset=10
PoolSize=5
EmitDNS=no
EmitRouter=no
EOF

echo "5. Enabling services, SSH key login, hostname, and archvegas marker..."
mkdir -p "\$R/etc/systemd/system/sysinit.target.wants" "\$R/etc/systemd/system/multi-user.target.wants"
ln -sfn /etc/systemd/system/vegas-modules.service "\$R/etc/systemd/system/sysinit.target.wants/vegas-modules.service"
ln -sfn /etc/systemd/system/vegas-usb-gadget.service "\$R/etc/systemd/system/multi-user.target.wants/vegas-usb-gadget.service"
ln -sfn /etc/systemd/system/vegas-boot-ok.service "\$R/etc/systemd/system/multi-user.target.wants/vegas-boot-ok.service"
ln -sfn /usr/lib/systemd/system/systemd-networkd.service "\$R/etc/systemd/system/multi-user.target.wants/systemd-networkd.service"
ln -sfn /usr/lib/systemd/system/sshd.service "\$R/etc/systemd/system/multi-user.target.wants/sshd.service"

mkdir -p "\$R/root/.ssh"
chmod 700 "\$R/root/.ssh"
printf '%s\n' "$PUBKEY" > "\$R/root/.ssh/authorized_keys"
chmod 600 "\$R/root/.ssh/authorized_keys"
mkdir -p "\$R/etc/ssh/sshd_config.d"
printf 'PermitRootLogin prohibit-password\n' > "\$R/etc/ssh/sshd_config.d/10-archvegas.conf"

echo "archvegas" > "\$R/etc/hostname"
printf 'LABEL=archvegas / ext4 noatime 0 1\n' > "\$R/etc/fstab"
printf 'Motorola Moto G Power 2026 (XT2617V / vegas) Arch Linux ARM\nkernel=%s\n' "\$KREL" > "\$R/etc/archvegas-release"

echo "6. Packing ext4 microSD rootfs image..."
size_mb=\$(( \$(du -sm "\$R" | cut -f1) + 768 ))
rm -f "\$OUT/archvegas-sdcard.img"
/usr/sbin/mkfs.ext4 -q -O ^orphan_file -L archvegas -d "\$R" "\$OUT/archvegas-sdcard.img" "\${size_mb}M"
/usr/sbin/e2fsck -fn "\$OUT/archvegas-sdcard.img" | tail -n 3
ls -lh "\$OUT/archvegas-sdcard.img"
INNER
echo "SDCARD_ROOTFS_READY"
