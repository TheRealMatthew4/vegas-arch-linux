#!/bin/bash
# repeated sleep cycles with RTC wake; checks the display after each
WL="runuser -u alarm -- env XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-0"
i=0
for d in 30 150 30 150 30 150 30 150 30 150; do
    i=$((i+1))
    echo off > /run/vegas-screen/ctl; sleep 6
    out=$(/usr/local/sbin/vegas-sleep $d 2>&1); rc=$?
    echo on > /run/vegas-screen/ctl; sleep 5
    timeout 6 $WL grim -s 0.1 /dev/null && after=ok || after=FROZEN
    echo "cycle $i sleep=$d rc=$rc [$(echo "$out" | grep -o 'display .*')] then=$after bars=$(pgrep -cx waybar) lock=$(pgrep -cf '[v]egas-lock$') ok=$(cat /sys/power/suspend_stats/success)"
done
echo done
