"""Reading eSIM QR codes: with the rear camera, or from a saved picture."""
import ctypes, os, subprocess, threading, time

from gi.repository import Adw, Gdk, GdkPixbuf, GLib, Gtk

LIB = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), "libvegasqr.so"))
LIB.vegas_qr_decode.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
# VEGAS_QR_CTL points at a stand-in camera for testing
CAMERA = ([os.environ["VEGAS_QR_CTL"]] if os.environ.get("VEGAS_QR_CTL")
          else ["sudo", "-n", "/usr/local/sbin/vegas-camera-ctl"])
FOLDERS = ("~/Pictures", "~/Pictures/Camera", "~/Pictures/Screenshots", "~/Downloads")


def decode_grey(grey, w, h):
    out = ctypes.create_string_buffer(2048)
    n = LIB.vegas_qr_decode(grey, w, h, out, len(out))
    return out.raw[:n].decode("utf-8", "replace").strip() if n >= 0 else None


def decode_picture(path):
    """Text of the QR code in an image file, or None.  Tries a few sizes: photos decode better when smaller."""
    for limit in (1600, 900, 2600):
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, limit, limit, True).apply_embedded_orientation()
        except GLib.Error:
            return None
        w, h, step, stride = pb.get_width(), pb.get_height(), pb.get_n_channels(), pb.get_rowstride()
        data = pb.get_pixels()
        grey = bytearray()
        for y in range(h):
            row = data[y * stride:y * stride + w * step][1::step]       # the green channel
            if pb.get_has_alpha():                                      # see-through parts count as white
                alpha = data[y * stride:y * stride + w * step][3::step]
                row = bytes(g if a > 127 else 255 for g, a in zip(row, alpha))
            grey += row
        text = decode_grey(bytes(grey), w, h)
        if text:
            return text
    return None


def recent_pictures(limit=12):
    found = []
    for folder in FOLDERS:
        try:
            with os.scandir(os.path.expanduser(folder)) as entries:
                found += [(e.stat().st_mtime, e.path) for e in entries
                          if e.is_file() and e.name.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]
        except OSError:
            pass
    return [path for _, path in sorted(found, reverse=True)[:limit]]


def rotation():
    try:
        out = subprocess.run(["wlr-randr"], capture_output=True, text=True, timeout=3).stdout
        return {"90": 270, "180": 180, "270": 90}.get(out.split("Transform:", 1)[1].split()[0], 0)
    except Exception:
        return 0


class ScanDialog(Adw.Dialog):
    """Camera preview that closes itself as soon as it has read a code."""

    def __init__(self, found):
        super().__init__(title="Scan QR code", content_width=500, content_height=900)
        self.found = found
        self.proc = None
        self.pending = False
        self.zoom = 2.5             # the lens cannot focus up close: look from further away and zoom in
        view = Adw.ToolbarView()
        view.add_top_bar(Adw.HeaderBar())
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_bottom=20)
        self.picture = Gtk.Picture(vexpand=True, content_fit=Gtk.ContentFit.CONTAIN)
        self.note = Gtk.Label(label="Starting the camera…", wrap=True, margin_start=12, margin_end=12)
        box.append(self.picture)
        box.append(self.note)
        zooms = Gtk.Box(spacing=12, halign=Gtk.Align.CENTER, homogeneous=True)
        first = None
        for z in (1.0, 2.5, 4.0):
            b = Gtk.ToggleButton(label=f"{z:g}×", css_classes=["pill"], group=first, active=z == self.zoom)
            first = first or b
            b.connect("toggled", self.set_zoom, z)
            zooms.append(b)
        box.append(zooms)
        view.set_content(box)
        self.set_child(view)
        self.connect("closed", lambda *_: self.stop())
        try:
            self.proc = subprocess.Popen(CAMERA + ["run", "0"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.DEVNULL)
        except OSError as e:
            self.note.set_label(f"Could not start the camera: {e}")
            return
        threading.Thread(target=self.read, args=(self.proc,), daemon=True).start()

    def set_zoom(self, button, z):
        if button.get_active():
            self.zoom = z
            self.send(f"zoom {z}")

    def send(self, line):
        try:
            self.proc.stdin.write((line + "\n").encode())
            self.proc.stdin.flush()
        except (OSError, ValueError, AttributeError):
            pass

    def read(self, proc):
        f = proc.stdout
        looked = 0.0
        read_one = False            # after a code, keep draining frames so the camera program can hear "quit"
        error = "The camera stopped"
        while True:
            line = f.readline()
            if not line:
                break
            kind, _, rest = line.decode(errors="replace").strip().partition(" ")
            if kind == "R":
                self.send(f"display {rotation()}")
                self.send(f"zoom {self.zoom}")
            elif kind == "E":
                error = rest
            elif kind == "F":
                w, h = map(int, rest.split())
                data = f.read(w * h * 3)
                if len(data) < w * h * 3:
                    break
                if not self.pending:
                    self.pending = True
                    GLib.idle_add(self.show, w, h, data)
                if not read_one and self.proc is proc and time.monotonic() - looked > 0.15:
                    looked = time.monotonic()
                    text = decode_grey(data[1::3], w, h)
                    if text:
                        read_one = True
                        GLib.idle_add(self.done, text)
        GLib.idle_add(self.failed, proc, error)

    def show(self, w, h, data):
        self.pending = False
        if self.proc:
            self.picture.set_paintable(Gdk.MemoryTexture.new(w, h, Gdk.MemoryFormat.R8G8B8, GLib.Bytes.new(data), w * 3))
            self.note.set_label("Hold the phone about half a metre away. Blurry? Move further back and zoom in.")

    def done(self, text):
        if self.proc:
            self.found(text)
            self.close()

    def failed(self, proc, error):
        if self.proc is proc:
            self.note.set_label(error)

    def stop(self):
        proc, self.proc = self.proc, None
        if not proc:
            return

        try:
            proc.stdin.write(b"quit\n")
            proc.stdin.close()
        except OSError:
            pass
        threading.Thread(target=proc.wait, daemon=True).start()
        # camera services off again; its own session, so it finishes even if Settings is closed meanwhile
        subprocess.Popen(CAMERA + ["stop"], start_new_session=True, stderr=subprocess.DEVNULL)


class PictureDialog(Adw.Dialog):
    """The newest pictures; tap the one that holds the QR code."""

    def __init__(self, found):
        super().__init__(title="Pick the picture", content_width=500, content_height=900)
        self.found = found
        view = Adw.ToolbarView()
        view.add_top_bar(Adw.HeaderBar())
        self.toasts = Adw.ToastOverlay()
        view.set_content(self.toasts)
        self.set_child(view)
        page = Adw.PreferencesPage()
        self.toasts.set_child(page)
        group = Adw.PreferencesGroup(description="Newest first, from Pictures and Downloads")
        page.add(group)
        paths = recent_pictures()
        if not paths:
            group.add(Adw.ActionRow(title="No pictures found",
                                    subtitle="Save the QR code to Pictures or Downloads"))
        for path in paths:
            row = Adw.ActionRow(title=GLib.markup_escape_text(os.path.basename(path)), activatable=True,
                                title_lines=2)
            try:
                pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, 160, 160, True)
                image = Gtk.Image.new_from_paintable(Gdk.Texture.new_for_pixbuf(pb))
                image.set_pixel_size(64)
                row.add_prefix(image)
            except GLib.Error:
                pass
            row.connect("activated", lambda _r, p=path: self.pick(p))
            group.add(row)

    def pick(self, path):
        text = decode_picture(path)
        if text:
            self.found(text)
            self.close()
        else:
            self.toasts.add_toast(Adw.Toast(title="No QR code found in that picture"))
