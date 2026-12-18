#!/bin/bash
set -euo pipefail

TAR=$HOME/vegas-arch-linux/out/archvegas-xfce-clone.tar
MNT=/tmp/new_arch

if [ ! -f "$TAR" ]; then
  echo "STOP: Missing archive $TAR"
  exit 1
fi

# Ironclad safety check: ONLY touch removable USB ~128GB SD card on /dev/sdc
RM=$(lsblk -ndo RM /dev/sdc)
TRAN=$(lsblk -ndo TRAN /dev/sdc)
BYTES=$(lsblk -bndo SIZE /dev/sdc)
if [ "$RM" != "1" ] || [ "$TRAN" != "usb" ] || [ "$BYTES" -lt 100000000000 ] || [ "$BYTES" -gt 140000000000 ]; then
  echo "STOP: /dev/sdc is NOT the removable 128GB USB SD card (RM=$RM TRAN=$TRAN BYTES=$BYTES)"
  exit 1
fi

echo "=== 1. Unmounting /dev/sdc1 if auto-mounted ==="
CUR_MNT=$(lsblk -ndo MOUNTPOINT /dev/sdc1 || true)
if [ -n "$CUR_MNT" ]; then
  fuser -km "$CUR_MNT" 2>/dev/null || true
  sleep 1
  umount "$CUR_MNT"
fi

echo "=== 2. Formatting /dev/sdc1 as ext4 (LABEL=archvegas, 5.15-compatible) ==="
sfdisk --part-type /dev/sdc 1 83 >/dev/null 2>&1 || true
mkfs.ext4 -F -O ^orphan_file -L archvegas /dev/sdc1

echo "=== 3. Extracting 1.7 GB Arch XFCE rootfs onto new A2 128GB card ==="
mkdir -p "$MNT"
mount -o noatime /dev/sdc1 "$MNT"
tar --numeric-owner --xattrs --xattrs-include='*' --acls \
    --checkpoint=5000 --checkpoint-action=totals \
    -xpf "$TAR" -C "$MNT"

# Clear any stale boot-pending marker so first boot starts clean
rm -f "$MNT/var/lib/archvegas/boot-pending"

echo "=== 4. Verifying critical files on new card ==="
for f in etc/archvegas-release usr/local/lib/noplanes.so etc/X11/xorg.conf.d/10-vegas.conf usr/local/sbin/reboot-bootloader; do
  if [ ! -e "$MNT/$f" ]; then
    echo "STOP: Missing $MNT/$f!"
    umount "$MNT"
    exit 1
  fi
done
df -h "$MNT"

echo "=== 5. Flushing writes (sync), unmounting, verifying fsck, powering off ==="
sync
umount "$MNT"
rmdir "$MNT"
e2fsck -fn /dev/sdc1
udisksctl power-off -b /dev/sdc

echo ""
echo "=== DONE: NEW 128GB A2 ARCH CARD READY! PUT IT IN vegas & PLUG PHONE IN ==="
