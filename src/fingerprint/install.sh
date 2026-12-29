#!/bin/bash
# Install the fingerprint reader. Run as root on the phone:  ./install.sh FPC-PROGRAM
# FPC-PROGRAM is /vendor/app/mcRegistry/04010000000000000000000000000000.tlbin from this phone's own Android.
# ROOT=dir installs into dir instead, without starting anything (for a trial).
set -euo pipefail
cd "$(dirname "$0")"
SHA=065294be2289eceae4b5a14585bcd6ca351ac95f2073460c886db4330461cc35
R=${ROOT:-} L=${ROOT:-}/usr/local/lib/vegas-fingerprint
[ $# = 1 ] && [ -f "$1" ] || { sed -n '2,4p' "$0" >&2; exit 1; }
[ "$(id -u)" = 0 ] || { echo "Run this as root." >&2; exit 1; }
if [ "$(sha256sum < "$1" | cut -d' ' -f1)" != $SHA ]; then
    echo "This is not the version fpcore.py knows (it uses fixed addresses inside the program). Nothing was changed." >&2
    exit 1
fi
install -d "$L" "$R/usr/local/bin" "$R/usr/share/applications" "$R/etc/systemd/system"
cc -O2 -o "$L/fpsrv" fpsrv.c
[ -x "$L/venv/bin/python" ] || python3 -m venv --system-site-packages "$L/venv"
"$L/venv/bin/python" -c 'import unicorn' 2>/dev/null || "$L/venv/bin/pip" install -q unicorn==2.1.4
install -m600 "$1" "$L/ta.bin"
install -m644 fpcore.py fpd.py live-seq.json "$L/"
install -m755 livegrab.py "$L/"
install -m755 vegas-fingerprint vegas-fingerview "$R/usr/local/bin/"
install -m644 org.vegas.*.desktop "$R/usr/share/applications/"
install -m644 phone-*.service phone-*.path "$R/etc/systemd/system/"
[ -n "$R" ] && { echo "Installed into $R"; exit 0; }
systemctl daemon-reload
systemctl enable phone-fingerprint.service phone-fplive.path
systemctl restart phone-fingerprint.service phone-fplive.path
echo "Installed. Add a finger in Settings > Screen & Display > Screen Lock > Fingerprint."
