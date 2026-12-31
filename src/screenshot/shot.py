"""Screenshots like on Android: a white flash, then the picture shrinks into the bottom left corner above a row of
buttons (share, edit, copy, delete).

Installed as /usr/local/lib/vegas-shot/shot.py. The panel lives in vegas-osd, which always runs, so it shows at once;
the share sheet is also used by the editor (vegas-shot-edit).
"""
import getpass
import json
import math
import os
import subprocess
import threading
import time

import cairo
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Graphene", "1.0")
gi.require_version("Gsk", "4.0")
from gi.repository import Gdk, Gio, GLib, Graphene, Gsk, Gtk  # noqa: E402

ICONS = os.environ.get("VEGAS_SHOT_ICONS", "/usr/local/share/vegas-shot/icons")
COPY = os.environ.get("VEGAS_SHOT_COPY", "/usr/local/bin/vegas-copy")
EDITOR = os.environ.get("VEGAS_SHOT_EDITOR", "/usr/local/bin/vegas-shot-edit")
FOLDER = os.environ.get("VEGAS_SCREENSHOTS") or os.path.join(os.path.expanduser("~"), "Pictures", "Screenshots")
SOUND = "/usr/share/sounds/freedesktop/stereo/screen-capture.oga"
# Messages may be closed: then start it and ask again until it answers
TO_MESSAGES = """ask() { gapplication action org.vegas.Messages share "$1" 2>/dev/null; }
ask "$1" && exit
gtk-launch org.vegas.Messages
for i in $(seq 60); do sleep 0.25; ask "$1" && exit; done
notify-send -a Screenshot -i dialog-error "Not shared" "Messages did not open."
"""
STAY = 6.0                                  # how long the buttons stay without a touch
FLASH_IN, FLASH_OUT, SHRINK = 0.08, 0.24, 0.42
SIDE, ROUND, STEP, EDGE = 104, 58, 73, 18   # short side of the small picture, button size and distance, margin
BAR = 54                                    # the bar at the bottom of the screen
LIGHT, DARK = "#c3cbea", "#1b2233"
CSS = """
window.vegas-shot { background: none; box-shadow: none; }
button.shotscrim, .shotedit button.shotscrim, button.shotscrim:hover, button.shotscrim:active { background: rgba(0,0,0,0.5); border: none; border-radius: 0;
    box-shadow: none; outline: none; }
.shotsheet { background: #1c2333; border-radius: 28px 28px 0 0; padding: 20px 14px 66px 14px; color: #eef2f8; }
.shotsheet .title { font-size: 20px; font-weight: bold; margin: 0 10px 10px 10px; }
.shotsheet button { background: none; border: none; box-shadow: none; border-radius: 18px; padding: 6px 10px;
    min-height: 52px; color: #eef2f8; font-size: 17px; font-weight: normal; }
.shotsheet button:active { background: #313a50; }
.shotsheet .dot { background: #c3cbea; color: #1b2233; border-radius: 22px; min-width: 44px; min-height: 44px; }
"""


def colour(text, alpha=1.0):
    c = Gdk.RGBA()
    c.parse(text)
    c.alpha *= alpha
    return c


def rect(x, y, w, h):
    return Graphene.Rect().init(x, y, w, h)


def setup(display):
    Gtk.IconTheme.get_for_display(display).add_search_path(ICONS)
    css = Gtk.CssProvider()
    css.load_from_string(CSS)
    Gtk.StyleContext.add_provider_for_display(display, css, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)


def clean_env():
    """Programs started from here must not inherit this one's drawing setup."""
    env = dict(os.environ)
    for k in ("LD_PRELOAD", "GSK_RENDERER"):
        env.pop(k, None)
    return env


def start(*command):
    try:
        subprocess.Popen(command, env=clean_env(), start_new_session=True, stdin=subprocess.DEVNULL)
    except OSError as e:
        print("screenshot:", e, flush=True)


def notify(title, text, icon="image-x-generic"):
    start("notify-send", "-a", "Screenshot", "-i", icon, title, text)


def background(work, done):
    """Run work() beside the window, then done(result, error) in it."""
    def run():
        try:
            answer = (work(), None)
        except Exception as e:
            answer = (None, e)
        GLib.idle_add(lambda: done(*answer) and False)
    threading.Thread(target=run, daemon=True).start()


def devices():
    """Computers and phones in the user's own Tailscale network that take files now: [(address, name)].

    Only when this user may send files: "tailscale set --operator=NAME" allows it."""
    prefs = json.loads(subprocess.run(["tailscale", "debug", "prefs"], capture_output=True, text=True, timeout=6,
                                      env=clean_env()).stdout or "{}")
    if prefs.get("OperatorUser") != getpass.getuser():
        return []
    out = subprocess.run(["tailscale", "file", "cp", "--targets"], capture_output=True, text=True, timeout=6,
                         env=clean_env()).stdout
    rows = [line.split("\t") for line in out.splitlines()]
    return [(r[0], r[1]) for r in rows if len(r) >= 2 and "offline" not in " ".join(r[2:])]


def send(path, address, name):
    def work():
        subprocess.run(["tailscale", "file", "cp", path, address + ":"], check=True, capture_output=True,
                       timeout=120, env=clean_env())

    def done(_r, error):
        if error:
            print("screenshot: not sent:", type(error).__name__, flush=True)
            notify("Not sent", f"The screenshot could not be sent to {name}.", "dialog-error")
        else:
            notify("Screenshot sent", f"It is in the Tailscale files of {name}.")
    background(work, done)


class ShareSheet(Gtk.Overlay):
    """Fills its place with a dark layer and a list at the bottom. get_file(then) calls then(path)."""

    def __init__(self, get_file, closed):
        super().__init__()
        self.get_file, self.closed = get_file, closed
        scrim = Gtk.Button(focusable=False)
        scrim.add_css_class("shotscrim")
        scrim.connect("clicked", lambda _b: closed(False))
        self.set_child(scrim)
        self.list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.END)
        self.list.add_css_class("shotsheet")
        title = Gtk.Label(label="Share screenshot", xalign=0)
        title.add_css_class("title")
        self.list.append(title)
        self.row("chat", "Messages", lambda path: start(
            "sh", "-c", TO_MESSAGES, "share", GLib.Variant("s", path).print_(False)))
        self.row("content_copy", "Copy", lambda path: start(COPY, path))
        self.add_overlay(self.list)
        background(devices, self.found)

    def row(self, icon, text, action):
        line = Gtk.Box(spacing=16)
        pic = Gtk.Image(icon_name=f"md-{icon}-symbolic", pixel_size=24, valign=Gtk.Align.CENTER)
        pic.add_css_class("dot")
        line.append(pic)
        line.append(Gtk.Label(label=text, xalign=0))
        b = Gtk.Button(child=line, focusable=False)

        def clicked(_b):
            self.get_file(action)
            self.closed(True)
        b.connect("clicked", clicked)
        self.list.append(b)

    def found(self, devs, _error):
        for address, name in devs or []:
            self.row("computer", f"Send to {name}", lambda path, a=address, n=name: send(path, a, n))


class Panel(Gtk.Widget):
    """The flash, the shrinking picture and its buttons. Drawn by hand: everything moves."""

    BUTTONS = (("share", "share"), ("edit", "edit"), ("content_copy", "copy"), ("delete", "delete"))

    def __init__(self, texture, act, gone):
        super().__init__(hexpand=True, vexpand=True)
        self.texture, self.act, self.gone = texture, act, gone
        self.began = None
        self.t = 0.0
        self.dx = 0.0
        self.leaving = None             # (start time, dx at the start, direction)
        self.last = time.monotonic()
        self.held = False
        self.press = None
        self.region = None
        theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
        self.icons = [theme.lookup_icon(f"md-{i}-symbolic", None, 26, 2, Gtk.TextDirection.LTR, 0)
                      for i, _ in self.BUTTONS]
        drag = Gtk.GestureDrag()
        drag.connect("drag-begin", self.down)
        drag.connect("drag-update", self.moved)
        drag.connect("drag-end", self.up)
        self.add_controller(drag)
        self.tick = self.add_tick_callback(self.frame)

    # ---- where things are
    def places(self):
        w, h = self.get_width(), self.get_height()
        tw, th = self.texture.get_width(), self.texture.get_height()
        k = SIDE / min(tw, th)
        sw, sh = tw * k, th * k
        row = h - BAR - 14 - ROUND
        return w, h, (EDGE, row - 16 - sh, sw, sh), row

    def hit(self, x, y):
        _w, _h, (sx, sy, sw, sh), row = self.places()
        if sx - 6 <= x <= sx + sw + 6 and sy - 6 <= y <= sy + sh + 6:
            return "edit"
        if row - 8 <= y <= row + ROUND + 8:
            n = (x - EDGE + (STEP - ROUND) / 2) / STEP
            if 0 <= n < len(self.BUTTONS):
                return self.BUTTONS[int(n)][1]
        return None

    # ---- time
    def frame(self, _w, clock):
        now = clock.get_frame_time() / 1e6
        if self.began is None:
            self.began = now
        self.t = now - self.began
        if self.leaving:
            begun, dx, way = self.leaving
            k = (time.monotonic() - begun) / 0.16
            self.dx = dx + way * 480 * min(k, 1)
            if k >= 1:
                self.tick = 0
                self.gone()
                return GLib.SOURCE_REMOVE
        elif self.t > FLASH_IN + max(SHRINK, FLASH_OUT):
            self.touchable()
            self.queue_draw()
            self.tick = 0
            GLib.timeout_add(200, self.wait)
            return GLib.SOURCE_REMOVE
        self.queue_draw()
        return GLib.SOURCE_CONTINUE

    def touchable(self):
        """Only the panel takes touches; everything beside it goes to the app below."""
        _w, h, (_x, y, sw, sh), row = self.places()
        width = EDGE + STEP * len(self.BUTTONS)
        area = cairo.Region(cairo.RectangleInt(0, int(y) - 8, int(EDGE + sw + 10), int(sh) + 20))
        area.union(cairo.RectangleInt(0, int(row) - 10, width, ROUND + 20))
        self.region = area
        native = self.get_native()
        if native:
            native.get_surface().set_input_region(area)

    def wait(self):
        if self.leaving or self.get_root() is None:
            return False
        if not self.held and time.monotonic() - self.last > STAY:
            self.leave(-1)
            return False
        return True

    def leave(self, way):
        if not self.leaving:
            self.leaving = (time.monotonic(), self.dx, way)
            if not self.tick:
                self.tick = self.add_tick_callback(self.frame)

    # ---- touch
    def down(self, _g, x, y):
        self.held, self.press = True, self.hit(x, y)
        self.queue_draw()

    def moved(self, _g, dx, _dy):
        if self.leaving:
            return
        if abs(dx) > 12 or self.dx:
            self.press, self.dx = None, dx
        self.queue_draw()

    def up(self, _g, dx, dy):
        self.held, self.last = False, time.monotonic()
        what, self.press = self.press, None
        if self.leaving:
            return
        if abs(self.dx) > 60:
            self.leave(1 if self.dx > 0 else -1)
        else:
            self.dx = 0
            if what and abs(dy) < 30:
                self.act(what)
        self.queue_draw()

    # ---- drawing
    def do_snapshot(self, s):
        w, h, (sx, sy, sw, sh), row = self.places()
        if self.t < FLASH_IN:
            white = self.t / FLASH_IN
        else:
            white = max(0, 1 - (self.t - FLASH_IN) / FLASH_OUT)
        k = min(1, max(0, (self.t - FLASH_IN) / SHRINK))
        k = 1 - (1 - k) ** 3
        if self.t >= FLASH_IN:
            s.save()
            s.translate(Graphene.Point().init(self.dx, 0))
            x, y = sx * k, sy * k
            pw, ph = w + (sw - w) * k, h + (sh - h) * k
            edge = 4 * k
            back = Gsk.RoundedRect()
            back.init_from_rect(rect(x - edge, y - edge, pw + 2 * edge, ph + 2 * edge), 16 * k)
            s.push_rounded_clip(back)
            s.append_color(colour(LIGHT), back.bounds)
            s.pop()
            clip = Gsk.RoundedRect()
            clip.init_from_rect(rect(x, y, pw, ph), 12 * k)
            s.push_rounded_clip(clip)
            s.append_scaled_texture(self.texture, Gsk.ScalingFilter.TRILINEAR if k > 0.5 else Gsk.ScalingFilter.LINEAR,
                                    clip.bounds)
            s.pop()
            shown = max(0, (k - 0.7) / 0.3)
            if shown:
                s.push_opacity(shown)
                for n, (icon, (_i, what)) in enumerate(zip(self.icons, self.BUTTONS)):
                    bx = EDGE + n * STEP
                    r = Gsk.RoundedRect()
                    r.init_from_rect(rect(bx, row, ROUND, ROUND), ROUND / 2)
                    s.append_outset_shadow(r, colour("#000000", 0.45), 0, 1, 1, 6)
                    s.push_rounded_clip(r)
                    s.append_color(colour("#ffffff" if self.press == what else LIGHT), r.bounds)
                    s.pop()
                    s.save()
                    s.translate(Graphene.Point().init(bx + (ROUND - 26) / 2, row + (ROUND - 26) / 2))
                    icon.snapshot_symbolic(s, 26, 26, [colour(DARK)])
                    s.restore()
                s.pop()
            s.restore()
        if white > 0:
            s.append_color(colour("#ffffff", white), rect(0, 0, w, h))


class Shooter:
    """Takes the picture, saves it and shows the panel."""

    def __init__(self, layer):
        self.layer = layer              # Gtk4LayerShell, loaded by the program itself
        self.win = self.overlay = self.sheet = None
        self.busy = False
        self.texture = self.path = None
        self.waiting = []
        setup(Gdk.Display.get_default())

    def take(self):
        if self.busy:
            return
        self.busy = True
        if self.win:
            self.close()                # never in the next picture
            GLib.timeout_add(130, self.grab)
        else:
            self.grab()

    def grab(self):
        stamp = time.strftime("%Y%m%d-%H%M%S")
        try:
            proc = Gio.Subprocess.new(["grim", "-t", "ppm", "-"], Gio.SubprocessFlags.STDOUT_PIPE)
        except GLib.Error as e:
            self.failed(e)
            return False
        proc.communicate_async(None, None, lambda p, res: self.grabbed(p, res, stamp))
        return False

    def failed(self, error):
        print("screenshot:", error, flush=True)
        self.busy = False
        self.waiting = []
        notify("Screenshot failed", "The picture could not be saved.", "dialog-error")

    def grabbed(self, proc, res, stamp):
        try:
            _ok, out, _err = proc.communicate_finish(res)
            data = out.get_data() if out else b""
            head = data[:40].split(None, 4)
            if len(head) < 4 or head[0] != b"P6":
                raise ValueError("no picture from grim")
            w, h = int(head[1]), int(head[2])
            pixels = GLib.Bytes.new(data[len(data) - w * h * 3:])
            texture = Gdk.MemoryTexture.new(w, h, Gdk.MemoryFormat.R8G8B8, pixels, w * 3)
        except (GLib.Error, ValueError) as e:
            return self.failed(e)
        self.texture, self.path, self.waiting, self.busy = texture, None, [], False
        locked = os.path.exists(os.path.join(os.environ.get("XDG_RUNTIME_DIR", ""), "vegas-locked"))
        if not locked:                  # the lock screen covers every window: only a message then
            self.show(texture)
        start("vegas-vibrate", "30")
        start("pw-play", "--volume", "0.5", SOUND)

        def work():
            os.makedirs(FOLDER, exist_ok=True)
            path, n = os.path.join(FOLDER, f"Screenshot_{stamp}.png"), 2
            while os.path.exists(path):
                path, n = os.path.join(FOLDER, f"Screenshot_{stamp}-{n}.png"), n + 1
            if not texture.save_to_png(path + ".part"):
                if os.path.exists(path + ".part"):
                    os.unlink(path + ".part")
                raise OSError("could not write the file")
            os.replace(path + ".part", path)
            return path

        def saved(path, error):
            if error:
                if self.texture is texture:
                    self.close()
                return self.failed(error)
            if locked:
                notify("Screenshot saved", "It is in Photos.")
            if self.texture is texture:
                self.path = path
                todo, self.waiting = self.waiting, []
                for then in todo:
                    then(path)
        background(work, saved)

    def file(self, then):
        """then(path) once the file is written."""
        if self.path:
            then(self.path)
        else:
            self.waiting.append(then)

    # ---- the window
    def show(self, texture):
        L = self.layer
        win = self.win = Gtk.Window()
        win.add_css_class("vegas-shot")
        L.init_for_window(win)
        L.set_namespace(win, "vegas-shot")
        L.set_layer(win, L.Layer.OVERLAY)
        L.set_exclusive_zone(win, -1)
        L.set_keyboard_mode(win, L.KeyboardMode.NONE)
        for edge in (L.Edge.TOP, L.Edge.BOTTOM, L.Edge.LEFT, L.Edge.RIGHT):
            L.set_anchor(win, edge, True)
        self.panel = Panel(texture, self.act, self.close)
        self.overlay = Gtk.Overlay(child=self.panel)
        win.set_child(self.overlay)
        win.connect("realize", lambda w: w.get_surface().set_input_region(cairo.Region()))
        win.present()

    def close(self):
        if self.win:
            self.win.destroy()
        self.win = self.overlay = self.sheet = None

    def act(self, what):
        if what == "share":
            self.sheet = ShareSheet(self.file, lambda _used: self.close())
            self.panel.held = True      # stays while the list is open
            self.win.get_surface().set_input_region(None)
            self.overlay.add_overlay(self.sheet)
            return
        if what == "edit":
            self.file(lambda path: start("vegas-gpu", "shot-edit", EDITOR, path))
        elif what == "copy":
            self.file(lambda path: start(COPY, path))
        elif what == "delete":
            self.file(os.unlink)
        self.panel.leave(-1)
