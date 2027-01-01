"""Settings of a SIM: access point (APN), roaming, and how much mobile data it used."""
import datetime, json, os, re, struct

USAGE = "/var/lib/vegas-phone/usage.json"
DEFAULT_APN = "/etc/vegas-phone/apn"
KEEP = 400                                   # days of usage to remember
MAGIC = bytes.fromhex("84195424")
ACT, DEACT = "DATA_ACT_CALL_REQ", "DATA_DEACT_CALL_REQ"


# ---------------------------------------------------------------- access point

def default_apn(path=DEFAULT_APN):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return ""

def check_apn(new, old=None):
    """A clean APN record from what Settings sent, or ValueError.  No password given: the old one stays."""
    text = lambda k: str(new.get(k) or "").strip()
    d = {"name": text("name")[:40], "apn": text("apn"), "user": text("user"), "auth": int(new.get("auth") or 0)}
    d["password"] = str(new["password"]) if new.get("password") is not None else (old or {}).get("password", "")
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9.-]{0,61}[A-Za-z0-9])?", d["apn"]):
        raise ValueError("The APN may only have letters, digits, dots and dashes")
    for k in ("user", "password"):
        if len(d[k]) > 63 or not all(" " <= c <= "~" for c in d[k]):
            raise ValueError("The user name or password has characters that do not work here")
    if d["auth"] not in (0, 1, 2, 3):
        raise ValueError("Unknown kind of sign-in")
    if not d["name"].isprintable():
        raise ValueError("The name has characters that do not work here")
    d["name"] = d["name"] or d["apn"]
    return d

def fields(frame):
    i = 16
    while i + 4 <= len(frame):
        t, n = struct.unpack_from("<HH", frame, i)
        yield t, frame[i + 4:i + 4 + n]
        i += (4 + n + 7) & ~7

def field(t, v):
    b = struct.pack("<HH", t, len(v)) + v
    return b + b"\0" * (-len(b) % 8)

def frame_with(frame, apn):
    """The captured request to connect, for another access point."""
    name = apn["apn"].encode()
    new = {0x101: name + b"\0"}
    if apn["auth"]:
        new.update({0x105: bytes([apn["auth"]]), 0x106: apn["user"].encode() + b"\0",
                    0x107: apn["password"].encode() + b"\0"})
    body = b""
    for t, v in fields(frame):
        k = t & 0x7fff
        if k == 0x10d and len(v) == 672:      # byte 1 is the length of the name, the name has 100 bytes from byte 4
            v = v[:1] + bytes([len(name)]) + v[2:4] + name.ljust(100, b"\0") + v[104:]
        elif k in new:
            v = new[k]
        body += field(t, v)
    return frame[:14] + struct.pack("<H", len(body)) + body

def close_frame(number):
    body = field(0x101, b"\1") + field(0x102, bytes([number]))
    return MAGIC + struct.pack("<IHHHH", 0, 1, 0x203, 0x71, len(body)) + body

def write_frames(source, target, apn=None, close=None):
    """A file for vegas-mipc that only root can read: it can hold a password."""
    with open(source) as f:
        frames = dict(l.split() for l in f if l.strip())
    out = {"INTERNAL_OPEN_REQ": frames["INTERNAL_OPEN_REQ"]}
    if apn:
        out[ACT] = frame_with(bytes.fromhex(frames[ACT]), apn).hex()
    if close is not None:
        out[DEACT] = close_frame(close).hex()
    if os.path.exists(target):
        os.unlink(target)
    with os.fdopen(os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        f.writelines("%s %s\n" % x for x in out.items())


# ---------------------------------------------------------------- usage

def period(today, day):
    """First day of the billing period that today is in (day: 1 to 28)."""
    if today.day >= day:
        return today.replace(day=day)
    last = today.replace(day=1) - datetime.timedelta(days=1)
    return last.replace(day=day)

def counters(ifc):
    out = []
    for k in ("rx_bytes", "tx_bytes"):
        with open("/sys/class/net/%s/statistics/%s" % (ifc, k)) as f:
            out.append(int(f.read()))
    return out

def boot_id():
    with open("/proc/sys/kernel/random/boot_id") as f:
        return f.read().strip()

class Usage:
    """Bytes per day and SIM.  Counted from the interface, so the carrier's own number can differ a little."""
    def __init__(self, path=USAGE, boot=boot_id, count=counters):
        self.path, self.count, self.boot = path, count, boot()
        self.dirty, self.saved = False, 0
        try:
            with open(path) as f:
                self.d = json.load(f)
            self.d["days"], self.d["last"]
        except (OSError, ValueError, KeyError, TypeError):
            self.d = {"days": {}, "last": {}, "boot": "", "since": ""}

    def tick(self, ifc, sim="1", today=None, now=None):
        """Adds what went through since the last time."""
        today = today or datetime.date.today()
        try:
            new = self.count(ifc)
        except (OSError, ValueError):
            return
        if not self.d["since"]:                       # the very first time: what was before is not known per day
            self.d["since"] = today.isoformat()
            self.d["boot"] = self.boot
            self.d["last"] = {ifc: new}
            self.dirty = True
        if self.d["boot"] != self.boot:               # the counters began again at zero
            self.d["boot"], self.d["last"] = self.boot, {}
        old = self.d["last"].get(ifc, [0, 0])
        add = [n - o if n >= o else n for n, o in zip(new, old)]
        if any(add) or ifc not in self.d["last"]:
            day = self.d["days"].setdefault(sim, {}).setdefault(today.isoformat(), [0, 0])
            day[0] += add[0]
            day[1] += add[1]
            self.d["last"][ifc] = new
            self.dirty = True

    def save(self, now, force=False):
        if not self.dirty or (now - self.saved < 120 and not force):
            return
        for days in self.d["days"].values():
            for old in sorted(days)[:-KEEP]:
                del days[old]
        with open(self.path + ".new", "w") as f:
            json.dump(self.d, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(self.path + ".new", self.path)
        self.dirty, self.saved = False, now

    def used(self, sim="1", day=1, today=None):
        first = period(today or datetime.date.today(), day).isoformat()
        return sum(sum(v) for k, v in self.d["days"].get(sim, {}).items() if k >= first)

    def recent(self, sim="1", n=31, today=None):
        today = today or datetime.date.today()
        days = self.d["days"].get(sim, {})
        keys = [(today - datetime.timedelta(days=i)).isoformat() for i in range(n)]
        return [[k, *days.get(k, [0, 0])] for k in keys if k >= (self.d["since"] or keys[0])]
