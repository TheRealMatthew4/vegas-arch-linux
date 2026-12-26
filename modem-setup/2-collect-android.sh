#!/bin/bash
# SPDX-License-Identifier: MIT
# Phone in ANDROID (rooted). Copies Android's system files and the radio partitions to the PC.
# Only reads from the phone. The partition copies contain your IMEI: they stay in private/.
. "$(dirname "$0")/lib.sh"; need_android_root
free=$(df -Pk "$P" | awk 'NR==2 {print int($4/1048576)}'); [ "$free" -ge 10 ] || die "need 10 GB free for $P, have $free GB"

echo "1/2  Android system files (a few GB)"
"${ADB[@]}" exec-out "su -c 'cd / && tar --exclude=apex/*@* --exclude=system/product --exclude=system/system_ext --exclude=*.apk --exclude=*.odex --exclude=*.vdex -cf - system system_ext vendor odm apex 2>/dev/null'" > "$P/android.tar" || true
list=$(tar -tf "$P/android.tar") || die "the system copy is damaged"
for f in vendor/bin/ccci_mdinit vendor/bin/ccci_rpcd apex/com.android.runtime/bin/linkerconfig system/build.prop; do
    grep -qx "$f" <<<"$list" || die "$f is missing from the copy"
done

echo "2/2  Radio partitions"
slot=$("${ADB[@]}" shell getprop ro.boot.slot_suffix | tr -d '\r')
mkdir -p "$P/partitions"
for p in nvram nvdata nvcfg protect1 protect2 persist proinfo md1img; do
    src=$p; out=$p
    [ $p = md1img ] && { src=md1img${slot:-_a}; out=md1img_a; }
    want=$(root "blockdev --getsize64 /dev/block/by-name/$src" | tr -d '\r')
    "${ADB[@]}" exec-out "su -c 'dd if=/dev/block/by-name/$src bs=1048576 2>/dev/null'" > "$P/partitions/$out.img"
    [ "$(stat -c %s "$P/partitions/$out.img")" = "$want" ] || die "$src copied with the wrong size"
    echo "     $src  $want bytes"
done
( cd "$P/partitions" && sha256sum ./*.img > SHA256SUMS )
echo "OK: copied. Keep $P/partitions as a backup. Next: 3-record.sh"
