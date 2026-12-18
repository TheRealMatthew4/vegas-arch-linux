#!/bin/sh
# Swap to Panfrost and start the Tux desktop. A restart undoes everything.
systemd-run --quiet --on-active=6min systemctl reboot    # failsafe
systemctl kill -s KILL vegas-hdos-window; systemctl stop --no-block vegas-hdos-window vegas-touchboost
systemctl stop getty@tty1; systemctl stop user@1000; sleep 3; pkill -x labwc
for i in $(seq 30); do [ "$(awk '/^mali_kbase/{print $3}' /proc/modules)" = 0 ] && break; sleep 1; done
sync
timeout 30 rmmod mali_kbase_mt6835 || { echo "rmmod failed"; exit 1; }
insmod /tmp/gpu-sched.ko && insmod /tmp/panfrost.ko || { echo "insmod failed"; exit 1; }
sleep 2; mkdir -p /tmp/pf/labwc; printf '<?xml version="1.0"?>\n<labwc_config/>\n' > /tmp/pf/labwc/rc.xml
chown -R alarm /tmp/pf; chmod -R a+rX /tmp/pf; chmod +x /tmp/pf/desk.sh; chvt 1; sync
systemd-run --unit=pfdesk --collect -p User=alarm -p PAMName=login -p TTYPath=/dev/tty1 -p StandardInput=tty \
  -p StandardOutput=file:/tmp/pf/desk.log -p StandardError=inherit /tmp/pf/desk.sh
sleep 18
echo "desk=$(systemctl is-active pfdesk) tux=$(pgrep -fc pf/tux.py)"
grep -E "pad: |GL renderer|Created GBM|EGL vendor|rror|ailed" /tmp/pf/desk.log | cut -c1-160 | head -40
echo ---; cat /tmp/pf/tux.log | head -8
cp /tmp/pf/desk.log /root/wlr-mesa/desk.log; sync
