import os, select, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wlwin
w = wlwin.Windows()
end = time.time() + 1.5
while time.time() < end:
    if select.select([w.sock], [], [], 0.3)[0]:
        w.process()
for oid, h in w.windows():
    print(oid, repr(h["app_id"]), repr(h["title"]), sorted(h["states"]), h["used"], w.identifier(oid))
print("ignored:", [(h["app_id"]) for h in w.handles.values() if h["app_id"].lower() in wlwin.IGNORE])
