#!/usr/bin/python3 -S
"""Stevia "pipe" completer: typed letters (or the path crossed by a swipe) on stdin, one suggestion per line out."""
import math, os, sys

WORDS = os.environ.get("SWIPE_WORDS", "/usr/local/share/tuxosk/en.txt")

def squash(s):
    return "".join(c for i, c in enumerate(s) if i == 0 or c != s[i - 1])

def on_path(word, path):
    it = iter(path)
    return all(c in it for c in word)

def main():
    typed = sys.stdin.read().strip()
    low = typed.lower()
    low = "".join(c for c in low if c.isalpha() or c == "'")   # a swipe may cross the number row
    if not low.replace("'", ""):
        return
    path = squash(low)
    prefix, swipe, edits, known = [], [], [], False
    letters = "abcdefghijklmnopqrstuvwxyz"
    near = set()
    if 2 < len(low) <= 12:   # one-letter slips: deletion, swap, replacement, insertion
        for i in range(len(low) + 1):
            a, b = low[:i], low[i:]
            if b:
                near.add(a + b[1:])
                near.update(a + c + b[1:] for c in letters)
            if len(b) > 1:
                near.add(a + b[1] + b[0] + b[2:])
            near.update(a + c + b for c in letters)
    with open(WORDS, encoding="utf-8") as f:
        for line in f:
            word, _, count = line.rstrip("\n").rpartition(" ")
            w = word.lower()
            if not w or w[0] == "'" or not w.replace("'", "").isalpha():
                continue
            known = known or w == low
            if w.startswith(low) and len(prefix) < 4:
                prefix.append(word)
            if w in near and len(edits) < 3:
                edits.append(word)
            key = squash(w.replace("'", ""))
            if len(path) >= 3 and len(key) >= 2 and key[0] == path[0] and key[-1] == path[-1] and on_path(key, path):
                swipe.append((math.log10(int(count) + 1 if count.isdigit() else 1) + 0.9 * len(key), word))
    swipe = [w for _, w in sorted(swipe, reverse=True)[:4]]
    # a prefix of real words is ordinary typing; anything else is most likely a swipe (or a typo)
    order = [typed] + ([] if known else edits[:2]) + prefix + swipe if prefix else swipe + edits + [typed]
    seen = set()
    for w in order:
        if typed[:1].isupper():
            w = w[:1].upper() + w[1:]
        if w not in seen and len(seen) < 5:
            seen.add(w)
            print(w)

main()
