"""The eSIM window of vegas-settings: list, switch, rename, add and remove profiles."""
import json, os, subprocess, threading

from gi.repository import Adw, Gdk, GLib, Gtk

# VEGAS_ESIM_CTL points at a stand-in for testing the window without touching the eSIM
COMMAND = ([os.environ["VEGAS_ESIM_CTL"]] if os.environ.get("VEGAS_ESIM_CTL")
           else ["sudo", "-n", "/usr/local/sbin/vegas-esim-ctl"])


def title_of(p):
    return p.get("nickname") or p.get("name") or "Unnamed"


CSS = """
.esim-card { background: alpha(currentColor, 0.06); border-radius: 22px; padding: 18px; }
.esim-hero { background: linear-gradient(135deg, #2f6fd6, #6b4bd1); color: white; border-radius: 26px; padding: 22px; }
.esim-hero .dim { opacity: 0.82; }
.esim-chip { background: rgba(255,255,255,0.18); border-radius: 18px; padding: 14px; }
.esim-badge { border-radius: 999px; padding: 3px 12px; font-size: 0.82em; font-weight: bold;
              background: alpha(currentColor, 0.10); }
.esim-badge.on { background: #2ea366; color: white; }
.esim-tile { border-radius: 22px; padding: 20px 8px; background: alpha(currentColor, 0.06); }
.esim-tile image { color: #6ea2ff; }
"""


def label(text, *classes, **kw):
    w = Gtk.Label(label=text, xalign=0, wrap=True, **kw)
    for c in classes:
        w.add_css_class(c)
    return w


def box(*children, horizontal=False, spacing=6, css=None):
    b = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL if horizontal else Gtk.Orientation.VERTICAL, spacing=spacing)
    if css:
        b.add_css_class(css)
    for c in children:
        b.append(c)
    return b


def keep_focus(widget):
    """Buttons that leave the text field focused: otherwise touching one closes the on-screen keyboard,
    the window moves under the finger and the touch is lost."""
    if isinstance(widget, Gtk.Button):
        widget.set_focus_on_click(False)
    child = widget.get_first_child()
    while child:
        keep_focus(child)
        child = child.get_next_sibling()


class EsimDialog(Adw.Dialog):
    def __init__(self):
        super().__init__(title="eSIMs", content_width=500, content_height=900)
        provider = Gtk.CssProvider()
        provider.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), provider,
                                                  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        view = Adw.ToolbarView()
        view.add_top_bar(Adw.HeaderBar())
        self.toasts = Adw.ToastOverlay()
        view.set_content(self.toasts)
        self.set_child(view)
        page = box(spacing=18)
        for side in ("top", "bottom", "start", "end"):
            getattr(page, "set_margin_" + side)(16)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True,
                                    child=Adw.Clamp(maximum_size=560, child=page))
        self.toasts.set_child(scroll)

        chip = box(Gtk.Image(icon_name="auth-sim-symbolic", pixel_size=38), css="esim-chip")
        chip.set_valign(Gtk.Align.CENTER)
        self.summary = label("Built into this phone", "dim")
        words = box(label("eSIM", "title-1"), self.summary, spacing=2)
        words.set_valign(Gtk.Align.CENTER)
        page.append(box(chip, words, horizontal=True, spacing=16, css="esim-hero"))

        self.spinner = Adw.Spinner(width_request=28, height_request=28, valign=Gtk.Align.CENTER)
        self.state_title = label("Reading the eSIM", "heading")
        self.state_detail = label("", "dim-label", "caption")
        text = box(self.state_title, self.state_detail, spacing=2)
        text.set_hexpand(True)
        text.set_valign(Gtk.Align.CENTER)
        self.retry = Gtk.Button(label="Retry", valign=Gtk.Align.CENTER, visible=False)
        self.retry.add_css_class("pill")
        self.retry.connect("clicked", lambda *_: self.load())
        self.status_card = box(self.spinner, text, self.retry, horizontal=True, spacing=14, css="esim-card")
        page.append(self.status_card)

        self.profiles = box(spacing=12)
        page.append(self.profiles)
        self.rows = []

        self.add_group = box(spacing=12)
        self.add_group.append(label("Add an eSIM", "title-4", margin_top=6))
        tiles = Gtk.Box(spacing=12, homogeneous=True)
        for title, icon, opener in (("Scan QR code", "camera-photo-symbolic", "ScanDialog"),
                                    ("From a picture", "image-x-generic-symbolic", "PictureDialog")):
            tile = Gtk.Button(child=box(Gtk.Image(icon_name=icon, pixel_size=34), Gtk.Label(label=title), spacing=10))
            tile.add_css_class("flat")
            tile.add_css_class("esim-tile")
            tile.connect("clicked", lambda _b, o=opener: self.read_qr(o))
            tiles.append(tile)
        self.add_group.append(tiles)
        entries = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        entries.add_css_class("boxed-list")
        self.manual = Adw.ExpanderRow(title="Type the code instead", subtitle="Starts with LPA:1$")
        self.code = Adw.EntryRow(title="Activation code")
        self.confirm = Adw.EntryRow(title="Confirmation code (only if given)")
        self.manual.add_row(self.code)
        self.manual.add_row(self.confirm)
        entries.append(self.manual)
        self.add_group.append(entries)
        self.download = Gtk.Button(label="Download eSIM", visible=False)
        self.download.add_css_class("suggested-action")
        self.download.add_css_class("pill")
        self.download.connect("clicked", lambda *_: self.add_profile())
        self.code.connect("changed", lambda *_: self.download.set_visible(bool(self.code.get_text().strip())))
        self.add_group.append(self.download)
        self.add_group.append(label("Downloading needs internet, and most codes work only once. Calls, texts "
                                    "and data still use the SIM card in the tray.", "dim-label", "caption"))
        page.append(self.add_group)

        self.load()

    # ---------------- talking to the helper ----------------
    def call(self, args, done, stdin=""):
        """Run the helper; done(result) is called on the main loop."""
        self.busy(True, "Working")

        def work():
            result = {"ok": False, "error": "the eSIM helper did not start"}
            try:
                proc = subprocess.Popen(COMMAND + args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, text=True)
                proc.stdin.write(stdin)
                proc.stdin.close()
                for line in proc.stdout:
                    try:
                        msg = json.loads(line)
                    except ValueError:
                        continue
                    if "progress" in msg:
                        GLib.idle_add(self.state_title.set_label, msg["progress"])
                    else:
                        result = msg
                proc.wait()
            except OSError as e:
                result = {"ok": False, "error": str(e)}
            GLib.idle_add(lambda: done(result) and False)

        threading.Thread(target=work, daemon=True).start()

    def busy(self, on, title=""):
        self.set_can_close(not on)          # a half-done change is worse than waiting
        self.profiles.set_sensitive(not on)
        self.add_group.set_sensitive(not on)
        self.retry.set_visible(False)
        self.spinner.set_visible(on)
        self.state_detail.set_label("Keep this window open" if on else "")
        self.state_title.set_label(title)
        self.status_card.set_visible(on)

    def failed(self, heading, error):
        self.busy(False)
        self.status_card.set_visible(True)
        self.state_title.set_label(heading)
        self.state_detail.set_label(error)
        self.retry.set_visible(True)

    def load(self, message=None):
        def done(res):
            if not res.get("ok"):
                self.failed("Could not read the eSIM", res.get("error", ""))
                return
            self.busy(False)
            self.render(res)
            if message:
                self.toasts.add_toast(Adw.Toast(title=message))

        self.call(["list"], done)

    def change(self, args, message, failure, stdin="", after=None):
        def done(res):
            if not res.get("ok"):
                self.failed(failure, res.get("error", ""))
                return
            if after:
                after()
            self.load(message)

        self.call(args, done, stdin)

    # ---------------- the list ----------------
    def render(self, res):
        for row in self.rows:
            self.profiles.remove(row)
        self.rows = []
        found = sorted(res.get("profiles", []), key=lambda p: p.get("class") != "operational")
        mine = [p for p in found if p.get("class") == "operational"]
        on = next((p for p in mine if p.get("enabled")), None)
        free = res.get("free")
        self.summary.set_label(" · ".join(x for x in (
            f"{title_of(on)} is on" if on else "No eSIM switched on",
            f"{free / 1e6:.1f} MB free" if free else "") if x))
        if mine:
            self.push(label("Your eSIMs", "title-4"))
        else:
            empty = box(Gtk.Image(icon_name="list-add-symbolic", pixel_size=28),
                        Gtk.Label(label="No eSIMs yet", css_classes=["heading"]),
                        Gtk.Label(label="Scan your provider's QR code below", css_classes=["dim-label"]),
                        spacing=8, css="esim-card")
            self.push(empty)
        for p in found:
            self.push(self.card(p))

    def push(self, widget):
        self.profiles.append(widget)
        self.rows.append(widget)

    def card(self, p):
        usable, on = p.get("class") == "operational", bool(p.get("enabled"))
        name = title_of(p)
        words = box(label(name, "heading"),
                    label(p.get("provider") or "Unknown provider", "dim-label", "caption"), spacing=2)
        words.set_hexpand(True)
        words.set_valign(Gtk.Align.CENTER)
        badge = Gtk.Label(label="On" if on else "Off" if usable else "Built in", valign=Gtk.Align.CENTER)
        badge.add_css_class("esim-badge")
        if on:
            badge.add_css_class("on")
        top = box(Adw.Avatar(size=46, text=name, show_initials=True), words, badge, horizontal=True, spacing=14)
        card = box(top, spacing=14, css="esim-card")
        if not usable:
            card.set_opacity(0.6)
            return card
        buttons = Gtk.Box(spacing=8)
        main = Gtk.Button(label="Turn off" if on else "Turn on", hexpand=True)
        main.add_css_class("pill")
        if not on:
            main.add_css_class("suggested-action")
        main.connect("clicked", lambda *_: self.ask_off(p) if on else self.ask_switch(p))
        buttons.append(main)
        self.icon(buttons, "document-edit-symbolic", "Rename", lambda: self.ask_rename(p))
        if not on:
            self.icon(buttons, "user-trash-symbolic", "Remove", lambda: self.ask_remove(p))
        card.append(buttons)
        return card

    def icon(self, row, name, tip, action):
        button = Gtk.Button(icon_name=name, tooltip_text=tip)
        button.add_css_class("circular")
        button.connect("clicked", lambda *_: action())
        row.append(button)

    # ---------------- changes ----------------
    def ask(self, heading, body, verb, style, action, extra=None):
        dialog = Adw.AlertDialog(heading=heading, body=body)
        dialog.add_response("cancel", "Cancel")
        dialog.add_response("go", verb)
        dialog.set_response_appearance("go", style)
        dialog.set_default_response("cancel")
        dialog.set_close_response("cancel")
        if extra:
            dialog.set_extra_child(extra)
        done = []

        def answer(_d, r):
            if r == "go" and not done:
                done.append(True)
                action()

        def enter(*_):
            answer(dialog, "go")
            dialog.close()

        dialog.connect("response", answer)
        if isinstance(extra, Gtk.Entry):
            extra.connect("activate", enter)
        dialog.present(self)
        keep_focus(dialog)

    def ask_switch(self, p):
        self.ask(f"Turn on “{title_of(p)}”?",
                 "Any other eSIM is switched off. Calls, texts and data still use the SIM card in the tray.",
                 "Turn on", Adw.ResponseAppearance.SUGGESTED,
                 lambda: self.change(["switch", p["id"]], "eSIM on", "Could not turn it on"))

    def ask_off(self, p):
        self.ask(f"Turn off “{title_of(p)}”?", "It stays on the phone and you can turn it on again.",
                 "Turn off", Adw.ResponseAppearance.SUGGESTED,
                 lambda: self.change(["off", p["id"]], "eSIM off", "Could not turn it off"))

    def ask_rename(self, p):
        entry = Gtk.Entry(text=p.get("nickname", ""), placeholder_text=p.get("name", ""), max_length=40,
                          activates_default=False)
        self.ask("Rename", "Leave empty to show the provider's name.", "Save",
                 Adw.ResponseAppearance.SUGGESTED,
                 lambda: self.change(["rename", p["id"], entry.get_text()], "Renamed", "Could not rename"),
                 entry)

    def ask_remove(self, p):
        self.ask(f"Remove “{title_of(p)}”?",
                 "This erases it from the phone for good. Many providers will not let you install "
                 "it again, and you may have to buy a new one.",
                 "Remove permanently", Adw.ResponseAppearance.DESTRUCTIVE,
                 lambda: self.change(["remove", p["id"]], "Removed", "Could not remove"))

    def read_qr(self, dialog_name):
        try:
            import vegas_qr
        except (ImportError, OSError) as e:
            self.toasts.add_toast(Adw.Toast(title=GLib.markup_escape_text(f"QR reading is not available: {e}")))
            return
        getattr(vegas_qr, dialog_name)(self.take_code).present(self)

    def take_code(self, text):
        if not text.upper().startswith("LPA:1$"):
            self.toasts.add_toast(Adw.Toast(title="That QR code is not an eSIM code"))
            return
        self.code.set_text(text)
        self.manual.set_expanded(True)
        self.toasts.add_toast(Adw.Toast(title="Code read. Tap Download to install it."))

    def add_profile(self):
        code, confirm = self.code.get_text().strip(), self.confirm.get_text().strip()
        if not code:
            self.toasts.add_toast(Adw.Toast(title="Enter the activation code first"))
            return

        def clear():
            self.code.set_text("")
            self.confirm.set_text("")

        self.change(["add"], "eSIM added. Tap Turn on to use it.", "Could not add the eSIM",
                    stdin=f"{code}\n{confirm}\n", after=clear)


class IdentityGroup(Adw.PreferencesGroup):
    """IMEIs and EID for vegas-settings.  Nothing is read until Show is tapped."""

    FIELDS = (("imei_esim", "IMEI (eSIM)"), ("imei_sim", "IMEI (SIM slot)"), ("eid", "EID (eSIM chip)"))

    def __init__(self, toast):
        super().__init__(title="Phone Identity")
        self.toast = toast
        self.row = Adw.ActionRow(title="IMEI and EID", subtitle="Carriers ask for these")
        self.button = Gtk.Button(label="Show", valign=Gtk.Align.CENTER)
        self.button.connect("clicked", lambda *_: self.load())
        self.row.add_suffix(self.button)
        self.add(self.row)

    def load(self):
        self.button.set_sensitive(False)
        self.row.set_subtitle("Reading (the first time can take a minute)")

        def work():
            result = {"ok": False, "error": "the eSIM helper did not start"}
            try:
                out = subprocess.run(COMMAND + ["info"], capture_output=True, text=True, timeout=600).stdout
                result = json.loads(out.strip().splitlines()[-1])
            except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
                pass
            GLib.idle_add(lambda: self.show_ids(result) and False)

        threading.Thread(target=work, daemon=True).start()

    def show_ids(self, result):
        if not result.get("ok"):
            self.button.set_sensitive(True)
            self.row.set_subtitle(GLib.markup_escape_text("Could not read: " + result.get("error", "")))
            return
        self.remove(self.row)
        for key, name in self.FIELDS:
            value = result.get(key)
            row = Adw.ActionRow(title=name, subtitle=value or "Not reported",
                                subtitle_selectable=True)
            row.add_css_class("property")
            if value:
                copy = Gtk.Button(icon_name="edit-copy-symbolic", tooltip_text="Copy", valign=Gtk.Align.CENTER)
                copy.add_css_class("flat")
                copy.connect("clicked", lambda _b, v=value: self.copy(v))
                row.add_suffix(copy)
            self.add(row)

    def copy(self, value):
        self.get_clipboard().set(value)
        self.toast("Copied")
