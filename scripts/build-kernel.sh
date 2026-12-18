#!/bin/bash
# Builds the Moto G Power 2026 (XT2617V / vegas) Arch Linux GKI 5.15.189 kernel
# with built-in non-destructive /archinit and verifies KMI CRCs against all 399
# stock vendor_boot + vendor_dlkm kernel modules.
set -euo pipefail

BASE=$HOME/vegas-arch-linux
K="$BASE/kernel/src"
O="$BASE/kernel/out"
CLANG="$BASE/kernel/clang"
TOOLS="$BASE/build-tools"

export PATH="$CLANG/bin:$TOOLS/bin:$PATH"
export LD_LIBRARY_PATH="$TOOLS/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

mkdir -p "$O" "$BASE/out"
chmod +x "$BASE/initramfs/archinit" "$BASE/initramfs/busybox"

echo "=== 1. Compiling tiny static reboot-bootloader helper ==="
"$CLANG/bin/clang" --target=aarch64-linux-gnu -nostdlib -static -ffreestanding \
  -fno-stack-protector -O2 -fuse-ld=lld \
  -o "$BASE/initramfs/reboot-bootloader" \
  "$BASE/reference-motopad/scripts/reboot-bootloader.c"

cat > "$BASE/kernel/initramfs.list" <<EOF
dir /dev 755 0 0
nod /dev/console 600 0 0 c 5 1
dir /archbin 755 0 0
file /archbin/busybox $BASE/initramfs/busybox 755 0 0
file /archbin/reboot-bootloader $BASE/initramfs/reboot-bootloader 755 0 0
file /archinit $BASE/initramfs/archinit 755 0 0
EOF

echo "=== 2. Merging stock.config + arch-fragment.config ==="
grep -v '^CONFIG_UNUSED_KSYMS_WHITELIST=' "$BASE/stock/stock.config" > "$O/.config"
"$K/scripts/kconfig/merge_config.sh" -m -O "$O" "$O/.config" "$BASE/kernel/arch-fragment.config" >/dev/null

MK=(make -C "$K" O="$O" ARCH=arm64 LLVM=1 LLVM_IAS=1 CROSS_COMPILE=aarch64-linux-gnu-)
"${MK[@]}" -s olddefconfig

for want in MODULE_SCMVERSION DEBUG_INFO_BTF_MODULES CFI_CLANG DEVTMPFS FHANDLE VT AUTOFS_FS; do
  grep -q "^CONFIG_$want=y" "$O/.config" || { echo "ABORT: CONFIG_$want lost!"; exit 2; }
done

echo "--- Config diff vs stock.config ---"
diff <(grep -E '^(# )?CONFIG_' "$BASE/stock/stock.config" | sort) \
     <(grep -E '^(# )?CONFIG_' "$O/.config" | sort) | head -n 60 || true

echo "=== 3. Building Image.gz + vmlinux.symvers ($(nproc) jobs) ==="
time "${MK[@]}" HOSTCFLAGS="-DOPENSSL_IS_BORINGSSL" KBUILD_BUILD_USER=archvegas KBUILD_BUILD_HOST=fedora -j"$(nproc)" Image.gz > "$BASE/kernel/build.log" 2>&1 || {
  echo "BUILD FAILED! Last 40 lines of build.log:"
  tail -n 40 "$BASE/kernel/build.log"
  exit 1
}

tail -n 12 "$BASE/kernel/build.log"
ls -lh "$O/arch/arm64/boot/Image.gz" "$O/vmlinux.symvers"

echo "=== 4. Running offline KMI CRC check against all 399 stock vegas modules ==="
python3 "$BASE/scripts/check-kmi.py"

echo "=== 5. Packing RAM-only boot-archvegas.img (header v4, matching stock boot_a) ==="
mkbootimg --header_version 4 --kernel "$O/arch/arm64/boot/Image.gz" -o "$BASE/out/boot-archvegas.img"
ls -lh "$BASE/out/boot-archvegas.img"
echo "ALL_KERNEL_BUILD_AND_KMI_CHECKS_PASSED"
