#!/bin/bash
# Pause all services at once (what suspend does), list what will not pause, resume.
self=$(cut -d: -f3 /proc/self/cgroup); out=/run/freezeall.txt; : > $out
groups=$(find /sys/fs/cgroup -mindepth 1 -maxdepth 1 -type d)
# our own parent slice has to stay running: take its other children instead
top=/sys/fs/cgroup/$(echo "$self" | cut -d/ -f2)
list=$(for g in $groups; do [ $g = $top ] && find $top -mindepth 1 -maxdepth 1 -type d ! -path "/sys/fs/cgroup$self" || echo $g; done)
thaw() { for g in $list; do echo 0 > $g/cgroup.freeze 2>/dev/null; done; }
trap thaw EXIT
for g in $list; do echo 1 > $g/cgroup.freeze 2>/dev/null; done
sleep 3
for g in $list; do
    [ -e $g/cgroup.events ] || continue
    grep -q "frozen 1" $g/cgroup.events && continue
    echo "STUCK ${g#/sys/fs/cgroup}" >> $out
    for p in $(find $g -name cgroup.procs -exec cat {} +); do for t in /proc/$p/task/*; do
        grep -q do_freezer_trap $t/stack 2>/dev/null && continue
        echo "  pid $p tid ${t##*/} $(cat $t/comm) $(awk -F') ' '{print substr($NF,1,1)}' $t/stat) wchan=$(cat $t/wchan)" >> $out
        head -8 $t/stack 2>/dev/null | sed 's/^/      /' >> $out
    done; done
done
thaw
echo "done, $(echo $list | wc -w) groups" >> $out
