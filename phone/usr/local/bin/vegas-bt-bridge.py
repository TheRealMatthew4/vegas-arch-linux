"""Bluetooth bridge for Moto G Power 2026: exposes MediaTek /dev/stpbt to BlueZ as hci0.

Speaks H4 HCI framing in both directions so every write() to /dev/vhci is guaranteed to be
exactly one complete HCI packet (handling both split reads and coalesced multi-packet reads
from MediaTek bt_drv_connac1x /dev/stpbt).
"""
import os
import select
import struct
import sys
import time


def log(m):
    print(f"pad-bt-bridge: {m}", flush=True)


def h4_packet_len(buf):
    n = len(buf)
    if n < 1:
        return None
    ptype = buf[0]
    if ptype == 0x01:  # HCI Command
        if n < 4:
            return None
        return 4 + buf[3]
    elif ptype == 0x02:  # HCI ACL
        if n < 5:
            return None
        dlen = struct.unpack_from("<H", buf, 3)[0]
        return 5 + dlen
    elif ptype == 0x03:  # HCI SCO
        if n < 4:
            return None
        return 4 + buf[3]
    elif ptype == 0x04:  # HCI Event
        if n < 3:
            return None
        return 3 + buf[2]
    elif ptype == 0x05:  # HCI ISO
        if n < 5:
            return None
        dlen = struct.unpack_from("<H", buf, 3)[0] & 0x3FFF
        return 5 + dlen
    return -1


for _ in range(30):
    if os.path.exists("/dev/stpbt") and os.path.exists("/dev/vhci"):
        break
    time.sleep(1)
else:
    log("missing /dev/stpbt or /dev/vhci")
    sys.exit(1)

bt = os.open("/dev/stpbt", os.O_RDWR | os.O_NOCTTY)
vh = os.open("/dev/vhci", os.O_RDWR)
os.write(vh, bytes([0xFF, 0x00]))
r = os.read(vh, 16)
log(f"vhci created controller, reply {r.hex()}")

bt_rx = bytearray()
stats = {"to_bt": 0, "to_host": 0, "split_reads": 0, "coalesced": 0, "resync": 0}
last = time.time()

while True:
    rd, _, _ = select.select([bt, vh], [], [], 30)
    for fd in rd:
        try:
            data = os.read(fd, 8192)
        except OSError as e:
            side = "stpbt" if fd == bt else "vhci"
            log(f"read error on {side}: {e}")
            sys.exit(1)
        if not data:
            continue

        if fd == vh:
            if data[:3] == b"\x01\x77\x0c":
                os.write(vh, bytes.fromhex("040e0b01770c0080000000020000"))
                log("answered Read Sync Train Params locally")
                continue
            view = memoryview(data)
            written = 0
            while written < len(view):
                w = os.write(bt, view[written:])
                if w <= 0:
                    raise OSError("short write to /dev/stpbt")
                written += w
            stats["to_bt"] += 1
            if stats["to_bt"] <= 8:
                log(f"host->bt {data[:24].hex()}")
        else:
            bt_rx.extend(data)
            emitted = 0
            while bt_rx:
                plen = h4_packet_len(bt_rx)
                if plen is None:
                    stats["split_reads"] += 1
                    break
                if plen < 0:
                    stats["resync"] += 1
                    log(f"WARNING: unexpected H4 byte 0x{bt_rx[0]:02x}, resyncing (buf={bt_rx[:16].hex()})")
                    del bt_rx[0]
                    continue
                if len(bt_rx) < plen:
                    stats["split_reads"] += 1
                    break
                pkt = bytes(bt_rx[:plen])
                del bt_rx[:plen]
                try:
                    os.write(vh, pkt)
                except OSError as e:
                    if e.errno in (6, 11):  # ENXIO (hci0 closed/down) or EAGAIN
                        continue
                    raise
                stats["to_host"] += 1
                emitted += 1
                if stats["to_host"] <= 8:
                    log(f"bt->host {pkt[:24].hex()}")
            if emitted > 1:
                stats["coalesced"] += emitted - 1

    if time.time() - last > 60:
        to_bt = stats["to_bt"]
        to_host = stats["to_host"]
        coal = stats["coalesced"]
        spl = stats["split_reads"]
        res = stats["resync"]
        log(f"packets host->bt {to_bt}, bt->host {to_host} (coalesced={coal}, split={spl}, resync={res})")
        last = time.time()
