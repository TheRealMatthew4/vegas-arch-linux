#!/bin/sh
# Swap to Panfrost and start HDOS Beta on a bare desktop. A restart undoes everything.
systemctl kill -s KILL vegas-hdos-window; systemctl stop --no-block vegas-hdos-window vegas-touchboost
systemctl stop getty@tty1; systemctl stop user@1000; sleep 3; pkill -x labwc
for i in $(seq 30); do [ "$(awk '/^mali_kbase/{print $3}' /proc/modules)" = 0 ] && break; sleep 1; done
sync
timeout 30 rmmod mali_kbase_mt6835 || { echo "rmmod failed"; exit 1; }
insmod /tmp/gpu-sched.ko && insmod /tmp/panfrost.ko || { echo "insmod failed"; exit 1; }
sleep 2; mkdir -p /tmp/pf/labwc /tmp/pf/fps; cp /etc/xdg/labwc/rc.xml /tmp/pf/labwc/rc.xml
chown -R alarm /tmp/pf; chmod -R a+rX /tmp/pf; chmod +x /tmp/pf/hdos-desk.sh; chvt 1; sync
systemd-run --quiet --unit=pfperf --collect sh /tmp/pf/perf.sh
systemd-run --quiet --unit=pfdesk --collect -p User=alarm -p PAMName=login -p TTYPath=/dev/tty1 -p StandardInput=tty \
  -p StandardOutput=file:/tmp/pf/desk.log -p StandardError=inherit /tmp/pf/hdos-desk.sh
sleep 40
echo "desk=$(systemctl is-active pfdesk) hdos=$(pgrep -fc hdos.Main) gpu=$(cat /sys/class/devfreq/13000000.mali/cur_freq)"
grep -E "GL renderer|Xwayland|pad: DSI|\[ERROR\]" /tmp/pf/desk.log | cut -c1-150 | head -12
grep -iE "exception|error|fail" /tmp/pf/hdos.log | grep -viE "JX_|token|session" | head -8 | cut -c1-200
dmesg | grep -iE "panfrost.*(fault|timeout|error)|Unable to handle|Oops|pending event" | tail -4 | cut -c1-180
