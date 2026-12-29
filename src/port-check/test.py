"""Runs the check against a pretend phone; needs no phone."""
import importlib.machinery, importlib.util, os, tempfile, time
root = tempfile.mkdtemp(); os.environ["PORT_CHECK_ROOT"] = root
here = os.path.dirname(os.path.abspath(__file__))
loader = importlib.machinery.SourceFileLoader("pc", here + "/vegas-port-check")
pc = importlib.util.module_from_spec(importlib.util.spec_from_loader("pc", loader)); loader.exec_module(pc)
def put(path, text):
    os.makedirs(os.path.dirname(root + path), exist_ok=True); open(root + path, "w").write(text)
def state(gate, role, partner):
    put("/sys/class/regulator/regulator.25/name", "usb_otg_gate\n"); put("/sys/class/regulator/regulator.25/state", gate)
    put("/sys/class/typec/port0/power_role", role); p = root + "/sys/class/typec/port0/port0-partner"
    if partner: os.makedirs(p, exist_ok=True)
    elif os.path.exists(p): os.rmdir(p)
for name, s, want in (("drive", ("enabled", "[source] sink", True), False), ("charger", ("disabled", "source [sink]", True), False),
                      ("nothing", ("disabled", "source [sink]", False), False), ("charger, stuck", ("enabled", "source [sink]", True), True),
                      ("nothing, stuck", ("enabled", "[source] sink", False), True)):
    state(*s); assert pc.stuck() == want, name
class End(Exception): pass
def run(steps, heal):
    done, n = [], [0]
    def sleep(_):
        n[0] += 1
        if n[0] > steps: raise End
    pc.time.sleep = sleep; pc.save = lambda: None
    def reset():
        done.append(n[0])
        if heal: state("disabled", "source [sink]", True)
    pc.reset = reset; state("enabled", "source [sink]", True)
    try: pc.main()
    except End: pass
    return done
import sys; sys.argv = ["x"]
assert run(30, True) == [3]; assert run(60, False) == [3, 6, 9]
print("all ok")
