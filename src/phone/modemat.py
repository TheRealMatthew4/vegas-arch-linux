"""A way to send AT commands to the modem, as a file descriptor.

Normally that is /dev/ttyC0. The modem has only one such channel, and with the standard modem setup it belongs
to ModemManager. Commands can also travel inside messages (MIPC, the modem's own protocol), on channels of
their own, so in that case this returns one end of a socket and a thread wraps and unwraps the messages.
What the modem says by itself only arrives on ttyC0."""
import os, select, socket, struct, threading, tty

STANDARD = "/var/lib/vegas-phone/standard-modem"     # exists: ModemManager owns ttyC0
MAGIC = bytes.fromhex("84195424")
OPEN_REQ, SYS_AT_REQ, SYS_AT_CNF, SYS_AT_IND = 0x0301, 0x0003, 0x0004, 0x4001
REPLY = 0x0100
CLOSE = MAGIC + struct.pack("<IHHHH", 0, 0xff, 0x0303, 3, 0)

def standard():
    return os.path.exists(STANDARD)

def request(text, tx):
    text += b"\0"
    body = struct.pack("<HH", 0x100, len(text)) + text
    body += b"\0" * (-len(body) % 8)
    return MAGIC + struct.pack("<IHHHH", 0, 1, SYS_AT_REQ, tx, len(body)) + body

def commands(buf):
    """Split what was written into whole commands: they end with a return, Ctrl-Z or Escape."""
    out = []
    while True:
        ends = [i for i in (buf.find(c) for c in (b"\r", b"\x1a", b"\x1b")) if i >= 0]
        if not ends:
            return out, buf
        out.append(buf[:min(ends) + 1])
        buf = buf[min(ends) + 1:]

def frames(buf):
    """Whole messages out of the stream, as (number, {field: value}), and what is left over."""
    out = []
    while True:
        k = buf.find(MAGIC)
        if k < 0:
            return out, buf[-3:]
        if len(buf) < k + 16:
            return out, buf[k:]
        n = 16 + struct.unpack_from("<H", buf, k + 14)[0]
        if len(buf) < k + n:
            return out, buf[k:]
        frame, buf, fields, i = buf[k:k + n], buf[k + n:], {}, 16
        while i + 4 <= n:
            t, size = struct.unpack_from("<HH", frame, i)
            fields[t & 0x7fff] = frame[i + 4:i + 4 + size]
            i += (4 + size + 7) & ~7
        out.append((struct.unpack_from("<H", frame, 10)[0], fields))

def bridge(port, sock):
    typed, said, tx = b"", b"", 0x100
    try:
        while True:
            ready = select.select([port, sock], [], [])[0]
            if sock in ready:
                new = sock.recv(8192)
                if not new:
                    break
                cmds, typed = commands(typed + new)
                for c in cmds:
                    tx = tx + 1 if tx < 0xfff0 else 0x101
                    os.write(port, request(c, tx))
            if port in ready:
                try:
                    said += os.read(port, 16384)
                except BlockingIOError:
                    continue
                got, said = frames(said)
                for number, fields in got:
                    if number in (SYS_AT_CNF, SYS_AT_IND) and fields.get(REPLY):
                        sock.sendall(fields[REPLY].rstrip(b"\0"))
    except OSError:
        pass
    finally:
        try:
            os.write(port, CLOSE)
        except OSError:
            pass
        os.close(port)
        sock.close()

def open_at(channel=2, hello="/etc/vegas-phone/private/frames-volte.txt"):
    if not standard():
        return os.open("/dev/ttyC0", os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    port = os.open("/dev/ttyCMIPC%d" % channel, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    try:
        with open(hello) as f:
            first = next(bytes.fromhex(l.split()[1]) for l in f if l.startswith("INTERNAL_OPEN_REQ "))
        os.write(port, first)
    except (OSError, StopIteration):
        os.close(port)
        raise OSError("the modem's message channel did not open")
    ours, theirs = socket.socketpair()
    threading.Thread(target=bridge, args=(port, theirs), daemon=True).start()
    return ours.detach()
