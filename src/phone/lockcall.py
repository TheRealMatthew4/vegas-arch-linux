"""Call screen for vegas-lock: answer, decline and hang up without unlocking. Nothing else is reachable from it."""
import json
import re
import socket
import time

from gi.repository import Gdk, GLib, Gtk, Pango

CSS = """
.lockcall { background: #111318; color: #e3e2e6; }
.lockcall button { background-image: none; border: none; box-shadow: none; border-radius: 999px; color: #fff; }
.lc-who { font-size: 40px; } .lc-status { font-size: 21px; color: #c4c6d0; } .lc-cap { font-size: 17px; color: #c4c6d0; }
.lc-face { background: #3f4759; color: #d9e2f9; border-radius: 999px; }
.lockcall button.lc-red { background: #dc362e; } .lockcall button.lc-green { background: #35a853; }
.lockcall button.lc-grey { background: #282a2f; }
.lockcall button.lc-grey.on { background: #dbe2f9; color: #141b2c; }
.lc-them, .lc-mine { font-size: 21px; border-radius: 20px; padding: 10px 16px; }
.lc-them { background: #282a2f; color: #e3e2e6; } .lc-mine { background: #dbe2f9; color: #141b2c; }
.lc-partial { color: #a9abb4; }
.lockcall button.lc-end { font-size: 18px; }
.lockcall button.lc-endsmall { background: #dc362e; padding: 0; }
.lockcall button.lc-key { background: #282a2f; font-size: 26px; border-radius: 20px; }
.lc-digits { font-size: 26px; }
.lockcall button.lc-chip { background: #282a2f; font-size: 18px; padding: 12px 6px; }
"""


class Feed:
    """One connection to vegas-phoned; tells the lock service whenever the state changes."""

    def __init__(self, on_change):
        self.on_change = on_change
        self.state = {"call": "idle"}
        self.lines = []                                     # what was said in a text call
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
            elif "transcript" in d:
                self.lines = d["transcript"]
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
        self.text = self.text_view()
        for w in (self.text_end, self.status, self.who, face):
            self.append(w)
        self.face = face
        self.gap = Gtk.Box(vexpand=True)
        self.append(self.gap)
        self.append(self.text)
        self.to_text = Gtk.Button(label="Text call", focusable=False, halign=Gtk.Align.CENTER, margin_bottom=24)
        self.to_text.add_css_class("lc-chip")
        self.to_text.set_size_request(180, -1)
        self.to_text.connect("clicked", lambda _b: (activity(), feed.send(cmd="textcall", on=True)))
        self.append(self.to_text)
        self.ringing = self.row(("Decline", "call-stop-symbolic", "lc-red", lambda: feed.send(cmd="hangup")),
                                ("Text call", "user-available-symbolic", "lc-grey",
                                 lambda: feed.send(cmd="textcall", on=True)),
                                ("Answer", "call-start-symbolic", "lc-green", lambda: feed.send(cmd="answer")))
        self.talking = self.row(
            ("Mute", "microphone-disabled-symbolic", "lc-grey",
             lambda: feed.send(cmd="mute", on=not feed.state.get("muted"))),
            ("Hang up", "call-stop-symbolic", "lc-red", lambda: feed.send(cmd="hangup")),
            ("Speaker", "audio-speakers-symbolic", "lc-grey",
             self.next_output))
        self.second = self.row(
            ("Decline", "call-stop-symbolic", "lc-red", lambda: feed.send(cmd="reject")),
            ("End & answer", "call-start-symbolic", "lc-green", lambda: feed.send(cmd="answer_end")),
            ("Hold & answer", "media-playback-pause-symbolic", "lc-green", lambda: feed.send(cmd="answer")))
        self.last, self.over_timer = "idle", 0
        self.since, self.name = 0, ""
        self.update()

    def text_view(self):
        """A text call without unlocking: what is said, and ready-made replies. Typing needs the Phone app."""
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, vexpand=True, visible=False,
                       margin_start=14, margin_end=14, margin_bottom=30)
        self.said = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, valign=Gtk.Align.END)
        end = Gtk.Button(child=Gtk.Image(icon_name="call-stop-symbolic", pixel_size=22), focusable=False,
                         halign=Gtk.Align.END)          # small and in the corner: hard to hit by accident
        end.add_css_class("lc-endsmall")
        end.set_size_request(48, 48)
        end.connect("clicked", lambda _b: (self.activity(), self.feed.send(cmd="hangup")))
        end.set_visible(False)
        end.set_margin_top(52)                          # clear of the camera and rounded corner
        end.set_margin_end(18)
        self.text_end = end
        scroll = Gtk.ScrolledWindow(vexpand=True, hscrollbar_policy=Gtk.PolicyType.NEVER, child=self.said)
        adj = scroll.get_vadjustment()
        adj.connect("changed", lambda a: a.set_value(a.get_upper() - a.get_page_size()))
        page.append(scroll)
        chips = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        for i, (short, words) in enumerate((("Yes", "Yes."), ("No", "No."), ("One moment", "One moment, please."),
                                            ("Say again", "Sorry, could you say that again?"),
                                            ("Call later", "I will call you back later."),
                                            ("Bye", "Thank you. Goodbye."))):
            b = Gtk.Button(label=short, focusable=False, hexpand=True)
            b.add_css_class("lc-chip")
            b.connect("clicked", lambda _b, w=words: (self.activity(), self.feed.send(cmd="say", text=w)))
            chips.attach(b, i % 3, i // 3, 1, 1)
        page.append(chips)
        self.chips = chips
        # numbers for phone menus, in place of the replies
        self.digits = Gtk.Label(ellipsize=Pango.EllipsizeMode.START)
        self.digits.add_css_class("lc-digits")
        keys = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        for i, k in enumerate("123456789*0#"):
            b = Gtk.Button(label=k, focusable=False, hexpand=True)
            b.add_css_class("lc-key")
            b.set_size_request(-1, 62)
            b.connect("clicked", lambda _b, k=k: self.tone(k))
            keys.attach(b, i % 3, i // 3, 1, 1)
        self.keys = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, visible=False)
        self.keys.append(self.digits)
        self.keys.append(keys)
        page.append(self.keys)
        hint = Gtk.Label(label="Unlock the phone to type a reply")
        hint.add_css_class("lc-cap")
        page.append(hint)
        ends = Gtk.Box(spacing=12)
        for title, cls, cb in (("Switch to voice", "lc-chip", lambda: self.feed.send(cmd="textcall", on=False)),
                               ("Keypad", "lc-chip", self.keypad)):
            b = Gtk.Button(label=title, focusable=False, hexpand=True)
            b.add_css_class(cls)
            b.add_css_class("lc-end")
            b.set_size_request(-1, 64)
            b.connect("clicked", lambda _b, f=cb: (self.activity(), f()))
            ends.append(b)
        self.keys_button = b
        page.append(ends)
        self.shown = None
        return page

    def keypad(self, show=None):
        show = not self.keys.get_visible() if show is None else show
        self.keys.set_visible(show)
        self.chips.set_visible(not show)
        self.keys_button.set_label("Hide keypad" if show else "Keypad")

    def next_output(self):
        """One button for where the call is heard: it shows the present place, a tap goes to the next."""
        now, all_ = self.feed.state.get("output"), self.feed.state.get("outputs", ["earpiece", "speaker"])
        self.feed.send(cmd="output", to=all_[(all_.index(now) + 1) % len(all_)] if now in all_ else all_[0])

    def tone(self, key):
        self.activity()
        self.feed.send(cmd="dtmf", key=key)
        self.digits.set_label(self.digits.get_label() + key)

    def fill_lines(self):
        if self.shown == self.feed.lines:                    # the call timer updates once a second
            return
        self.shown = self.feed.lines
        while (c := self.said.get_first_child()):
            self.said.remove(c)
        for x in self.feed.lines:
            mine = x["who"] == "me"
            words = Gtk.Label(label=x["text"], xalign=0, wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR,
                              max_width_chars=26, halign=Gtk.Align.END if mine else Gtk.Align.START)
            words.add_css_class("lc-mine" if mine else "lc-them")
            if not x["final"]:
                words.add_css_class("lc-partial")
            self.said.append(words)

    def over(self):
        self.over_timer = 0
        self.set_visible(False)
        return False

    def row(self, *items):
        row = Gtk.Box(homogeneous=True, margin_bottom=90)
        row.buttons, row.captions = [], []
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
            row.captions.append(caption)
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
                for row in (self.ringing, self.talking, self.second, self.to_text, self.text, self.text_end):
                    row.set_visible(False)
                self.keypad(False)
                self.digits.set_label("")
                self.face.set_visible(True)
                self.gap.set_visible(True)
                self.status.set_margin_top(110)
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
        texting = bool(s.get("textcall")) and call != "ringing" and not waiting
        self.second.set_visible(bool(waiting))
        self.ringing.set_visible(call == "ringing")
        self.talking.set_visible(call != "ringing" and not waiting and not texting)
        self.to_text.set_visible(call == "active" and not waiting and not texting)
        self.text.set_visible(texting)
        self.text_end.set_visible(texting)
        self.face.set_visible(not texting)
        self.gap.set_visible(not texting)
        self.status.set_margin_top(0 if texting else 110)
        if texting:
            self.fill_lines()
        out = s.get("output", "earpiece")
        name, title = {"speaker": ("audio-speakers-symbolic", "Speaker"), "bluetooth": ("bluetooth-symbolic", "Bluetooth"),
                       "headphones": ("audio-headphones-symbolic", "Headphones")}.get(out, ("call-start-symbolic", "Earpiece"))
        self.talking.buttons[2].get_child().set_from_icon_name(name)
        self.talking.captions[2].set_label(title)
        for button, lit in ((self.talking.buttons[0], s.get("muted")), (self.talking.buttons[2], out != "earpiece")):
            (button.add_css_class if lit else button.remove_css_class)("on")
