"""The button that moves a call between earpiece, speaker, Bluetooth and wired headphones, without a phone."""
import importlib.machinery, importlib.util, os, sys, threading, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.dont_write_bytecode = True
loader = importlib.machinery.SourceFileLoader("phoned", here + "/vegas-phoned")
m = importlib.util.module_from_spec(importlib.util.spec_from_loader("phoned", loader)); loader.exec_module(m)
m.settings = lambda: {}; m.mark_call = lambda on: None; m.NOSLEEP = "/tmp/vegas-test-nosleep"
mix = {}
a = m.Audio.__new__(m.Audio)
a.speaker = a.phones = a.headmic = a.ear = a.going = a.muted = a.text = a.texting = a.blue = a.blue_ready = False
a.level, a.stop, a.thread, a.moving, a.regs = 4, threading.Event(), True, threading.Lock(), bytearray(0x1000)
a.amix = lambda n, v: mix.__setitem__(n, v)
class H:
    name = "Buds"; works = True
    def on(self): time.sleep(.1); return self.works
    def off(self): pass
    def volume(self, l): pass
a.headset = H()
p = m.Phone.__new__(m.Phone); p.audio, p.clients, p.holding, p.awake_until = a, [], False, 0
p.contacts = type("C", (), {"name": lambda s, n: ""})()
p.state = {"radio": "on", "call": "active", "number": "", "waiting": "", "held": "", "speaker": False, "output": "earpiece"}
a.changed = lambda: p.push(bluetooth=a.blue_ready, **p.sound())
end = False
def follow():                               # what the sound thread does with blue_ready
    while not end:
        if a.blue != a.blue_ready: a.route(False, a.blue_ready)
        time.sleep(.01)
threading.Thread(target=follow, daemon=True).start()
def tap():
    now, all_ = p.state["output"], a.outputs()
    p.command({"cmd": "output", "to": all_[(all_.index(now) + 1) % len(all_)]}); first = p.state["output"]
    time.sleep(.3); assert p.state["output"] == first, (first, p.state["output"]); return first
ear = lambda: mix["Left PCM Playback Volume"] != "1023" and mix["Right PCM Playback Volume"] == "720" and mix.get("HPL Mux") != "Audio Playback"
assert a.outputs() == ["earpiece", "speaker", "bluetooth"]
assert tap() == "speaker" and mix["Right PCM Playback Volume"] == "48"
assert tap() == "bluetooth" and a.blue and mix["Left PCM Playback Volume"] == "1023"
assert tap() == "earpiece" and not a.blue and ear()
a.jack = lambda n: True; a.plug(); assert p.state["output"] == "headphones" and mix["PGA_L_Mux"] == "AIN1"
assert tap() == "earpiece" and ear() and mix["PGA_L_Mux"] == "AIN0" and mix["HPL Mux"] == "Open"
assert [tap() for _ in range(3)] == ["speaker", "bluetooth", "headphones"] and mix["HPL Mux"] == "Audio Playback"
a.jack = lambda n: False; a.plug(); assert p.state["output"] == "earpiece" and ear()
for to in ("bluetooth", "earpiece", "bluetooth", "speaker"): p.command({"cmd": "output", "to": to})   # fast taps
time.sleep(1); assert p.state["output"] == "speaker" and not a.blue, p.state["output"]
a.headset.works = False; p.command({"cmd": "output", "to": "bluetooth"}); time.sleep(.3); assert p.state["output"] == "earpiece"
a.headset.name = ""; assert a.outputs() == ["earpiece", "speaker"]
print("output button: all ok", flush=True); end = True; os._exit(0)
