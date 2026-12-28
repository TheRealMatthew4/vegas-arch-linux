"""VideoArea: a GTK 4 widget that plays a video inside a program, for the Camera and Photos apps. Needs libmpv.
MIT licence. Copyright (c) 2026 TheRealMatthew4
"""
import ctypes
import locale

import gi
gi.require_version("Gtk", "4.0")
from gi.repository import GLib, Gtk


class MpvParam(ctypes.Structure):
    _fields_ = [("type", ctypes.c_int), ("data", ctypes.c_void_p)]


class VideoArea(Gtk.GLArea):
    """Plays one video, drawn on the GPU by libmpv. It is made for each playback and frees everything when removed."""
    GET_PROC = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char_p)
    UPDATE = ctypes.CFUNCTYPE(None, ctypes.c_void_p)
    FLAG, DOUBLE = 3, 5

    def __init__(self, path, name="Video"):
        super().__init__(vexpand=True, hexpand=True)
        self.path, self.ctx, self.failed = path, None, False
        self.lib = lib = ctypes.CDLL("libmpv.so.2")
        p, s, i = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int
        for name, res, args in (("mpv_create", p, []), ("mpv_initialize", i, [p]), ("mpv_terminate_destroy", None, [p]),
                                ("mpv_set_option_string", i, [p, s, s]), ("mpv_set_property_string", i, [p, s, s]),
                                ("mpv_get_property", i, [p, s, i, p]),
                                ("mpv_command", i, [p, ctypes.POINTER(s)]),
                                ("mpv_render_context_create", i, [ctypes.POINTER(p), p, ctypes.POINTER(MpvParam)]),
                                ("mpv_render_context_set_update_callback", None, [p, self.UPDATE, p]),
                                ("mpv_render_context_update", ctypes.c_uint64, [p]),
                                ("mpv_render_context_render", i, [p, ctypes.POINTER(MpvParam)]),
                                ("mpv_render_context_free", None, [p])):
            f = getattr(lib, name)
            f.restype, f.argtypes = res, args
        self.egl = ctypes.CDLL("libEGL.so.1")
        self.egl.eglGetProcAddress.restype, self.egl.eglGetProcAddress.argtypes = p, [s]
        locale.setlocale(locale.LC_NUMERIC, "C")        # mpv refuses to start otherwise
        self.mpv = lib.mpv_create()
        if not self.mpv:
            raise OSError("libmpv did not start")
        for k, v in (("vo", "libmpv"), ("config", "no"), ("keep-open", "yes"), ("osd-level", "0"),
                     ("audio-client-name", name), ("terminal", "no")):
            lib.mpv_set_option_string(self.mpv, k.encode(), v.encode())
        if lib.mpv_initialize(self.mpv) < 0:
            lib.mpv_terminate_destroy(self.mpv)
            raise OSError("libmpv did not start")
        self.get_proc = self.GET_PROC(lambda _c, name: self.egl.eglGetProcAddress(name))
        self.update = self.UPDATE(lambda _c: GLib.idle_add(self.fresh, priority=GLib.PRIORITY_DEFAULT) and None)
        self.connect("realize", self.on_realize)
        self.connect("unrealize", self.on_unrealize)
        self.connect("render", self.on_render)

    def fresh(self):
        if self.ctx and self.lib.mpv_render_context_update(self.ctx) & 1:
            self.queue_render()
        return False

    def on_realize(self, *_):
        self.make_current()
        if self.get_error():
            self.failed = True
            return
        init = (ctypes.c_void_p * 2)(ctypes.cast(self.get_proc, ctypes.c_void_p), None)
        api = ctypes.c_char_p(b"opengl")
        params = (MpvParam * 3)((1, ctypes.cast(api, ctypes.c_void_p)), (2, ctypes.cast(init, ctypes.c_void_p)), (0, None))
        ctx = ctypes.c_void_p()
        if self.lib.mpv_render_context_create(ctypes.byref(ctx), self.mpv, params) < 0:
            self.failed = True
            return
        self.ctx = ctx
        self.lib.mpv_render_context_set_update_callback(ctx, self.update, None)
        self.command("loadfile", self.path)

    def on_unrealize(self, *_):
        ctx, self.ctx = self.ctx, None
        if ctx:
            self.make_current()
            self.lib.mpv_render_context_set_update_callback(ctx, self.UPDATE(), None)
            self.lib.mpv_render_context_free(ctx)
        mpv, self.mpv = self.mpv, None
        if mpv:
            self.lib.mpv_terminate_destroy(mpv)

    def on_render(self, *_):
        if not self.ctx:
            return False
        fbo = ctypes.c_int()
        ctypes.CFUNCTYPE(None, ctypes.c_uint, ctypes.POINTER(ctypes.c_int))(
            self.egl.eglGetProcAddress(b"glGetIntegerv"))(0x8CA6, ctypes.byref(fbo))      # GL_FRAMEBUFFER_BINDING
        k = self.get_scale_factor()
        target = (ctypes.c_int * 4)(fbo.value, self.get_width() * k, self.get_height() * k, 0)
        flip = ctypes.c_int(1)
        self.lib.mpv_render_context_render(self.ctx, (MpvParam * 3)(
            (3, ctypes.cast(target, ctypes.c_void_p)), (4, ctypes.cast(ctypes.pointer(flip), ctypes.c_void_p)), (0, None)))
        return True

    def command(self, *words):
        if self.mpv:
            self.lib.mpv_command(self.mpv, (ctypes.c_char_p * (len(words) + 1))(*[w.encode() for w in words], None))

    def number(self, name):
        v = ctypes.c_double()
        ok = self.mpv and self.lib.mpv_get_property(self.mpv, name.encode(), self.DOUBLE, ctypes.byref(v)) >= 0
        return v.value if ok else None

    def flag(self, name):
        v = ctypes.c_int()
        return bool(self.mpv and self.lib.mpv_get_property(self.mpv, name.encode(), self.FLAG, ctypes.byref(v)) >= 0 and v.value)

    def pause(self, on):
        if self.mpv:
            self.lib.mpv_set_property_string(self.mpv, b"pause", b"yes" if on else b"no")

    def replay_or_resume(self):
        if self.flag("eof-reached"):
            self.command("seek", "0", "absolute")
        self.pause(False)

    def seek_to(self, seconds):
        self.command("seek", f"{max(seconds, 0):.2f}", "absolute")

    def clock(self):
        """(position, length, "0:03 / 0:10"), or None before the video is open."""
        now, length = self.number("time-pos"), self.number("duration")
        if now is None or not length:
            return None
        return now, length, "{}:{:02d} / {}:{:02d}".format(*divmod(int(now), 60), *divmod(round(length), 60))
