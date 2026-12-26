#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 TheRealMatthew4
"""Build the three files vegas-phoned needs from recordings made on YOUR OWN phone.

usage: extract-modem-setup.py BOOT.strace CALL.strace OUTDIR
The output is for your phone only: do not share it, or the recordings."""
import os, re, sys

MAGIC = bytes.fromhex("84195424")
# name: (SIM slot, message id, smallest length, largest length), as seen on the wire
FRAMES = {"INTERNAL_OPEN_REQ": (0x00ff, 0x0301, 56, 56),
          "PRE0": (1, 0x0a00, 64, 64), "PRE1": (1, 0x0a00, 40, 40),
          "PRE2": (1, 0x0113, 1000, 4096), "PRE3": (1, 0x0101, 64, 64),
          "DATA_SET_DATA_ALLOW_REQ": (1, 0x020d, 16, 16),
          "DATA_ACT_CALL_REQ": (1, 0x0201, 500, 4096)}
AT = ["AT+EIMSPDN=", "AT+EIAREG=", "AT+EIMSRCS=", "AT+EXCAPUAS="]


def writes(path):
    """(fd, bytes) for every write in an strace -xx log."""
    pattern = re.compile(r'write\((\d+)(?:<[^>]*>)?, "((?:\\x[0-9a-f]{2})+)"')
    with open(path, errors="replace") as f:
        for line in f:
            m = pattern.search(line)
            if m:
                yield int(m[1]), bytes.fromhex(m[2].replace("\\x", ""))


def boot(path):
    frames, at = {}, {}
    for _, b in writes(path):
        if b[:4] != MAGIC or len(b) < 16:
            continue
        slot, msg = (int.from_bytes(b[i:i + 2], "little") for i in (8, 10))
        for name, (want_slot, want_msg, low, high) in FRAMES.items():
            if name not in frames and (slot, msg) == (want_slot, want_msg) and low <= len(b) <= high:
                frames[name] = b
        for command in AT:
            start = b.find(command.encode())
            if start >= 0 and command not in at:
                at[command] = b[start:].split(b"\0")[0].decode("ascii").strip()
    return frames, at


def speech(path):
    """The first two data messages written to the call audio channel (the one that carries mailbox messages)."""
    log = list(writes(path))
    channel = {fd for fd, b in log if len(b) == 16 and b[:4] == b"\xff" * 4}
    return [b for fd, b in log if fd in channel and len(b) > 16 and b[:4] != b"\xff" * 4][:2]


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    frames, at = boot(sys.argv[1])
    sph = speech(sys.argv[2])
    missing = [n for n in FRAMES if n not in frames] + [c for c in AT if c not in at]
    if len(sph) != 2:
        missing.append("call audio messages")
    if missing:
        sys.exit("not found in the recordings: " + ", ".join(missing))
    out = sys.argv[3]
    os.makedirs(out, mode=0o700, exist_ok=True)
    for name, text in (("frames-volte.txt", "".join(f"{n} {frames[n].hex()}\n" for n in FRAMES)),
                       ("at-volte.txt", "".join(at[c] + "\n" for c in AT)),
                       ("sph-on.hex", " ".join(b.hex() for b in sph) + "\n")):
        with open(os.open(os.path.join(out, name), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            f.write(text)
    print("wrote 3 files to", out)


if __name__ == "__main__":
    main()
