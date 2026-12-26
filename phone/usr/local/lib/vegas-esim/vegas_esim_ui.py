"""The eSIM window of vegas-settings: list, switch, rename, add and remove profiles."""
import json, os, subprocess, threading

from gi.repository import Adw, GLib, Gtk

# VEGAS_ESIM_CTL points at a stand-in for testing the window without touching the eSIM
COMMAND = ([os.environ["VEGAS_ESIM_CTL"]] if os.environ.get("VEGAS_ESIM_CTL")
           else ["sudo", "-n", "/usr/local/sbin/vegas-esim-ctl"])


def title_of(p):
    return p.get("nickname") or p.get("name") or "Unnamed"


class EsimDialog(Adw.Dialog):
    def __init__(self):
        super().__init__(title="eSIM", content_width=500, content_height=900)
        view = Adw.ToolbarView()
        view.add_top_bar(Adw.HeaderBar())
        self.toasts = Adw.ToastOverlay()
        view.set_content(self.toasts)
        self.set_child(view)
        page = Adw.PreferencesPage()
        self.toasts.set_child(page)

        status = Adw.PreferencesGroup()
        page.add(status)
        self.status = Adw.ActionRow(title="Reading the eSIM")
        self.spinner = Adw.Spinner()
        self.status.add_prefix(self.spinner)
        self.retry = Gtk.Button(label="Retry", valign=Gtk.Align.CENTER, visible=False)
        self.retry.connect("clicked", lambda *_: self.load())
        self.status.add_suffix(self.retry)
        status.add(self.status)
        self.status_group = status

        self.profiles = Adw.PreferencesGroup(title="Profiles")
        page.add(self.profiles)
        self.rows = []

        self.add_group = Adw.PreferencesGroup(
            title="Add an eSIM",
            description="Scan the provider's QR code, or type the activation code (LPA:1$…). "
                        "The download needs Wi-Fi. Most codes work only once.")
        page.add(self.add_group)
        for title, icon, opener in (("Scan QR code", "camera-photo-symbolic", "ScanDialog"),
                                    ("From a picture", "image-x-generic-symbolic", "PictureDialog")):
            row = Adw.ActionRow(title=title, activatable=True)
            row.add_prefix(Gtk.Image(icon_name=icon))
            row.add_suffix(Gtk.Image(icon_name="go-next-symbolic"))
            row.connect("activated", lambda _r, o=opener: self.read_qr(o))
            self.add_group.add(row)
        self.code = Adw.EntryRow(title="Activation code")
        self.confirm = Adw.EntryRow(title="Confirmation code (only if given)")
        self.add_group.add(self.code)
        self.add_group.add(self.confirm)
        button = Gtk.Button(label="Download", halign=Gtk.Align.CENTER, margin_top=12)
        button.add_css_class("suggested-action")
        button.add_css_class("pill")
        button.connect("clicked", lambda *_: self.add_profile())
        self.add_group.add(button)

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
                        GLib.idle_add(self.status.set_title, GLib.markup_escape_text(msg["progress"]))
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
        self.status.set_subtitle("")
        self.status.set_title(title)
        self.status_group.set_visible(on)

    def failed(self, heading, error):
        self.busy(False)
        self.status_group.set_visible(True)
        self.status.set_title(heading)
        self.status.set_subtitle(GLib.markup_escape_text(error))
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
        free = res.get("free")
        self.profiles.set_description(f"{free / 1e6:.1f} MB free on the eSIM" if free else "")
        for p in res.get("profiles", []):
            usable = p.get("class") == "operational"
            state = "In use" if p.get("enabled") else "Not in use" if usable else "Built in"
            name = title_of(p)
            row = Adw.ActionRow(
                title=GLib.markup_escape_text(name),
                subtitle=GLib.markup_escape_text(" · ".join(x for x in (p.get("provider"), state) if x)))
            if usable and not p.get("enabled"):
                use = Gtk.Button(label="Use", valign=Gtk.Align.CENTER)
                use.connect("clicked", lambda _b, p=p: self.ask_switch(p))
                row.add_suffix(use)
            if usable:
                self.icon(row, "document-edit-symbolic", "Rename", lambda p=p: self.ask_rename(p))
            if usable and not p.get("enabled"):
                self.icon(row, "user-trash-symbolic", "Remove", lambda p=p: self.ask_remove(p))
            self.profiles.add(row)
            self.rows.append(row)

    def icon(self, row, name, tip, action):
        button = Gtk.Button(icon_name=name, tooltip_text=tip, valign=Gtk.Align.CENTER)
        button.add_css_class("flat")
        button.connect("clicked", lambda *_: action())
        row.add_suffix(button)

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
        dialog.connect("response", lambda _d, r: r == "go" and action())
        dialog.present(self)

    def ask_switch(self, p):
        self.ask(f"Use “{title_of(p)}”?",
                 "Mobile data will use this eSIM and the current one is switched off. "
                 "You can switch back here. A different provider may need a different APN.",
                 "Switch", Adw.ResponseAppearance.SUGGESTED,
                 lambda: self.change(["switch", p["id"]], "Switched", "Could not switch"))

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
        self.toasts.add_toast(Adw.Toast(title="Code read. Tap Download to install it."))

    def add_profile(self):
        code, confirm = self.code.get_text().strip(), self.confirm.get_text().strip()
        if not code:
            self.toasts.add_toast(Adw.Toast(title="Enter the activation code first"))
            return

        def clear():
            self.code.set_text("")
            self.confirm.set_text("")

        self.change(["add"], "eSIM added. Tap Use to switch to it.", "Could not add the eSIM",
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
