# SPDX-License-Identifier: MIT
# Copyright (c) 2026 TheRealMatthew4
# Shared by the setup scripts. Run them on a PC.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
P=${PRIVATE:-$here/private}            # everything taken from your phone lands here. Never share it.
umask 077; mkdir -p "$P"; chmod 700 "$P"
ADB=(adb ${SERIAL:+-s "$SERIAL"})
PHONE=${PHONE:-root@10.55.0.1}
SSH=(ssh ${SSH_KEY:+-i "$SSH_KEY"} -o ConnectTimeout=10 "$PHONE")
die() { echo "STOP: $*" >&2; exit 1; }
root() { "${ADB[@]}" shell "su -c '$1'"; }
need_android_root() { [ "$(root 'id -u' 2>/dev/null | tr -d '\r')" = 0 ] || die "no rooted Android phone on adb (allow root for 'Shell' on the phone)"; }
need_linux() { "${SSH[@]}" 'test "$(id -u)" = 0' || die "cannot log in to the phone's Linux as root at $PHONE"; }
