#!/usr/bin/env python3
"""
O20-R: RE20b —— **POST-HOC（後驗）** 加權版：實測 d_obs 追 ΛCDM 之 d_CAMB(k) 嗎？
=========================================================================================
`30_re20_lcdm_dk.py`（事前宣告、無權重）結果：PA ✅（ΛCDM d(k) σ = 10.81）、PB 🔴 r = +0.35、
PC 🔴 RMS 13.17 → 13.06、PD ✅（均值 74.59）。
無權重比較被 **σ = 12–25 嘅高 k hi 側點** 主導（k6hi σ 24.7、k7hi σ 19.3、k7lo σ 12.2）⟹ 判別力被淹沒。

本支屬 **POST-HOC**（見結果後才設計），只可作**路線判別**，不得當盲測命中。
加權（w = 1/σ²）重做，並同時報「只取 σ ≤ 5 之精確子集」之結果。
判準（本支宣告，標 POST-HOC）：
  QA 加權 χ²(d_obs − d_CAMB) < χ²(d_obs − 77)（χ² 改善 ≥ 2×）
  QB 加權 Pearson r ≥ 0.8
  QC 精確子集（σ ≤ 5）RMS：d_CAMB 版 ≤ 0.6 × 77 版
  QD 加權自由度加權殘差 χ²/dof（d_CAMB 版）≤ 3
"""
import json
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT = os.path.join(O20_DIR, "data")
PK30 = json.load(open(os.path.join(OUT, "30_re20_lcdm_dk.json")))


print("=" * 100)
print("O20-R: RE20b（POST-HOC 加權）—— 實測 d_obs 追 ΛCDM d_CAMB(k) 嗎？")
print("=" * 100)

rows = PK30["rows"]          # [k, side, d_obs, d_CAMB, sigma]
print(f"\n  數據：n = {len(rows)}（來自 `30` 之 ACT DR6 b20 TE 5 點擬合）")
print(f"  {'k':>2} {'側':>3} {'d_obs':>8} {'d_CAMB':>8} {'σ':>8} {'obs−77':>8} {'obs−CAMB':>9} {'z(CAMB)':>8}")
for k, side, do, dc, sg in rows:
    print(f"  {k:>2} {side:>3} {do:>8.2f} {dc:>8.2f} {sg:>8.3f} {do - 77:>+8.2f} {do - dc:>+9.2f} "
          f"{(do - dc) / sg:>+8.2f}")

d_obs = np.array([r[2] for r in rows], float)
d_cam = np.array([r[3] for r in rows], float)
sig = np.array([r[4] for r in rows], float)
w = 1.0 / sig ** 2

chi2_77 = float(np.sum(w * (d_obs - 77.0) ** 2))
chi2_cam = float(np.sum(w * (d_obs - d_cam) ** 2))
rw = float(np.corrcoef(d_obs, d_cam, ) [0, 1])
# 加權 Pearson
mw_o = float(np.sum(w * d_obs) / np.sum(w))
mw_c = float(np.sum(w * d_cam) / np.sum(w))
cov_w = float(np.sum(w * (d_obs - mw_o) * (d_cam - mw_c)) / np.sum(w))
var_o = float(np.sum(w * (d_obs - mw_o) ** 2) / np.sum(w))
var_c = float(np.sum(w * (d_cam - mw_c) ** 2) / np.sum(w))
r_w = cov_w / np.sqrt(var_o * var_c)

m5 = sig <= 5.0
rms77_sub = float(np.sqrt(np.mean((d_obs[m5] - 77.0) ** 2)))
rmscam_sub = float(np.sqrt(np.mean((d_obs[m5] - d_cam[m5]) ** 2)))

print("\n" + "-" * 100)
print("加權比較")
print("-" * 100)
print(f"  χ²(d_obs − 77)     = {chi2_77:.1f}  / n = {len(rows)} ⟹ χ²/dof = {chi2_77 / len(rows):.2f}")
print(f"  χ²(d_obs − d_CAMB) = {chi2_cam:.1f}  / n = {len(rows)} ⟹ χ²/dof = {chi2_cam / len(rows):.2f}")
print(f"  改善倍數 = {chi2_77 / chi2_cam:.2f}×")
print(f"  Pearson r（無權）= {rw:+.3f} ；r（加權）= {r_w:+.3f}")
print(f"  精確子集（σ ≤ 5，n = {int(m5.sum())}）：RMS(obs−77) = {rms77_sub:.2f}；RMS(obs−CAMB) = {rmscam_sub:.2f}"
      f"（改善 {rms77_sub / rmscam_sub:.2f}×）")

rr = {
    "QA 加權 χ² 改善 ≥ 2×": (chi2_77 / chi2_cam) >= 2.0,
    "QB 加權 r ≥ 0.8": r_w >= 0.8,
    "QC 精確子集 RMS 改善 ≥ 1.67×（CAMB 版 ≤ 0.6 × 77 版）": rmscam_sub <= 0.6 * rms77_sub,
    "QD 加權 χ²/dof（CAMB 版）≤ 3": (chi2_cam / len(rows)) <= 3.0,
}
print("\n" + "=" * 100)
print("判詞（RE20b，POST-HOC）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
  ⟹ {'實測 d_obs 追蹤 ΛCDM 之 d_CAMB(k)（加權 r = %+.2f）⟹ 「波浪」= ΛCDM 相位結構，唔係新物理' % r_w if rr['QB 加權 r ≥ 0.8'] else '加權相關仍不足（r = %+.2f）' % r_w}
  ⟹ {'χ² 改善 %.1f× ⟹ 常數 ±77 係 ΛCDM d(k) 之粗略平均（均值 74.59、σ 10.81）' % (chi2_77 / chi2_cam) if rr['QA 加權 χ² 改善 ≥ 2×'] else 'χ² 改善只有 %.2f×' % (chi2_77 / chi2_cam)}
  ⟹ canon 之 ℓ_TE = ℓ_E ± 77 屬【ΛCDM 平均值之四捨五入】，非獨立結構律
""")

out = dict(kind="re20b_weighted_posthoc", label="POST-HOC",
           n=len(rows), chi2_77=round(chi2_77, 2), chi2_camb=round(chi2_cam, 2),
           chi2_gain=round(chi2_77 / chi2_cam, 3),
           pearson_unweighted=round(rw, 3), pearson_weighted=round(r_w, 3),
           subset_sigma_le_5=dict(n=int(m5.sum()),
                                  rms_77=round(rms77_sub, 3),
                                  rms_camb=round(rmscam_sub, 3),
                                  gain=round(rms77_sub / rmscam_sub, 3)),
           delta_25=round(float(PK30["d_camb_std"]), 3),
           d_camb_mean=PK30["d_camb_mean"],
           checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "31_re20b_weighted.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/31_re20b_weighted.json")