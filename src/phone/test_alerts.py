"""Emergency alerts from the modem's text to the screen state, without a modem. Run on a PC."""
import importlib.machinery, importlib.util, os, sys, tempfile, threading, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.dont_write_bytecode = True
import cbs
tmp = tempfile.mkdtemp()
loader = importlib.machinery.SourceFileLoader("phoned", here + "/vegas-phoned")
m = importlib.util.module_from_spec(importlib.util.spec_from_loader("phoned", loader)); loader.exec_module(m)
sys.path.insert(0, here)
calls = []
m.NOSLEEP = tmp + "/nosleep"; m.ALERT = tmp + "/tone.wav"
m.settings = lambda: {}; m.mark_call = lambda on: None; m.buzz = lambda ms: calls.append(("buzz", ms))
m.ALERT_BEAT[:] = [(.02, .01)] * 2
class R: stdout = "Volume: 0.30\n"; returncode = 0
def as_user(*a, **k):
    calls.append(a); return R
m.as_user = as_user
class Proc:
    def __init__(self, a): calls.append(("play", a[-1])); self.code = None
    def poll(self): return self.code
    def wait(self, *_): self.code = 0
    def terminate(self): calls.append(("stopped",))
m.subprocess.Popen = lambda a, **k: Proc(a)
p = m.Phone.__new__(m.Phone)
p.contacts = type("C", (), {"name": lambda s, n: ""})(); p.audio = type("A", (), {"jack": lambda s, n: False})()
p.own, p.clients, p.reports, p.holding = "", [], [], False
p.alerts = cbs.Alerts(tmp + "/alerts.json"); p.alert_call = m.AlertCall(p); p.alert_lock = threading.RLock()
p.showing, p.awake_until, p.heard, p.broadcast = [], 0, "", []
p.state = {"radio": "on", "call": "idle", "number": "", "waiting": "", "held": "", "alert": None}
real = m.AlertCall.show; m.AlertCall.show = lambda s: calls.append(("show",))
def feed(channel, serial, text):
    raw = "\r\n+CBM: 256\r\n" + cbs.encode(channel, serial, text) + "\r\n"
    for i in range(0, len(raw), 100):                   # in pieces, as it comes from the modem
        p.watch(raw[i:i + 100])
    p.watch("AT+CLCC\r\r\nOK\r\n"); p.alarms(); time.sleep(.15)
feed(4371, 5, "Flash flood warning. " * 20)
a = p.state["alert"]
assert a["kind"] == "extreme" and a["text"].startswith("Flash flood") and os.path.exists(m.NOSLEEP)
assert ("show",) in calls and ("play", m.ALERT) in calls and ("buzz", 20) in calls
vol = [c for c in calls if "set-volume" in c]; assert [c[-1] for c in vol] == ["0.90", "0.30"], vol
n = len(calls); feed(4371, 5, "Flash flood warning. " * 20); assert len(calls) == n             # repeat: quiet
p.alert_example(); assert p.state["alert"] is a                                                  # never over a real one
feed(4379, 6, "AMBER"); assert p.state["alert"]["kind"] == "amber"
p.alert_ok(p.state["alert"]["id"]); assert p.state["alert"] is a                                 # the older one is next
p.alert_ok(a["id"]); assert p.state["alert"] is None and not os.path.exists(m.NOSLEEP)
calls.clear(); p.alert_example(); time.sleep(.1)
assert p.state["alert"]["example"] and calls == [("show",)] and len(p.alerts.all) == 2           # no sound, not kept
feed(4373, 7, "Real"); assert not p.state["alert"].get("example")
p.alert_ok(p.state["alert"]["id"]); assert p.state["alert"] is None                              # the example is gone
R.stdout = "Volume: 0.30 [MUTED]\n"; calls.clear(); feed(4373, 8, "Muted"); assert not [c for c in calls if c[0] == "play"]
calls.clear(); feed(4370, 9, "National"); assert ("play", m.ALERT) in calls and calls[-1][-1] == "1"
p.state["call"] = "active"; calls.clear(); feed(4370, 10, "In a call"); assert not [c for c in calls if c[0] == "play"]
m.make_alert_tone(); print("alerts: all ok, tone", os.path.getsize(m.ALERT) // 192000, "s", flush=True)
os._exit(0)
