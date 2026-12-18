import subprocess, struct, sys, tempfile, os
BASE = "$HOME/vegas-arch-linux"
def versions(ko):
    with tempfile.NamedTemporaryFile() as t:
        subprocess.run([BASE + "/kernel/clang/bin/llvm-objcopy", "-O", "binary", "--only-section=__versions",
                        "--set-section-flags", "__versions=alloc", ko, t.name], check=True)
        d = open(t.name, "rb").read()
    return {d[i+8:i+64].split(b"\0")[0].decode(): struct.unpack_from("<Q", d, i)[0] for i in range(0, len(d), 64)}
want = {}
for f in (BASE + "/kernel/out/vmlinux.symvers", "../gpufreq.symvers", "Module.symvers"):
    for l in open(f):
        c, n = l.split("\t")[:2]; want[n] = int(c, 16)
# what the stock kbase was built against, as a cross-check for the vendor functions
stock = versions(BASE + "/stock/vendor_dlkm_a.d/lib/modules/mali_kbase_mt6835.ko")
for ko in ("gpu-sched.ko", "panfrost.ko"):
    v = versions(ko)
    bad = [n for n, c in v.items() if want.get(n) != c or (n in stock and stock[n] != c)]
    undef = subprocess.run([BASE + "/kernel/clang/bin/llvm-nm", "-u", ko], capture_output=True, text=True).stdout.split()[1::2]
    print(ko, "symbols", len(v), "mismatched", bad, "without version", [u for u in undef if u not in v],
          "vendor", sorted(n for n in v if n.startswith("gpufreq")))
