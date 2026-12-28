"""The automatic service against a simulated charger, pump and battery. No hardware, no waiting."""
import importlib.machinery, importlib.util
l = importlib.machinery.SourceFileLoader("p", "vegas-pump"); p = importlib.util.module_from_spec(importlib.util.spec_from_loader("p", l)); l.exec_module(p)
PORT = "/PORT/"
class End(Exception): pass
class W:
    def __init__(s, soc=.3, temp=300, vmax=11e6, imax=5e6, end=3600, events=(), heat=0):
        s.t, s.soc, s.temp, s.end, s.heat = 1e6, soc, temp, end, heat
        s.t0, s.plug, s.vmax, s.imax = s.t, True, vmax, imax
        s.online, s.volts, s.on, s.pet, s.break_pump = 1, 9e6, False, 0, False
        s.events, s.log, s.peak, s.maxv, s.sessions, s.hung = sorted(events, key=lambda e: e[0]), [], 0, 0, 0, 0
    def ocv(s): return 3.55e6 + .93e6 * s.soc
    def ibus(s):
        if not (s.on and s.plug and s.online == 2): return 0
        return max(0, (s.volts - 2 * s.ocv() - .5e6 * .3) / (.3 + 4 * .07))
    def ibat(s):
        main = (0 if not s.plug else .6e6 if s.online == 2 or p.FLAG in F else 2.7e6)
        return 2 * s.ibus() + main if s.plug else -.4e6
    def vbat(s): return s.ocv() + s.ibat() * .07
    def sleep(s, d):
        while d > 0:
            x = min(d, .5); d -= x; s.t += x; s.soc = min(1, s.soc + s.ibat() * x / 3600 / 5e6)
            s.temp += s.heat * x * (s.ibat() / 5e6 if s.on else -1)
            if s.on: s.peak = max(s.peak, s.ibat()); s.maxv = max(s.maxv, s.vbat())
            if s.on and s.t - s.pet > 5: s.on = False
            while s.events and s.t - s.t0 >= s.events[0][0]: s.events.pop(0)[1](s)
        if s.t - s.t0 > s.end: raise End
class Pump:
    def __init__(s): pass
    def setup(s): W_.on = False
    def enable(s, on): W_.on = on and not W_.break_pump; W_.pet = W_.t; W_.sessions += on
    def pet_(s): W_.pet = W_.t
    pet = pet_
    def switching(s): return W_.on and W_.ibus() > 0
    def ibus(s): return W_.ibus()
    def vbus(s): return W_.volts
    def die(s): return 450
    def flags(s): return "sim"
def unplug(w): w.plug, w.online = False, 0
def plug(w): w.plug, w.online, w.volts = True, 1, 9e6
def go(**k):
    global W_, F
    W_, F = W(**k), {}
    def read(f):
        a = f.rsplit("/", 1)[1]
        if f.startswith(PORT):
            return str(int({"online": W_.online, "voltage_max": W_.vmax, "current_max": W_.imax}[a])) if a != "usb_type" else "PD_PPS"
        return F[f]
    def write(f, v):
        if f == PORT + "online": W_.online = int(v); W_.volts = 9e6
        else: F[f] = str(v)
    def ask(f, v):
        if not W_.plug: raise p.Stop("charger keeps refusing")
        W_.sleep(.25)
        if f.endswith("online"): W_.online = v
        if f.endswith("voltage_now"): assert v <= W_.vmax; W_.volts = v
        if f.endswith("current_now"): assert v <= W_.imax
    p.read, p.write, p.ask, p.Pump, p.pd = read, write, ask, Pump, lambda: PORT
    p.battery = lambda: (int(W_.vbat()), int(W_.ibat()), int(W_.temp // 10 * 10), int(W_.soc * 100))
    p.pps_charger = lambda: W_.plug
    class T: time = staticmethod(lambda: W_.t); sleep = staticmethod(lambda d: W_.sleep(d))
    p.time = T
    class O:
        path = type("P", (), {"exists": staticmethod(lambda f: f in F), "basename": staticmethod(str)})
        unlink = staticmethod(lambda f: F.pop(f)); getpid = staticmethod(lambda: 1)
    p.os = O
    p.subprocess = type("S", (), {"run": staticmethod(lambda *a, **k: None)})
    p.print = lambda *a, **k: W_.log.append(" ".join(map(str, a)))
    try: p.auto()
    except End: pass
    return W_
ends = lambda w: [x for x in w.log if "back to" in x]
def show(n, w): print(f"{n}: sessions {w.sessions}, peak {w.peak/1e6:.2f} A, max {w.maxv/1e6:.3f} V, {w.soc:.0%}, {w.temp/10:.0f} C; {ends(w)[:3]}")
w = go(); show("full charge", w); assert w.sessions == 1 and 5.4e6 < w.peak < 6.1e6 and w.maxv < 4.5e6 and "as fast" in ends(w)[0] and not w.on and w.online == 1 and not {p.FLAG, p.NOSLEEP} & set(F)
w = go(events=[(120, unplug), (300, plug)], end=500); show("unplug, replug", w); assert w.sessions == 2 and "unplugged" in ends(w)[0]
w = go(events=[(120, unplug)], end=200); assert not w.on and not {p.FLAG, p.NOSLEEP} & set(F); show("unplugged", w)
w = go(soc=.95); show("nearly full", w); assert w.sessions == 0
w = go(temp=460, end=600); show("hot battery", w); assert w.sessions == 0
w = go(temp=100, end=600); show("cold battery", w); assert w.sessions == 0
w = go(vmax=5.9e6, end=900); show("low-voltage charger", w); assert w.sessions == 0 and w.online == 1
w = go(imax=2e6, end=900); show("weak charger", w); assert w.sessions == 0
w = go(imax=3e6, end=300); show("3 A charger", w); assert w.sessions == 1 and 4.5e6 < w.peak < 5.4e6
w = go(heat=.25, end=2400); show("heating up", w); assert w.temp < 460 and w.sessions > 1
def brk(w): w.break_pump = True; w.on = False
w = go(events=[(60, brk)], end=1500); show("pump fails", w); assert w.sessions == 3 and "three failures" in " ".join(w.log)
w = go(events=[(600, lambda w: F.__setitem__(p.HOLD, ""))], end=1800); show("80 % limit", w); assert w.sessions == 1 and not w.on and "limit" in ends(w)[0]
assert [p.volt_limit(5.8, v) for v in (4_300_000, 4_320_000, 4_445_000)] == [5.8, 5.2, 4.0] and p.volt_limit(5.2, 4_200_000) == 5.2
W_, F = W(), {p.NOSLEEP: "mine"}; p.drop_flags(); assert p.NOSLEEP in F
print("automatic service: all cases ok")
