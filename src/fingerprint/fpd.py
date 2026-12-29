"""phone-fingerprint: the fingerprint service (root).

One JSON object per line on /run/vegas-fingerprint.sock (group alarm):
  {"cmd": "status"}                       -> {"fingers": [{"id", "name"}], "pin", "pin_first", "tries"}
  {"cmd": "enroll", "pin", "name"}        -> {"event": "touch" | "progress" | "lift" | "done" | "error", ...}
  {"cmd": "verify", "test": true|false}   -> {"event": "match" | "nomatch" | "pin", ...} until the client leaves
  {"cmd": "delete", "id", "pin"} / {"cmd": "rename", "id", "name"} / {"cmd": "pinok", "pin"}

Templates stay in /var/lib/vegas-fingerprint (root only). Pictures are never written anywhere.
Like Android: the PIN is needed to add or remove a finger, after a restart, and after MAX_FAILS wrong touches.
"""
import grp
import hashlib
import hmac
import json
import os
import pwd
import select
import socket
import sys
import time

import fpcore

SOCK = "/run/vegas-fingerprint.sock"
STORE = "/var/lib/vegas-fingerprint"
USER = pwd.getpwnam("alarm")
PIN_FILE = USER.pw_dir + "/.config/vegas-lock.json"          # written by vegas-lock
LOCKED = f"/run/user/{USER.pw_uid}/vegas-locked"
MIN_SCORE = 220          # FPC's own limit is about 190. In tests wrong prints reached 162, the right one 192-365
LEARN_SCORE = 300        # keep what FPC learned from a touch only if the match was this good
MAX_PARTS = 3            # templates per finger ("Teach more")
MAX_FAILS = 5
MAX_FINGERS = 5
FREE_TRIES, WAIT_SECONDS = 5, 30                             # same as vegas-lock

HINTS = {1: "Lift and touch again", 2: "Press a little more firmly", 1002: "Cover the whole button",
         1005: "Hold still a moment longer"}


def log(*a):
    print(*a, flush=True)


class Gone(Exception):
    """The client left."""


class Client:
    def __init__(self, conn):
        self.c = conn
        self.buf = b""

    def send(self, **msg):
        try:
            self.c.sendall(json.dumps(msg).encode() + b"\n")
        except OSError:
            raise Gone from None

    def line(self, timeout):
        """The next request, or None. Raises Gone if the client left."""
        end = time.monotonic() + timeout
        while b"\n" not in self.buf:
            left = end - time.monotonic()
            if left < 0 or not select.select([self.c], [], [], max(0, left))[0]:
                return None
            try:
                data = self.c.recv(4096)
            except OSError:
                data = b""
            if not data or len(self.buf) > 65536:
                raise Gone
            self.buf += data
        one, self.buf = self.buf.split(b"\n", 1)
        try:
            msg = json.loads(one)
        except ValueError:
            raise Gone from None
        if not isinstance(msg, dict):
            raise Gone
        return msg


class Pin:
    """The lock screen's PIN file, including its count of wrong guesses."""

    @staticmethod
    def load():
        try:
            fd = os.open(PIN_FILE, os.O_RDONLY | os.O_NOFOLLOW)
            with open(fd) as f:
                d = json.load(f)
            return d if "hash" in d else {}
        except (OSError, ValueError, TypeError):
            return {}

    @staticmethod
    def save(d):
        tmp = PIN_FILE + ".fp"
        try:
            os.unlink(tmp)
        except OSError:
            pass
        with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "w") as f:
            json.dump(d, f)
            os.fchown(f.fileno(), USER.pw_uid, USER.pw_gid)
        os.replace(tmp, PIN_FILE)

    @classmethod
    def right(cls, d, pin):
        h = hashlib.scrypt(str(pin).encode(), salt=bytes.fromhex(d["salt"]), n=2**14, r=8, p=1).hex()
        return hmac.compare_digest(h, d["hash"])

    @classmethod
    def check(cls, pin):
        """Returns "" if the PIN is right, else what to tell the user."""
        d = cls.load()
        if not d:
            return "Set a PIN first"
        if d.get("until", 0) > time.time():
            return f"Try again in {int(d['until'] - time.time()) + 1} s"
        if cls.right(d, pin):
            if d.get("fails"):
                d.update(fails=0, until=0)
                cls.save(d)
            return ""
        d["fails"] = d.get("fails", 0) + 1
        text = "Wrong PIN"
        if d["fails"] >= FREE_TRIES:
            d["until"] = time.time() + WAIT_SECONDS
            text = f"Wrong PIN. Try again in {WAIT_SECONDS} s"
        cls.save(d)
        return text


class Store:
    def __init__(self):
        os.makedirs(STORE, mode=0o700, exist_ok=True)
        os.chmod(STORE, 0o700)
        self.index, self.data = [], {}
        try:
            with open(STORE + "/fingers.json") as f:
                self.index = json.load(f)
        except (OSError, ValueError):
            pass
        for e in list(self.index):
            parts = []
            for n in range(MAX_PARTS):
                try:
                    with open(f"{STORE}/{self.file(e['id'], n)}", "rb") as f:
                        parts.append(f.read())
                except OSError:
                    break
            if parts:
                self.data[e["id"]] = parts
            else:
                log("finger missing:", e["id"])
                self.index.remove(e)

    @staticmethod
    def file(ident, part):
        return f"{ident}.tpl" if part == 0 else f"{ident}-{part}.tpl"

    @staticmethod
    def write(name, data):
        path = f"{STORE}/{name}"
        with open(os.open(path + ".new", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(path + ".new", path)

    def save_index(self):
        self.write("fingers.json", json.dumps(self.index).encode())

    def add(self, name, data):
        new = max((e["id"] for e in self.index), default=0) + 1
        self.write(f"{new}.tpl", data)
        self.data[new] = [data]
        self.index.append({"id": new, "name": name})
        self.save_index()
        return new

    def add_part(self, ident, data):
        self.write(self.file(ident, len(self.data[ident])), data)
        self.data[ident].append(data)

    def update(self, ident, part, data):
        self.write(self.file(ident, part), data)
        self.data[ident][part] = data

    def listing(self):
        return [dict(e, parts=len(self.data[e["id"]]), more=len(self.data[e["id"]]) < MAX_PARTS) for e in self.index]

    def delete(self, ident):
        self.index = [e for e in self.index if e["id"] != ident]
        self.save_index()
        self.data.pop(ident, None)
        for n in range(MAX_PARTS) if isinstance(ident, int) else ():
            try:
                os.unlink(f"{STORE}/{self.file(ident, n)}")
            except OSError:
                pass


class Service:
    def __init__(self):
        self.store = Store()
        self.sensor = fpcore.Sensor()
        self.core = None
        self.pin_first = True          # nothing unlocks by finger until the PIN was entered once
        self.fails = 0
        self.unlocked_only = False

    # sensor
    def wake(self):
        self.sensor.on()
        if self.core is None:
            t = time.monotonic()
            self.core = fpcore.Core(self.sensor)
            log("sensor ready in %.1f s" % (time.monotonic() - t))

    def wait(self, client, down=True, timeout=None):
        """Wait until a finger is there (or lifted). The sensor sleeps meanwhile and raises its interrupt."""
        r = self.core.command(3 if down else 2)
        if r < 0:
            raise fpcore.SensorError(f"wait: {r & 0xffffffff:#x}")
        end = time.monotonic() + timeout if timeout else None
        while not self.sensor.irq():
            if client.line(0.025) is not None:             # any further request ends this one
                raise Gone
            if self.unlocked_only and os.path.exists(LOCKED):   # the lock screen needs the sensor
                raise Gone
            if end and time.monotonic() > end:
                return False
        return True

    def picture(self):
        """A usable picture of the finger that just landed, or a reason why not."""
        code = 1
        for _ in range(5):
            code = self.core.picture()
            if code == 0:
                return 0
            time.sleep(0.04)
        return code

    def settled(self):
        """For adding a finger: the picture that shows most of it, once it has landed. 0 or the reason why not."""
        code = self.picture()
        best, most = None, -1
        for _ in range(4):
            if code == 0:
                zones = self.core.zones()
                if zones >= most:
                    best, most = self.core.keep(), zones
            elif best:
                break                                        # lifted
            time.sleep(0.03)
            code = self.core.picture()
        if best is None:
            return code or 1
        self.core.put(best)
        return 0

    # requests
    def status(self):
        return dict(fingers=self.store.listing(), pin=bool(Pin.load()), pin_first=self.pin_first,
                    tries=max(0, MAX_FAILS - self.fails))

    def enroll(self, client, msg):
        name = str(msg.get("name") or "").strip()[:40] or f"Finger {len(self.store.index) + 1}"
        more = msg.get("id")                                 # teach a known finger more
        if more is not None and len(self.store.data.get(more, [None] * MAX_PARTS)) >= MAX_PARTS:
            return client.send(event="error", text="This finger is full. Remove it to start over")
        if more is None and len(self.store.index) >= MAX_FINGERS:
            return client.send(event="error", text=f"You can add up to {MAX_FINGERS} fingers")
        if os.path.exists(LOCKED):
            return client.send(event="error", text="Unlock the phone first")
        wrong = Pin.check(msg.get("pin", ""))
        if wrong:
            return client.send(event="error", text=wrong, pin=True)
        self.wake()
        self.core.enrol_begin()
        done = False
        try:
            client.send(event="touch", percent=0, text="Rest your finger on the power button")
            while True:
                self.wait(client)
                code = self.settled()
                if code:
                    client.send(event="lift", text=HINTS.get(code, "Lift and touch again"))
                else:
                    percent, quality, reason, size, left = self.core.enrol()
                    log(f"enrolling: {percent} %, quality {quality}, reason {reason:#x}, {left} left")
                    if left == 0 and size:
                        done = True
                        data = self.core.enrol_end(size)
                        if more is None:
                            ident = self.store.add(name, data)
                        else:
                            ident = more
                            self.store.add_part(more, data)
                        self.pin_first, self.fails = False, 0
                        log(f"finger {ident} added")
                        return client.send(event="done", percent=100, id=ident, text="Finger learned")
                    client.send(event="progress", percent=percent, good=reason == 0,
                                text="Lift, then touch again a little higher, lower or tilted" if reason == 0
                                else "That spot is known already. Move your finger a bit")
                self.wait(client, down=False)
        finally:
            if not done:
                self.core.enrol_cancel()
                self.core = None                             # start clean next time

    def verify(self, client, test):
        if not self.store.index:
            return client.send(event="none", text="No finger added")
        while True:
            if not test and (self.pin_first or self.fails >= MAX_FAILS):
                client.send(event="pin", why="restart" if self.pin_first else "fails")
                while True:                                  # until the client leaves
                    if client.line(60) is not None:
                        raise Gone
            self.wake()
            self.wait(client)
            t = time.monotonic()
            flat = [(e["id"], n, d) for e in self.store.index for n, d in enumerate(self.store.data[e["id"]])]
            who, best, code, compared, seen = None, 0, 0, 0, []
            for _ in range(2):                               # two rounds of quick pictures, then compare
                shots = []
                for _ in range(4):
                    code = self.core.picture()
                    if code == 0:
                        shots.append((self.core.zones(), len(shots), self.core.keep()))
                    elif shots:
                        break                                # lifted
                    time.sleep(0.02)
                for _zones, _n, shot in sorted(shots, reverse=True)[:2]:       # most finger first, then newest
                    self.core.put(shot)
                    index, score, updates = self.core.identify([d for _i, _p, d in flat])
                    compared += 1
                    seen.append(score)
                    best = max(best, score)
                    if index is not None and score >= MIN_SCORE:
                        who = flat[index][0]
                        for k, data in updates.items():
                            if flat[k][0] == who and score >= LEARN_SCORE:
                                self.store.update(who, flat[k][1], data)
                        break
                if who or code == 1002:                      # recognised, or lifted
                    break
            ms = int((time.monotonic() - t) * 1000)
            log(f"{'test' if test else 'unlock'}: {'match ' + str(who) if who else 'no match'}, "
                f"scores {seen}, picture code {code}, {ms} ms")
            if who:
                if not test:
                    self.fails = 0
                name = next(e["name"] for e in self.store.index if e["id"] == who)
                client.send(event="match", id=who, name=name, score=best, ms=ms)
                if not test:
                    return
            elif compared:
                if not test:
                    self.fails += 1
                client.send(event="nomatch", score=best, tries=max(0, MAX_FAILS - self.fails))
            else:
                client.send(event="again", text=HINTS.get(code, "Lift and touch again"))
            self.wait(client, down=False)

    def handle(self, client):
        while True:
            msg = client.line(5)
            if msg is None:
                return
            cmd = msg.get("cmd")
            self.unlocked_only = cmd == "enroll" or bool(msg.get("test"))
            if cmd == "status":
                client.send(**self.status())
            elif cmd == "enroll":
                self.enroll(client, msg)
            elif cmd == "verify":
                self.verify(client, bool(msg.get("test")))
            elif cmd == "pinok":
                d = Pin.load()
                if d and Pin.right(d, msg.get("pin", "")):
                    self.pin_first, self.fails = False, 0
                client.send(**self.status())
            elif cmd == "rename":
                for e in self.store.index:
                    if e["id"] == msg.get("id") and str(msg.get("name") or "").strip():
                        e["name"] = str(msg["name"]).strip()[:40]
                        self.store.save_index()
                client.send(**self.status())
            elif cmd == "delete":
                wrong = Pin.check(msg.get("pin", ""))
                if wrong:
                    client.send(event="error", text=wrong, pin=True)
                else:
                    self.store.delete(msg.get("id"))
                    client.send(event="deleted", **self.status())
            else:
                client.send(event="error", text="unknown request")

    def run(self):
        try:
            os.unlink(SOCK)
        except OSError:
            pass
        s = socket.socket(socket.AF_UNIX)
        old = os.umask(0o117)
        s.bind(SOCK)
        os.umask(old)
        os.chown(SOCK, 0, grp.getgrnam("alarm").gr_gid)
        os.chmod(SOCK, 0o660)
        s.listen(8)
        log(f"{len(self.store.index)} finger(s) known")
        if self.store.index:                                 # calibrate now, so the first unlock is quick
            try:
                self.wake()
            except fpcore.SensorError as e:
                log("sensor:", e)
            self.sensor.off()
        while True:
            conn, _ = s.accept()
            client = Client(conn)
            try:
                self.handle(client)
            except Gone:
                pass
            except fpcore.SensorError as e:
                log("sensor:", e)
                self.core = None
                try:
                    client.send(event="error", text=f"Sensor problem: {e}", retry=True)
                except Gone:
                    pass
            except Exception as e:                           # one bad request must not end the service
                log("error:", repr(e))
                self.core = None
            finally:
                conn.close()
                if not select.select([s], [], [], 0.3)[0]:   # nobody else waiting: sensor off
                    self.sensor.off()


if __name__ == "__main__":
    sys.exit(Service().run())
