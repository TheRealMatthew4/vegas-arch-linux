"""Wireless emergency alerts: decode the modem's cell broadcast messages and keep the ones already shown.

Two layouts exist (3GPP TS 23.041): 88 bytes per page on 2G, and all pages in one message on 3G, 4G and 5G."""
import json
import os
import time

from mms import septets

STORE = "/var/lib/vegas-phone/alerts.json"
SAME = 86400                        # the network repeats an alert for hours: the same one counts as new after a day

KINDS = {"national": "National alert", "extreme": "Extreme threat", "severe": "Severe threat",
         "amber": "AMBER alert", "safety": "Public safety message", "test": "Test alert"}
DEFAULTS = {"national": "sound", "extreme": "sound", "severe": "sound", "amber": "sound", "safety": "sound",
            "test": "off"}
CHOICES = ("sound", "silent", "off")


def kind(channel):
    """(kind, is it the copy in another language) for a channel number, or (None, False) if it is no alert."""
    other = 4383 <= channel <= 4395 or channel in (4397, 4399)
    base = channel - 13 if 4383 <= channel <= 4395 else channel - 1 if other else channel
    if base == 4370:
        return "national", other
    if base in (4371, 4372):
        return "extreme", other
    if 4373 <= base <= 4378:
        return "severe", other
    if base == 4379:
        return "amber", other
    if base in (4380, 4381, 4382, 4398, 4355):
        return "test", other
    if base == 4396:
        return "safety", other
    if base in (4352, 4353, 4354, 4356):                    # earthquake and tsunami warnings, other countries
        return "extreme", other
    return None, False


def seven(data):
    text = septets(data, len(data) * 8 // 7)
    # seven unused bits at the end would read as one more character
    return text[:-1] if len(text) % 8 == 0 and text.endswith("@") else text


def words(dcs, data):
    """One page of text. GSM 7-bit, 8-bit or UCS-2, some with a language code in front."""
    group = dcs >> 4
    if dcs == 0x10:
        return seven(data)[3:]
    if dcs == 0x11:
        return data[2:len(data) // 2 * 2].decode("utf-16-be", "replace")
    if group in (4, 5, 6, 7, 9):
        alphabet = dcs >> 2 & 3
        if alphabet == 2:
            return data[:len(data) // 2 * 2].decode("utf-16-be", "replace")
        if alphabet == 1:
            return data.decode("latin1")
    elif group == 15 and dcs & 4:
        return data.decode("latin1")
    return seven(data)


def tidy(text):
    return text.replace("\r\n", "\n").replace("\r", "\n").strip("\n\x00 ")


def decode(pdu_hex):
    """{channel, serial, page, pages, text}. All pages are already joined in the 3G and later layout."""
    b = bytes.fromhex(pdu_hex)
    if len(b) < 7:
        raise ValueError("too short")
    if len(b) <= 88:
        page, pages = b[5] >> 4 or 1, b[5] & 15 or 1
        return {"serial": b[0] << 8 | b[1], "channel": b[2] << 8 | b[3], "page": min(page, pages), "pages": pages,
                "text": words(b[4], b[6:])}
    if b[0] != 1 or not 1 <= b[6] <= 15 or len(b) < 7 + 83 * b[6]:
        raise ValueError("not a broadcast message")
    text = ""
    for i in range(b[6]):
        page = b[7 + 83 * i:7 + 83 * (i + 1)]
        text += words(b[5], page[:min(page[82], 82)])
    return {"channel": b[1] << 8 | b[2], "serial": b[3] << 8 | b[4], "page": 1, "pages": 1, "text": text}


def channel(pdu_hex):
    try:
        return decode(pdu_hex)["channel"]
    except ValueError:
        return None


class Alerts:
    def __init__(self, store=STORE):
        self.store, self.parts = store, {}
        try:
            with open(store) as f:
                self.all = json.load(f)
        except (OSError, ValueError):
            self.all = []

    def save(self):
        with open(self.store + ".new", "w") as f:
            json.dump(self.all, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(self.store + ".new", self.store)

    def take(self, pdu, choices, now=None):
        """A new alert as a dict, or None: unknown channel, repeat, switched off, or pages still missing."""
        now = now or time.time()
        m = decode(pdu)
        what, other = kind(m["channel"])
        if what is None:
            return None
        key = (m["channel"], m["serial"])
        if any((a["channel"], a["serial"]) == key and 0 <= now - a["time"] < SAME for a in self.all):
            return None
        if m["pages"] > 1:
            self.parts = {k: v for k, v in self.parts.items() if now - v["time"] < 600}
            got = self.parts.setdefault(key, {"time": now})
            got[m["page"]] = m["text"]
            if any(n not in got for n in range(1, m["pages"] + 1)):
                return None
            m["text"] = "".join(got[n] for n in range(1, m["pages"] + 1))
            del self.parts[key]
        how = choices.get(what, DEFAULTS[what])
        a = {"id": max((x["id"] for x in self.all), default=0) + 1, "channel": m["channel"], "serial": m["serial"],
             "kind": what, "title": KINDS[what], "text": tidy(m["text"]) or "No text was sent with this alert.",
             "time": int(now), "how": how}
        if how == "off" or other:               # the copy in another language comes besides the English one
            return None
        self.all = (self.all + [a])[-50:]
        self.save()
        return a


def encode(channel, serial, text):
    """A message as the network would send it, for tests and the example."""
    out = bytearray([1, channel >> 8, channel & 255, serial >> 8, serial & 255, 0x48])
    data = text.encode("utf-16-be")
    pages = [data[i:i + 82] for i in range(0, len(data), 82)][:15]
    out.append(len(pages))
    for p in pages:
        out += p + b"\0" * (82 - len(p)) + bytes([len(p)])
    return out.hex().upper()


def selftest():
    import tempfile
    from mms import to_septets

    def pack(text):
        n = 0
        s = [c for units in to_septets(text) for c in units]
        for i, c in enumerate(s):
            n |= c << 7 * i
        return n.to_bytes((7 * len(s) + 7) // 8, "little")

    f = os.path.join(tempfile.mkdtemp(), "a.json")
    A, t = Alerts(f), 1_800_000_000
    long = "TORNADO WARNING in this area until 4:15 PM. Take shelter now. " * 4
    a = A.take(encode(4371, 0x4010, long), {}, t)
    assert a["kind"] == "extreme" and a["text"] == long.strip() and a["how"] == "sound"
    assert A.take(encode(4371, 0x4010, long), {}, t + 3600) is None                      # repeat
    assert Alerts(f).take(encode(4371, 0x4010, long), {}, t + 3600) is None              # repeat after a restart
    assert A.take(encode(4371, 0x4011, long), {}, t + 3600)                              # update
    assert A.take(encode(4371, 0x4010, long), {}, t + SAME + 1)                          # next day
    assert A.take(encode(4380, 1, "Monthly test"), {}, t) is None                        # tests are off
    assert A.take(encode(4380, 1, "Monthly test"), {"test": "silent"}, t)["how"] == "silent"
    assert A.take(encode(4384, 9, "Aviso"), {}, t) is None                               # Spanish copy
    assert A.take(encode(50, 9, "Not an alert"), {}, t) is None
    assert A.take(encode(4370, 9, "x"), {"national": "off"}, t) is None
    # 7-bit text, as sent on 4G: one page, padded with returns
    p = pack("AMBER Alert: LIC/ABC123 (TX)")
    pad = pack("AMBER Alert: LIC/ABC123 (TX)" + "\r" * 65)
    assert len(pad) == 82, len(pad)
    a = A.take((bytes([1, 0x11, 0x1b, 0, 7, 0x0f, 1]) + pad + bytes([len(p)])).hex(), {}, t)
    assert a["kind"] == "amber" and a["text"] == "AMBER Alert: LIC/ABC123 (TX)", a
    assert words(0x0f, pack("Flood 7")) == "Flood 7"
    # 2G layout: two pages, the second one first
    def old(n, text):
        return (bytes([0, 8, 0x11, 0x2c, 0x0f, n << 4 | 2]) + pack((text + "\r" * 93)[:93])).hex()
    assert A.take(old(2, "water."), {}, t) is None
    first = "Boil " + "x" * 88
    a = A.take(old(1, first), {}, t)
    assert a["kind"] == "safety" and a["text"] == first + "water.", a
    for bad in ("", "01", "02" * 200, "01" * 89):
        try:
            assert decode(bad) is None
        except ValueError:
            pass
    assert [kind(c)[0] for c in (4370, 4372, 4378, 4379, 4392, 4396, 4398, 4400)] == \
        ["national", "extreme", "severe", "amber", "amber", "safety", "test", None]
    print("cbs: all ok")


if __name__ == "__main__":
    selftest()
