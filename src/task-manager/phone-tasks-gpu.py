#!/usr/bin/python3
"""Counts graphics work per app while Task Manager is open.

systemd starts this when Task Manager connects to /run/phone-tasks.sock. The counters go off again when the last
connection ends, also after a crash of the app."""
import glob
import select
import socket

SWITCH = glob.glob("/sys/bus/platform/drivers/panfrost/*.gpu/profiling")


def counters(on):
    for p in SWITCH:
        try:
            with open(p, "w") as f:
                f.write("1" if on else "0")
        except OSError as e:
            print("graphics counters:", e, flush=True)


door, guests = socket.socket(fileno=3), []
try:
    while True:
        ready = select.select([door, *guests], [], [], 2 if guests else 5)[0]
        if door in ready:
            guests.append(door.accept()[0])
        for g in [g for g in guests if g in ready]:
            try:
                gone = not g.recv(64)
            except OSError:
                gone = True
            if gone:
                guests.remove(g)
                g.close()
        if not guests and not ready:
            break
        counters(bool(guests))                      # again and again: phone-force-close turns them off after use
finally:
    counters(False)
