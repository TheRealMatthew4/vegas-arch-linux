"""Cut-offs and voltage steering of vegas-pump, without any hardware."""
import importlib.machinery, importlib.util
l = importlib.machinery.SourceFileLoader("p", "vegas-pump"); p = importlib.util.module_from_spec(importlib.util.spec_from_loader("p", l)); l.exec_module(p)

def stops(f, *a):
    try: f(*a)
    except p.Stop: return True
    return False

assert not stops(p.check_start, 40, 3_900_000, 300)
assert all(stops(p.check_start, *a) for a in [(85, 3_900_000, 300), (40, 4_400_000, 300), (40, 3_400_000, 300), (40, 3_900_000, 450), (40, 3_900_000, 100)])
assert not stops(p.check_running, 4_000_000, 5_700_000, 440, 2_600_000, 700, 5.8)
ok = (4_000_000, 2_900_000, 320, 1_500_000, 400, 3.0)
assert not stops(p.check_running, *ok)
for i, bad in [(0, 4_495_000), (1, 3_800_000), (2, 450), (3, 3_150_000), (4, 800)]:
    a = list(ok); a[i] = bad; assert stops(p.check_running, *a), i
# steering against a crude battery: 2:1 pump behind 80 milliohm
vbat, volts, worst = 3_900_000, 2 * 3_900_000 + 200_000, 0
for _ in range(400):
    ibat = max(0, int((volts / 2 - vbat) / 0.08)); ibus = ibat // 2
    worst = max(worst, ibat)
    volts = p.next_volts(volts, ibus, ibat, 1_500_000, 3.0, vbat)
assert 2_600_000 <= ibat <= 3_100_000, ibat
assert worst <= 3_100_000, worst
assert p.next_volts(20_000_000, 0, 0, 1_500_000, 3.0, 4_200_000) <= 10_300_000
# 5.8 A through the resistances measured on the phone (0.3 ohm cable, 70 milliohm battery and board)
ocv, volts, worst_a, worst_bus = 4_000_000, 2 * 4_000_000 + 400_000, 0, 0
for _ in range(400):
    ibus = max(0, (volts - 2 * ocv - 150_000) / 0.58); ibat = 2 * ibus + 550_000; vb = ocv + ibat * 0.07
    worst_a, worst_bus = max(worst_a, ibat), max(worst_bus, ibus)
    volts = p.next_volts(volts, ibus, ibat, p.IBUS_WANT, 5.8, vb)
    assert not stops(p.check_running, vb, ibat, 320, ibus, 500, 5.8)
assert 5_400_000 <= ibat and worst_a <= 5_900_000 and worst_bus <= 2_800_000, (ibat, worst_a, worst_bus)
print("5.8 A: settles at %.2f A, input %.2f A" % (ibat / 1e6, ibus / 1e6))
print("all cut-offs and steering ok; settles at %.2f A" % (ibat / 1e6))
