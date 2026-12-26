#!/bin/bash
# SPDX-License-Identifier: MIT
# Phone in ANDROID (rooted), your SIM in, calls and mobile data working. Records what Android sends to
# the modem, then builds the three files the Linux side needs. Restarts the phone once.
# A real call is made: either dial by hand when asked, or set CALL=<number> to have it dialled.
. "$(dirname "$0")/lib.sh"; need_android_root
B=$P/strace-bundle; [ -f "$B/strace" ] || die "run 1-get-strace.sh first"
D=/data/local/tmp/vegas-rec
S="$D/ld-linux-aarch64.so.1 --library-path $D $D/strace"
tmp=$P/recording
cleanup() { root "rm -rf $D /data/adb/post-fs-data.d/vegas-rec.sh" >/dev/null 2>&1 || true; rm -rf "$tmp"; }
trap cleanup EXIT
mkdir -p "$tmp"

"${ADB[@]}" shell "rm -rf $D; mkdir -p $D"
"${ADB[@]}" push "$B/." $D/ >/dev/null
"${ADB[@]}" shell "chmod 755 $D/*"
cat > "$tmp/hook.sh" <<HOOK
#!/system/bin/sh
# one time: record the modem program from its start, then remove this file
(
  i=0; while [ \$i -lt 600 ]; do p=\$(pidof mtkfusionrild) && break; sleep 0.1; i=\$((i+1)); done
  timeout 150 $S -f -p \$p -e trace=write -xx -s 4096 -o $D/boot.strace
) >/dev/null 2>&1 &
rm -f /data/adb/post-fs-data.d/vegas-rec.sh
HOOK
"${ADB[@]}" push "$tmp/hook.sh" /data/local/tmp/vegas-rec.sh >/dev/null
root "mkdir -p /data/adb/post-fs-data.d; mv /data/local/tmp/vegas-rec.sh /data/adb/post-fs-data.d/; chmod 755 /data/adb/post-fs-data.d/vegas-rec.sh"

echo "1/2  Restarting the phone. Unlock it and leave mobile data on. This takes about four minutes."
"${ADB[@]}" reboot; "${ADB[@]}" wait-for-device
sleep 200
need_android_root

echo "2/2  Recording the call audio set-up"
root "p=\$(pidof android.hardware.audio.service.mediatek); timeout 90 $S -f -p \$p -e trace=write -xx -s 512 -o $D/call.strace >/dev/null 2>&1 &"
sleep 3
if [ -n "${CALL:-}" ]; then
    "${ADB[@]}" shell "am start -a android.intent.action.CALL -d tel:$CALL" >/dev/null
    sleep 14; "${ADB[@]}" shell input keyevent KEYCODE_ENDCALL
else
    read -r -p "     Make a call of about 10 seconds on the phone, hang up, then press Enter here. "
fi
sleep 3
root "pkill -f vegas-re[c]/strace" >/dev/null 2>&1 || true; sleep 2
for f in boot.strace call.strace; do "${ADB[@]}" exec-out "su -c 'cat $D/$f'" > "$tmp/$f"; done
python3 -I "$here/extract-modem-setup.py" "$tmp/boot.strace" "$tmp/call.strace" "$P/files"
echo "OK: three files are in $P/files. Next: restart the phone into Linux, then run 4-install.sh"
