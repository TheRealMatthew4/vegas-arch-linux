#!/usr/bin/python3
"""Feed synthetic touch sequences into vegas-longpress --dry-run through a FIFO and report."""
import os, struct, subprocess, sys, time

FIFO = "/tmp/lp-test.fifo"
if os.path.exists(FIFO):
    os.unlink(FIFO)
os.mkfifo(FIFO)

p = subprocess.Popen([sys.argv[1], "--dry-run", "--device", FIFO],
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
w = os.open(FIFO, os.O_WRONLY)
time.sleep(0.4)


def ev(t, c, v):
    return struct.pack("<qqHHi", 0, 0, t, c, v)


def send(*evs):
    os.write(w, b"".join(evs))


def down(slot, tid, x, y):
    send(ev(3, 0x2F, slot), ev(3, 0x39, tid), ev(3, 0x35, x), ev(3, 0x36, y), ev(0, 0, 0))


def move(slot, x, y):
    send(ev(3, 0x2F, slot), ev(3, 0x35, x), ev(3, 0x36, y), ev(0, 0, 0))


def up(slot):
    send(ev(3, 0x2F, slot), ev(3, 0x39, -1), ev(0, 0, 0))


def mark(name):
    send()  # no-op
    print(f"--- {name}", flush=True)
    time.sleep(0.05)


results = []
def case(name, fn, expect):
    before = len(open("/tmp/lp-out.txt").read().splitlines()) if os.path.exists("/tmp/lp-out.txt") else 0
    fn()
    time.sleep(0.2)
    results.append((name, expect))


def tap():
    down(0, 1, 2000, 5000); time.sleep(0.12); up(0); time.sleep(0.3)

def hold():
    down(0, 2, 2000, 5000); time.sleep(1.1); up(0); time.sleep(0.2)

def drag():
    down(0, 3, 2000, 5000); time.sleep(0.15)
    for i in range(1, 8):
        move(0, 2000, 5000 + i * 60); time.sleep(0.05)
    time.sleep(0.9); up(0); time.sleep(0.2)

def jitter():   # small wobble inside slop must still fire
    down(0, 4, 2000, 5000); time.sleep(0.2); move(0, 2020, 5015); time.sleep(0.9); up(0); time.sleep(0.2)

def two_finger():
    down(0, 5, 2000, 5000); time.sleep(0.15); down(1, 6, 2400, 5000); time.sleep(0.9); up(1); up(0); time.sleep(0.2)

def slow_scroll_then_stop():  # moved far, then held still: must NOT fire
    down(0, 7, 2000, 5000); time.sleep(0.1); move(0, 2000, 5400); time.sleep(0.9); up(0); time.sleep(0.2)

seq = [("tap", tap, 0), ("hold", hold, 1), ("drag", drag, 0), ("jitter-in-slop", jitter, 1),
       ("two-finger", two_finger, 0), ("scroll-then-pause", slow_scroll_then_stop, 0)]

counts = []
for name, fn, exp in seq:
    fn()
    counts.append((name, exp))
    print(f"ran {name}", flush=True)

time.sleep(0.3)
os.close(w)
time.sleep(0.2)
p.terminate()
out = p.communicate(timeout=3)[0]
print(out)
fires = [l for l in out.splitlines() if "FIRE" in l]
print(f"total FIRE lines: {len(fires)} (expected {sum(e for _, e in seq)})")
os.unlink(FIFO)
sys.exit(0 if len(fires) == sum(e for _, e in seq) else 1)
