#!/usr/bin/python3
"""Asks the window in front to close. Runs as the desktop's user; prints one JSON line.

front.py look | close
{"front": app id or "", "title", "closed": true|false}. Leaves with 1 if the desktop does not answer.
"""
import json
import select
import sys
import time

sys.path.insert(0, "/usr/local/lib/vegas-switcher")
import wlwin


def run(w, seconds, until=lambda: False):
    end = time.monotonic() + seconds
    while time.monotonic() < end and not until():
        if select.select([w.sock], [], [], 0.05)[0]:
            w.process()


w = wlwin.Windows()
run(w, 1.0, lambda: any(wlwin.ACTIVATED in h["states"] for _o, h in w.windows()))
if w.wlr is None:
    sys.exit(1)
front = next(((o, h) for o, h in w.windows() if wlwin.ACTIVATED in h["states"] and wlwin.MINIMIZED not in h["states"]),
             None)
out = {"front": "", "title": "", "closed": False}
if front:
    oid, h = front
    out.update(front=h["app_id"] or h["title"] or "window", title=h["title"])
    if sys.argv[1:] == ["close"]:
        w.close(oid)
        gone = lambda: oid not in dict(w.windows())
        run(w, 2.0, gone)
        out["closed"] = gone()
print(json.dumps(out))
