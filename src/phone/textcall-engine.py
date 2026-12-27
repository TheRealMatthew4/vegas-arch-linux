#!/usr/bin/python3
"""Text call engine, run by vegas-phoned while a call is in text mode. All on the phone, nothing is stored.

stdin, frames of: 1 byte type, u32 length, data.  "A": what the other person says (16 kHz mono s16)
                                                  "S": text to speak to them (UTF-8)
Two recognizers hear them: a light one shows the words as they are said, and at each pause a much better one
writes the sentence again, with punctuation.

stdout, JSON lines: {"heard": text, "id": sentence number, "final": bool} and {"speech": base64 of 32 kHz stereo s16}.
"""
import base64, json, os, queue, re, struct, sys, threading

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HOME, "py"))
import numpy as np
import sherpa_onnx

out = threading.Lock()
words = queue.Queue()
sentences = queue.Queue()


def send(**m):
    with out:
        print(json.dumps(m), flush=True)


def speaker():
    d = HOME + "/tts/"
    tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        num_threads=2, vits=sherpa_onnx.OfflineTtsVitsModelConfig(
            model=d + "en_US-lessac-medium.onnx", tokens=d + "tokens.txt", data_dir=d + "espeak-ng-data"))))
    while True:
        # one sentence at a time, so speech starts sooner
        for part in re.split(r"(?<=[.!?])\s+", words.get().strip()):
            if not part:
                continue
            au = tts.generate(part)
            if not au.samples:
                continue
            x = np.asarray(au.samples, dtype=np.float32)
            n = len(x) * 32000 // au.sample_rate
            y = np.interp(np.arange(n) * au.sample_rate / 32000, np.arange(len(x)), x)
            pcm = np.repeat((np.clip(y, -1, 1) * 26000).astype("<i2"), 2)
            send(speech=base64.b64encode(pcm.tobytes() + bytes(32000)).decode())    # and a short pause


def pretty(text):
    """The model writes capitals only."""
    text = re.sub(r"\bi\b", "I", text.lower().strip())
    return text[:1].upper() + text[1:]


def rewriter():
    """The second, accurate pass over each finished sentence."""
    d = HOME + "/stt2/"
    rec = None
    if os.path.exists(d + "encoder.int8.onnx"):
        try:
            rec = sherpa_onnx.OfflineRecognizer.from_transducer(
                encoder=d + "encoder.int8.onnx", decoder=d + "decoder.int8.onnx", joiner=d + "joiner.int8.onnx",
                tokens=d + "tokens.txt", num_threads=2, model_type="nemo_transducer")
        except Exception as e:                  # without it the quick text stays
            print("second pass not loaded:", e, file=sys.stderr, flush=True)
    while True:
        n, audio, quick = sentences.get()
        text = ""
        if rec:
            s = rec.create_stream()
            s.accept_waveform(16000, audio)
            rec.decode_stream(s)
            text = s.result.text.strip()
        send(heard=text or quick, id=n, final=True)


def loudness(x):
    return float(np.sqrt(np.mean(x * x))) if len(x) else 0.0


def read(n):
    b = sys.stdin.buffer.read(n)
    if len(b) < n:
        os._exit(0)
    return b


def main():
    os.nice(5)                      # the call audio comes first
    inbox = queue.Queue()

    def reader():
        while True:
            kind, n = struct.unpack("<cI", read(5))
            data = read(n)
            if kind == b"S":
                words.put(data.decode("utf-8", "replace"))
            else:
                inbox.put(data)

    threading.Thread(target=reader, daemon=True).start()
    threading.Thread(target=speaker, daemon=True).start()
    threading.Thread(target=rewriter, daemon=True).start()
    d = HOME + "/stt/"
    rec = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=d + "tokens.txt", num_threads=2, encoder=d + "encoder-epoch-99-avg-1.int8.onnx",
        decoder=d + "decoder-epoch-99-avg-1.int8.onnx", joiner=d + "joiner-epoch-99-avg-1.int8.onnx",
        enable_endpoint_detection=True, rule1_min_trailing_silence=2.4, rule2_min_trailing_silence=0.9,
        rule3_min_utterance_length=1000)    # long speech is split below instead
    stream, last = rec.create_stream(), ""
    number, sound = 0, []                       # the current sentence and its audio (at most 30 s)
    while True:
        x = np.frombuffer(inbox.get(), dtype="<i2").astype(np.float32) / 32768
        stream.accept_waveform(16000, x)
        sound.append(x)
        while sum(map(len, sound)) > 30 * 16000:
            sound.pop(0)
        while rec.is_ready(stream):
            rec.decode_stream(stream)
        text = rec.get_result(stream)
        # someone who talks on and on: break at the next short gap after 12 s, and only past 28 s regardless
        long = sum(map(len, sound)) / 16000 if text.strip() else 0
        gap = long > 12 and max(map(loudness, sound[-12:])) < 0.12 * max(map(loudness, sound))
        if rec.is_endpoint(stream) or gap or long > 28:
            if text.strip():
                send(heard=pretty(text), id=number, final=False)
                sentences.put((number, np.concatenate(sound), pretty(text)))
                number += 1
                sound = []
            else:                               # silence: keep only the last moment of it
                sound = sound[-25:]
            rec.reset(stream)
            last = ""
        elif text != last:
            last = text
            send(heard=pretty(text), id=number, final=False)


if __name__ == "__main__":
    main()
