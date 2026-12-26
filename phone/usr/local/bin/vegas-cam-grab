#!/usr/bin/env python3
"""Capture a 3264x2448 MTK-packed RAW10 frame from OV08D via CAMSV2 on MT6835."""
import mmap
import os
import struct
import sys
import time

IOVA_BASE = 0xC8100000
FRAME_SIZE = 4080 * 2448  # 3264x2448 10-bit packed = 9,987,840 bytes


def wr(m, off, val):
    m[off:off + 4] = struct.pack("<I", val)


def rd(m, off):
    return struct.unpack("<I", m[off:off + 4])[0]


def setup_iommu(fd):
    cmdq = "/sys/kernel/debug/vegas-cmdq/cmd"
    if os.path.exists(cmdq):
        with open(cmdq, "w") as f:
            f.write("m 0\n")
        with open(cmdq, "w") as f:
            f.write("s bb00ffa7 c8000000 cc000000\n")

    io = mmap.mmap(fd, 0x1000, offset=0x1E802000)
    wr(io, 0x048, 0)
    wr(io, 0x050, 0)
    wr(io, 0x060, 0)
    wr(io, 0x110, 0x100A)
    wr(io, 0x114, 0xC8000000)
    wr(io, 0x120, 0x63 | (1 << 12))
    wr(io, 0x120, 0x63)
    wr(io, 0x124, 0x1FBF)
    wr(io, 0x020, 0x2)

    for larb in (0x1A001000, 0x1A002000):
        m = mmap.mmap(fd, 0x1000, offset=larb)
        for o in range(0x380, 0x3C0, 4):
            wr(m, o, 1)
        m.close()
    io.close()


def capture_frame(out_path):
    fd = os.open("/dev/mem", os.O_RDWR | os.O_SYNC)
    try:
        setup_iommu(fd)
        sv = mmap.mmap(fd, 0x1000, offset=0x1A092000)
        buf = mmap.mmap(fd, 0xA00000, offset=IOVA_BASE)

        wr(sv, 0x134, 0)
        wr(sv, 0x014, 0)
        wr(sv, 0x010, 0)
        wr(sv, 0x020, 1)
        for _ in range(100):
            if (rd(sv, 0x020) & 3) == 3:
                break
            time.sleep(0.001)
        wr(sv, 0x020, 4)
        wr(sv, 0x020, 0)

        wr(sv, 0x018, 0x800FFFFF)
        wr(sv, 0x01C, 0xFFFFFFFF)
        wr(sv, 0x02C, 0x10)
        wr(sv, 0x030, 0x8005)
        wr(sv, 0x038, 0x01000000)
        wr(sv, 0x048, 0)
        wr(sv, 0x138, 3264 << 16)
        wr(sv, 0x13C, 2448 << 16)
        wr(sv, 0x130, 0x12001)
        wr(sv, 0xA00, 0)
        wr(sv, 0x800, 0)
        wr(sv, 0x420, IOVA_BASE)
        wr(sv, 0x424, 0)
        wr(sv, 0x428, 0)
        wr(sv, 0x430, 4080 - 1)
        wr(sv, 0x434, 2448 - 1)
        wr(sv, 0x438, 0x08070FF0)

        buf[0:FRAME_SIZE] = b"\x00" * FRAME_SIZE
        wr(sv, 0x010, 0x00000015)
        wr(sv, 0x014, 1)
        wr(sv, 0x134, 1)

        t0 = time.time()
        while time.time() - t0 < 1.5:
            st = rd(sv, 0x01C)
            if (st & 0x408) != 0:
                break
            time.sleep(0.005)
        wr(sv, 0x134, 0)
        time.sleep(0.03)

        st = rd(sv, 0x01C)
        with open(out_path, "wb") as f:
            f.write(buf[0:FRAME_SIZE])
        print(f"Wrote {FRAME_SIZE} bytes to {out_path} (0x01c={st:#x}, dt={time.time()-t0:.3f}s)")
        buf.close()
        sv.close()
    finally:
        os.close(fd)


if __name__ == "__main__":
    capture_frame(sys.argv[1] if len(sys.argv) > 1 else "/tmp/frame.raw")
