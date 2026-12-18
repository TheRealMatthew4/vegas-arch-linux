#!/bin/sh
# Full CPU and GPU speed for the test; drops back if the phone gets too warm.
G=/sys/class/devfreq/13000000.mali
temp() { for z in /sys/class/thermal/thermal_zone*; do [ "$(cat $z/type)" = "$1" ] && cat $z/temp; done; }
for c in /sys/devices/system/cpu/cpufreq/policy*; do echo performance > $c/scaling_governor; done
echo performance > $G/governor
while [ "$(temp cpu_big1)" -lt 85000 ] && [ "$(temp gpu1)" -lt 75000 ]; do sleep 2; done
echo simple_ondemand > $G/governor
for c in /sys/devices/system/cpu/cpufreq/policy*; do echo sugov_ext > $c/scaling_governor || echo schedutil > $c/scaling_governor; done
echo "performance dropped: cpu=$(temp cpu_big1) gpu=$(temp gpu1)"
