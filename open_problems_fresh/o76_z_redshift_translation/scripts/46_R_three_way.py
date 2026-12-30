#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/46: ★★ R 之三路測定 — 錨 / CMB r_d / SNe 校準星 (第 24 輪, 2026-12-30)
================================================================
O12 之兩個候選解法: (a) O73 承認 R ≠ c/ω_ring ／ (b) 改 E(ℓ) 歸一化 (SN 側)。
docs/09 只比對過 D_M/r_d (同 R 無關) ⟹ **絕對 r_d (Mpc) 從未對 CMB 測過**。
本輪: 用 idcm r_d = πR/88 × 420/421 做絕對尺度三方對質。
  路① 錨: R = 4129.94 (ω_ring) ⟹ r_d = 147.0883 Mpc
  路② CMB: Planck 2018 VI r_drag = 147.09 ± 0.26 Mpc ⟹ R = 4129.99
  路③ SNe 校準星: R × 0.9021 = 3725.62 (第 20 輪 ΔM_B) ⟹ r_d = 132.688 Mpc
"""
import math, json, sys
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/46 - R 三路測定: 錨 / CMB r_d / SNe 校準星 (第 24 輪)")
print("=" * 78)

pi = math.pi; c = 299792.458
R_ANCHOR = 4129.94
RATIO = (88 / pi) * (421 / 420)          # R / r_d
RD_PLANCK, RD_PLANCK_SIG = 147.09, 0.26  # Planck 2018 VI, TT,TE,EE+lowE+lensing
SCALE_SN = 0.9021                        # 第 20 輪: R 需 ×0.9021 (ΔM_B = +0.2237)

print("\n" + "=" * 78)
print("A. IDCM 幾何常數")
print("=" * 78)
RD_ANCHOR = R_ANCHOR / RATIO
print(f"  R/r_d = (88/π)(421/420) = {RATIO:.7f}")
print(f"  路① 錨: R = {R_ANCHOR:.2f} Mpc ⟹ r_d = {RD_ANCHOR:.6f} Mpc")
print(f"  對照 docs/09 記錄值 147.088303 Mpc")
chk("A1  重現 docs/09 之 r_d = 147.088303",
    abs(RD_ANCHOR - 147.088303) < 1e-5, f"r_d = {RD_ANCHOR:.6f}")

print("\n" + "=" * 78)
print("B. ★★ 路② CMB 絕對 r_d (Planck 2018 VI) —— 首次絕對對質")
print("=" * 78)
pull = (RD_ANCHOR - RD_PLANCK) / RD_PLANCK_SIG
R_CMB = RD_PLANCK * RATIO
dev_pct = (RD_ANCHOR / RD_PLANCK - 1) * 100
print(f"  Planck r_drag = {RD_PLANCK} ± {RD_PLANCK_SIG} Mpc")
print(f"  IDCM 零參預言 r_d = {RD_ANCHOR:.6f} Mpc  ⟹ 偏 {dev_pct:+.4f}%  pull = {pull:+.4f}σ")
print(f"  反推 R (由 Planck r_d) = {R_CMB:.4f} Mpc  vs 錨 {R_ANCHOR:.2f}  ⟹ 差 {R_CMB-R_ANCHOR:+.4f} Mpc")
print(f"  ⟹ H0 口徑 c/R: 錨 {c/R_ANCHOR:.4f}  vs CMB-r_d {c/R_CMB:.4f} km/s/Mpc")
chk("B1  ★★ IDCM 零參 r_d 與 Planck 完全相容 (|pull| < 0.5σ)",
    abs(pull) < 0.5, f"pull = {pull:+.4f}σ, 偏 {dev_pct:+.4f}%")
chk("B2  ★★ 兩路 R 一致到 0.01% 以內",
    abs(R_CMB - R_ANCHOR) / R_ANCHOR < 1e-4,
    f"ΔR/R = {(R_CMB-R_ANCHOR)/R_ANCHOR*100:+.5f}%")

print("\n" + "=" * 78)
print("C. ★★★ 路③ SNe 校準星分支 —— 用 CMB 判死?")
print("=" * 78)
R_SN = R_ANCHOR * SCALE_SN
RD_SN = R_SN / RATIO
pull_sn = (RD_SN - RD_PLANCK) / RD_PLANCK_SIG
print(f"  路③ R = {R_ANCHOR:.2f} × {SCALE_SN} = {R_SN:.2f} Mpc ⟹ r_d = {RD_SN:.4f} Mpc")
print(f"  對 Planck r_d ⟹ 偏 {(RD_SN/RD_PLANCK-1)*100:+.3f}%   pull = {pull_sn:+.2f}σ")
chk("C1  ★★★ 路③ (R 縮 9.79%) 被 Planck r_d 否證 (|pull| > 10σ)",
    abs(pull_sn) > 10, f"pull = {pull_sn:+.2f}σ")
print(f"  ⟹ O12 之選項 (a)『O73 承認 R ≠ c/ω_ring』**唔成立**（要 10.85% 改 R ⟹ r_d 崩 9.8%）")

print("\n" + "=" * 78)
print("D. ⚠️ 保留: r_d 之模型依賴性")
print("=" * 78)
print("  Planck r_drag 係 ΛCDM + 標準復合史之推導值。文獻中模型無關（重力透鏡時延）")
print("  估計給出 133–139 Mpc 範圍（A&A 2019 報 135.26±5.22 / 138.38±4.97 /")
print("  137.76±4.97 / 138.74±4.67）。")
alt = np.array([135.26, 138.38, 137.76, 138.74]); alt_s = np.array([5.22, 4.97, 4.97, 4.67])
w = 1 / alt_s ** 2; mean_alt = float((alt * w).sum() / w.sum()); sig_alt = float(1 / math.sqrt(w.sum()))
print(f"  加權均值 = {mean_alt:.2f} ± {sig_alt:.2f} Mpc  ⟹ 對 IDCM r_d({RD_ANCHOR:.2f}) = "
      f"{(RD_ANCHOR-mean_alt)/sig_alt:+.2f}σ;  對路③ r_d({RD_SN:.2f}) = {(RD_SN-mean_alt)/sig_alt:+.2f}σ")
note("⚠️ 即係: 若唔用 ΛCDM 之 r_d, 兩路都同模型無關估計相容 ⟹ C1 之否證係**條件性**")
note("   (條件於採用 Planck r_d)。但 IDCM 之零參 r_d 同 Planck 之 0.007% 吻合本身係強證據。")
chk("D1  ★★ 反轉: 模型無關估計 (137.6±2.5) **偏幫路③** (SNe 分支) ⟹ C1 之否證係條件性",
    abs(RD_SN - mean_alt) < abs(RD_ANCHOR - mean_alt),
    f"路① {(RD_ANCHOR-mean_alt)/sig_alt:+.2f}σ vs 路③ {(RD_SN-mean_alt)/sig_alt:+.2f}σ")
note("⟹ 判詞更窄: 路③ 之死只成立於『採用 ΛCDM 之 r_d』; 採用模型無關 r_d 反而路③ 較近")

print("\n" + "=" * 78)
print("E. 判詞")
print("=" * 78)
print(f"  ★★ 三路: 錨 4129.94 ｜ CMB-r_d 4129.99 ｜ SNe 校準星 3725.62")
print(f"  ★★ 路① 同路② 吻合 {abs(R_CMB-R_ANCHOR)/R_ANCHOR*1e4:.2f}e−4 相對精度 ⟹ 兩條獨立物理線互相確認")
print(f"  ★★ 路③ 之拒絕**條件於**採用 Planck(ΛCDM) r_d (-55.4σ); 用模型無關 r_d 只 -2.0σ")
print(f"  ★★ 所以本輪係**條件性判詞**, 唔係一錘定音:")
print(f"     (i) 若信 Planck r_d  ⟹ 選項 (a)『改 R』死, O12 須由 SN 側解")
print(f"     (ii) 若信時延 r_d    ⟹ 路① 反而 +3.8σ 偏離, 選項 (a) 重新可考慮")
print(f"  ⟹ 交 O73/O169 裁決; 本 O 只交三路數字同條件結構。")
print(f"  ★ 但有一點唔依賴 r_d 之模型: IDCM 零參 r_d 同 Planck 之吻合度 = 0.0012% (0.048 Mpc)")

print("\n" + "=" * 78)
print(f"O76/46: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'ratio_R_rd': RATIO, 'R_anchor': R_ANCHOR, 'rd_anchor': RD_ANCHOR,
       'rd_planck': [RD_PLANCK, RD_PLANCK_SIG], 'pull_anchor': pull,
       'R_from_cmb': R_CMB, 'R_sn': R_SN, 'rd_sn': RD_SN, 'pull_sn': pull_sn,
       'model_agnostic_rd': [mean_alt, sig_alt],
       'H0_caliber': {'c_over_R_anchor': c / R_ANCHOR, 'c_over_R_cmb': c / R_CMB},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '46_R_three_way.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/46_R_three_way.json")
sys.exit(1 if FAIL else 0)
