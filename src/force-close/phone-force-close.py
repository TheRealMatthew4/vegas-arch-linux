#!/usr/bin/python3
"""Hold both volume buttons for 2 seconds: closes the app that hogs the phone.

Works while the desktop is stuck, because it reads the buttons itself and does not use the graphics chip.
If one app keeps the graphics chip busy, that one is closed. Otherwise the app in front is asked to close, and forced
if it does not react. If the desktop does not answer, the app that uses the processor most is closed. The desktop's
own programs are never closed. One long buzz: closed. Two short buzzes: nothing to close. Three: it did not work.

--dry-run        only say what would be closed
--now            check once and leave (with --dry-run: just look)
--device NAME    listen to this input device only (for tests)
"""
import array
import fcntl
import glob
import json
import os
import pwd
import select
import signal
import struct
import subprocess
import sys
import time

EV_KEY, DOWN, UP = 1, 114, 115
EV_FMT = "llHHi"
EV_SIZE = struct.calcsize(EV_FMT)
EVIOCGRAB = 0x40044590
HOLD = 2.0
SCREEN = "/run/vegas-screen/state"
PROFILING = glob.glob("/sys/bus/platform/drivers/panfrost/*.gpu/profiling")
UID = pwd.getpwnam("alarm").pw_uid
# Of the graphics chip, of one core, KiB. An ordinary app (Discord in Chromium) reached 30 % of the graphics chip.
GPU_SHARE, GPU_SHARE_STUCK, CPU_SHARE, GPU_MEMORY = 0.60, 0.30, 0.60, 150 * 1024
TICKS = os.sysconf("SC_CLK_TCK")

# never closed, and an app's parents are followed only up to these (names as in /proc/PID/comm, 15 letters)
KEEP = {"systemd", "(sd-pam)", "vegas-wayland-session", "labwc", "Xwayland", "Xwayland.real", "tuxosk", "agent",
        "swaync", "swaync-client", "waybar", "swaybg", "wob", "vegas-drawer", "vegas-drawer-start",
        "vegas-switcher", "vegas-switcher-start", "vegas-lock", "vegas-ui-mode", "vegas-bard", "vegas-osd", "vegas-longpress",
        "vegas-dialer", "pipewire", "pipewire-pulse", "wireplumber", "dbus-broker", "dbus-broker-launch",
        "dbus-daemon", "feedbackd", "callaudiod", "wayvnc", "xdg-desktop-portal", "xdg-desktop-portal-gtk",
        "xdg-desktop-portal-wlr", "xdg-document-portal", "xdg-permission-store", "flatpak-session-helper",
        "at-spi-bus-launcher", "at-spi2-registryd", "sshd", "sshd-session", "tmux: server", "tmux: client", "login"}
KEEP = {k[:15] for k in KEEP}
HELPERS = {b"env", b"sh", b"bash", b"python3", b"exec", b"flatpak", b"run", b"vegas-gpu", b"gtk-launch"}


def log(*a):
    print(*a, flush=True)


def buzz(*ms):
    for n in ms:
        subprocess.run(["/usr/local/bin/vegas-vibrate", str(n)], check=False, timeout=3)
        time.sleep(n / 1000 + 0.12)


class Procs:
    """The user's programs, with graphics time (ns), graphics memory (KiB) and processor time (s)."""

    def __init__(self):
        self.at = time.monotonic()
        self.name, self.parent, self.cpu, self.gpu, self.memory, self.start = {}, {}, {}, {}, {}, {}
        for d in os.listdir("/proc"):
            if not d.isdigit():
                continue
            pid = int(d)
            try:
                if os.stat(f"/proc/{pid}").st_uid != UID:
                    continue
                with open(f"/proc/{pid}/stat") as f:
                    head, tail = f.read().rsplit(")", 1)
                v = tail.split()
                self.name[pid], self.parent[pid] = head.split("(", 1)[1], int(v[1])
                self.cpu[pid], self.start[pid] = (int(v[11]) + int(v[12])) / TICKS, v[19]
                self.graphics(pid)
            except (OSError, ValueError, IndexError):
                self.name.pop(pid, None)

    def graphics(self, pid):
        seen = set()
        for fd in os.listdir(f"/proc/{pid}/fd"):
            try:
                if not os.readlink(f"/proc/{pid}/fd/{fd}").startswith("/dev/dri/"):
                    continue
                with open(f"/proc/{pid}/fdinfo/{fd}") as f:
                    info = dict(line.split(":", 1) for line in f if ":" in line)
            except OSError:
                continue
            client = info.get("drm-client-id", "").strip()
            if not client or client in seen:
                continue
            seen.add(client)
            for k, v in info.items():
                if k.startswith("drm-engine-"):
                    self.gpu[pid] = self.gpu.get(pid, 0) + int(v.split()[0])
                elif k == "drm-resident-memory":
                    n = v.split()
                    self.memory[pid] = self.memory.get(pid, 0) + int(n[0]) * {"MiB": 1024}.get((n + [""])[1], 1)

    def app(self, pid):
        """The top program of the app that pid belongs to, or None if it is part of the desktop."""
        if self.name.get(pid) in KEEP or pid not in self.name:
            return None
        while True:
            up = self.parent[pid]
            if up <= 1 or up not in self.name or self.name[up] in KEEP:
                return pid
            pid = up

    def family(self, top):
        out = [top]
        for pid in out:
            out += [p for p, up in self.parent.items() if up == pid and p in self.name and self.name[p] not in KEEP]
        return out


def culprit(old, new, stuck):
    """(top pid, why) or None. The processor and memory only count if the desktop is stuck."""
    span = max(new.at - old.at, 0.1)
    gpu, cpu, memory = {}, {}, {}
    for pid in new.name:
        top = new.app(pid)
        if top is None:
            continue
        if old.start.get(pid) == new.start[pid]:
            cpu[top] = cpu.get(top, 0) + (new.cpu[pid] - old.cpu[pid]) / span
            if pid in new.gpu:
                gpu[top] = gpu.get(top, 0) + max(0, new.gpu[pid] - old.gpu.get(pid, 0)) / 1e9 / span
        memory[top] = memory.get(top, 0) + new.memory.get(pid, 0)
    for what, use, least, unit in (("graphics chip", gpu, GPU_SHARE_STUCK if stuck else GPU_SHARE, 100), ("processor", cpu, CPU_SHARE, 100),
                                   ("graphics memory", memory, GPU_MEMORY, 1 / 1024))[:3 if stuck else 1]:
        if use:
            top = max(use, key=use.get)
            if use[top] >= least:
                return top, f"{what} {use[top] * unit:.0f} {'MB' if unit < 1 else '%'}"
    return None


def title(procs, family):
    names = [procs.name[p] for p in family if procs.name[p] not in ("bwrap", "sh", "bash", "xdg-dbus-proxy")]
    return names[0] if names else procs.name[family[0]]


def alive(procs, pid):
    try:
        with open(f"/proc/{pid}/stat") as f:
            v = f.read().rsplit(")", 1)[1].split()
        return v[19] == procs.start[pid] and v[0] != "Z"      # the same program, not a new one with its number
    except OSError:
        return False


def close(procs, top):
    family = procs.family(top)
    for sig, wait in ((signal.SIGTERM, 1.5), (signal.SIGKILL, 1.5)):
        for pid in family:
            if alive(procs, pid):
                try:
                    os.kill(pid, sig)
                except ProcessLookupError:
                    pass
        end = time.monotonic() + wait
        while time.monotonic() < end:
            if not any(alive(procs, p) for p in family):
                return True
            time.sleep(0.05)
    return False


def notify(text):
    subprocess.Popen(["runuser", "-u", "alarm", "--", "env", f"XDG_RUNTIME_DIR=/run/user/{UID}",
                      f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{UID}/bus", "timeout", "10", "notify-send",
                      "-a", "Force close", "-i", "process-stop-symbolic", "App closed", text],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def profiling(on):
    for p in PROFILING:
        try:
            with open(p, "w") as f:
                f.write("1" if on else "0")
        except OSError as e:
            log("graphics counters:", e)


def front(what):
    """The answer of front.py, or None if the desktop is stuck."""
    try:
        r = subprocess.run(["runuser", "-u", "alarm", "--", "env", f"XDG_RUNTIME_DIR=/run/user/{UID}",
                            "WAYLAND_DISPLAY=wayland-0", "python3", "-I",
                            os.path.dirname(os.path.abspath(__file__)) + "/front.py", what],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=6, check=True)
        return json.loads(r.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def by_app_id(procs, app_id):
    """The one app whose programs carry this window's name, or None."""
    word, programs = app_id.rsplit(".", 1)[-1].lower().encode(), set()
    for d in ("/usr/share", "/usr/local/share", pwd.getpwuid(UID).pw_dir + "/.local/share"):
        try:
            with open(f"{d}/applications/{app_id}.desktop") as f:
                line = next(line for line in f if line.startswith("Exec="))[5:]
        except (OSError, StopIteration):
            continue
        # every program the launcher names, without the helpers that start many apps
        programs |= {os.path.basename(w.strip('"')).lower().encode() for w in line.split()
                     if "=" not in w and w[0] not in "-%"} - HELPERS
    tops = set()
    for pid in list(procs.name):
        top = procs.app(pid)
        if top is None:
            continue
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                words = f.read().lower().split(b"\0")
        except OSError:
            continue
        names = [os.path.basename(w) for w in words[:2]]
        if (len(word) > 3 and any(word in n for n in names)) or app_id.lower().encode() in words or programs & set(names):
            tops.add(top)
    return tops.pop() if len(tops) == 1 else None


def force(procs, top, why, dry):
    family = procs.family(top)
    name = title(procs, family)
    log(f"{'would close' if dry else 'closing'} {name} ({why}): " + " ".join(f"{p}:{procs.name[p]}" for p in family))
    ok = dry or close(procs, top)
    log("closed" if ok else "did not close")
    return ok, name


def act(old, dry):
    new = Procs()
    ok, name, text = False, "", ""
    found = culprit(old, new, False)
    if found:
        ok, name = force(new, *found, dry)
        text = f"{name} was slowing the phone down."
    else:
        window = front("look" if dry else "close")
        if window and not window["front"]:
            log("nothing to close")
            return dry or buzz(60, 60)
        if window:
            name = window["title"] or window["front"]
            ok = window["closed"]
            log(f"in front: {window['front']}, " + ("only looking" if dry else "closed" if ok else "did not react"))
            top = None if ok else by_app_id(new, window["front"])
            if top:
                ok, _ = force(new, top, "in front", dry)
        else:
            log("the desktop does not answer")
            found = culprit(old, new, True)
            if not found:
                log("nothing is hogging the phone")
                return dry or buzz(60, 60)
            ok, name = force(new, *found, dry)
        text = f"{name} was closed with the volume buttons."
    if dry:
        return
    buzz(400) if ok else buzz(60, 60, 60)
    if ok:
        notify(text)


class Buttons:
    def __init__(self, only=None):
        self.only, self.fds, self.lost = only, {}, time.monotonic()

    def scan(self):
        have = set(self.fds.values())
        for path in glob.glob("/sys/class/input/event*"):
            dev = "/dev/input/" + os.path.basename(path)
            try:
                with open(path + "/device/name") as f:
                    name = f.read().strip()
                with open(path + "/device/capabilities/key") as f:
                    bits = int("".join(w.rjust(16, "0") for w in f.read().split()), 16)
                if dev in have or not (bits >> UP & 1 or bits >> DOWN & 1) or (self.only and name != self.only):
                    continue
                self.fds[os.open(dev, os.O_RDWR | os.O_NONBLOCK | os.O_CLOEXEC)] = dev
            except (OSError, ValueError):
                continue

    def drop(self, fd):
        os.close(fd)
        self.fds.pop(fd, None)
        self.lost = time.monotonic()

    def held(self, fd):
        bits = array.array("B", bytes(96))
        try:
            fcntl.ioctl(fd, 0x80604518, bits)                  # EVIOCGKEY(96)
        except OSError:
            return set()
        return {k for k in (DOWN, UP) if bits[k // 8] >> k % 8 & 1}

    def state(self):
        return set().union(*[self.held(fd) for fd in self.fds])

    def wait(self, timeout):
        ready = select.select(list(self.fds), [], [], timeout)[0]
        for fd in ready:
            try:
                while len(os.read(fd, EV_SIZE * 64)) == EV_SIZE * 64:
                    pass
            except BlockingIOError:
                pass
            except OSError:
                self.drop(fd)                                  # unplugged, or its service restarted

    def write(self, fd, keys, value):
        os.write(fd, b"".join(struct.pack(EV_FMT, 0, 0, EV_KEY, k, value) for k in keys)
                 + struct.pack(EV_FMT, 0, 0, 0, 0, 0))

    def take(self):
        """Keep the buttons for ourselves until they are let go, so the volume does not run up or down."""
        for fd in list(self.fds):
            keys = self.held(fd)
            if keys:
                try:
                    fcntl.ioctl(fd, EVIOCGRAB, 1)
                    fcntl.ioctl(fd, EVIOCGRAB, 0)
                except OSError:
                    continue                                   # vegas-screend has it, and passes its keys on elsewhere
                try:
                    self.write(fd, keys, 0)                    # the desktop sees them let go ...
                    fcntl.ioctl(fd, EVIOCGRAB, 1)
                    self.write(fd, keys, 1)                    # ... and we still see them held
                except OSError as e:
                    log("buttons:", e)

    def give_back(self):
        for fd in self.fds:
            try:
                fcntl.ioctl(fd, EVIOCGRAB, 0)
            except OSError:
                pass


def screen_on():
    try:
        with open(SCREEN) as f:
            return f.read().strip() != "off"
    except OSError:
        return True


def main():
    dry = "--dry-run" in sys.argv
    if "--now" in sys.argv:
        profiling(True)
        old = Procs()
        time.sleep(1.5)
        try:
            return act(old, dry)
        finally:
            profiling(False)
    only = sys.argv[sys.argv.index("--device") + 1] if "--device" in sys.argv else None
    b = Buttons(only)
    log("ready")
    while True:
        b.scan()
        # look for new devices often while one is missing (its service restarts), else rarely
        settled = len(b.fds) > (0 if only else 1) and time.monotonic() - b.lost > 60
        b.wait(30 if settled else 2)
        if b.state() != {DOWN, UP} or not (screen_on() or only):
            continue
        profiling(True)
        try:
            b.take()
            start, old = time.monotonic(), Procs()
            while b.state() == {DOWN, UP} and time.monotonic() - start < HOLD:
                b.wait(max(0.01, HOLD - (time.monotonic() - start)))
            if b.state() == {DOWN, UP}:
                act(old, dry)
                end = time.monotonic() + 10
                while b.state() and time.monotonic() < end:
                    b.wait(0.5)
        except Exception as e:                                 # stay available for the next time
            log("error:", repr(e))
        finally:
            b.give_back()
            profiling(False)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    main()
