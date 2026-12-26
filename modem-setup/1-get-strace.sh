#!/bin/bash
# SPDX-License-Identifier: MIT
# Phone in LINUX. Copies the phone's own strace program (and its libraries) to the PC, for step 3.
. "$(dirname "$0")/lib.sh"; need_linux
"${SSH[@]}" 'command -v strace >/dev/null' || die "strace is not installed on the phone: pacman -S strace"
rm -rf "$P/strace-bundle"; mkdir -p "$P/strace-bundle"
"${SSH[@]}" 'set -e; b=$(command -v strace)
  tar -chf - --transform "s,.*/,," $b $(ldd $b | grep -oE "/[^ ]+" ) 2>/dev/null' | tar -xf - -C "$P/strace-bundle"
[ -f "$P/strace-bundle/strace" ] && [ -f "$P/strace-bundle/ld-linux-aarch64.so.1" ] || die "the copy is incomplete"
echo "OK: strace saved. Next: restart the phone into Android, then run 2-collect-android.sh"
