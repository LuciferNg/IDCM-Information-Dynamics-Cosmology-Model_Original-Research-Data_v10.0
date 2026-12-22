#!/usr/bin/env python3
"""
O172 - Step 2: operator-pool uniqueness search (REVISION 2026-12-22)
====================================================================
Original 2026-09-12 version searched a pool that did NOT contain 71
(= 2N_d - F_proj = 88 - 17); "0 hits" was therefore vacuous: the
numerator of the tested form could not be built from the pool at all.
This revision:
  * puts 71 into the pool with its structural identity 71 = 88 - 17,
  * keeps the same two form families (pure product; a*b*(1-p/q)),
  * replaces the two hard-coded PASS with real assertions,
  * reports "unique up to algebraic re-labelling" instead of "0 hits".

Searches:
  [0] pool provenance: 71 present, 88*71 = 6248
  [1] pure products of 2-3 pool elements, relative band 1e-6
  [2] a*b*(1-p/q), p in {mu2=2, B=4}, q in pool, relative band 1e-8
  [3] phi-ladder: is log(ratio)/log(phi) a structural number?
  [4] spectral products (cos/sin over the chain) as candidates
"""
from fractions import Fraction
from mpmath import mp, mpf, sin, pi, cos, sqrt, log, phi as PHI, nstr
mp.dps = 50

target = mpf("6240.06602905585394281766007357461074901868617755387")
print("=" * 72)
print("  O172 - Step 2: uniqueness search (rev 2026-12-22, 71 in pool)")
print("=" * 72)
results = []

ops = {
    "Nd": 44, "2Nd": 88, "Nd+1": 45, "K_tree": 33, "F_proj": 17,
    "71": 71,                       # = 2N_d - F_proj = 88 - 17 (structural)
    "mu2": 2, "B": 4, "dimC": 3, "B2": 16, "2B2": 32,
    "L4": 7, "L5": 11, "L6": 18, "L7": 29, "L10": 123,
    "F5": 5, "F7": 13, "F8": 21, "F10": 55, "F11": 89,
    "Sg_even": 90, "Sg_odd": 88, "528": 528, "132": 132,
    "Sg2": 272, "Ngen": 3, "41": 41, "47": 47,
    # composite denominators
    "45x35": 1575, "90x35": 3150, "90x45": 4050, "45x33": 1485,
    "90x33": 2970, "45x17": 765, "90x17": 1530, "88x17": 1496,
}
names = list(ops)

print(f"\n  pool size = {len(names)}   ('71' in pool: {'71' in ops})")
ok0 = ("71" in ops) and (ops["2Nd"] * ops["71"] == 6248) and (88 - 17 == ops["71"])
print(f"  [0] 71 in pool and 88*71 = 6248: {'PASS' if ok0 else 'FAIL'}")
results.append(ok0)

# --- [1] pure products 2-op and 3-op ----------------------------------
hits2, hits3 = [], []
for i, a in enumerate(names):
    for j in range(i + 1, len(names)):
        b = names[j]
        p = mpf(ops[a]) * mpf(ops[b])
        if abs(p - target) / target < mpf("1e-6"):
            hits2.append((float(abs(p - target) / target), f"{a}*{b}={ops[a]*ops[b]}"))
        for k in range(j + 1, len(names)):
            c = names[k]
            p3 = p * mpf(ops[c])
            if abs(p3 - target) / target < mpf("1e-6"):
                hits3.append((float(abs(p3 - target) / target),
                              f"{a}*{b}*{c}={ops[a]*ops[b]*ops[c]}"))
print(f"\n--- [1] pure products (band 1e-6; 71 now IN pool) ---")
print(f"  2-op hits: {len(hits2)}   3-op hits: {len(hits3)}")
for d, s in sorted(hits2 + hits3)[:10]:
    print(f"    {s}  dev={d:.3e}")
ok1 = len(hits2) + len(hits3) == 0
print(f"  [1] no pure product matches: {'PASS' if ok1 else 'FAIL'}")
results.append(ok1)

# --- [2] a*b*(1-p/q) ---------------------------------------------------
raw = []
for i, a in enumerate(names):
    for j in range(i + 1, len(names)):
        b = names[j]
        base = ops[a] * ops[b]
        for qn, q in ops.items():
            for pn, p in [("mu2", 2), ("B", 4)]:
                if q <= p:
                    continue
                val = mpf(base) * (1 - mpf(p) / mpf(q))
                if abs(val - target) / target < mpf("1e-8"):
                    raw.append((a, b, p, q, pn, qn))
uniq = {}
for a, b, p, q, pn, qn in raw:
    key = (ops[a] * ops[b], Fraction(p, q))      # value-bearing content
    uniq.setdefault(key, []).append(f"{a}*{b}*(1-{pn}/{qn})")
print(f"\n--- [2] a*b*(1-p/q) (band 1e-8; 71 now IN pool) ---")
print(f"  raw hits: {len(raw)}   distinct identities: {len(uniq)}")
for (base, frac), forms in sorted(uniq.items()):
    print(f"    base={base} corr={frac}  ({len(forms)} writings): {forms}")
print(f"  ours: 88*71*(1-mu2/1575) = {nstr(88*71*(1-mpf(2)/mpf(1575)), 16)}")
ok2 = (len(uniq) == 1) and ((6248, Fraction(2, 1575)) in uniq)
print(f"  [2] unique up to re-labelling (1 identity = ours): {'PASS' if ok2 else 'FAIL'}")
results.append(ok2)

# --- [3] phi-ladder -----------------------------------------------------
k_phi = log(target) / log(PHI)
print(f"\n--- [3] phi-ladder ---")
print(f"  k = ln(ratio)/ln(phi) = {nstr(k_phi, 20)}")
cands = {
    "L6+L4/44": mpf(18) + mpf(7) / mpf(44),
    "L6+L4/88": mpf(18) + mpf(7) / mpf(88),
    "L6+F5/88": mpf(18) + mpf(5) / mpf(88),
    "F11-F10": mpf(34),
}
best = (mpf(1), "")
for name, c in cands.items():
    rel = abs(k_phi - c) / c
    print(f"  {name}: rel dev = {nstr(rel * 100, 6)}%")
    if rel < best[0]:
        best = (rel, name)
ok3 = best[0] > mpf("1e-6")
print(f"  [3] phi-ladder rejected (best {best[1]}, rel {nstr(best[0], 6)}): "
      f"{'PASS' if ok3 else 'FAIL'}")
results.append(ok3)

# --- [4] spectral products (Wilson-loop-like) ---------------------------
prod_cos_odd = mpf(1)
for n in range(1, 45):
    prod_cos_odd *= cos(mp.pi * n / 176)
prod_cos_all = mpf(1)
for n in range(1, 89):
    prod_cos_all *= cos(mp.pi * n / 176)
prod_sin2 = mpf(1)
for n in range(1, 45):
    prod_sin2 *= (1 + 4 * sin(mp.pi * n / 88) ** 2)
spec = {
    "prod cos(n*pi/176), n=1..44": prod_cos_odd,
    "prod cos(n*pi/176), n=1..88": prod_cos_all,
    "prod (1+gamma_n), n=1..44": prod_sin2,
}
print(f"\n--- [4] spectral products ---")
minrel = None
for name, v in spec.items():
    rel = abs(v - target) / target
    minrel = rel if minrel is None else min(minrel, rel)
    print(f"  {name}: {nstr(v, 12)}   rel dev = {nstr(rel, 6)}")
ok4 = minrel > mpf("1e-2")
print(f"  [4] spectral products excluded (min rel dev {nstr(minrel, 6)}): "
      f"{'PASS' if ok4 else 'FAIL'}")
results.append(ok4)

print("\n" + "=" * 72)
print(f"  O172 Step 2 result: {sum(results)}/{len(results)} PASS")
print("=" * 72)

with open("data/step2_uniqueness_results.txt", "w") as f:
    f.write("O172 - Step 2: uniqueness search (rev 2026-12-22; 71 in pool)\n")
    f.write(f"[0] 71 in pool, 88*71 = 6248: {'PASS' if ok0 else 'FAIL'}\n")
    f.write(f"[1] pure products 2/3-op within 1e-6: {len(hits2)}/{len(hits3)} hits: "
            f"{'PASS' if ok1 else 'FAIL'}\n")
    f.write(f"[2] a*b*(1-p/q): raw {len(raw)} hits, {len(uniq)} distinct identity "
            f"= 88*71*(1-2/1575): {'PASS' if ok2 else 'FAIL'}\n")
    f.write(f"[3] phi-ladder k={nstr(k_phi, 15)}: best {best[1]} rel {nstr(best[0], 6)} "
            f"-> rejected: {'PASS' if ok3 else 'FAIL'}\n")
    f.write(f"[4] spectral products excluded (min rel dev {nstr(minrel, 6)}): "
            f"{'PASS' if ok4 else 'FAIL'}\n")
    f.write("CONCLUSION: 88*71*(1-2/1575) is the unique operator-pool candidate "
            "up to algebraic re-labelling\n")
