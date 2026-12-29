"""The full-screen emergency alert, for the lock screen (vegas-lock) and on top of everything else (vegas-alert)."""
import time

from gi.repository import Gdk, Gtk, Pango

CSS = """
.alertview { background: #7a1610; color: #ffffff; }
.alertview.example { background: #1c2333; }
.av-title { font-size: 34px; font-weight: bold; } .av-when { font-size: 17px; color: rgba(255,255,255,0.8); }
.av-text { font-size: 22px; }
.av-example { background: #ffd54a; color: #1c2333; font-size: 19px; font-weight: bold; border-radius: 14px; padding: 10px; }
.alertview button.av-ok { background: #ffffff; background-image: none; color: #7a1610; border: none; box-shadow: none;
    border-radius: 999px; font-size: 24px; font-weight: bold; min-height: 76px; }
.alertview.example button.av-ok { color: #1c2333; }
"""


def load_css():
    css = Gtk.CssProvider()
    css.load_from_string(CSS)
    Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 3)


def label(css, **kw):
    w = Gtk.Label(wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR, xalign=0, **kw)
    w.add_css_class(css)
    return w


class AlertView(Gtk.Box):
    """update(alert) shows it, update(None) hides it. done(id) is called when OK is pressed."""

    def __init__(self, done):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=16, visible=False, hexpand=True, vexpand=True)
        self.add_css_class("alertview")
        self.alert, self.done, self.shown_at = None, done, 0
        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16, vexpand=True, margin_top=80,
                        margin_bottom=56, margin_start=26, margin_end=26)
        icon = Gtk.Image(icon_name="dialog-warning-symbolic", pixel_size=72, halign=Gtk.Align.START)
        self.example = label("av-example", label="EXAMPLE. This is not a real alert.")
        self.title, self.when, self.text = label("av-title"), label("av-when"), label("av-text")
        self.text.set_valign(Gtk.Align.START)
        self.scroll = Gtk.ScrolledWindow(vexpand=True, hscrollbar_policy=Gtk.PolicyType.NEVER, child=self.text)
        ok = Gtk.Button(label="OK", focusable=False)
        ok.add_css_class("av-ok")
        ok.connect("clicked", self.pressed)
        for w in (icon, self.example, self.title, self.when, self.scroll, ok):
            inner.append(w)
        self.append(inner)

    def pressed(self, _button):
        # a finger already on its way to something else must not close it
        if self.alert and time.monotonic() - self.shown_at > 1.5:
            self.done(self.alert["id"])

    def update(self, alert):
        if alert and (not self.alert or alert["id"] != self.alert["id"]):
            self.shown_at = time.monotonic()
            self.title.set_label(alert["title"])
            self.text.set_label(alert["text"])
            self.when.set_label(time.strftime("%A, %B %-d, %-I:%M %p", time.localtime(alert["time"])))
            self.example.set_visible(bool(alert.get("example")))
            (self.add_css_class if alert.get("example") else self.remove_css_class)("example")
            self.scroll.get_vadjustment().set_value(0)
        self.alert = alert
        self.set_visible(bool(alert))
