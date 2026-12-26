"""Call screen for vegas-lock: answer, decline and hang up without unlocking. Nothing else is reachable from it."""
import json
import re
import socket
import time

from gi.repository import Gdk, GLib, Gtk

CSS = """
.lockcall { background: #111318; color: #e3e2e6; }
.lockcall button { background-image: none; border: none; box-shadow: none; border-radius: 999px; color: #fff; }
.lc-who { font-size: 40px; } .lc-status { font-size: 21px; color: #c4c6d0; } .lc-cap { font-size: 17px; color: #c4c6d0; }
.lc-face { background: #3f4759; color: #d9e2f9; border-radius: 999px; }
.lockcall button.lc-red { background: #dc362e; } .lockcall button.lc-green { background: #35a853; }
.lockcall button.lc-grey { background: #282a2f; }
.lockcall button.lc-grey.on { background: #dbe2f9; color: #141b2c; }
"""


class Feed:
    """One connection to vegas-phoned; tells the lock service whenever the state changes."""

    def __init__(self, on_change):
        self.on_change = on_change
        self.state = {"call": "idle"}
        self.sock, self.buf = None, b""
        css = Gtk.CssProvider()
        css.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css,
                                                  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 2)
        self.connect()
        GLib.timeout_add_seconds(3, self.connect)

    def connect(self):
        if self.sock is None:
            try:
                s = socket.socket(socket.AF_UNIX)
                s.connect("/run/vegas-phone.sock")
                self.sock, self.buf = s, b""
                GLib.io_add_watch(s.fileno(), GLib.PRIORITY_DEFAULT, GLib.IOCondition.IN | GLib.IOCondition.HUP,
                                  self.incoming)
            except OSError:
                pass
        return True

    def incoming(self, *_):
        try:
            data = self.sock.recv(65536)
        except OSError:
            data = b""
        if not data:
            self.sock.close()
            self.sock = None
            self.state = {"call": "idle"}
            self.on_change()
            return False
        *lines, self.buf = (self.buf + data).split(b"\n")
        for line in lines:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if "call" in d:
                self.state = d
                self.on_change()
        return True

    def send(self, **m):
        if self.sock:
            try:
                self.sock.sendall((json.dumps(m) + "\n").encode())
            except OSError:
                pass


def pretty(number):
    d = re.sub(r"\D", "", number)
    if len(d) == 11 and d[0] == "1":
        d = d[1:]
    return "(%s) %s-%s" % (d[:3], d[3:6], d[6:]) if len(d) == 10 else number


class CallView(Gtk.Box):
    def __init__(self, feed, activity):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14, visible=False)
        self.add_css_class("lockcall")
        self.feed, self.activity = feed, activity
        self.status, self.who = Gtk.Label(margin_top=110), Gtk.Label()
        self.status.add_css_class("lc-status")
        self.who.add_css_class("lc-who")
        face = Gtk.Image(icon_name="avatar-default-symbolic", pixel_size=85, halign=Gtk.Align.CENTER, margin_top=30)
        face.add_css_class("lc-face")
        face.set_size_request(170, 170)
        for w in (self.status, self.who, face):
            self.append(w)
        self.append(Gtk.Box(vexpand=True))
        self.ringing = self.row(("Decline", "call-stop-symbolic", "lc-red", lambda: feed.send(cmd="hangup")),
                                ("Answer", "call-start-symbolic", "lc-green", lambda: feed.send(cmd="answer")))
        self.talking = self.row(
            ("Mute", "microphone-disabled-symbolic", "lc-grey",
             lambda: feed.send(cmd="mute", on=not feed.state.get("muted"))),
            ("Hang up", "call-stop-symbolic", "lc-red", lambda: feed.send(cmd="hangup")),
            ("Speaker", "audio-speakers-symbolic", "lc-grey",
             lambda: feed.send(cmd="speaker", on=not feed.state.get("speaker"))))
        self.second = self.row(
            ("Decline", "call-stop-symbolic", "lc-red", lambda: feed.send(cmd="reject")),
            ("End & answer", "call-start-symbolic", "lc-green", lambda: feed.send(cmd="answer_end")),
            ("Hold & answer", "media-playback-pause-symbolic", "lc-green", lambda: feed.send(cmd="answer")))
        self.last, self.over_timer = "idle", 0
        self.since, self.name = 0, ""
        self.update()

    def over(self):
        self.over_timer = 0
        self.set_visible(False)
        return False

    def row(self, *items):
        row = Gtk.Box(homogeneous=True, margin_bottom=90)
        row.buttons = []
        for title, icon, cls, cb in items:
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            b = Gtk.Button(child=Gtk.Image(icon_name=icon, pixel_size=40), focusable=False, halign=Gtk.Align.CENTER)
            b.add_css_class(cls)
            b.set_size_request(112, 112)
            b.connect("clicked", lambda _b, f=cb: (self.activity(), f()))
            box.append(b)
            caption = Gtk.Label(label=title)
            caption.add_css_class("lc-cap")
            box.append(caption)
            row.append(box)
            row.buttons.append(b)
        self.append(row)
        return row

    def update(self):
        s = self.feed.state
        call = s.get("call", "idle")
        if call == "idle":
            if self.last != "idle":                          # say so before the lock screen comes back
                length = max(0, int(time.time() - self.since)) if self.last == "active" and self.since else None
                self.status.set_label("Call ended" if length is None else "Call ended · %02d:%02d" % divmod(length, 60))
                self.who.set_label(self.name)
                for row in (self.ringing, self.talking, self.second):
                    row.set_visible(False)
                self.set_visible(True)
                self.over_timer = GLib.timeout_add(3500, self.over)
            elif not self.over_timer:
                self.set_visible(False)
            self.last = "idle"
            return
        if self.over_timer:
            GLib.source_remove(self.over_timer)
            self.over_timer = 0
        self.set_visible(True)
        self.last, self.since = call, s.get("since", 0)
        self.name = s.get("name") or pretty(s.get("number", "")) or "Unknown caller"
        self.who.set_label(self.name)
        if call == "active":
            t = max(0, int(time.time() - s.get("since", time.time())))
            self.status.set_label("%02d:%02d" % (t // 60, t % 60))
        else:
            self.status.set_label("Incoming call" if call == "ringing" else "Calling…")
        waiting = s.get("waiting")
        if waiting:
            self.status.set_label("Second call: %s" % (s.get("waiting_name") or pretty(waiting)))
        self.second.set_visible(bool(waiting))
        self.ringing.set_visible(call == "ringing")
        self.talking.set_visible(call != "ringing" and not waiting)
        for button, lit in ((self.talking.buttons[0], s.get("muted")), (self.talking.buttons[2], s.get("speaker"))):
            (button.add_css_class if lit else button.remove_css_class)("on")
