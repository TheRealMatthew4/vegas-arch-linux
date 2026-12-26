#!/bin/bash
# SPDX-License-Identifier: MIT
# Phone in LINUX. Puts everything in place. Existing files are never overwritten.
# MODULES=/folder/with/the/seven/ccci/.ko files (build them from the kernel repository, see SETUP.md)
# DEST=/some/folder installs into that folder on the phone only, for a trial run (nothing is started).
. "$(dirname "$0")/lib.sh"; need_linux
repo=$(cd "$here/.." && pwd); DEST=${DEST:-}
[ -f "$P/android.tar" ] && [ -d "$P/partitions" ] || die "run 2-collect-android.sh first"
[ -f "$P/files/frames-volte.txt" ] || die "run 3-record.sh first"
( cd "$P/partitions" && sha256sum --quiet -c SHA256SUMS ) || die "a partition copy has changed"
for f in vegas-modem-start619 vegas-android-mount; do [ -f "$repo/phone/usr/local/sbin/$f" ] || die "$f not found: keep modem-setup inside the vegas-arch-linux repository"; done
if [ -z "$DEST" ]; then
    : "${MODULES:?set MODULES to the folder with the ccci .ko files}"
    [ "$(ls "$MODULES"/{ccci_util_lib,ccci_auxadc,ccmni,ccci_md_all,ccci_ccif,ccci_dpmaif,ccci_fsm_scp}.ko | wc -l)" = 7 ] || die "modules missing"
    kver=$("${SSH[@]}" uname -r)
    modinfo -F vermagic "$MODULES/ccmni.ko" | grep -q "^$kver " || die "the modules were not built for the phone's kernel $kver"
fi
T="$DEST/opt/android-full"; W="$DEST/var/lib/vegas-modem"
if "${SSH[@]}" "test -e $T/system/build.prop"; then
    echo "Android files already at $T: kept"
else
    echo "Copying Android system files to the phone"
    "${SSH[@]}" "set -e; mkdir -p $T && cd $T && tar -xf -
        mkdir -p dev proc sys data product odm linkerconfig mnt config tmp acct data/local/modem
        [ -e bin ] || ln -s /system/bin bin; [ -e etc ] || ln -s /system/etc etc" < "$P/android.tar"
fi
"${SSH[@]}" "mkdir -p -m 700 $W; mkdir -p $DEST/var/lib/android-data/local/modem $DEST/etc/vegas-phone/private $DEST/usr/local/sbin"
for img in "$P"/partitions/*.img; do
    n=${img##*/}
    "${SSH[@]}" "if [ -e $W/$n ]; then cat >/dev/null; echo '$n: kept the one already there'; else cat > $W/$n.part && mv $W/$n.part $W/$n; fi" < "$img"
done
put() { "${SSH[@]}" "if [ -e $2 ]; then cat >/dev/null; echo '${2##*/}: kept'; else cat > $2 && chmod $3 $2; fi" < "$1"; }
for f in sph-on.hex frames-volte.txt at-volte.txt; do put "$P/files/$f" "$DEST/etc/vegas-phone/private/$f" 600; done
put "$here/prebuilt/libmodemprops.so" "$DEST/var/lib/android-data/local/modem/libmodemprops.so" 644
for f in vegas-modem-start619 vegas-android-mount; do put "$repo/phone/usr/local/sbin/$f" "$DEST/usr/local/sbin/$f" 755; done
[ -z "$DEST" ] || { echo "OK: trial copy in $DEST. Nothing was started."; exit 0; }
"${SSH[@]}" "mkdir -p /usr/lib/vegas-ccci/$kver"
for m in "$MODULES"/*.ko; do "${SSH[@]}" "cat > /usr/lib/vegas-ccci/$kver/${m##*/}" < "$m"; done
tar -C "$repo/src" -cf - phone | "${SSH[@]}" 'rm -rf /root/vegas-phone-src && mkdir -p /root/vegas-phone-src && tar -xf - -C /root/vegas-phone-src && cd /root/vegas-phone-src/phone && sh install.sh'
"${SSH[@]}" sync
echo "OK: installed. Restart the phone, then run 5-check.sh"
