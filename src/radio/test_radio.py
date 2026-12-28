#!/usr/bin/python3
# SPDX-License-Identifier: MIT
"""Runs the radio without its window, into a silent output: test_radio.py OUTPUT_NAME"""
import importlib.machinery as m, importlib.util as u, sys, threading, time
l = m.SourceFileLoader("r", "/usr/local/bin/vegas-radio"); r = u.module_from_spec(u.spec_from_loader("r", l)); l.exec_module(r)
t0 = time.monotonic()
def show(s):
    print(f"{time.monotonic()-t0:5.1f}", {k: s[k] for k in ("on", "busy", "freq", "name", "call", "text", "rssi", "jack", "out", "problem")}, "stations", s["stations"], flush=True)
if len(sys.argv) > 2:      # any second word: play at volume 0
    real = r.subprocess.Popen
    r.subprocess.Popen = lambda a, **k: real(a[:-1] + ["--volume", "0", "-"] if a[0] == "pw-cat" else a, **k)
rad = r.Radio(show); rad.state["out"] = sys.argv[1]; rad.start(); time.sleep(1)
print("outputs", rad.state["outputs"])
rad.do("on"); time.sleep(6)
if len(sys.argv) > 2:
    for out in sys.argv[2:]:
        rad.do("out", out); time.sleep(4)
        print(out, "alive", rad.sound.alive(), "sinks", r.sinks())
    e = threading.Event(); rad.do("quit", e); print("quit", e.wait(8)); sys.exit()
rad.do("scan"); time.sleep(8)
rad.do("tune", 1015); time.sleep(6)
print("sound alive", rad.sound.alive())
e = threading.Event(); rad.do("quit", e); print("quit", e.wait(8))
