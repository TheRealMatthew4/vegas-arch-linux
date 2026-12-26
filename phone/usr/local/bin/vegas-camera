#!/usr/bin/env python3
"""Camera app for the phone: live preview and photos through Android's camera service (vegas-camera-ctl)."""
import glob, os, shutil, struct, subprocess, threading, time
os.environ.setdefault("GSK_RENDERER", "cairo")

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("GdkPixbuf", "2.0")
gi.require_version("Graphene", "1.0")
from gi.repository import Adw, Gdk, GdkPixbuf, Gio, GLib, Graphene, Gtk

CTL = ["sudo", "-n", "/usr/local/sbin/vegas-camera-ctl"]
INCOMING = "/var/lib/android-data/local/camera-out"
PHOTOS = os.path.expanduser("~/Pictures/Camera")
CSS = b"""
window.cam { background: #0d1119; }
.cam button { border: none; box-shadow: none; }
.shutter { min-width: 72px; min-height: 72px; border-radius: 999px; padding: 0; background: #fff;
           outline: 4px solid #fff; outline-offset: 4px; }
.shutter:active { background: #bbb; }
.shutter:disabled { background: #555; outline-color: #555; }
.round { min-width: 56px; min-height: 56px; border-radius: 999px; padding: 0; background: #2b2b2b; color: #fff; }
.zoom { min-width: 40px; min-height: 40px; border-radius: 999px; padding: 0; background: #1c1c1c; color: #fff;
        font-weight: bold; }
.zoom:checked { background: #fff; color: #000; }
.zoombar { background: rgba(0,0,0,0.45); border-radius: 999px; padding: 4px; }
.cambtn { min-height: 36px; border-radius: 999px; padding: 4px 14px; background: #1c1c1c; color: #fff;
          font-weight: bold; }
.cambtn:checked { background: #fff; color: #000; }
.cambar { background: #161a24; border-radius: 999px; padding: 4px; }
.mode { background: #3a3f4a; color: #cfe0ff; border-radius: 999px; padding: 5px 18px; font-weight: bold; }
.note { color: #fff; background: rgba(0,0,0,0.6); border-radius: 12px; padding: 10px 16px; }
.blink { background: #000; }
.viewer { background: #0d1119; }
.loading { background: #0d1119; color: #fff; }
.loading label { color: #fff; font-size: 20px; letter-spacing: 3px; }
.loading progressbar trough { min-height: 14px; min-width: 260px; background: #0d1119; border: 2px solid #fff;
                              border-radius: 999px; padding: 2px; }
.loading progressbar progress { min-height: 10px; background: #fff; border: none; border-radius: 999px; }
"""


LOGO = b"""<svg xmlns="http://www.w3.org/2000/svg" width="360" height="300" viewBox="0 0 120 100">
<path fill="#fff" fill-rule="evenodd" d="M14 24h22l9-14h30l9 14h22a10 10 0 0 1 10 10v48a10 10 0 0 1-10 10H14
A10 10 0 0 1 4 82V34a10 10 0 0 1 10-10z M60 34a24 24 0 1 0 0.01 0z M60 43a15 15 0 1 1-0.01 0z"/></svg>"""


def logo():
    loader = GdkPixbuf.PixbufLoader()
    loader.write(LOGO)
    loader.close()
    return Gdk.Texture.new_for_pixbuf(loader.get_pixbuf())


def square_thumbnail(path, size=112):
    try:
        pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, 640, 640, True).apply_embedded_orientation()
        side = min(pb.get_width(), pb.get_height())
        cut = pb.new_subpixbuf((pb.get_width() - side) // 2, (pb.get_height() - side) // 2, side, side)
        return Gdk.Texture.new_for_pixbuf(cut.scale_simple(size, size, GdkPixbuf.InterpType.BILINEAR))
    except GLib.Error:
        return None


def upright(path, limit=3072):
    """The photo as it should be seen: Gtk.Picture alone ignores the orientation tag the camera writes."""
    try:
        pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, limit, limit, True).apply_embedded_orientation()
        return Gdk.Texture.new_for_pixbuf(pb)
    except GLib.Error:
        return None


def rotate_right(path):
    """Turn a JPEG a quarter clockwise by changing its orientation tag: instant, and no quality is lost."""
    turn = {1: 6, 6: 3, 3: 8, 8: 1}
    with open(path, "rb") as f:
        data = bytearray(f.read())
    pos, done = 2, False
    while pos + 4 <= len(data) and data[pos] == 0xFF and data[pos + 1] != 0xDA and not done:
        size = struct.unpack_from(">H", data, pos + 2)[0]
        if data[pos + 1] == 0xE1 and data[pos + 4:pos + 10] == b"Exif\0\0":
            tiff = pos + 10
            end = "<" if data[tiff:tiff + 2] == b"II" else ">"
            ifd = tiff + struct.unpack_from(end + "I", data, tiff + 4)[0]
            for i in range(struct.unpack_from(end + "H", data, ifd)[0]):
                entry = ifd + 2 + 12 * i
                if struct.unpack_from(end + "H", data, entry)[0] == 0x0112:
                    now = struct.unpack_from(end + "H", data, entry + 8)[0]
                    struct.pack_into(end + "H", data, entry + 8, turn.get(now, 6))
                    done = True
                    break
        pos += 2 + size
    if not done:   # no tag yet: add a tiny Exif block right at the start, where it takes precedence
        tiff = b"MM\0*" + struct.pack(">IHHHIHHI", 8, 1, 0x0112, 3, 1, 6, 0, 0)
        data[2:2] = b"\xff\xe1" + struct.pack(">H", len(tiff) + 8) + b"Exif\0\0" + tiff
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(data)
    shutil.copystat(path, tmp)
    os.replace(tmp, path)


def display_rotation():
    """How far the phone is turned, in Android's sense, which runs opposite to the screen transform."""
    try:
        out = subprocess.run(["wlr-randr"], capture_output=True, text=True, timeout=3).stdout
        t = out.split("Transform:", 1)[1].split()[0]
        return {"90": 270, "180": 180, "270": 90}.get(t, 0)
    except Exception:
        return 0


def screen_off():
    try:
        return open("/run/vegas-screen/state").read().strip() == "off"
    except OSError:
        return False


def photos():
    return sorted(glob.glob(PHOTOS + "/IMG_*.jpg"))


class ZoomPicture(Gtk.Widget):
    """A photo that can be pinched, dragged and double-tapped. Unzoomed, drags slide between adjacent photos."""
    MAX = 6.0
    GAP = 24

    def __init__(self, on_swipe):
        super().__init__(vexpand=True, hexpand=True, overflow=Gtk.Overflow.HIDDEN)
        self.on_swipe, self.texture, self.prev_tex, self.next_tex = on_swipe, None, None, None
        self.pinching, self.swipe_x, self.anim_id, self.drag_t0 = False, 0.0, 0, 0.0
        self.reset()
        pinch = Gtk.GestureZoom()
        pinch.connect("begin", self.pinch_begin)
        pinch.connect("scale-changed", self.pinch_change)
        pinch.connect("end", lambda *_: setattr(self, "pinching", False))
        pinch.connect("cancel", lambda *_: setattr(self, "pinching", False))
        drag = Gtk.GestureDrag()
        drag.connect("drag-begin", self.drag_begin)
        drag.connect("drag-update", self.drag_update)
        drag.connect("drag-end", self.drag_end)
        tap = Gtk.GestureClick()
        tap.connect("pressed", self.tapped)
        for g in (pinch, drag, tap):
            self.add_controller(g)

    def cancel_anim(self):
        if self.anim_id:
            GLib.source_remove(self.anim_id)
            self.anim_id = 0

    def show_photo(self, texture, prev_tex=None, next_tex=None):
        self.cancel_anim()
        self.texture, self.prev_tex, self.next_tex = texture, prev_tex, next_tex
        self.swipe_x = 0.0
        self.reset()

    def reset(self):
        self.scale, self.x, self.y = 1.0, 0.0, 0.0      # x, y: shift of the photo's centre from the view's centre
        self.queue_draw()

    def fitted(self, tex=None):
        tex = tex or self.texture
        w, h = self.get_width(), self.get_height()
        if not tex or not w or not h:
            return 0, 0
        f = min(w / tex.get_width(), h / tex.get_height())
        return tex.get_width() * f, tex.get_height() * f

    def clamp(self):
        fw, fh = self.fitted()
        mx = max(0.0, (fw * self.scale - self.get_width()) / 2)
        my = max(0.0, (fh * self.scale - self.get_height()) / 2)
        self.x, self.y = max(-mx, min(mx, self.x)), max(-my, min(my, self.y))
        self.queue_draw()

    def zoom_to(self, scale, px, py, from_scale, from_x, from_y, from_px, from_py):
        """Change the zoom so the spot that was under (from_px, from_py) ends up under (px, py)."""
        self.cancel_anim()
        self.swipe_x = 0.0
        self.scale = max(1.0, min(self.MAX, scale))
        cx, cy, k = self.get_width() / 2, self.get_height() / 2, self.scale / from_scale
        self.x = (px - cx) - (from_px - cx - from_x) * k
        self.y = (py - cy) - (from_py - cy - from_y) * k
        self.clamp()

    def centre(self, gesture):
        ok, px, py = gesture.get_bounding_box_center()
        return (px, py) if ok else (self.get_width() / 2, self.get_height() / 2)

    def pinch_begin(self, gesture, _seq):
        self.cancel_anim()
        self.swipe_x = 0.0
        self.pinching = True
        self.start = (self.scale, self.x, self.y, *self.centre(gesture))

    def pinch_change(self, gesture, factor):
        self.zoom_to(self.start[0] * factor, *self.centre(gesture), *self.start)

    def drag_begin(self, _g, _x, _y):
        self.cancel_anim()
        self.dragged_from, self.was_pinch = (self.x, self.y), False
        self.drag_t0 = time.monotonic()

    def drag_update(self, _g, dx, dy):
        self.was_pinch = self.was_pinch or self.pinching
        if self.was_pinch:
            return
        if self.scale > 1.01:
            self.x, self.y = self.dragged_from[0] + dx, self.dragged_from[1] + dy
            self.clamp()
        else:
            if (dx > 0 and self.prev_tex is None) or (dx < 0 and self.next_tex is None):
                self.swipe_x = dx * 0.25
            else:
                self.swipe_x = dx
            self.queue_draw()

    def animate_swipe(self, target_x, done_dir=0, duration=0.18):
        self.cancel_anim()
        start_x = self.swipe_x
        t0 = time.monotonic()

        def tick():
            t = min(1.0, (time.monotonic() - t0) / duration)
            ease = 1.0 - (1.0 - t) ** 3
            self.swipe_x = start_x + (target_x - start_x) * ease
            self.queue_draw()
            if t >= 1.0:
                self.anim_id = 0
                if done_dir:
                    self.on_swipe(done_dir)
                return False
            return True

        self.anim_id = GLib.timeout_add(16, tick)

    def slide_step(self, d):
        if (d < 0 and self.prev_tex is None) or (d > 0 and self.next_tex is None):
            return
        self.reset()
        step_w = self.get_width() + self.GAP
        self.animate_swipe(-step_w if d > 0 else step_w, done_dir=d, duration=0.20)

    def drag_end(self, _g, dx, dy):
        if self.was_pinch or self.pinching or self.scale > 1.01:
            return
        vw = max(1, self.get_width())
        dt = max(0.01, time.monotonic() - self.drag_t0)
        vel = abs(dx) / dt
        step_w = vw + self.GAP
        go_next = dx < 0 and self.next_tex is not None and (abs(dx) > vw * 0.22 or (vel > 500 and abs(dx) > 35))
        go_prev = dx > 0 and self.prev_tex is not None and (abs(dx) > vw * 0.22 or (vel > 500 and abs(dx) > 35))
        if go_next:
            self.animate_swipe(-step_w, done_dir=1)
        elif go_prev:
            self.animate_swipe(step_w, done_dir=-1)
        else:
            self.animate_swipe(0.0, done_dir=0, duration=0.16)

    def tapped(self, _g, presses, px, py):
        if presses == 2:
            if self.scale > 1.01:
                self.reset()
            else:
                self.zoom_to(2.5, px, py, 1.0, 0.0, 0.0, px, py)

    def draw_tex(self, snapshot, tex, cx_off, cy_off, scale):
        fw, fh = self.fitted(tex)
        if not fw:
            return
        w, h = fw * scale, fh * scale
        rect = Graphene.Rect().init((self.get_width() - w) / 2 + cx_off, (self.get_height() - h) / 2 + cy_off, w, h)
        snapshot.append_texture(tex, rect)

    def do_snapshot(self, snapshot):
        if not self.texture:
            return
        step_w = self.get_width() + self.GAP
        if self.scale <= 1.01 and abs(self.swipe_x) > 0.5:
            if self.swipe_x > 0 and self.prev_tex:
                self.draw_tex(snapshot, self.prev_tex, self.swipe_x - step_w, 0.0, 1.0)
            elif self.swipe_x < 0 and self.next_tex:
                self.draw_tex(snapshot, self.next_tex, self.swipe_x + step_w, 0.0, 1.0)
            self.draw_tex(snapshot, self.texture, self.swipe_x, 0.0, 1.0)
        else:
            self.draw_tex(snapshot, self.texture, self.x, self.y, self.scale)

    def do_size_allocate(self, *_):
        self.clamp()


class Camera(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Camera")
        self.add_css_class("cam")
        self.set_default_size(540, 1100)
        self.cam, self.proc, self.rotation, self.zoom = "0", None, -1, 1.0
        self.frame, self.pending, self.inactive_since, self.shooting = None, False, None, False
        self.released = False
        os.makedirs(PHOTOS, exist_ok=True)

        self.picture = Gtk.Picture(content_fit=Gtk.ContentFit.CONTAIN, vexpand=True, hexpand=True, can_shrink=True)
        self.note = Gtk.Label(css_classes=["note"], halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER, wrap=True)
        self.blink = Gtk.Box(css_classes=["blink"], visible=False)
        zoombar = Gtk.Box(spacing=8, css_classes=["zoombar"], halign=Gtk.Align.CENTER, valign=Gtk.Align.END,
                          margin_bottom=12)
        group, self.chips, self.zoom_max, self.zoom_sent = None, [], 4.0, 0.0
        for z in (1.0, 2.0, 4.0):
            chip = Gtk.ToggleButton(label=f"{z:g}×", css_classes=["zoom"], group=group, active=z == 1.0)
            group = group or chip
            chip.connect("clicked", lambda _b, z=z: self.set_zoom(z))
            self.chips.append((z, chip))
            zoombar.append(chip)
        view = Gtk.Overlay(child=self.picture, vexpand=True, hexpand=True)
        for w in (self.blink, zoombar, self.note):
            view.add_overlay(w)
        pinch = Gtk.GestureZoom()
        pinch.connect("begin", lambda *_: setattr(self, "pinch_from", self.zoom))
        pinch.connect("scale-changed", lambda _g, scale: self.set_zoom(self.pinch_from * scale))
        pinch.connect("end", lambda *_: self.set_zoom(self.zoom, force=True))
        view.add_controller(pinch)

        self.thumb = Gtk.Image(pixel_size=56)
        thumbframe = Gtk.Button(css_classes=["round"], child=self.thumb, overflow=Gtk.Overflow.HIDDEN,
                                width_request=56, height_request=56, valign=Gtk.Align.CENTER, halign=Gtk.Align.CENTER)
        thumbframe.connect("clicked", lambda *_: self.open_viewer())
        self.shutter = Gtk.Button(css_classes=["shutter"], valign=Gtk.Align.CENTER, halign=Gtk.Align.CENTER,
                                  sensitive=False)
        self.shutter.connect("clicked", lambda *_: self.shoot())
        spacer = Gtk.Box(width_request=56, height_request=56)

        self.buttons = Gtk.CenterBox(start_widget=thumbframe, center_widget=self.shutter, end_widget=spacer)
        self.cambar = Gtk.Box(spacing=6, css_classes=["cambar"], halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        cgroup, self.cam_btns = None, {}
        for cid, label in (("0", "Main"), ("2", "Wide"), ("1", "Front")):
            b = Gtk.ToggleButton(label=label, css_classes=["cambtn"], group=cgroup, active=(cid == self.cam))
            cgroup = cgroup or b
            b.connect("toggled", lambda btn, c=cid: self.switch_to(c) if btn.get_active() else None)
            self.cam_btns[cid] = b
            self.cambar.append(b)
        self.panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.panel.append(self.buttons)
        self.panel.append(self.cambar)

        self.layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.layout.append(view)
        self.layout.append(self.panel)
        self.root = Gtk.Overlay(child=self.layout)
        self.loading = self.build_loading()
        self.root.add_overlay(self.loading)
        self.viewer = self.build_viewer()
        self.root.add_overlay(self.viewer)
        self.set_child(self.root)

        self.arrange(False)
        self.update_thumb()
        self.connect("close-request", self.on_close)
        self.start()
        GLib.timeout_add(700, self.tick)

    # ---- layout follows the screen orientation
    def arrange(self, landscape):
        self.landscape = landscape
        v, h = Gtk.Orientation.VERTICAL, Gtk.Orientation.HORIZONTAL
        self.layout.set_orientation(h if landscape else v)
        self.buttons.set_orientation(v if landscape else h)
        self.cambar.set_orientation(v if landscape else h)
        for m in ("set_margin_top", "set_margin_bottom"):
            getattr(self.panel, m)(12 if landscape else 18)
        self.panel.set_margin_start(20 if landscape else 36)
        self.panel.set_margin_end(20 if landscape else 36)
        self.buttons.set_vexpand(landscape)

    def tick(self):
        w, h = self.get_width(), self.get_height()
        if w and h and (w > h) != self.landscape:
            self.arrange(w > h)
        # don't keep the camera running while the app is in the background or the screen is off
        away = screen_off() or not self.is_active()
        if away:
            self.inactive_since = self.inactive_since or time.monotonic()
            if time.monotonic() - self.inactive_since > 6:
                if self.proc:
                    self.stop()
                if not self.released:   # also shut the camera services down if we stay away
                    self.released = True
                    subprocess.Popen(CTL + ["stop-later"])
        else:
            self.inactive_since, self.released = None, False
            if not self.proc and not self.viewer.get_visible() and not self.retry.get_visible():
                self.start()
        if self.proc:
            r = display_rotation()
            if r != self.rotation:
                self.rotation = r
                self.send(f"display {r}")
        return True

    # ---- loading screen, shown until the first picture arrives
    def build_loading(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=26, css_classes=["loading"], visible=False,
                      valign=Gtk.Align.FILL, halign=Gtk.Align.FILL)
        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=26, valign=Gtk.Align.CENTER, vexpand=True)
        icon = Gtk.Image(paintable=logo(), pixel_size=150, halign=Gtk.Align.CENTER)
        self.bar = Gtk.ProgressBar(halign=Gtk.Align.CENTER)
        self.word = Gtk.Label(label="Loading", wrap=True, justify=Gtk.Justification.CENTER)
        self.retry = Gtk.Button(label="Try again", css_classes=["mode"], halign=Gtk.Align.CENTER, visible=False)
        self.retry.connect("clicked", lambda *_: self.start())
        for w in (icon, self.bar, self.word, self.retry):
            inner.append(w)
        box.append(inner)
        return box

    def show_loading(self):
        # the services take a while the first time; the bar follows the usual time and finishes with the picture
        warm = subprocess.run(["systemctl", "is-active", "-q", "vegas-camsrv"]).returncode == 0
        self.expect, self.since = (2.5 if warm else 24.0), time.monotonic()
        self.bar.set_fraction(0)
        self.bar.set_visible(True)
        self.word.set_label("Loading")
        self.retry.set_visible(False)
        if not self.loading.get_visible():
            self.loading.set_visible(True)
            GLib.timeout_add(100, self.advance)

    def advance(self):
        if not self.loading.get_visible() or self.retry.get_visible():
            return False
        t = (time.monotonic() - self.since) / self.expect
        self.bar.set_fraction(min(t * 0.92, 0.92) if t < 1 else min(0.92 + (t - 1) * 0.02, 0.98))
        return True

    # ---- the camera process
    def start(self):
        self.note.set_visible(False)
        self.show_loading()
        self.shutter.set_sensitive(False)
        log = open(os.path.join(GLib.get_user_runtime_dir(), "vegas-camera.log"), "ab")
        self.proc = subprocess.Popen(CTL + ["run", self.cam], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log)
        self.rotation = -1
        threading.Thread(target=self.read, args=(self.proc,), daemon=True).start()

    def stop(self):
        proc, self.proc = self.proc, None
        self.shooting = False
        self.shutter.set_sensitive(False)
        if proc:
            try:
                proc.stdin.write(b"quit\n")
                proc.stdin.close()
            except OSError:
                pass
            threading.Thread(target=proc.wait, daemon=True).start()
        return proc

    def send(self, line):
        if self.proc:
            try:
                self.proc.stdin.write((line + "\n").encode())
                self.proc.stdin.flush()
            except OSError:
                pass

    def read(self, proc):
        f = proc.stdout
        error = None
        while True:
            line = f.readline()
            if not line:
                break
            kind, _, rest = line.decode(errors="replace").strip().partition(" ")
            if kind == "F":
                w, h = map(int, rest.split())
                data = f.read(w * h * 3)
                if len(data) < w * h * 3:
                    break
                self.frame = (proc, w, h, data)
                if not self.pending:
                    self.pending = True
                    GLib.idle_add(self.show_frame)
            elif kind == "R":
                GLib.idle_add(self.on_ready, proc, rest)
            elif kind == "S":
                GLib.idle_add(self.on_saved, rest)
            elif kind == "E":
                error = rest
                GLib.idle_add(self.on_error, proc, rest)
        proc.wait()
        if not error:
            GLib.idle_add(self.on_error, proc, "The camera stopped")

    def say(self, text):
        self.note.set_label(text)
        self.note.set_visible(True)

    def show_frame(self):
        self.pending = False
        proc, w, h, data = self.frame
        if proc is self.proc:
            self.picture.set_paintable(Gdk.MemoryTexture.new(w, h, Gdk.MemoryFormat.R8G8B8, GLib.Bytes.new(data), w * 3))
            if self.loading.get_visible():
                self.loading.set_visible(False)
                self.shutter.set_sensitive(True)

    def on_ready(self, proc, info):
        if proc is self.proc:
            try:
                self.zoom_max = float(info.split()[1])
            except (IndexError, ValueError):
                pass
            self.set_zoom(self.zoom, force=True)
            self.rotation = display_rotation()
            self.send(f"display {self.rotation}")

    def on_error(self, proc, text):
        if proc is self.proc:
            self.stop()
            self.bar.set_visible(False)
            self.word.set_label(text)
            self.retry.set_visible(True)
            self.loading.set_visible(True)

    # ---- taking pictures
    def set_zoom(self, z, force=False):
        self.zoom = max(1.0, min(z, self.zoom_max))
        # the button at or below the current level lights up and shows it
        lit = [c for c in self.chips if c[0] <= self.zoom + 0.05][-1]
        for value, chip in self.chips:
            chip.set_label(f"{self.zoom if chip is lit[1] else value:.2g}×")
        lit[1].set_active(True)
        now = time.monotonic()
        if force or now - self.zoom_sent > 0.05:     # a pinch changes faster than the camera needs to hear
            self.zoom_sent = now
            self.send(f"zoom {self.zoom:.2f}")

    def shoot(self):
        if self.shooting:
            return
        self.shooting = True
        self.shutter.set_sensitive(False)
        self.blink.set_visible(True)
        GLib.timeout_add(120, lambda: self.blink.set_visible(False))
        self.send(time.strftime("shot IMG_%Y%m%d_%H%M%S.jpg"))

    def on_saved(self, name):
        src, dst = os.path.join(INCOMING, name), os.path.join(PHOTOS, name)
        try:
            shutil.copyfile(src, dst)
            os.remove(src)
        except OSError as e:
            self.say(f"Could not save: {e.strerror}")
        self.shooting = False
        self.shutter.set_sensitive(self.proc is not None)
        self.update_thumb()

    def switch_to(self, cam):
        if cam == self.cam:
            return
        self.cam = cam
        old = self.stop()

        def again():
            if old and old.poll() is None:
                return True
            if not self.proc:
                self.picture.set_paintable(None)
                self.start()
            return False
        GLib.timeout_add(150, again)

    def update_thumb(self):
        have = photos()
        self.thumb.set_from_paintable(square_thumbnail(have[-1]) if have else None)

    # ---- looking at the photos
    def build_viewer(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, css_classes=["viewer"], visible=False)
        self.tex_cache = {}
        self.shown = ZoomPicture(self.step)
        self.caption = Gtk.Label(css_classes=["note"], halign=Gtk.Align.CENTER)
        bar = Gtk.Box(spacing=18, halign=Gtk.Align.CENTER, margin_top=14, margin_bottom=20)
        for icon, fn in (("camera-photo-symbolic", self.close_viewer), ("pan-start-symbolic", lambda: self.shown.slide_step(-1)),
                         ("pan-end-symbolic", lambda: self.shown.slide_step(1)), ("object-rotate-right-symbolic", self.rotate),
                         ("user-trash-symbolic", self.delete)):
            b = Gtk.Button(icon_name=icon, css_classes=["round"])
            b.connect("clicked", lambda _b, f=fn: f())
            bar.append(b)
        box.append(self.shown)
        box.append(self.caption)
        box.append(bar)
        return box

    def load_tex(self, path):
        if not path:
            return None
        try:
            key = (path, os.path.getmtime(path))
        except OSError:
            return None
        if key not in self.tex_cache:
            if len(self.tex_cache) > 6:
                self.tex_cache.clear()
            self.tex_cache[key] = upright(path)
        return self.tex_cache[key]

    def open_viewer(self):
        if photos():
            self.index = len(photos()) - 1
            self.viewer.set_visible(True)
            self.stop()
            self.step(0)

    def step(self, d):
        have = photos()
        if not have:
            return self.close_viewer()
        self.index = max(0, min(len(have) - 1, self.index + d))
        cur = self.load_tex(have[self.index])
        prev_t = self.load_tex(have[self.index - 1]) if self.index > 0 else None
        next_t = self.load_tex(have[self.index + 1]) if self.index + 1 < len(have) else None
        self.shown.show_photo(cur, prev_t, next_t)
        self.caption.set_label(f"{self.index + 1} of {len(have)}")

    def close_viewer(self):
        self.shown.cancel_anim()
        self.tex_cache.clear()
        self.viewer.set_visible(False)
        self.update_thumb()
        if not self.proc:
            self.start()

    def rotate(self):
        have = photos()
        if have:
            try:
                rotate_right(have[min(self.index, len(have) - 1)])
            except (OSError, struct.error) as e:
                self.caption.set_label(f"Could not rotate: {e}")
                return
            self.step(0)

    def delete(self):
        have = photos()
        if not have:
            return
        path = have[min(self.index, len(have) - 1)]
        dlg = Adw.AlertDialog(heading="Delete this photo?")
        dlg.add_response("cancel", "Cancel")
        dlg.add_response("delete", "Delete")
        dlg.set_response_appearance("delete", Adw.ResponseAppearance.DESTRUCTIVE)

        def done(_d, r):
            if r == "delete":
                os.remove(path)
                self.step(0)
        dlg.connect("response", done)
        dlg.present(self)

    def on_close(self, *_):
        self.stop()
        # closed means closed: shut the camera services down now (the helper outlives this window)
        subprocess.Popen(CTL + ["stop"], start_new_session=True)
        return False


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.archvegas.Camera", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        if not self.props.active_window:
            css = Gtk.CssProvider()
            css.load_from_data(CSS)
            Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css,
                                                      Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
            Camera(self)
        for w in self.get_windows():
            w.present()


if __name__ == "__main__":
    App().run(None)
