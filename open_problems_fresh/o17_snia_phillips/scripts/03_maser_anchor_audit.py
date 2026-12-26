#!/usr/bin/env python3
"""
O17: Maser H₀ 錨點審計 — 上游更正 (O16 handed_off 2026-12-06) 之獨立重算
==========================================================================
入站: O16 handed_off 2026-12-06T00:07:02 (ref: o16_cepheid_pl/01_problem_record.md)
來源: O186 docs/10_mcp_2026_reanalysis.md + scripts/08_mcp_2026_update.py (8/8)

目的: 獨立重算 — 唔 import O186 碼, 唔以其結果作輸入; 只用其轉錄之文獻數值
      (raw P20 / PV-corrected 四值) + 本 O 自己嘅結構預言 (72.59, 73.9095)。

判據 (盲測式):
  T1 幾何 72.59 對 4 個 PV-corrected 值 max|z| < 2σ (相容)
  T2 4/4 PV-corrected 值: 候選 73.9095 較幾何更遠 (無一支持候選)
  T3 每個 2ΔlnL(cand−geom) ∈ (0, 3.84): 利幾何但單個不可判
  T4 PV-corrected 中位 70.8; raw 73.9 高 +3.1
  T5 舊「0.01% 吻合」只對 raw 73.9 成立 (算術無誤) — 對 PV 中位 dev 4.4% (失效)
  T6 代數身份 34 = F₉ = N_d − 10 不變 (φ⁹+φ⁻⁹)/√5 = 34, 44−10=34, 10=11−1
  T7 SN Ia M_B 不受影響: −2.5·log₁₀(λ_sync·κ·N_d)−12 = −19.2724 (0.10%)
"""
import math

try:
    import mpmath as mp
    mp.mp.dps = 50
    phi = mp.mpf((1 + mp.sqrt(5)) / 2)
    log10 = lambda x: mp.log(x, 10)
    use = "mpmath dps=50"
except Exception:
    phi = (1 + 5 ** 0.5) / 2
    log10 = math.log10
    use = "float fallback"

phi_inv = 1 / phi
H_GEOM = mp.mpf("72.59") if use.startswith("mpmath") else 72.59
H_CAND = H_GEOM * (1 + phi_inv / 34)

# 文獻值 (transcribed from O186 docs/10 §1 — 不重算 erratum 距離)
DATA = [
    ("P20 raw (no PV correction)", 73.9, 3.0, "raw"),
    ("C15 PV", 71.5, 2.6, "pv"),
    ("M25 PV (non-linear)", 69.7, 2.6, "pv"),
    ("Manticore-Local PV", 71.6, 3.7, "pv"),
    ("2M++ (Boruah) PV", 70.1, 2.9, "pv"),
]

print("=" * 78)
print("O17 scripts/03: Maser H0 anchor audit (upstream correction, 2026-12-25)")
print("=" * 78)
print(f"  precision: {use}")
print(f"  H_GEOM = {H_GEOM}  (c/R_world, O73)")
print(f"  H_CAND = 72.59 x (1 + phi^-1/34) = {float(H_CAND):.6f}")

rows = []
print("\n[A] 逐值比較 (z = (pred - H)/sigma ; 2dlnL = z_cand^2 - z_geom^2)")
print(f"  {'data':32s} {'H0':>6s} {'sig':>5s} {'z_geom':>8s} {'z_cand':>8s} {'2dlnL':>8s} {'closer':>7s}")
for name, h, s, kind in DATA:
    h = mp.mpf(str(h)); s = mp.mpf(str(s))
    zg = (H_GEOM - h) / s
    zc = (H_CAND - h) / s
    d2 = zc * zc - zg * zg
    closer = "geom" if abs(zg) < abs(zc) else "cand"
    rows.append(dict(name=name, h=h, s=s, kind=kind, zg=zg, zc=zc, d2=d2, closer=closer))
    print(f"  {name:32s} {float(h):6.1f} {float(s):5.1f} {float(zg):+8.2f} {float(zc):+8.2f} {float(d2):+8.2f} {closer:>7s}")

pv = [r for r in rows if r["kind"] == "pv"]
max_zg = max(abs(r["zg"]) for r in pv)
max_zc = max(abs(r["zc"]) for r in pv)
all_geom_closer = all(r["closer"] == "geom" for r in pv)
d2s = [float(r["d2"]) for r in pv]
med = sorted(float(r["h"]) for r in pv)
med = (med[1] + med[2]) / 2

tests = []
tests.append(("T1 geom max|z| < 2 (compatible)", float(max_zg) < 2.0,
              f"max|z_geom|={float(max_zg):.3f}"))
tests.append(("T2 4/4 PV: cand farther than geom", all_geom_closer,
              f"max|z_cand|={float(max_zc):.3f}"))
tests.append(("T3 2dlnL in (0, 3.84) all", all(0 < d < 3.84 for d in d2s),
              "range " + f"{min(d2s):+.2f}..{max(d2s):+.2f}"))
tests.append(("T4 median PV = 70.8; raw - median = +3.1", abs(med - 70.8) < 1e-9 and abs(73.9 - med - 3.1) < 1e-9,
              f"median={med:.1f}, raw-median={73.9-med:+.1f}"))
old_dev = abs(float(H_CAND) - 73.9) / 73.9 * 100
new_dev = abs(float(H_CAND) - med) / med * 100
tests.append(("T5 old 0.01% vs raw ok; vs PV median fails",
              old_dev < 0.05 and new_dev > 1.0,
              f"dev_raw={old_dev:.4f}%, dev_PVmedian={new_dev:.2f}%"))
f9 = float((phi ** 9 + phi ** (-9)) / mp.sqrt(5)) if use.startswith("mpmath") else round((phi**9+phi**-9)/math.sqrt(5))
tests.append(("T6 algebraic identity 34 = F9 = Nd - 10 retained",
              abs(f9 - 34) < 1e-25 and (44 - 10) == 34,
              f"F9={f9:.12f}, Nd-10=34"))
lsync = mp.mpf("294.88") if use.startswith("mpmath") else 294.88
kappa = mp.mpf(1) / 16 if use.startswith("mpmath") else 1 / 16
coupling = lsync * kappa * 44
MB = -mp.mpf("2.5") * log10(coupling) - 12
MB_obs = mp.mpf("-19.253")
mb_dev = abs(float(MB) - float(MB_obs)) / abs(float(MB_obs)) * 100
tests.append(("T7 SN Ia M_B unaffected 0.10%", abs(mb_dev - 0.10) < 0.01,
              f"M_B={float(MB):.4f}, dev={mb_dev:.3f}%"))

print("\n[B] 判定")
npass = 0
for tag, ok, detail in tests:
    print(f"  {'✅' if ok else '❌'} {tag} — {detail}")
    npass += int(ok)

print("\n" + "=" * 78)
print(f"結果: {npass}/{len(tests)} PASS")
print("=" * 78)
raise SystemExit(0 if npass == len(tests) else 1)
