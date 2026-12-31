"""Android-style power menu: the screen dims and a rounded square offers four round buttons.

Installed as /usr/local/lib/vegas-power/powermenu.py. Used by vegas-drawer (normal use and
desktop mode) and by vegas-lock, which has to draw it itself because a session lock covers
every other window.
"""
import math
import os
import subprocess
from pathlib import Path

import cairo
from gi.repository import Gdk, Gio, GLib, Gtk

SCREEN_STATE = "/run/vegas-screen/state"
ENV_FILE = Path(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")) / "vegas-drawer.env"
FADE_US = 160000.0

CSS = """
.powermenu button.scrim, .powermenu button.scrim:active, .powermenu button.scrim:hover {
    background: rgba(0, 0, 0, 0.66); border: none; border-radius: 0; box-shadow: none; }
.powermenu .powercard { background: #1c2333; border-radius: 40px; padding: 30px 26px; }
.powermenu button.power { background: #313a50; border: none; box-shadow: none; padding: 0;
    border-radius: 50px; min-width: 96px; min-height: 96px; }
.powermenu button.power:active { background: #4b6090; }
.powermenu label { color: #eef2f8; font-size: 14px; }
.powermenu label.asktitle { font-size: 20px; font-weight: bold; }
.powermenu button.askcancel { background: #313a50; border: none; box-shadow: none; border-radius: 28px;
    min-height: 56px; padding: 0 22px; color: #eef2f8; }
.powermenu button.askyes { background: #c0392b; border: none; box-shadow: none; border-radius: 28px;
    min-height: 56px; padding: 0 22px; color: #ffffff; font-weight: bold; }
.powermenu button.askyes.safe { background: #2f6fd0; }
"""


def android_icon(cr):
    """A green robot head on a 48 x 48 canvas."""
    cr.set_source_rgb(0.24, 0.86, 0.52)
    cr.arc(24, 34, 19, math.pi, 2 * math.pi)
    cr.close_path()
    cr.fill()
    cr.set_line_width(2.6)
    cr.set_line_cap(cairo.LineCap.ROUND)
    for x0, x1 in ((14, 9), (34, 39)):
        cr.move_to(x0, 19)
        cr.line_to(x1, 11)
        cr.stroke()
    cr.set_source_rgb(0.11, 0.14, 0.2)
    for x in (16.5, 31.5):
        cr.arc(x, 26, 2.4, 0, 2 * math.pi)
        cr.fill()


def power_icon(cr):
    cr.set_source_rgb(1.0, 0.42, 0.42)
    cr.set_line_width(4.2)
    cr.set_line_cap(cairo.LineCap.ROUND)
    cr.arc(24, 25, 15, -math.pi / 2 + 0.65, 3 * math.pi / 2 - 0.65)
    cr.stroke()
    cr.move_to(24, 6)
    cr.line_to(24, 23)
    cr.stroke()


def restart_icon(cr):
    cr.set_source_rgb(0.93, 0.95, 0.97)
    cr.set_line_width(4.2)
    cr.set_line_cap(cairo.LineCap.ROUND)
    cr.arc(24, 24, 14.5, 0, 1.65 * math.pi)    # open at the upper right
    cr.stroke()
    # arrow head at the end of the arc, pointing clockwise
    end = 1.65 * math.pi
    x, y = 24 + 14.5 * math.cos(end), 24 + 14.5 * math.sin(end)
    ahead, out = end + math.pi / 2, end
    cr.move_to(x + 9 * math.cos(ahead), y + 9 * math.sin(ahead))
    cr.line_to(x + 7 * math.cos(out), y + 7 * math.sin(out))
    cr.line_to(x - 7 * math.cos(out), y - 7 * math.sin(out))
    cr.close_path()
    cr.fill()


def desktop_icon(cr):
    cr.set_source_rgb(0.45, 0.72, 1.0)
    cr.set_line_width(3.6)
    cr.set_line_join(cairo.LineJoin.ROUND)
    cr.set_line_cap(cairo.LineCap.ROUND)
    cr.rectangle(7, 9, 34, 23)
    cr.stroke()
    cr.move_to(24, 32)
    cr.line_to(24, 39)
    cr.move_to(15, 40)
    cr.line_to(33, 40)
    cr.stroke()


def phone_icon(cr):
    cr.set_source_rgb(0.45, 0.72, 1.0)
    cr.set_line_width(3.6)
    cr.set_line_join(cairo.LineJoin.ROUND)
    cr.set_line_cap(cairo.LineCap.ROUND)
    r = 5
    for cx, cy, a in ((29, 11, -math.pi / 2), (29, 37, 0), (19, 37, math.pi / 2), (19, 11, math.pi)):
        cr.arc(cx, cy, r, a, a + math.pi / 2)
    cr.close_path()
    cr.stroke()
    cr.move_to(21, 36)
    cr.line_to(27, 36)
    cr.stroke()


def screenshot_icon(cr):
    """The four corners of a picture, and a lens."""
    cr.set_source_rgb(1.0, 0.8, 0.36)
    cr.set_line_width(3.8)
    cr.set_line_join(cairo.LineJoin.ROUND)
    cr.set_line_cap(cairo.LineCap.ROUND)
    for x, y, dx, dy in ((8, 8, 1, 1), (40, 8, -1, 1), (40, 40, -1, -1), (8, 40, 1, -1)):
        cr.move_to(x + 9 * dx, y)
        cr.line_to(x, y)
        cr.line_to(x, y + 9 * dy)
        cr.stroke()
    cr.arc(24, 24, 6.5, 0, 2 * math.pi)
    cr.fill()


MODE_FILE = Path.home() / ".vegas-ui-mode"    # written by vegas-ui-mode


def mode_choice():
    """The bottom-left button offers the mode you are not in."""
    try:
        desktop = MODE_FILE.read_text().strip() == "desktop"
    except OSError:
        desktop = False
    if desktop:
        return "Phone", phone_icon, ["/usr/local/bin/vegas-ui-mode", "phone"]
    return "Desktop", desktop_icon, ["/usr/local/bin/vegas-ui-mode", "desktop"]


# top left, top right; the mode button (mode_choice()) follows. Android is picked in the start-up menu.
CHOICES = (
    ("Power off", power_icon, ["sudo", "-n", "systemctl", "poweroff"]),
    ("Restart", restart_icon, ["sudo", "-n", "systemctl", "reboot"]),
)


SCREENSHOT = ("Screenshot", screenshot_icon, ["/usr/local/bin/vegas-screenshot"])      # bottom right


def session_env():
    """The session's own environment: nothing started here should inherit a GPU app's setup."""
    try:
        env = dict(e.split("=", 1) for e in ENV_FILE.read_text().split("\0") if "=" in e)
    except OSError:
        env = dict(os.environ)
    env.pop("LD_PRELOAD", None)
    env.pop("VEGAS_UI_ESCAPED", None)
    return env


class PowerMenu(Gtk.Overlay):
    """Fills whatever it is put in; hidden until show_menu()."""

    def __init__(self, on_close=None):
        super().__init__(visible=False)
        self.on_close = on_close
        self.anim = 0
        self.add_css_class("powermenu")
        provider = Gtk.CssProvider()
        provider.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)

        scrim = Gtk.Button(focusable=False)
        scrim.add_css_class("scrim")
        scrim.connect("clicked", lambda _b: self.dismiss())
        self.set_child(scrim)

        card = Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        card.add_css_class("powercard")
        self.grid = Gtk.Grid(row_spacing=22, column_spacing=38)
        self.tiles = []
        self.choices = {}
        for n, choice in enumerate((*CHOICES, mode_choice(), SCREENSHOT)):
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            area = Gtk.DrawingArea(content_width=48, content_height=48,
                                   halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
            button = Gtk.Button(child=area, focusable=False, halign=Gtk.Align.CENTER)
            button.add_css_class("power")
            button.connect("clicked", lambda _b, n=n: self.choose(*self.choices[n]))
            label = Gtk.Label()
            box.append(button)
            box.append(label)
            self.grid.attach(box, n % 2, n // 2, 1, 1)
            self.tiles.append((area, label))
            self.set_choice(n, choice)
        card.append(self.grid)
        self.message = Gtk.Label(visible=False, wrap=True, max_width_chars=22,
                                 justify=Gtk.Justification.CENTER)
        card.append(self.message)
        self.ask = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=22, visible=False,
                           halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        self.ask_title = Gtk.Label(wrap=True, max_width_chars=20, justify=Gtk.Justification.CENTER)
        self.ask_title.add_css_class("asktitle")
        self.ask.append(self.ask_title)
        row = Gtk.Box(spacing=18, homogeneous=True)
        cancel = Gtk.Button(label="Cancel", focusable=False)
        cancel.add_css_class("askcancel")
        cancel.connect("clicked", lambda _b: self.cancel_ask())
        self.ask_yes = Gtk.Button(focusable=False)
        self.ask_yes.add_css_class("askyes")
        self.ask_yes.connect("clicked", lambda _b: self.confirmed())
        row.append(cancel)
        row.append(self.ask_yes)
        self.ask.append(row)
        self.pending = None
        card.append(self.ask)
        self.add_overlay(card)

        self.watch = Gio.File.new_for_path(SCREEN_STATE).monitor_file(Gio.FileMonitorFlags.NONE, None)
        self.watch.connect("changed", lambda *_: self.screen_changed())

    def set_choice(self, n, choice):
        name, draw, command = choice
        area, label = self.tiles[n]
        area.set_draw_func(lambda _a, cr, _w, _h: draw(cr))
        label.set_label(name)
        self.choices[n] = (name, command)

    def screen_changed(self):
        try:
            off = Path(SCREEN_STATE).read_text().strip() == "off"
        except OSError:
            return
        if off and self.get_visible():
            self.dismiss()

    def show_menu(self):
        self.set_choice(len(CHOICES), mode_choice())
        self.grid.set_visible(True)
        self.message.set_visible(False)
        self.ask.set_visible(False)
        self.pending = None
        # not from 0: with nothing to draw there is no frame, and the fade never starts
        self.set_opacity(0.05)
        self.set_visible(True)
        start = [None]

        def fade(_widget, clock):
            if start[0] is None:
                start[0] = clock.get_frame_time()
            t = min((clock.get_frame_time() - start[0]) / FADE_US, 1.0)
            self.set_opacity(max(0.05, t))
            if t < 1.0:
                return GLib.SOURCE_CONTINUE
            self.anim = 0
            return GLib.SOURCE_REMOVE

        if not self.anim:
            self.anim = self.add_tick_callback(fade)

    def dismiss(self):
        if self.anim:
            self.remove_tick_callback(self.anim)
            self.anim = 0
        self.set_visible(False)
        if self.on_close:
            self.on_close()

    def say(self, text):
        self.grid.set_visible(False)
        self.message.set_label(text)
        self.message.set_visible(True)

    ASK = {"Android": ("Switch to Android?", "Android", True),
           "Power off": ("Power off the phone?", "Power off", False),
           "Restart": ("Restart the phone?", "Restart", False)}

    def choose(self, name, command):
        if name in self.ASK:
            title, yes, safe = self.ASK[name]
            self.pending = (name, command)
            self.grid.set_visible(False)
            self.ask_title.set_label(title)
            self.ask_yes.set_label(yes)
            if safe:
                self.ask_yes.add_css_class("safe")
            else:
                self.ask_yes.remove_css_class("safe")
            self.ask.set_visible(True)
            return
        self.run(name, command)

    def cancel_ask(self):
        self.pending = None
        self.ask.set_visible(False)
        self.grid.set_visible(True)

    def confirmed(self):
        if self.pending:
            name, command = self.pending
            self.pending = None
            self.ask.set_visible(False)
            self.run(name, command)

    def run(self, name, command):
        if name == "Android":
            self.say("Starting Android…")
        elif name in ("Power off", "Restart"):
            self.say("Powering off…" if name == "Power off" else "Restarting…")
        try:
            process = subprocess.Popen(command, env=session_env(), start_new_session=True)
        except OSError as e:
            self.say(f"{name} did not start: {e.strerror}")
            return
        if name in ("Desktop", "Phone", "Screenshot"):
            self.dismiss()
            return

        def finished(_pid, status):
            if status != 0 and self.get_visible():
                self.say(f"{name} did not work")

        GLib.child_watch_add(GLib.PRIORITY_DEFAULT, process.pid, finished)
