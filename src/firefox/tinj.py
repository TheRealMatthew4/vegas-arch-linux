#!/usr/bin/env python3
# tinj.py tap X Y | hold X Y MS | swipe X1 Y1 X2 Y2 MS  -- coords in screenshot px (540x1194 grid); raw = css*8
import os, struct, sys, time
fd = os.open("/dev/input/event3", os.O_WRONLY)
def ev(t, c, v):
    now = time.time(); os.write(fd, struct.pack("llHHi", int(now), int((now % 1) * 1e6), t, c, v))
def syn(): ev(0, 0, 0)
def pos(x, y): ev(3, 0x35, int(x * 8)); ev(3, 0x36, int(y * 8))
def down(x, y): ev(3, 0x2f, 0); ev(3, 0x39, 1234); pos(x, y); ev(1, 0x14a, 1); syn()
def move(x, y): ev(3, 0x2f, 0); pos(x, y); syn()
def up(): ev(3, 0x2f, 0); ev(3, 0x39, -1); ev(1, 0x14a, 0); syn()
a = sys.argv[1]; n = [float(v) for v in sys.argv[2:]]
if a == "tap": down(n[0], n[1]); time.sleep(.07); up()
elif a == "hold": down(n[0], n[1]); time.sleep(n[2] / 1000); up()
elif a == "swipe":
    x1, y1, x2, y2, ms = n; steps = max(8, int(ms / 16)); down(x1, y1)
    for i in range(1, steps + 1):
        f = i / steps; move(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f); time.sleep(ms / 1000 / steps)
    up()
elif a == "dragto":  # long-press then drag: x1 y1 x2 y2 holdms
    x1, y1, x2, y2, hold = n; down(x1, y1); time.sleep(hold / 1000)
    for i in range(1, 21): f = i / 20; move(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f); time.sleep(.03)
    time.sleep(.2); up()
