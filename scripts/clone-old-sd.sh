#!/bin/bash
set -euo pipefail

OUT=$HOME/vegas-arch-linux/out/archvegas-xfce-clone.tar
MNT=/tmp/old_arch

# Verify /dev/sdc is a removable USB ~30G card with archvegas label
RM=$(lsblk -ndo RM /dev/sdc)
TRAN=$(lsblk -ndo TRAN /dev/sdc)
LABEL=$(lsblk -ndo LABEL /dev/sdc1)
if [ "$RM" != "1" ] || [ "$TRAN" != "usb" ] || [ "$LABEL" != "archvegas" ]; then
  echo "STOP: /dev/sdc1 does not look like the removable archvegas microSD (RM=$RM TRAN=$TRAN LABEL=$LABEL)"
  exit 1
fi

mkdir -p "$MNT"
mountpoint -q "$MNT" || mount -o ro /dev/sdc1 "$MNT"

echo "=== Archiving working Arch XFCE rootfs from /dev/sdc1 (live progress every ~50 MB) ==="
rm -f "$OUT"
tar --numeric-owner --xattrs --xattrs-include='*' --acls \
    --checkpoint=5000 --checkpoint-action=totals \
    -cpf "$OUT" -C "$MNT" .

chown TheRealMatthew4:TheRealMatthew4 "$OUT"
umount "$MNT"
rmdir "$MNT"
udisksctl power-off -b /dev/sdc

echo ""
ls -lh "$OUT"
echo "=== DONE: SAFE TO UNPLUG OLD 32GB CARD AND INSERT NEW 128GB A2 CARD ==="
