import sys; sys.path.insert(0, "."); from calcengine import *
def run(keys):
    c = Calc()
    for tok in keys.split():
        for k in ([tok] if tok in ("1/x",) or not tok.replace(".", "").isdigit() else list(tok)):
            c.key(k)
    return c
cases = [
 ("7 × 8 =", "56"), ("0.1 + 0.2 =", "0.3"), ("1 ÷ 3 =", "0.333333333333333"),
 ("5 ÷ 0 =", None), ("2 + 3 × 4 =", "14"), ("( 2 + 3 ) × 4 =", "20"), ("( 2 + 3 =", "5"),
 ("9 √ =", "3"), ("5 ± ± =", "5"), ("8 − 1 1 ± =", "19"), ("√ 9 =", "3"), ("2 ^ 10 =", "1024"), ("5 ² =", "25"), ("50 % =", "0.5"),
 ("5 × − 3 =", "−15"), ("5 + × 3 =", "15"), ("1 2 ⌫ 3 =", "13"), ("0 0 7 =", "7"),
 ("1 . 5 . 5 + 1 =", "2.55"), ("2 π =", "6.28318530717959"), ("9 9 9 9 9 9 9 9 9 9 × 9 9 9 9 9 9 9 9 9 9 =", "9.999999998E19"),
 ("5 ± =", "−5"), ("5 + 3 =  × 2 =", "16"), ("5 + 3 = 4 =", "4"), ("4 1/x =", "0.25"),
 ("2 ^ 0 . 5 =", "1.4142135623731"), ("1 0 0 0 0 0 0 =", "1000000"),
]
bad = 0
for keys, want in cases:
    c = run(keys)
    got = c.expr if c.fresh else (c.error or "(not finished) " + c.expr)
    ok = (want is None and c.error) or (want is not None and got.startswith(want[:10]))
    if not ok: bad += 1
    print("ok " if ok else "BAD", keys, "->", got, "| small:", c.small())
print("live preview:", run("1 2 + 3 ×").small(), "|", run("1 2 + 3 × 4").small(), "|", run("12").small() or "(none)", "|", pretty("1234567.891+1000"))
print("FAILED" if bad else "all passed", bad)
