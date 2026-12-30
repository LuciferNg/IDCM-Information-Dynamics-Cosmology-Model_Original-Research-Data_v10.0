#!/usr/bin/env python3
"""
O20-R: RE20 —— 殘差波浪係唔係 ΛCDM 自身嘅 d(k) 非定值？
================================================================================
`25_re19_te_structure.md`：TE 殘差（相對 ℓ_E ± 77）無低階 k-結構（膨脹版五模型 χ²/dof ≥ 35）。
`23_re17_offset.md`：共享偏移 d = 76.03 ± 0.70 —— 而 77 與 ℓ_A/4 = 75.43 兩者皆係【常數】。

本支問一個更根本嘅問題：**ΛCDM 自身**嘅 TE 極值相對 EE 峰嘅偏移 d(k) 係唔係常數？
  若 d_CAMB(k) 本身係波浪 ⟹ 數據所見「波浪」= ΛCDM 相位結構 ⟹ 常數 ±77 只係近似（唔係物理律）
  ⟹ RE19 之「無低階結構」有解：結構在 ΛCDM 之 k-依賴，唔在整數／格點律

做法（binning 一致係關鍵）：
  1. CAMB 算 TE／EE D_ℓ（與 ACT DR6 同 cosmology，lmax 2500）
  2. **按 ACT DR6 b20 之 bin  centres 分箱**（Δℓ = 21，算術平均）—— 唔分箱會系統偏
  3. binned EE 峰（k=2..7）＋ binned TE 極值（ℓ_E ∓ 77 附近）各 5 點加權拋物線
  4. d_CAMB(k) = {ℓ_E − ℓ_TE,lo, ℓ_TE,hi − ℓ_E}；比對 `27` 之實測 dev
判準（事前寫死）：
  PA  ΛCDM d(k) 非定值（lo 與 hi 序列之標準差 ≥ 3 ℓ）
  PB  實測 dev−77 與 d_CAMB−77 相關（Pearson |r| ≥ 0.5）
  PC  以 d_CAMB 取代 77 後 RMS 改善 ≥ 2×（data−d_CAMB 之 RMS ≤ 0.5 × data−77 之 RMS）
  PD  d_CAMB 之平均落 [74, 78]
"""
import json
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
RAW = os.path.join(O20_DIR, "data", "raw")
B20 = os.path.join(RAW, "act_b20", "binning_20", "combined")
OUT = os.path.join(O20_DIR, "data")

ELL_E = {2: 688, 3: 991, 4: 1300, 5: 1610, 6: 1924, 7: 2238}
OFF = 77.0

print("=" * 100)
print("O20-R: RE20 —— ΛCDM 自身之 TE−EE 偏移 d(k) 係唔係常數？")
print("=" * 100)

# ── 1. CAMB ──
import camb

pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, mnu=0.06, omk=0, tau=0.0544)
pars.InitPower.set_params(As=2.1e-9, ns=0.9649)
pars.set_for_lmax(2500, lens_potential_accuracy=1)
res = camb.get_results(pars)
cl = res.get_cmb_power_spectra(pars, CMB_unit="muK")["total"]
print(f"  CAMB total 欄：TT / EE / BB / TE（shape {cl.shape}）；lmax = 2500")
lam = np.arange(cl.shape[0], dtype=float)
TT, EE, BB, TE = cl[:, 0], cl[:, 1], cl[:, 2], cl[:, 3]

# ── 2. 按 ACT b20 bin centres 分箱 ──
cent = []
for line in open(os.path.join(B20, "fg_subtracted_EE.dat")):
    if line.startswith("#") or not line.strip():
        continue
    p = line.split()
    if len(p) >= 3:
        cent.append(float(p[0]))
cent = np.array(cent)
dstep = float(np.median(np.diff(cent)))
print(f"  ACT DR6 b20 bin centres：n = {len(cent)}，Δℓ = {dstep:.0f}")


def bin_curve(curve, centres, width):
    out = np.full(len(centres), np.nan)
    lo = np.floor(centres - width / 2.0 + 0.5).astype(int)
    hi = np.floor(centres + width / 2.0).astype(int)
    for i, (a, b) in enumerate(zip(lo, hi)):
        a = max(a, 2)
        b = min(b, len(curve) - 1)
        if b > a:
            out[i] = curve[a:b + 1].mean()
    return out


EE_b = bin_curve(EE, cent, dstep)
TE_b = bin_curve(TE, cent, dstep)
ok = np.isfinite(EE_b) & np.isfinite(TE_b)
lx, EE_b, TE_b = cent[ok], EE_b[ok], TE_b[ok]


def fit5(x, y, target, kind=None):
    o = np.argsort(np.abs(x - target))[:5]
    if len(o) < 5:
        return None
    idx = np.sort(o)
    X, Y = x[idx], y[idx]
    xm = X.mean()
    A = np.vstack([np.ones_like(X), X - xm, (X - xm) ** 2]).T
    b, *_ = np.linalg.lstsq(A, Y, rcond=None)
    c = b[2]
    if abs(c) < 1e-14:
        return None
    if kind == "max" and c >= 0:
        return None
    if kind == "min" and c <= 0:
        return None
    v = xm - b[1] / (2 * c)
    if not (X[0] <= v <= X[-1]):
        return None
    return float(v), ("max" if c < 0 else "min")


print("\n" + "-" * 100)
print("ΛCDM（分箱後）之 EE 峰 與 TE 極值")
print("-" * 100)
print(f"  {'k':>2} {'ℓ_E(canon)':>11} {'EE峰(CAMB)':>11} {'TE lo':>9} {'TE hi':>9} {'d_lo':>8} {'d_hi':>8}")
dcamb_lo, dcamb_hi = {}, {}
for k, lE in ELL_E.items():
    e = fit5(lx, EE_b, lE, kind="max")
    lo = fit5(lx, TE_b, lE - OFF)
    hi = fit5(lx, TE_b, lE + OFF)
    if e is None or lo is None or hi is None:
        print(f"  {k:>2} {lE:>11}   （擬合拒收）")
        continue
    d_lo, d_hi = e[0] - lo[0], hi[0] - e[0]
    dcamb_lo[k], dcamb_hi[k] = d_lo, d_hi
    print(f"  {k:>2} {lE:>11} {e[0]:>11.2f} {lo[0]:>9.2f} {hi[0]:>9.2f} {d_lo:>8.2f} {d_hi:>8.2f}")

all_d = list(dcamb_lo.values()) + list(dcamb_hi.values())
print(f"\n  ΛCDM d(k)：n = {len(all_d)}；均值 {np.mean(all_d):.2f}；σ = {np.std(all_d, ddof=1):.2f}；"
      f"範圍 [{min(all_d):.2f}, {max(all_d):.2f}]")

# ── 3. 對照實測 dev（`27` 之 ACT b20，逐位置同 5 點拋物線）──
te = []
for line in open(os.path.join(B20, "fg_subtracted_TE.dat")):
    if line.startswith("#") or not line.strip():
        continue
    p = line.split()
    if len(p) >= 3:
        te.append((float(p[0]), float(p[1]), float(p[2])))
te = np.array(te)
tx, ty, ts = te[:, 0], te[:, 1], te[:, 2]


def vertex_w(x, y, s, target):
    o = np.argsort(np.abs(x - target))[:5]
    idx = np.sort(o)
    X, Y, S = x[idx], y[idx], s[idx]
    xm = X.mean()
    A = np.vstack([np.ones_like(X), X - xm, (X - xm) ** 2]).T
    W = np.diag(1.0 / S ** 2)
    cov = np.linalg.inv(A.T @ W @ A)
    b = cov @ (A.T @ W @ Y)
    if abs(b[2]) < 1e-12:
        return None
    v = xm - b[1] / (2 * b[2])
    if not (X[0] <= v <= X[-1]):
        return None
    J = np.array([0.0, -1.0 / (2 * b[2]), b[1] / (2 * b[2] ** 2)])
    return float(v), float(np.sqrt(max(float(J @ cov @ J), 0.0)))


print("\n" + "-" * 100)
print("實測（ACT b20 TE）vs 77 vs ΛCDM d(k)")
print("-" * 100)
print(f"  {'k':>2} {'側':>3} {'d_obs':>9} {'d_CAMB':>9} {'obs−77':>8} {'CAMB−77':>9} {'obs−CAMB':>9}")
rows = []
for k in ELL_E:
    for side, pred in (("lo", ELL_E[k] - OFF), ("hi", ELL_E[k] + OFF)):
        r = vertex_w(tx, ty, ts, pred)
        if r is None:
            continue
        v, sg = r
        d_obs = (ELL_E[k] - v) if side == "lo" else (v - ELL_E[k])
        dc = (dcamb_lo.get(k) if side == "lo" else dcamb_hi.get(k))
        if dc is None:
            continue
        rows.append((k, side, d_obs, dc, sg))
        print(f"  {k:>2} {side:>3} {d_obs:>9.2f} {dc:>9.2f} {d_obs - OFF:>+8.2f} "
              f"{dc - OFF:>+9.2f} {d_obs - dc:>+9.2f}")

o77 = np.array([r[2] - OFF for r in rows])
c77 = np.array([r[3] - OFF for r in rows])
diff = np.array([r[2] - r[3] for r in rows])
rms77 = float(np.sqrt(np.mean(o77 ** 2)))
rmsc = float(np.sqrt(np.mean(diff ** 2)))
r = float(np.corrcoef(o77, c77)[0, 1])
print(f"\n  n = {len(rows)}")
print(f"  RMS(obs − 77)   = {rms77:.2f}")
print(f"  RMS(obs − CAMB) = {rmsc:.2f}")
print(f"  Pearson r(obs−77, CAMB−77) = {r:+.3f}")
print(f"  平均 d_CAMB = {np.mean([r[3] for r in rows]):.2f}；平均 d_obs = {np.mean([r[2] for r in rows]):.2f}")

rr = {
    "PA ΛCDM d(k) 非定值（σ ≥ 3 ℓ）": float(np.std(all_d, ddof=1)) >= 3.0,
    "PB |r| ≥ 0.5（實測殘差與 ΛCDM 殘差相關）": abs(r) >= 0.5,
    "PC 以 d_CAMB 取代 77 後 RMS 改善 ≥ 2×": rmsc <= 0.5 * rms77,
    "PD 平均 d_CAMB 落 [74, 78]": 74.0 <= float(np.mean(all_d)) <= 78.0,
}
print("\n" + "=" * 100)
print("判詞（RE20）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
  ⟹ {'ΛCDM 自身之 d(k) 本身就係波浪（σ = %.2f）⟹ 常數 ±77 只係佢嘅粗略平均' % np.std(all_d, ddof=1) if rr['PA ΛCDM d(k) 非定值（σ ≥ 3 ℓ）'] else 'ΛCDM 之 d(k) 大致常數'}
  ⟹ {'實測殘差與 ΛCDM 殘差同向（r = %+.2f）⟹ RE19 之「波浪」有物理來源：ΛCDM 相位結構' % r if rr['PB |r| ≥ 0.5（實測殘差與 ΛCDM 殘差相關）'] else '兩者唔相關（r = %+.2f）⟹ 波浪另有來源' % r}
  ⟹ {'以 d_CAMB 取代 77：RMS %.2f → %.2f（改善 %.1f×）' % (rms77, rmsc, rms77 / rmsc) if rmsc > 0 else ''}
""")

out = dict(kind="re20_lcdm_dk",
           camb=dict(H0=67.36, ombh2=0.02237, omch2=0.12, tau=0.0544, ns=0.9649, As=2.1e-9, lmax=2500),
           bin_width=dstep,
           d_camb_lo={str(k): round(v, 2) for k, v in dcamb_lo.items()},
           d_camb_hi={str(k): round(v, 2) for k, v in dcamb_hi.items()},
           d_camb_mean=round(float(np.mean(all_d)), 3),
           d_camb_std=round(float(np.std(all_d, ddof=1)), 3),
           rows=[[r[0], r[1], round(r[2], 2), round(r[3], 2), round(r[4], 3)] for r in rows],
           rms_obs_minus_77=round(rms77, 3), rms_obs_minus_camb=round(rmsc, 3),
           pearson_r=round(r, 3), mean_d_obs=round(float(np.mean([r[2] for r in rows])), 3),
           checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "30_re20_lcdm_dk.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/30_re20_lcdm_dk.json")