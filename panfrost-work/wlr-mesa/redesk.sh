#!/bin/sh
# Restart only the test desktop; the panfrost driver stays loaded.
timeout 100 systemctl stop pfdesk 2>/dev/null
# games live in the desktop's login session, which stopping the unit does not end
for s in $(loginctl list-sessions --no-legend | awk '$3=="alarm" && /tty1/{print $1}'); do timeout 20 loginctl terminate-session $s; done; sleep 3
for n in java labwc Xwayland.real grim; do pkill -u alarm -x $n; done
for i in $(seq 100); do [ "$(systemctl is-active user@1000)" != deactivating ] && break; sleep 1; done
rm -f /tmp/pf/desk.log /tmp/pf/hdos.log
[ -n "$NEWLIB" ] && cp --remove-destination "$NEWLIB" /usr/local/pad-mesa/lib/libwlroots-0.20.so
echo leftovers=$(pgrep -u alarm -fc 'hdos-start|hdos\.|labwc')
rm -rf /tmp/pf/go-hdos /tmp/pf/fps; mkdir -p /tmp/pf/fps; chown -R alarm /tmp/pf; chmod -R a+rX /tmp/pf; chvt 1
systemd-run --quiet --unit=pfdesk --collect -p User=alarm -p PAMName=login -p TTYPath=/dev/tty1 -p StandardInput=tty \
  -p StandardOutput=file:/tmp/pf/desk.log -p StandardError=inherit /tmp/pf/hdos-desk.sh
sleep 9
A="runuser -u alarm -- env XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-0"
timeout 8 $A wlr-randr | grep -E "Scale|Transform"
ok=0; for i in 1 2 3; do timeout 8 $A grim -s 0.25 /tmp/pf/probe.png && ok=$((ok+1)); sleep 1; done
echo drawing=$ok/3
grep -E "commit 0x10|pick primary|doesn.t support" /tmp/pf/desk.log | cut -c1-140 | head -5
