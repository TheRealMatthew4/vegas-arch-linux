#!/bin/bash
# Pause every service's cgroup for a moment, one at a time, and report tasks that will not pause.
self=$(cut -d: -f3 /proc/self/cgroup)
trap 'for f in $(find /sys/fs/cgroup -name cgroup.freeze); do echo 0 > $f 2>/dev/null; done' EXIT
n=0
for dir in $(find /sys/fs/cgroup -mindepth 1 -type d); do
    [ -s $dir/cgroup.procs ] 2>/dev/null || [ -n "$(cat $dir/cgroup.procs 2>/dev/null)" ] || continue
    [ "${dir#/sys/fs/cgroup}" = "$self" ] && continue
    echo 1 > $dir/cgroup.freeze 2>/dev/null || continue
    n=$((n+1))
    for i in $(seq 20); do grep -q "frozen 1" $dir/cgroup.events && break; sleep 0.1; done
    if ! grep -q "frozen 1" $dir/cgroup.events; then
        echo "STUCK ${dir#/sys/fs/cgroup}"
        for p in $(cat $dir/cgroup.procs); do for t in /proc/$p/task/*; do
            s=$(awk '{print $3}' $t/stat 2>/dev/null)
            [ "$(grep -c do_freezer_trap $t/stack 2>/dev/null)" = 0 ] || continue
            echo "  tid ${t##*/} $(cat $t/comm) state=$s wchan=$(cat $t/wchan) cmd=$(tr '\0' ' ' < /proc/$p/cmdline | cut -c1-80)"
            sed 's/^/      /' $t/stack 2>/dev/null | head -8
        done; done
    fi
    echo 0 > $dir/cgroup.freeze
done
echo "probed $n groups"
