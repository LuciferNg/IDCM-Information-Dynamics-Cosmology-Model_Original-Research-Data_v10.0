#!/usr/bin/env python3
"""
O20-R: RE17 —— ±77 vs ℓ_A/4 = 75.43 之判別：ACT DR6 binning_20 之 TE/EE 全局偏移
====================================================================================
背景：`17_re15_lattice_alignment.md` 得 ±77 之相位精度 δ̄ = 6.93，但 ±77 與 ℓ_A/4 = 75.43
      （差 1.57 = 2.0%）**分唔開**（當時資料 σ_ℓ ≈ 6.5）。新開 RE17。

本支做法（ACT DR6 binning_20，Δℓ = 21，combined fg-subtracted TE／EE，ℓ 593–8319）：
  1. 對每個預言位置（ℓ_E(k) ± 77，k = 2..7；k = 1 低於覆蓋）取最近 5 個 bin，
     加權二次擬合求頂點（sub-bin），得 σ_stat（雅可比傳播）
  2. **共享偏移** d：把 12 個極值之 (位置 − 預言) 以 1/σ² 加權平均 ⟹ d ± σ_d
     （等價於「單一共享偏移」之聯合擬合；每個極值之振幅／曲率自由）
  3. 另測 EE 峰之共享偏移 δ（6 峰，ℓ_E(k) 為預言）—— 檢查 canon 位置是否需整體移
  4. 判別：z(77) = (d − 77)/σ_d、z(75.43) = (d − 75.43)/σ_d
     另報 σ_tot（含 bin 量化底 21/√12 = 6.06）之保守版本
判準（事前寫死）：
  WA d 與 77 相容（|z| ≤ 3）
  WB d 與 75.43 相容（|z| ≤ 3）
  WC 可判別（兩者只有一個 |z| ≤ 2）⟺ 分辨力足夠
  WD EE 共享偏移 δ 與 0 相容（|z| ≤ 3）
"""
import json
import math
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
CB = os.path.join(O20_DIR, "data", "raw", "act_b20", "binning_20", "combined")
OUT = os.path.join(O20_DIR, "data")

ELL_E = {1: 395, 2: 688, 3: 991, 4: 1300, 5: 1610, 6: 1924, 7: 2238}
OFF77, OFF_A4 = 77.0, 75.43

print("=" * 100)
print("O20-R: RE17 —— ±77 vs ℓ_A/4 = 75.43（ACT DR6 binning_20 共享偏移）")
print("=" * 100)


def load(name):
    dat = []
    for line in open(os.path.join(CB, name)):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        if len(p) >= 3:
            dat.append((float(p[0]), float(p[1]), float(p[2])))
    a = np.array(dat)
    return a[:, 0], a[:, 1], a[:, 2]


def vertex5(x, y, s, target, kind=None):
    """取最接近 target 之 5 個 bin，加權二次；回傳 vertex, sigma_stat, sigma_q, cur"""
    o = np.argsort(np.abs(x - target))
    if len(o) < 5 or abs(x[o[4]] - target) > 3.2 * float(np.median(np.diff(x))):
        return None
    idx = np.sort(o[:5])
    X, Y, S = x[idx], y[idx], s[idx]
    xm = X.mean()
    A = np.vstack([np.ones_like(X), X - xm, (X - xm) ** 2]).T
    W = np.diag(1.0 / S ** 2)
    try:
        cov = np.linalg.inv(A.T @ W @ A)
    except np.linalg.LinAlgError:
        return None
    b = cov @ (A.T @ W @ Y)
    c = b[2]
    if kind == "max" and c >= 0:
        return None
    if kind == "min" and c <= 0:
        return None
    if kind is None and abs(c) < 1e-12:
        return None
    lv = xm - b[1] / (2 * c)
    if not (X[0] <= lv <= X[-1]):
        return None
    J = np.array([0.0, -1.0 / (2 * c), b[1] / (2 * c ** 2)])
    sig = float(np.sqrt(max(float(J @ cov @ J), 0.0)))
    dl = float(np.mean(np.diff(X)))
    return dict(v=float(lv), sig=sig, sigq=dl / np.sqrt(12.0),
                kind=("max" if c < 0 else "min"), cur=float(c))


# ── TE：12 個預言位置（ℓ_E ± 77，k = 2..7）──
t_x, t_y, t_s = load("fg_subtracted_TE.dat")
te_rows = []
print(f"\nTE（ACT DR6 combined，n = {len(t_x)}，Δℓ = {np.median(np.diff(t_x)):.0f}）")
print(f"  {'k':>2} {'側':>3} {'預言':>7} {'頂點':>9} {'σ_stat':>7} {'σ_q':>6} {'dev':>7} {'dev/σ':>7}")
print("  " + "-" * 62)
for k in range(2, 8):
    for side, pred in (("lo", ELL_E[k] - OFF77), ("hi", ELL_E[k] + OFF77)):
        r = vertex5(t_x, t_y, t_s, pred)
        if r is None:
            print(f"  {k:>2} {side:>3} {pred:>7.0f}   （擬合拒收）")
            continue
        dev = r["v"] - pred
        te_rows.append(dict(k=k, side=side, pred=pred, vertex=round(r["v"], 2),
                            sig=round(r["sig"], 3), sigq=round(r["sigq"], 2),
                            dev=round(dev, 2), z=round(dev / r["sig"], 2), kind=r["kind"]))
        print(f"  {k:>2} {side:>3} {pred:>7.0f} {r['v']:>9.2f} {r['sig']:>7.3f} {r['sigq']:>6.2f} "
              f"{dev:>+7.2f} {dev / r['sig']:>+7.2f}")

# ── 共享偏移 d：以 (ℓ_E∓d) 之形式重寫 —— lo: d = ℓ_E − v；hi: d = v − ℓ_E ──
num = den = 0.0
vals = []
for r in te_rows:
    d = (ELL_E[r["k"]] - r["vertex"]) if r["side"] == "lo" else (r["vertex"] - ELL_E[r["k"]])
    w = 1.0 / r["sig"] ** 2
    num += d * w
    den += w
    vals.append(d)
d_stat = num / den
sd_stat = 1.0 / math.sqrt(den)
# 保守版：σ_tot = hypot(σ_stat, σ_q)
num2 = den2 = 0.0
for r in te_rows:
    d = (ELL_E[r["k"]] - r["vertex"]) if r["side"] == "lo" else (r["vertex"] - ELL_E[r["k"]])
    s = math.hypot(r["sig"], r["sigq"])
    num2 += d / s ** 2
    den2 += 1.0 / s ** 2
d_tot = num2 / den2
sd_tot = 1.0 / math.sqrt(den2)

# ── 常數偏移模型之 χ²（若散度超噪，σ_d 需 inflated）──
chi2_c = 0.0
for r in te_rows:
    d = (ELL_E[r["k"]] - r["vertex"]) if r["side"] == "lo" else (r["vertex"] - ELL_E[r["k"]])
    chi2_c += ((d - d_stat) / r["sig"]) ** 2
dof_c = len(te_rows) - 1
scale = math.sqrt(chi2_c / dof_c) if dof_c > 0 else 1.0
sd_inf = sd_stat * max(scale, 1.0)

print("\n" + "-" * 100)
print("共享偏移 d（12 個 TE 極值；1/σ² 加權平均 ＝ 單一共享偏移之聯合擬合）")
print("-" * 100)
print(f"  常數模型 χ² = {chi2_c:.2f} / dof {dof_c} = {chi2_c / dof_c:.2f}"
      f" ⟹ 需 inflate ×{max(scale, 1.0):.2f}（散度超噪 ⟹ 常數偏移模型只近似）")
print(f"  ⟹ σ_d(inflated) = {sd_inf:.3f}")
print(f"  逐點 d = {[round(x, 2) for x in vals]}")
print(f"  統計誤差版：d = {d_stat:.3f} ± {sd_stat:.3f}")
print(f"  保守版（含 Δℓ/√12）：d = {d_tot:.3f} ± {sd_tot:.3f}")
for lbl, d_, s_ in (("統計", d_stat, sd_stat), ("inflated", d_stat, sd_inf), ("保守", d_tot, sd_tot)):
    print(f"  [{lbl}] z(77) = {(d_ - OFF77) / s_:+6.2f}σ ；z(75.43) = {(d_ - OFF_A4) / s_:+6.2f}σ")

# ── EE 共享偏移 δ（canon 位置是否需整體移）──
e_x, e_y, e_s = load("fg_subtracted_EE.dat")
ee_rows = []
for k in range(2, 8):
    r = vertex5(e_x, e_y, e_s, ELL_E[k], kind="max")
    if r is None:
        continue
    ee_rows.append(dict(k=k, pred=ELL_E[k], vertex=round(r["v"], 2),
                        sig=round(r["sig"], 3), dev=round(r["v"] - ELL_E[k], 2)))
num3 = sum((r["dev"]) / r["sig"] ** 2 for r in ee_rows)
den3 = sum(1.0 / r["sig"] ** 2 for r in ee_rows)
delta = num3 / den3
sdelta = 1.0 / math.sqrt(den3)
print("\n" + "-" * 100)
print("EE 共享偏移 δ（6 峰，σ_stat 權重）")
print("-" * 100)
print(f"  逐峰 dev = {[r['dev'] for r in ee_rows]}")
print(f"  δ = {delta:+.3f} ± {sdelta:.3f} ⟹ z(0) = {delta / sdelta:+.2f}σ")

# ── 判詞 ──
z77, za4 = (d_stat - OFF77) / sd_stat, (d_stat - OFF_A4) / sd_stat
rr = {
    "WA d 與 77 相容（統計版 |z| ≤ 3）": abs(z77) <= 3.0,
    "WB d 與 75.43 相容（統計版 |z| ≤ 3）": abs(za4) <= 3.0,
    "WC 可判別（兩者只有一個 |z| ≤ 2）": (abs(z77) <= 2) != (abs(za4) <= 2),
    "WD EE 共享偏移 δ 與 0 相容（|z| ≤ 3）": abs(delta / sdelta) <= 3.0,
}
print("\n" + "=" * 100)
print("判詞（RE17）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
  d（統計）= {d_stat:.3f} ± {sd_stat:.3f}
   z(77) = {z77:+.2f}σ ；z(75.43) = {za4:+.2f}σ
  d（保守）= {d_tot:.3f} ± {sd_tot:.3f}
   z(77) = {(d_tot - OFF77) / sd_tot:+.2f}σ ；z(75.43) = {(d_tot - OFF_A4) / sd_tot:+.2f}σ
  EE 共享偏移 δ = {delta:+.3f} ± {sdelta:.3f}（z = {delta / sdelta:+.2f}σ）⟹ {'canon 位置無需整體移' if abs(delta / sdelta) <= 3 else 'canon 需整體修'}
  inflated 版：z(77) = {(d_stat - OFF77) / sd_inf:+.2f}σ ；z(75.43) = {(d_stat - OFF_A4) / sd_inf:+.2f}σ
  ⟹ {'**已判別**：'+('77 較優' if abs(z77) < abs(za4) else '75.43 較優') if rr['WC 可判別（兩者只有一個 |z| ≤ 2）'] else '**仍未判別**（三者皆相容）⟹ RE17 維持 🟡；要判別 1.57 之差需 σ_d ≲ 0.4（現 0.70 統計／0.98 inflated）'}
""")

out = dict(kind="re17_offset_discrimination", data="ACT DR6 binning_20 combined (fg-subtracted)",
           n_te_extrema=len(te_rows), te_extrema=te_rows,
           d_stat=round(d_stat, 3), sd_stat=round(sd_stat, 3),
           chi2_const=round(chi2_c, 2), dof_const=dof_c,
           chi2_const_over_dof=round(chi2_c / dof_c, 2), sigma_inflate=round(max(scale, 1.0), 3),
           sd_inflated=round(sd_inf, 3),
           z77_inflated=round((d_stat - OFF77) / sd_inf, 2),
           z_a4_inflated=round((d_stat - OFF_A4) / sd_inf, 2),
           d_cons=round(d_tot, 3), sd_cons=round(sd_tot, 3),
           z77_stat=round(z77, 2), z_a4_stat=round(za4, 2),
           z77_cons=round((d_tot - OFF77) / sd_tot, 2),
           z_a4_cons=round((d_tot - OFF_A4) / sd_tot, 2),
           ee_rows=ee_rows, delta_ee=round(delta, 3), sdelta_ee=round(sdelta, 3),
           off77=OFF77, off_ellA4=OFF_A4,
           checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "27_re17_offset.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/27_re17_offset.json")