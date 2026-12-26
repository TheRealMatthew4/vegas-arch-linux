#!/bin/bash
# SPDX-License-Identifier: MIT
# Phone in LINUX, a few minutes after starting. Changes nothing.
. "$(dirname "$0")/lib.sh"; need_linux
"${SSH[@]}" 'bad=0
t() { if eval "$2" >/dev/null 2>&1; then echo "PASS  $1"; else echo "FAIL  $1"; bad=1; fi; }
t "modem modules loaded"      "grep -q ^ccci_md_all /proc/modules"
t "modem running"             "dmesg | grep -q \"md_state change from 3 to 4\" || test -e /run/vegas-modem-booted"
t "modem command port"        "test -e /dev/ttyC0"
t "phone service running"     "systemctl is-active phone-calls.service"
t "three private files"       "test -s /etc/vegas-phone/private/sph-on.hex -a -s /etc/vegas-phone/private/frames-volte.txt -a -s /etc/vegas-phone/private/at-volte.txt"
t "mobile network interface"  "ip -6 addr show scope global | grep -q ccmni || ip link show | grep -q \"ccmni.*UP\""
exit $bad' && echo "OK: now make a test call, send a text, and turn Wi-Fi off and load a web page." || die "see the FAIL lines, then SETUP.md 'If something fails'"
