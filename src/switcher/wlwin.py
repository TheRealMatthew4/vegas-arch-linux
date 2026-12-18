"""wlwin: the list of open windows, straight from the compositor.

A tiny zero-dependency Wayland client (same idea as the one in vegas-bard). It follows
zwlr_foreign_toplevel_manager_v1 (titles, app ids, minimized/activated state, and the requests
to raise or close a window) and ext_foreign_toplevel_list_v1 (the identifiers `grim -T` wants
for a window screenshot). It never polls: feed process() when fileno() is readable.
"""
import os
import socket
import struct

MAXIMIZED, MINIMIZED, ACTIVATED, FULLSCREEN = 0, 1, 2, 3

# Things that are windows to the compositor but not apps to the person
IGNORE = {"squeekboard", "nwg-drawer", "vegas-drawer", "tuxosk", "vegas-switcher"}


def _pack_str(text):
    raw = text.encode() + b"\0"
    return struct.pack("<I", len(raw)) + raw + b"\0" * ((-len(raw)) & 3)


def _read_str(body, off):
    n = struct.unpack_from("<I", body, off)[0]
    text = body[off + 4:off + 4 + max(n - 1, 0)].decode("utf-8", "replace")
    return text, off + 4 + ((n + 3) & ~3)


class Windows:
    def __init__(self, on_change=None):
        self.on_change = on_change
        path = os.path.join(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"),
                            os.environ.get("WAYLAND_DISPLAY", "wayland-0"))
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.connect(path)
        self.sock.setblocking(False)
        self.buf = b""
        self.next_id = 2
        self.reg = self.alloc()
        self.wlr = self.ext = self.seat = None      # object ids of the globals
        self.handles = {}       # wlr handle id -> dict
        self.ext_handles = {}   # ext handle id -> dict
        self.counter = 0        # ticks up on every activation: bigger = used more recently
        self.send(1, 1, struct.pack("<I", self.reg))    # wl_display.get_registry

    # ---- plumbing -------------------------------------------------------------------
    def alloc(self):
        self.next_id += 1
        return self.next_id - 1

    def fileno(self):
        return self.sock.fileno()

    def send(self, oid, op, payload=b""):
        try:
            self.sock.sendall(struct.pack("<II", oid, ((8 + len(payload)) << 16) | op) + payload)
        except OSError:
            pass

    def bind(self, name, iface, version):
        oid = self.alloc()
        self.send(self.reg, 0, struct.pack("<I", name) + _pack_str(iface)
                  + struct.pack("<II", version, oid))
        return oid

    def process(self):
        """Read and handle whatever the compositor sent. Returns False if it went away."""
        try:
            chunk = self.sock.recv(65536)
        except BlockingIOError:
            return True
        except OSError:
            return False
        if not chunk:
            return False
        self.buf += chunk
        changed = False
        while len(self.buf) >= 8:
            oid, size_op = struct.unpack_from("<II", self.buf, 0)
            size, op = size_op >> 16, size_op & 0xFFFF
            if size < 8 or len(self.buf) < size:
                break
            body = self.buf[8:size]
            self.buf = self.buf[size:]
            changed |= self.event(oid, op, body)
        if changed and self.on_change:
            self.on_change()
        return True

    # ---- events ---------------------------------------------------------------------
    def event(self, oid, op, body):
        if oid == self.reg and op == 0:
            name = struct.unpack_from("<I", body, 0)[0]
            iface, off = _read_str(body, 4)
            ver = struct.unpack_from("<I", body, off)[0]
            if iface == "zwlr_foreign_toplevel_manager_v1" and self.wlr is None:
                self.wlr = self.bind(name, iface, min(ver, 3))
            elif iface == "ext_foreign_toplevel_list_v1" and self.ext is None:
                self.ext = self.bind(name, iface, 1)
            elif iface == "wl_seat" and self.seat is None:
                self.seat = self.bind(name, iface, 1)
            return False
        if oid == self.wlr and op == 0:
            hid = struct.unpack_from("<I", body, 0)[0]
            self.handles[hid] = {"title": "", "app_id": "", "states": set(), "pending": {},
                                 "used": 0, "ready": False}
            return False
        if oid == self.ext and op == 0:
            hid = struct.unpack_from("<I", body, 0)[0]
            self.ext_handles[hid] = {"title": "", "app_id": "", "id": "", "ready": False}
            return False
        if oid in self.handles:
            return self.wlr_event(oid, self.handles[oid], op, body)
        if oid in self.ext_handles:
            return self.ext_event(oid, self.ext_handles[oid], op, body)
        return False

    def wlr_event(self, oid, h, op, body):
        if op == 0:
            h["pending"]["title"] = _read_str(body, 0)[0]
        elif op == 1:
            h["pending"]["app_id"] = _read_str(body, 0)[0]
        elif op == 4:
            n = struct.unpack_from("<I", body, 0)[0]
            h["pending"]["states"] = set(struct.unpack_from(f"<{n // 4}I", body, 4))
        elif op == 5:       # done
            was_active = ACTIVATED in h["states"]
            h.update(h["pending"])
            h["pending"] = {}
            first = not h["ready"]
            h["ready"] = True
            if ACTIVATED in h["states"] and (first or not was_active):
                self.counter += 1
                h["used"] = self.counter
            elif first:
                h["used"] = 0
            self.pair()
            return True
        elif op == 6:       # closed
            self.handles.pop(oid, None)
            self.send(oid, 7)
            self.pair()
            return True
        return False

    def ext_event(self, oid, h, op, body):
        if op == 0:         # closed
            self.ext_handles.pop(oid, None)
            self.send(oid, 0)
            self.pair()
            return True
        if op == 1:
            h["ready"] = True
            self.pair()
            return True
        if op in (2, 3, 4):
            h[("title", "app_id", "id")[op - 2]] = _read_str(body, 0)[0]
        return False

    def pair(self):
        """Match each window to its ext handle (same app id and title) for screenshots."""
        taken = {h.get("ext") for h in self.handles.values()}
        for h in self.handles.values():
            e = self.ext_handles.get(h.get("ext"))
            if e and (e["app_id"], e["title"]) == (h["app_id"], h["title"]):
                continue
            h["ext"] = None
            taken.discard(None)
            for eid, e in self.ext_handles.items():
                if (eid not in taken and e["ready"]
                        and (e["app_id"], e["title"]) == (h["app_id"], h["title"])):
                    h["ext"] = eid
                    taken.add(eid)
                    break

    # ---- what the switcher wants ----------------------------------------------------
    def windows(self):
        """Open app windows, least recently used first."""
        out = [(oid, h) for oid, h in self.handles.items()
               if h["ready"] and h["app_id"].lower() not in IGNORE]
        out.sort(key=lambda item: (item[1]["used"], item[0]))
        return out

    def recents(self, n=2):
        """The n most recently used app windows, newest first."""
        return list(reversed(self.windows()))[:n]

    def is_showing(self, oid):
        """On screen right now: not minimized, and focused (or nothing is focused: HDOS under
        Xwayland is never reported as focused)."""
        st = self.handles.get(oid, {}).get("states", set())
        if MINIMIZED in st:
            return False
        return ACTIVATED in st or not any(ACTIVATED in h["states"] for h in self.handles.values())

    def minimize(self, oid):
        if oid in self.handles:
            self.send(oid, 2)                                   # set_minimized

    def identifier(self, oid):
        e = self.ext_handles.get(self.handles.get(oid, {}).get("ext"))
        return e["id"] if e and e["id"] else None

    def activate(self, oid):
        if oid in self.handles and self.seat:
            self.send(oid, 3)                                   # unset_minimized
            self.send(oid, 4, struct.pack("<I", self.seat))     # activate(seat)

    def close(self, oid):
        if oid in self.handles:
            self.send(oid, 5)
