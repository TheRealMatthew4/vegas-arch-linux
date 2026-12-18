import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gtk, Gdk, GLib

def activate(app):
    css = Gtk.CssProvider()
    css.load_from_string("window { background: #0d1119; } label { color: #eef2f8; font: 600 48px 'Noto Sans'; }")
    Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css, 800)
    win = Gtk.ApplicationWindow(application=app)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=48, valign=Gtk.Align.CENTER, halign=Gtk.Align.CENTER)
    pic = Gtk.Picture.new_for_filename("/tmp/pf/tux.png")
    pic.set_size_request(800, 943)
    box.append(pic)
    box.append(Gtk.Label(label="Tux, drawn by Panfrost"))
    win.set_child(box)
    win.fullscreen()
    win.present()
    GLib.timeout_add_seconds(3, lambda: print("renderer", type(win.get_renderer()).__name__, flush=True))

app = Gtk.Application(application_id="org.archvegas.Tux")
app.connect("activate", activate)
app.run()
