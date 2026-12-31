"""Readings for Task Manager: the phone's parts, and what every app and service uses."""
import glob
import json
import os
import re
import shlex
import signal
import time

TICKS, PAGE, CORES = os.sysconf("SC_CLK_TCK"), os.sysconf("SC_PAGE_SIZE"), os.cpu_count() or 1
UID = os.getuid()
# programs that make up the desktop (names as in /proc/PID/comm, 15 letters); not offered for closing
DESKTOP = {n[:15] for n in (
    "systemd", "(sd-pam)", "vegas-wayland-session", "labwc", "Xwayland", "Xwayland.real", "tuxosk", "agent", "swaync",
    "swaync-client", "waybar", "swaybg", "wob", "vegas-osd", "vegas-copy", "p11-kit-server", "vegas-drawer", "vegas-drawer-start", "vegas-switcher", "vegas-switcher-start",
    "vegas-lock", "vegas-lock-start", "vegas-ui-mode", "vegas-bard", "vegas-longpress", "vegas-dialer", "pipewire", "pipewire-pulse",
    "wireplumber", "dbus-broker", "dbus-broker-launch", "dbus-broker-lau", "dbus-daemon", "feedbackd", "callaudiod", "wayvnc", "xdg-desktop-portal",
    "xdg-desktop-portal-gtk", "xdg-desktop-portal-wlr", "xdg-document-portal", "xdg-permission-store", "flatpak-session-helper",
    "flatpak-portal", "at-spi-bus-launcher", "at-spi2-registryd", "gvfsd", "gvfsd-fuse", "dconf-service", "sshd", "sshd-session", "tmux: server",
    "tmux: client", "login", "phone-polkit-agent")}
STARTERS = {"env", "sh", "bash", "python3", "python", "vegas-gpu", "hybris-run", "flatpak", "exec", "gtk-launch", "gpu-run", "nohup", "setsid"}
SHARED = {"run", "chromium-mobile"}         # programs that start many apps say nothing about which one runs


def read(path, default=""):
    try:
        with open(path) as f:
            return f.read().strip()
    except (OSError, ValueError):
        return default


def number(path):
    try:
        return int(read(path))
    except ValueError:
        return None


class Phone:
    """The phone as a whole. take() returns what happened since the last call."""

    def __init__(self):
        self.old = {}
        self.gpu_dir = next(iter(glob.glob("/sys/class/devfreq/*.gpu")), "")
        self.zones = {}
        for z in glob.glob("/sys/class/thermal/thermal_zone*"):
            self.zones.setdefault(re.split(r"\d*-thermal|\d+$", read(z + "/type"))[0], []).append(z + "/temp")
        names = os.listdir("/sys/block") if os.path.isdir("/sys/block") else []
        self.disks = [d for d in names if re.fullmatch(r"sd[a-z]|mmcblk\d|nvme\dn\d", d)]
        self.freq = [f"/sys/devices/system/cpu/cpu{n}/cpufreq/" for n in range(CORES)]
        self.top = [number(f + "cpuinfo_max_freq") for f in self.freq]

    def heat(self, *kinds):
        t = [number(p) for k in kinds for p in self.zones.get(k, [])]
        t = [v / 1000 for v in t if v is not None and v > 0]
        return max(t) if t else None

    def per_second(self, key, value, span):
        old, self.old[key] = self.old.get(key), value
        return max(0, value - old) / span if old is not None and span > 0 else 0.0

    def take(self):
        now = time.monotonic()
        span = now - self.old.get("at", now)
        self.old["at"] = now
        r = {"cores": [], "clock": [], "top": self.top}
        total = [0, 0]
        for line in read("/proc/stat").splitlines():
            if not line.startswith("cpu"):
                break
            name, *v = line.split()
            v = [int(x) for x in v[:8]]
            busy, idle = sum(v) - v[3] - v[4], v[3] + v[4]
            b0, i0 = self.old.get(name, (busy, idle))
            self.old[name] = busy, idle
            use = 100 * (busy - b0) / max(1, busy - b0 + idle - i0)
            if name == "cpu":
                r["cpu"] = use
            else:
                r["cores"].append(use)
        r["clock"] = [number(f + "scaling_cur_freq") for f in self.freq]
        r["load"] = read("/proc/loadavg").split()[:3]
        r["up"] = float(read("/proc/uptime", "0").split()[0])
        r["heat"] = self.heat("cpu-big", "cpu-little", "x86_pkg_temp", "coretemp")
        r["gpu_heat"] = self.heat("gpu")

        m = {k: int(v.split()[0]) * 1024 for k, v in (x.split(":", 1) for x in read("/proc/meminfo").splitlines())}
        r["mem_total"], r["mem_used"] = m["MemTotal"], m["MemTotal"] - m["MemAvailable"]
        r["mem_free"], r["mem_cache"] = m["MemFree"], max(0, m["MemAvailable"] - m["MemFree"])
        r["swap_total"], r["swap_used"] = m["SwapTotal"], m["SwapTotal"] - m["SwapFree"]

        r["gpu_clock"], r["gpu_top"] = number(self.gpu_dir + "/cur_freq"), number(self.gpu_dir + "/max_freq")

        net = {"wifi": [0, 0], "mobile": [0, 0]}
        for line in read("/proc/net/dev").splitlines()[2:]:
            name, v = line.split(":", 1)
            kind = "wifi" if re.match(r"\s*(wl|en|eth)", name) else "mobile" if re.match(r"\s*(ccmni|wwan)", name) else ""
            if kind:
                v = v.split()
                net[kind][0] += int(v[0])
                net[kind][1] += int(v[8])
        r["net"] = net
        r["down"] = self.per_second("down", net["wifi"][0] + net["mobile"][0], span)
        r["sent"] = self.per_second("sent", net["wifi"][1] + net["mobile"][1], span)

        got = put = 0
        for line in read("/proc/diskstats").splitlines():
            v = line.split()
            if v[2] in self.disks:
                got, put = got + int(v[5]) * 512, put + int(v[9]) * 512
        r["disk_read"], r["disk_write"] = self.per_second("read", got, span), self.per_second("write", put, span)
        s = os.statvfs("/")
        r["disk_total"], r["disk_free"] = s.f_blocks * s.f_frsize, s.f_bavail * s.f_frsize

        b = "/sys/class/power_supply/battery/"
        amps, volts, r["charge"] = number(b + "current_now"), number(b + "voltage_now"), number(b + "capacity")
        r["amps"], r["volts"] = (None if amps is None else amps / 1e6), (None if volts is None else volts / 1e6)
        r["watts"] = amps / 1e6 * volts / 1e6 if amps is not None and volts else None    # below zero: being used up
        r["charging"] = read(b + "status")
        t = number(b + "temp")
        r["bat_heat"] = None if t is None else t / 10
        return r


class Launchers:
    """Which app a program belongs to."""

    def __init__(self, infos):
        self.by_id, self.by_program = {}, {}
        for info in sorted(infos, key=lambda i: not i.should_show()):    # of two launchers the visible one counts
            self.by_id[info.get_id()] = info
            program = self.program(info)
            if program:
                self.by_program.setdefault(program, info.get_id())

    @staticmethod
    def program(info):
        try:
            words = shlex.split(info.get_commandline() or "")
        except ValueError:
            return ""
        skip = False
        for w in words:
            name = os.path.basename(w)
            if skip:
                skip = False
            elif name == "vegas-gpu":               # vegas-gpu NAME PROGRAM
                skip = True
            elif name not in STARTERS and "=" not in w and not w.startswith("-"):
                return "" if name in SHARED else name
        return ""

    def find(self, pid):
        try:
            with open(f"/proc/{pid}/environ", "rb") as f:
                env = dict(e.split(b"=", 1) for e in f.read().split(b"\0") if b"=" in e)
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                argv = [os.path.basename(a.decode(errors="replace")) for a in f.read().split(b"\0")[:3] if a]
        except OSError:
            return ""
        flat = env.get(b"FLATPAK_ID", b"").decode(errors="replace")
        if flat + ".desktop" in self.by_id:
            return flat + ".desktop"
        first = argv[1:3] if argv and (argv[0] in STARTERS or argv[0].startswith("python")) else argv[:1]
        started = os.path.basename(env.get(b"GIO_LAUNCHED_DESKTOP_FILE", b"").decode(errors="replace"))
        # an app opened from another app carries that one's mark, so the mark counts only if it fits the program
        line = self.by_id[started].get_commandline() or "" if started in self.by_id else ""
        if line and any(name and name in line for name in first):
            return started
        for name in first:
            if name in self.by_program:
                return self.by_program[name]
        return started if started in self.by_id else ""


class Program:
    __slots__ = ("pid", "start", "name", "parent", "mine", "ticks", "cpu", "mem", "gpu_ns", "gpu", "gpu_mem", "app", "unit", "kernel", "dri")


class Programs:
    """Every program that runs, put together into apps and parts of the system."""

    def __init__(self):
        self.all, self.at, self.round, self.gpu_now = {}, None, 0, None

    def scan(self, launchers):
        now = time.monotonic()
        span = now - self.at if self.at else 0
        self.at = now
        self.round += 1                         # the slow looks take turns: a part of the programs each time
        new, lanes = {}, {}
        for d in os.listdir("/proc"):
            if not d.isdigit():
                continue
            pid = int(d)
            try:
                with open(f"/proc/{pid}/stat") as f:
                    head, tail = f.read().rsplit(")", 1)
                v = tail.split()
                if v[0] == "Z":
                    continue
                p = self.all.get(pid)
                ticks = int(v[11]) + int(v[12])
                if p is None or p.start != v[19]:
                    p = Program()
                    p.pid, p.start, p.ticks, p.cpu, p.gpu, p.gpu_ns, p.gpu_mem, p.mem, p.dri = pid, v[19], ticks, 0.0, 0.0, None, 0, None, None
                    p.name, p.app, p.unit = head.split("(", 1)[1], "", ""
                    p.mine = os.stat(f"/proc/{pid}").st_uid == UID
                    p.kernel = pid == 2 or v[1] == "2"
                elif head.split("(", 1)[1] != p.name:           # it became another program
                    p.name, p.app, p.unit, p.dri = head.split("(", 1)[1], "", "", None
                p.parent = int(v[1])
                if span:
                    use = 100 * (ticks - p.ticks) / TICKS / span / CORES
                    p.cpu = p.cpu * 0.4 + use * 0.6
                    if p.cpu < 0.02:
                        p.cpu = 0.0
                p.ticks = ticks
                if not p.kernel and (p.mem is None or (pid + self.round) % 3 == 0):
                    p.mem = self.weight(pid, p.mine)
                if not p.unit and not p.kernel:
                    p.unit = read(f"/proc/{pid}/cgroup").rsplit("::", 1)[-1] or "/"
                if p.mine:
                    if not p.app:
                        p.app = "" if p.name in DESKTOP else launchers.find(pid)
                    self.graphics(p, span, lanes)
            except (OSError, ValueError, IndexError):
                continue
            new[pid] = p
        self.all = new
        # both halves of the chip work side by side: the busier one says how full it is
        self.gpu_now = min(100.0, max(lanes.values())) if lanes and span else None
        return self.groups(launchers)

    @staticmethod
    def weight(pid, mine):
        """Memory of a program; what it shares with others counts by its part only."""
        if mine:
            for line in read(f"/proc/{pid}/smaps_rollup").splitlines():
                if line.startswith("Pss:"):
                    return int(line.split()[1]) * 1024
        v = read(f"/proc/{pid}/statm").split()
        return (int(v[1]) - int(v[2])) * PAGE if v else 0

    def graphics(self, p, span, lanes):
        seen, work, mem = set(), {}, 0
        if p.dri is None or (p.pid + self.round) % 4 == 0:       # which of its open files are the graphics chip
            p.dri = []
            for fd in os.listdir(f"/proc/{p.pid}/fd"):
                try:
                    if os.readlink(f"/proc/{p.pid}/fd/{fd}").startswith("/dev/dri/"):
                        p.dri.append(fd)
                except OSError:
                    continue
        for fd in p.dri:
            try:
                with open(f"/proc/{p.pid}/fdinfo/{fd}") as f:
                    info = dict(line.split(":", 1) for line in f if ":" in line)
            except OSError:
                continue
            client = info.get("drm-client-id", "").strip()
            if not client or client in seen or info.get("drm-driver", "").strip() != "panfrost":
                continue
            seen.add(client)
            for k, v in info.items():
                if k.startswith("drm-engine-"):
                    work[k] = work.get(k, 0) + int(v.split()[0])
                elif k.startswith("drm-resident-"):
                    n = v.split()
                    mem += int(n[0]) * {"KiB": 1024, "MiB": 1 << 20}.get((n + [""])[1], 1)
        p.gpu_mem, use = mem, 0.0
        for k, v in work.items():
            if p.gpu_ns and k in p.gpu_ns and span:
                share = max(0, v - p.gpu_ns[k]) / 1e7 / span
                lanes[k] = lanes.get(k, 0) + share
                use = max(use, share)
            else:
                lanes.setdefault(k, 0)
        p.gpu_ns = work
        p.gpu = p.gpu * 0.4 + use * 0.6 if p.gpu_ns else 0.0
        if p.gpu < 0.05:
            p.gpu = 0.0

    def place(self, p, launchers):
        """(kind, name): app, own (a program of the user without a launcher) or system."""
        if p.name.startswith(("vegas-cam-stre", "vegas-cam-up", "vegas-cam-ctl")):
            return "system", "Camera"
        seen = top = p
        for _ in range(30):                     # a helper belongs to the app that started it
            if seen.app:
                return "app", seen.app
            if not seen.mine or seen.name in DESKTOP or seen.parent not in self.all:
                break
            seen = self.all[seen.parent]
            if seen.mine and seen.name not in DESKTOP:
                top = seen
        if p.kernel:
            return "system", "Linux kernel"
        if "/lxc/" in p.unit or p.unit.startswith("/lxc"):
            return "system", "Android apps"
        unit = re.findall(r"/([^/]+)\.service", p.unit)
        if p.mine:
            if p.name in DESKTOP or seen is not p and seen.name in DESKTOP and p.name in STARTERS | {"sleep", "cat"}:
                return "system", "Desktop, bars and sound"
            if "/user@" not in p.unit and unit:
                return "system", unit[-1]
            return "own", f"{top.pid} {top.name}"           # each on its own: many programs are called python3
        if p.unit.startswith("/user.slice"):
            return "system", "Sign-in and remote access"
        return "system", unit[-1] if unit else p.name

    def groups(self, launchers):
        out = {}
        for p in self.all.values():
            key = self.place(p, launchers)
            g = out.setdefault(key, {"kind": key[0], "id": key[1], "cpu": 0.0, "mem": 0, "gpu": 0.0, "gpu_mem": 0, "parts": []})
            g["cpu"] += p.cpu
            g["mem"] += p.mem or 0
            g["gpu"] += p.gpu
            g["gpu_mem"] += p.gpu_mem
            g["parts"].append((p.name, p.pid, p.cpu, p.mem or 0, p.start))
        return out


def same(pid, start):
    """True while this very program runs (not a new one that got its number)."""
    try:
        with open(f"/proc/{pid}/stat") as f:
            v = f.read().rsplit(")", 1)[1].split()
        return v[19] == start and v[0] != "Z"
    except OSError:
        return False


def stop(find):
    """Asks all programs that find() names to end, and ends them after two seconds. True if none is left."""
    left = find()
    for sig, wait in ((signal.SIGTERM, 2.0), (signal.SIGKILL, 1.5)):
        for pid, start in left:
            if pid != os.getpid() and same(pid, start):
                try:
                    os.kill(pid, sig)
                except OSError:
                    pass
        end = time.monotonic() + wait
        while time.monotonic() < end:
            if not any(same(*x) for x in left):
                break
            time.sleep(0.1)
        left = [x for x in set(left) | set(find()) if same(*x)]
        if not left:
            return True
    return False


if __name__ == "__main__":                          # python3 probe.py: one look, as text
    from gi.repository import Gio
    phone, programs, launch = Phone(), Programs(), Launchers(Gio.AppInfo.get_all())
    phone.take(); programs.scan(launch); time.sleep(2)
    print(json.dumps(phone.take(), indent=None))
    t = time.monotonic(); c = time.process_time()
    groups = programs.scan(launch)
    print("gpu", programs.gpu_now, "scan ms", round((time.monotonic() - t) * 1000), "cpu ms", round((time.process_time() - c) * 1000))
    for g in sorted(groups.values(), key=lambda g: (g["kind"], -g["mem"])):
        print(f"{g['kind']:7}{g['id'][:44]:46}{g['cpu']:6.1f}%{g['mem'] / 1e6:8.0f} MB  gpu {g['gpu']:5.1f}% {g['gpu_mem'] / 1e6:5.0f} MB  {len(g['parts'])}")
