"""Runs FPC's own sensor and matching code (ta.bin, taken from the phone's Android) in a small emulator.

Only that code's plain helper functions are replaced: the SPI transfer, waiting, time, memory and logging.
Its data never leaves this process except as templates, which the caller keeps private.
"""
import os
import struct
import subprocess
import time

from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import (UC_ARM64_REG_CPACR_EL1, UC_ARM64_REG_LR, UC_ARM64_REG_PC, UC_ARM64_REG_SP,
                                 UC_ARM64_REG_X0)

HERE = os.path.dirname(os.path.abspath(__file__))
STOP, HEAP, HEAP_SIZE, STACK = 0x500000, 0x1000000, 0x4000000, 0x8000000
NEED_SIZE = -9


class SensorError(Exception):
    pass


class Sensor:
    """The real sensor through fpsrv. Powered only between on() and off()."""

    def __init__(self):
        self.p = None

    def on(self):
        if self.p is None:
            p = subprocess.Popen([HERE + "/fpsrv"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL)
            self.p = p
            try:
                self.irq()
            except SensorError:
                self.off()
                raise SensorError("the sensor is in use") from None

    def off(self):
        if self.p is not None:
            p, self.p = self.p, None
            for f in (p.stdin, p.stdout):
                try:
                    f.close()
                except OSError:
                    pass
            p.wait()

    def _io(self, op, arg, data=b"", want=0):
        if self.p is None:
            raise SensorError("the sensor is off")
        try:
            self.p.stdin.write(op + struct.pack("<I", arg) + data)
            self.p.stdin.flush()
            out = b""
            while len(out) < want:
                part = self.p.stdout.read(want - len(out))
                if not part:
                    raise SensorError("the sensor tool stopped")
                out += part
            return out
        except OSError as e:
            raise SensorError(str(e)) from None

    def x(self, tx):
        return self._io(b"X", len(tx), tx, len(tx))

    def delay(self, us):
        self._io(b"D", us)

    def irq(self):
        return self._io(b"I", 0, want=1)[0]


class Core:
    def __init__(self, sensor, ta=HERE + "/ta.bin"):
        self.dev = sensor
        with open(ta, "rb") as f:
            d = f.read()
        text, data = struct.unpack_from("<I", d, 0x1000 - 0x1000 + 0)[0], 0x10d818
        assert struct.unpack("<I", b"MCLF")[0] == text, "not the expected program"
        u = self.u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        u.mem_map(0, 0x200000)
        u.mem_write(0x1000, d[:data])
        u.mem_write(0x110000, d[data:data + 0xeb0])
        u.mem_map(STOP, 0x1000)
        u.mem_map(HEAP, HEAP_SIZE)
        u.mem_map(STACK, 0x400000)
        u.reg_write(UC_ARM64_REG_CPACR_EL1, 3 << 20)
        self.brk, self.sizes, self.free_lists = HEAP + 0x40000, {}, {}
        self.fault = None
        self.epoch = time.monotonic()
        self.hooks = {0xab258: self._spi, 0xaa440: self._usleep, 0xabb98: self._time, 0xaa4d8: lambda: 0,
                      0xa9d88: self._malloc, 0xa9d98: self._free, 0xaa4e8: lambda: 0, 0xab678: self._stack_smash,
                      0xa9df0: lambda: int((time.monotonic() - self.epoch) * 1000)}
        for a in self.hooks:
            u.hook_add(UC_HOOK_CODE, self._hook, begin=a, end=a)
        self.b = HEAP                                       # scratch for call arguments
        r = self.command(0)
        if r:
            raise SensorError(f"start failed: {r & 0xffffffff:#x}")
        self.sctx = self.u64(0x1110b8)
        self.call(0xa7598)
        self.wb = self.u64(self.x0() + 8)                   # where pictures go
        self.call(0x14a8, 0, self.b)
        size = self.u32(self.b)
        self.u.mem_write(self.b, struct.pack("<I", size))
        self.bio = self.alloc(size)
        self.check(self.call(0x14a8, self.bio, self.b), "matcher start")

    # emulator plumbing
    def _hook(self, u, addr, _size, _data):
        if self.fault:
            u.emu_stop()
            return
        try:
            v = self.hooks[addr]() or 0
        except Exception as e:                              # do not raise through the emulator
            self.fault = e
            u.emu_stop()
            return
        u.reg_write(UC_ARM64_REG_X0, v & (2**64 - 1))
        u.reg_write(UC_ARM64_REG_PC, u.reg_read(UC_ARM64_REG_LR))

    def arg(self, n):
        return self.u.reg_read(UC_ARM64_REG_X0 + n)

    x0 = lambda self: self.arg(0)

    def u32(self, a):
        return struct.unpack("<I", self.u.mem_read(a, 4))[0]

    def u64(self, a):
        return struct.unpack("<Q", self.u.mem_read(a, 8))[0]

    def _spi(self):
        n = self.arg(3) & 0xffffffff
        if n > 0x10000:
            raise SensorError("transfer too long")
        self.u.mem_write(self.arg(2), self.dev.x(bytes(self.u.mem_read(self.arg(1), n))))

    def _usleep(self):
        self.dev.delay(min(self.arg(0) & 0xffffffff, 1000000))

    def _time(self):
        self.u.mem_write(self.arg(0), struct.pack("<Q", int((time.monotonic() - self.epoch) * 1e6)))

    def alloc(self, n):
        n = (n + 31) & ~15
        free = self.free_lists.get(n)
        if free:
            a = free.pop()
        else:
            a = self.brk
            self.brk += n
            if self.brk > HEAP + HEAP_SIZE:
                raise SensorError("out of memory")
        self.u.mem_write(a, bytes(n))
        self.sizes[a] = n
        return a

    def release(self, a):
        n = self.sizes.pop(a, None)
        if n:
            self.free_lists.setdefault(n, []).append(a)

    def _malloc(self):
        return self.alloc(self.arg(0))

    def _free(self):
        self.release(self.arg(0))

    def _stack_smash(self):
        raise SensorError("stack damaged")

    def call(self, f, *args):
        u = self.u
        self.fault = None
        u.reg_write(UC_ARM64_REG_SP, STACK + 0x3f0000)
        u.reg_write(UC_ARM64_REG_LR, STOP)
        for i, v in enumerate(args):
            u.reg_write(UC_ARM64_REG_X0 + i, v)
        u.emu_start(f, STOP)
        if self.fault:
            raise self.fault if isinstance(self.fault, SensorError) else SensorError(repr(self.fault))
        v = self.x0() & 0xffffffff
        return v - (1 << 32) if v >> 31 else v

    @staticmethod
    def check(r, what):
        if r:
            raise SensorError(f"{what}: {r & 0xffffffff:#x}")

    # the sensor: 0 start and calibrate, 2 wait for a finger, 3 wait until it is lifted, 4 picture, 5 deep sleep
    def command(self, n, *fields):
        self.u.mem_write(self.b, bytes(0x200))
        for off, v in fields:
            self.u.mem_write(self.b + off, struct.pack("<I", v))
        return self.call(0xa8270, self.b, 0x200, n)

    def zones(self):
        """How many of the 12 zones a finger touches."""
        r = self.call(0xf678, self.sctx, self.b, self.b + 8)
        return self.u32(self.b) if r >= 0 else 0

    def picture(self):
        """Take a picture for the next enrol() or identify(). Returns 0 if it is good, else a code."""
        r = self.command(4)
        code = self.u32(self.b + 0x10)
        if r < 0:
            raise SensorError(f"picture: {r & 0xffffffff:#x}")
        return code or r

    def _image(self):
        self.call(0x10480, self.wb, 12)
        return self.x0() + 8, 28 + 32 * 100

    def keep(self):
        """The last picture, to use it later with put()."""
        a, n = self._image()
        return bytes(self.u.mem_read(a, n))

    def put(self, image):
        self.u.mem_write(self._image()[0], image)

    # matching
    def enrol_begin(self):
        self.check(self.call(0x1c58, self.bio), "enrolment")

    def enrol(self):
        """Returns (percent, quality, reason not used or 0, template size, touches left)."""
        self.u.mem_write(self.b, bytes(64))
        self.check(self.call(0x1cd8, self.bio, self.wb, self.b), "enrol")
        v = struct.unpack("<7i", self.u.mem_read(self.b, 28))
        return v[0], v[1], v[2], v[3], v[6]

    def enrol_end(self, size):
        p = self.alloc(size)
        self.u.mem_write(self.b, struct.pack("<QI", p, size))
        try:
            self.check(self.call(0x2348, self.bio, self.b), "template")
            return bytes(self.u.mem_read(p, size))
        finally:
            self.u.mem_write(p, bytes(size))
            self.release(p)

    def enrol_cancel(self):
        self.call(0x1c18, self.bio)

    def identify(self, templates):
        """Compare the last picture. Returns (index or None, score 0-1000, {index: updated template})."""
        n, held = len(templates), []
        try:
            for i, t in enumerate(templates):
                p = self.alloc(len(t))
                held.append(p)
                self.u.mem_write(p, t)
                self.u.mem_write(self.b + 16 * i, struct.pack("<QQ", p, len(t)))
            self.check(self.call(0x1640, self.bio, self.b, n), "templates")
            q, res = self.b + 0x400, self.b + 0x800
            self.u.mem_write(q, bytes(0x800))
            r = self.call(0x1718, self.bio, self.wb, q)
            if r < 0:
                raise SensorError(f"qualify: {r & 0xffffffff:#x}")
            r = self.call(0x1848, self.bio, self.wb, res)
            if r < 0:
                raise SensorError(f"identify: {r & 0xffffffff:#x}")
            found, score, index = struct.unpack("<3i", self.u.mem_read(res, 12))
            r = self.call(0x1ae0, self.bio, res)
            updates = {}
            count, changed = self.u32(res + 0x40), self.u32(res + 0x44)
            if found == 1 and r == 0 and changed == 1 and 0 < count <= n:
                which = struct.unpack(f"<{count}I", self.u.mem_read(res + 0x18, 4 * count))
                size = struct.unpack(f"<{count}I", self.u.mem_read(res + 0x2c, 4 * count))
                arr, new = res + 0x100, []
                for i, s in enumerate(size):
                    p = self.alloc(min(s, 0x400000))
                    held.append(p)
                    new.append(p)
                    self.u.mem_write(arr + 16 * i, struct.pack("<QQ", p, s))
                if self.call(0x24c8, self.bio, res + 0x18, arr, count) == 0:
                    updates = {w: bytes(self.u.mem_read(p, s)) for w, p, s in zip(which, new, size) if w < n}
            return (index if found == 1 and 0 <= index < n else None), score, updates
        finally:
            self.call(0x1c18, self.bio)
            for p in held:
                self.release(p)
