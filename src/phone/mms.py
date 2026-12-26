#!/usr/bin/python3
"""Picture and group messages: SMS PDUs (for the MMS notification), the MMS encoding (OMA MMS
encapsulation over WSP), and HTTP over the mobile data interface to the carrier's MMS server."""
import calendar, http.client, os, random, re, socket, struct, time

HTTPError = http.client.HTTPException
Connection = http.client.HTTPConnection

MMSC = ["http://metropcs.mmsmvno.com/mms/wapenc", "http://mms.msg.eng.t-mobile.com/mms/wapenc"]

# ---------------------------------------------------------------- SMS PDUs (3GPP TS 23.040)
GSM = ("@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞ\x1bÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?¡ABCDEFGHIJKLMNOPQRSTUVWXYZ"
       "ÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà")
GSM_EXT = {10: "\f", 20: "^", 40: "{", 41: "}", 47: "\\", 60: "[", 61: "~", 62: "]", 64: "|", 101: "€"}

def septets(data, count, skip_bits=0):
    n = int.from_bytes(data, "little") >> skip_bits
    out, esc = [], False
    for i in range(count):
        c = (n >> (7 * i)) & 0x7f
        if esc:
            out.append(GSM_EXT.get(c, " "))
        elif c != 27:
            out.append(GSM[c])
        esc = c == 27 and not esc
    return "".join(out)

def digits(data):
    return "".join("%x%x" % (b & 15, b >> 4) for b in data).rstrip("f")

def to_septets(text):
    """Characters as GSM 7-bit codes, one list per character (two for the extended ones); None if not possible."""
    ext = {v: k for k, v in GSM_EXT.items()}
    out = []
    for ch in text:
        if ch in ext:
            out.append([27, ext[ch]])
        elif ch in GSM and ch != "\x1b":
            out.append([GSM.index(ch)])
        else:
            return None
    return out

def cut(units, size):
    """Join units into pieces of at most size, never splitting a unit."""
    pieces, now = [], []
    for u in units:
        if len(now) + len(u) > size:
            pieces.append(now)
            now = []
        now += u
    return pieces + [now]

def submit(number, text, ref, want_report=True):
    """A text as SMS-SUBMIT PDUs, long ones as joined parts, each asking for a delivery report.
    Returns [(length for AT+CMGS, hex)]."""
    codes = to_septets(text)
    if codes is None:
        units = [list(c.encode("utf-16-be")) for c in text]
        pieces = cut(units, 140) if len(text.encode("utf-16-be")) <= 140 else cut(units, 134)
    else:
        pieces = cut(codes, 160) if sum(map(len, codes)) <= 160 else cut(codes, 153)
    num = number.lstrip("+")
    swapped = num + "F" * (len(num) % 2)
    address = bytes([len(num), 0x91 if number.startswith("+") else 0x81]) + bytes.fromhex(
        "".join(swapped[i + 1] + swapped[i] for i in range(0, len(swapped), 2)))
    out = []
    for k, piece in enumerate(pieces):
        head = bytes([5, 0, 3, ref & 255, len(pieces), k + 1]) if len(pieces) > 1 else b""
        first = (0x31 if want_report else 0x11) | (0x40 if head else 0)     # submit, relative validity, report
        if codes is None:
            dcs, udl, ud = 8, len(head) + len(piece), head + bytes(piece)
        else:
            skip = (len(head) * 8 + 6) // 7
            n = 0
            for i, c in enumerate(piece):
                n |= c << (7 * (skip + i))
            n |= int.from_bytes(head, "little")
            udl = skip + len(piece)
            dcs, ud = 0, n.to_bytes((udl * 7 + 7) // 8, "little")
        tpdu = bytes([first, 0]) + address + bytes([0, dcs, 167, udl]) + ud
        out.append((len(tpdu), "00" + tpdu.hex().upper()))
    return out

def report(pdu_hex):
    """A delivery report: {"ref", "number", "status": "delivered" | "waiting" | "failed"}, or None."""
    p = bytes.fromhex(pdu_hex)
    i = 1 + p[0]
    if p[i] & 3 != 2:
        return None
    ref, n, kind = p[i + 1], p[i + 2], p[i + 3]
    addr = p[i + 4:i + 4 + (n + 1) // 2]
    st = p[i + 4 + (n + 1) // 2 + 14]
    return {"ref": ref, "number": ("+" if kind & 0x70 == 0x10 else "") + digits(addr)[:n],
            "status": "delivered" if st < 0x20 else "waiting" if st < 0x40 else "failed"}

def deliver(pdu_hex):
    """A received SMS PDU: dict with number, time, text or data, port, part (ref, seq, total)."""
    p = bytes.fromhex(pdu_hex)
    i = 1 + p[0]
    first = p[i]
    if first & 3 != 0:                        # not SMS-DELIVER (a delivery report, say)
        return None
    n, kind = p[i + 1], p[i + 2]
    addr = p[i + 3:i + 3 + (n + 1) // 2]
    if kind & 0x70 == 0x50:
        number = septets(addr, n * 4 // 7)
    else:
        number = ("+" if kind & 0x70 == 0x10 else "") + digits(addr)[:n]
    i += 3 + (n + 1) // 2
    dcs = p[i + 1]
    t = [(b & 15) * 10 + (b >> 4) for b in p[i + 2:i + 8]]
    z = p[i + 8]
    quarters = (z & 7) * 10 + (z >> 4)
    when = calendar.timegm((2000 + t[0], t[1], t[2], t[3], t[4], t[5])) - (-1 if z & 8 else 1) * quarters * 900
    udl, ud = p[i + 9], p[i + 10:]
    out = {"number": number, "time": when, "port": None, "part": None, "text": None, "data": None,
           "voicemail": None, "silent": False}
    if 0xc0 <= dcs <= 0xef and not dcs & 3:           # "message waiting" group, type voicemail
        out["voicemail"] = 1 if dcs & 8 else 0
        out["silent"] = dcs & 0xf0 == 0xc0
    head = 0
    if first & 0x40:
        head = ud[0] + 1
        j = 1
        while j + 1 < head:
            iei, size = ud[j], ud[j + 1]
            v = ud[j + 2:j + 2 + size]
            if iei == 0 and size == 3:
                out["part"] = (v[0], v[2], v[1])
            elif iei == 8 and size == 4:
                out["part"] = (v[0] * 256 + v[1], v[3], v[2])
            elif iei == 1 and size == 2 and not v[0] & 0x7f:      # special indication: voicemail count
                out["voicemail"] = v[1]
                out["silent"] = not v[0] & 0x80
            elif iei == 5 and size == 4:
                out["port"] = v[0] * 256 + v[1]
            j += 2 + size
    if dcs & 0xf0 == 0xf0:
        coding = 1 if dcs & 4 else 0
    elif dcs & 0xf0 == 0xe0:
        coding = 2
    else:
        coding = (dcs >> 2) & 3
    if coding == 0:
        skip = (head * 8 + 6) // 7
        out["text"] = septets(ud, udl - skip, skip * 7)
    elif coding == 2:
        out["text"] = ud[head:udl].decode("utf-16-be", "replace")
    else:
        out["data"] = bytes(ud[head:udl])
    return out

# ---------------------------------------------------------------- MMS encoding
CT = {0x03: "text/plain", 0x02: "text/html", 0x0c: "multipart/mixed", 0x1d: "image/gif", 0x1e: "image/jpeg",
      0x1f: "image/tiff", 0x20: "image/png", 0x21: "image/vnd.wap.wbmp", 0x23: "application/vnd.wap.multipart.mixed",
      0x26: "application/vnd.wap.multipart.alternative", 0x33: "application/vnd.wap.multipart.related"}
FIELDS = {0x81: "bcc", 0x82: "cc", 0x83: "location", 0x84: "type", 0x85: "date", 0x89: "from", 0x8b: "id",
          0x8c: "kind", 0x92: "status", 0x93: "status_text", 0x96: "subject", 0x97: "to", 0x98: "tid",
          0x99: "retrieve_status"}

def uintvar(b, i):
    v = 0
    while True:
        v = v << 7 | b[i] & 0x7f
        i += 1
        if not b[i - 1] & 0x80:
            return v, i

def put_uintvar(v):
    out = [v & 0x7f]
    while v > 0x7f:
        v >>= 7
        out.insert(0, v & 0x7f | 0x80)
    return bytes(out)

def value(b, i):
    """One header value: bytes (length prefixed), str (text) or int (short integer). Returns (value, next)."""
    c = b[i]
    if c < 31:
        return b[i + 1:i + 1 + c], i + 1 + c
    if c == 31:
        n, j = uintvar(b, i + 1)
        return b[j:j + n], j + n
    if c < 128:
        end = b.index(0, i)
        return b[i:end].lstrip(b"\x7f").decode("utf-8", "replace"), end + 1
    return c & 0x7f, i + 1

def encoded_text(v):
    """An Encoded-string-value: plain text, or charset followed by text."""
    if isinstance(v, str):
        return v
    if isinstance(v, int) or not v:
        return ""
    if v[0] & 0x80:
        charset, i = v[0] & 0x7f, 1
    elif v[0] < 31:
        charset, i = int.from_bytes(v[1:1 + v[0]], "big"), 1 + v[0]
    else:
        charset, i = 106, 0
    raw = v[i:].lstrip(b"\x7f").split(b"\0\0" if charset == 1015 else b"\0")[0]
    return raw.decode({1015: "utf-16", 1000: "utf-16-be", 4: "latin-1"}.get(charset, "utf-8"), "replace")

def content_type(v):
    """Returns (mime type, {"charset": n, "name": s})."""
    params = {}
    if isinstance(v, int):
        return CT.get(v, "application/octet-stream"), params
    if isinstance(v, str):
        return v.lower(), params
    t, i = value(v, 0)
    mime = CT.get(t, "application/octet-stream") if isinstance(t, int) else str(t).lower()
    while i < len(v):
        p, i = value(v, i)
        if i >= len(v):
            break
        x, i = value(v, i)
        if p == 0x01:
            params["charset"] = x if isinstance(x, int) else int.from_bytes(x, "big") if isinstance(x, bytes) else 106
        elif p in (0x05, 0x17, 0x06, 0x18) and isinstance(x, str):
            params["name"] = x
    return mime, params

def phone(address):
    return address.split("/TYPE=")[0]

def decode(b):
    """An MMS PDU: dict of headers, plus parts [(mime, params, data)] if it has a body."""
    out, i = {"to": [], "cc": [], "parts": []}, 0
    while i < len(b):
        field = b[i]
        i += 1
        if field < 0x80:                      # a header written as text: skip its name and value
            i = b.index(0, i) + 1
            _, i = value(b, i)
            continue
        v, i = value(b, i)
        name = FIELDS.get(field)
        if name in ("to", "cc"):
            out[name].append(phone(encoded_text(v)))
        elif name == "from":
            out["from"] = phone(encoded_text(v[1:])) if isinstance(v, bytes) and v[:1] == b"\x80" else ""
        elif name in ("subject", "status_text"):
            out[name] = encoded_text(v)
        elif name == "date":
            out["date"] = int.from_bytes(v, "big") if isinstance(v, bytes) else 0
        elif name == "type":
            out["type"] = content_type(v)[0]
            if i < len(b):
                out["parts"] = parts(b, i)
            break
        elif name:
            out[name] = v
    return out

def parts(b, i):
    out = []
    count, i = uintvar(b, i)
    for _ in range(count):
        hlen, i = uintvar(b, i)
        dlen, i = uintvar(b, i)
        head, data = b[i:i + hlen], b[i + hlen:i + hlen + dlen]
        i += hlen + dlen
        v, _ = value(head, 0)
        mime, params = content_type(v)
        if mime.startswith("application/vnd.wap.multipart"):
            out += parts(data, 0)
        else:
            out.append((mime, params, data))
    return out

def text_of(mime_params_data):
    _, params, data = mime_params_data
    cs = params.get("charset", 106)
    return data.decode({1015: "utf-16", 1000: "utf-16-be", 4: "latin-1", 3: "ascii"}.get(cs, "utf-8"), "replace")

def notification(push):
    """The WAP push that announces an MMS: returns the decoded m-notification-ind, or None."""
    if len(push) < 4 or push[1] != 0x06:
        return None
    n, i = uintvar(push, 2)
    d = decode(push[i + n:])
    return d if d.get("kind") == 2 and d.get("location") else None

def enc_header_value(payload):
    return (bytes([len(payload)]) if len(payload) < 31 else b"\x1f" + put_uintvar(len(payload))) + payload

EXT = {"image/jpeg": "jpg", "image/png": "png", "image/gif": "gif", "audio/mp4": "m4a", "audio/amr": "amr",
       "audio/mpeg": "mp3", "audio/ogg": "ogg", "audio/aac": "aac", "video/mp4": "mp4", "video/3gpp": "3gp",
       "text/vcard": "vcf", "text/x-vcard": "vcf"}

def send_req(numbers, text, attachments=()):
    """m-send-req. attachments: [(mime, data)]."""
    tid = "%x" % random.getrandbits(40)
    b = b"\x8c\x80" + b"\x98" + tid.encode() + b"\0" + b"\x8d\x92" + b"\x89\x01\x81"
    for n in numbers:
        b += b"\x97" + (n + "/TYPE=PLMN").encode() + b"\0"
    b += b"\x8a\x80" + b"\x86\x81" + b"\x90\x81"           # personal, no delivery or read reports
    b += b"\x84\xa3"                                       # multipart.mixed
    items = []
    for k, (mime, data) in enumerate(attachments):
        code = {"image/jpeg": 0x9e, "image/png": 0xa0, "image/gif": 0x9d}.get(mime)
        items.append(("%s%d.%s" % (mime.split("/")[0], k, EXT[mime]),
                      bytes([code]) if code else mime.encode() + b"\0", data))
    if text:
        items.append(("text.txt", b"\x83\x81\xea", text.encode()))       # text/plain; charset=utf-8
    b += put_uintvar(len(items))
    for name, ct, data in items:
        params = ct + b"\x85" + name.encode() + b"\0"
        head = enc_header_value(params) + b"\x8e" + name.encode() + b"\0"
        b += put_uintvar(len(head)) + put_uintvar(len(data)) + head + data
    return tid, b

def notify_resp(tid):
    """Tells the server the message was fetched, so it stops announcing it."""
    return b"\x8c\x83\x98" + tid.encode() + b"\0\x8d\x92\x95\x81\x91\x81"

# ---------------------------------------------------------------- HTTP over the mobile interface
def lookup(name, server, ifc):
    """The IPv6 addresses of a name, asked of the carrier's DNS64 (IPv4-only names get one too)."""
    q = struct.pack(">HHHHHH", random.getrandbits(16), 0x0100, 1, 0, 0, 0)
    q += b"".join(bytes([len(p)]) + p.encode() for p in name.split(".")) + b"\0" + struct.pack(">HH", 28, 1)
    s = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
    try:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, ifc.encode())
        s.settimeout(6)
        s.sendto(q, (server, 53))
        r = s.recv(4096)
    finally:
        s.close()

    def skip(i):
        while r[i]:
            if r[i] & 0xc0 == 0xc0:
                return i + 2
            i += r[i] + 1
        return i + 1

    i, found = skip(12) + 4, []
    for _ in range(struct.unpack(">H", r[6:8])[0]):
        i = skip(i)
        kind, _, _, size = struct.unpack(">HHIH", r[i:i + 10])
        i += 10
        if kind == 28 and size == 16:
            found.append(socket.inet_ntop(socket.AF_INET6, r[i:i + 16]))
        i += size
    if not found:
        raise OSError("no address for " + name)
    return found

def request(url, ifc, dns, body=None):
    m = re.match(r"http://([^/:]+)(?::(\d+))?(/.*)?$", url)
    if not m:
        raise OSError("not an http address")
    host, port, path = m.group(1), int(m.group(2) or 80), m.group(3) or "/"
    error = None
    addresses = lookup(host, dns[0], ifc)
    random.shuffle(addresses)
    for address in addresses * 2:                 # some of the carrier's servers do not answer
        s = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, ifc.encode())
        s.settimeout(30)
        c = Connection(host, port)
        try:
            s.connect((address, port))
            c.sock = s
            headers = {"Accept": "*/*, application/vnd.wap.mms-message", "User-Agent": "Android-Mms/2.0"}       # the server ignores names it does not know
            if body is not None:
                headers["Content-Type"] = "application/vnd.wap.mms-message"
            c.request("POST" if body is not None else "GET", path, body, headers)
            r = c.getresponse()
            data = r.read(8_000_000)
            if r.status != 200:
                raise OSError("server said %d" % r.status)
            return data
        except (TimeoutError, ConnectionError) as e:
            error = e
            if body is not None:                  # sending twice could deliver twice
                raise
        finally:
            s.close()
    raise error

def selftest():
    img = b"\xff\xd8" + bytes(5000)
    tid, pdu = send_req(["+15550100123", "5550100456"], "héllo", [("image/jpeg", img)])
    d = decode(pdu)
    assert d["kind"] == 0 and d["to"] == ["+15550100123", "5550100456"] and d["tid"] == tid, d
    assert d["parts"][0][0] == "image/jpeg" and d["parts"][0][2] == img
    assert text_of(d["parts"][1]) == "héllo" and d["type"] == "application/vnd.wap.multipart.mixed"
    # SMS-DELIVER, GSM 7-bit "hellohello" (the worked example of the specification's literature)
    m = deliver("07911326040000F0040B911346610089F60000208062917314080AE8329BFD4697D9EC37")
    assert m["text"] == "hellohello" and m["number"] == "+31641600986", m
    # an MMS notification as a WAP push
    n = (b"\x8c\x82\x98abc\0\x8d\x92\x89\x18\x80+15550100123/TYPE=PLMN\0\x8a\x80\x8e\x02\x12\x34"
         b"\x88\x05\x81\x03\x01\x51\x80\x83http://mms.example/x?id=1\0")
    push = b"\x01\x06\x22" + b"application/vnd.wap.mms-message\0\xaf\x84" + n
    push = b"\x01\x06" + bytes([34]) + push[3:]
    got = notification(push)
    assert got and got["location"] == "http://mms.example/x?id=1" and got["from"] == "+15550100123", got
    _, pdu = send_req(["5550100456"], "", [("audio/mp4", b"abc"), ("text/x-vcard", b"BEGIN:VCARD")])
    assert [x[0] for x in decode(pdu)["parts"]] == ["audio/mp4", "text/x-vcard"]
    for body in ("hi", "a" * 160, "{" * 200, "héllo wörld " * 30, "\U0001f600" * 80):
        got = []
        for length, pdu in submit("+15550100123", body, 7):
            b = bytes.fromhex(pdu)
            assert len(b) == length + 1, length
            # turn the submit into the matching deliver to read it back
            a = 2 + (b[3] + 1) // 2
            tp = b[3:3 + a]
            rest = b[3 + a:]
            d = bytes([0, 0x04 | b[1] & 0x40]) + tp + rest[:2] + bytes.fromhex("52211390000000") + rest[3:]
            m = deliver(d.hex())
            assert m["number"] == "+15550100123", m
            got.append(m["text"])
        assert "".join(got) == body, (body[:10], len(got))
    r = report("00" + "02" + "2a" + "0b91" + "5155100021f3" + "52211390000000" * 2 + "00")
    assert r == {"ref": 42, "number": "+15550100123", "status": "delivered"}, r
    print("ok")

if __name__ == "__main__":
    selftest()
