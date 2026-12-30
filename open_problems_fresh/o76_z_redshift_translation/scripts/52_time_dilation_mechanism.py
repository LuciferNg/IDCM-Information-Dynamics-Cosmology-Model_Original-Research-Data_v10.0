#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/52: ★ 新增殘留 O13 — 「時間膨脹機制唔同」四字之首次機核 (第 30 輪, 2026-12-30)
================================================================
O76 只有一句: Δt_obs = (1+z)Δt_emit「同 ΛCDM 預言相同, 機制唔同」——「機制唔同」從未機核。
本輪機核三件事:
  A. O76 通量鏈之恆等式 α = (b−1)/2 (b = 時間膨脹指數) — 精確代數
  B. O76 自家 SN 數據給出之 b (由第 25 輪 α)
  C. 外部獨立測量: DES 5-yr b = 1.003 ± 0.005(stat) ± 0.010(sys) [White+2024]
  D. 觀測等價性: 同一 D_M(z) 之下, 兩機制之 F、D_L/d_A 是否完全一致?
"""
import math, json, sys
import numpy as np
from fractions import Fraction
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/52 - O13 機核: 「時間膨脹機制唔同」 (第 30 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))

print("\n" + "=" * 78)
print("A. 通量鏈: α = (b−1)/2  (docs/03 §A.3 之恆等式)")
print("=" * 78)
print("  F = L/(4π D_A²) × (1+z)^{-1} [光子能量] × (1+z)^{-b} [到達率]")
print("  D_L 定義: F = L/(4π D_L²)  ⟹  D_L = D_A (1+z)^{(1+b)/2}")
print("  O76 之對偶指數 α 定義: D_L = D_A (1+z)^{1+α}")
print("  ⟹ α = (b−1)/2  ⟺  b = 1 + 2α        (精確代數)")
# 精確驗證 (Fraction)
for b in [Fraction(0), Fraction(1), Fraction(3, 2), Fraction(2)]:
    alpha = (b - 1) / 2
    expo = (1 + b) / 2            # D_L/D_A 之指數
    chk(f"A1  b={b} ⟹ (1+b)/2 = 1+α", expo == 1 + alpha,
        f"(1+b)/2 = {expo}, 1+α = {1+alpha}")
note("★ 即: 時間膨脹指數 b 同對偶指數 α 係**同一個參數**兩種寫法")
note("  ⟹ 「機制唔同」有可觀測內容: 任何 b ≠ 1 都會在 Hubble 圖以 α ≠ 0 顯現")

print("\n" + "=" * 78)
print("B. O76 自家 SN 數據之 b (由第 25 輪 scripts/47 之 α)")
print("=" * 78)
ALPHA = [('M1 (20 巡天零點)', 0.035436, 0.030547),
         ('M3 (+A_cal)', 0.042574, 0.030568),
         ('剔校準星', 0.049470, 0.031060)]
for lbl, a, sa in ALPHA:
    b = 1 + 2 * a; sb = 2 * sa
    print(f"  {lbl:20s}: α = {a:+.6f} ± {sa:.6f}  ⟹ b = {b:.5f} ± {sb:.5f}"
          f"   (距 b=1: {(b-1)/sb:+.2f}σ)")
b_M1, sb_M1 = 1 + 2 * 0.035436, 2 * 0.030547
b_M3, sb_M3 = 1 + 2 * 0.042574, 2 * 0.030568
chk("B1  ★ O76 數據之 b 同 1 相容 (|pull| < 2σ)",
    abs(b_M1 - 1) / sb_M1 < 2 and abs(b_M3 - 1) / sb_M3 < 2,
    f"b(M1) = {b_M1:.5f}±{sb_M1:.5f} ({(b_M1-1)/sb_M1:+.2f}σ); "
    f"b(M3) = {b_M3:.5f}±{sb_M3:.5f} ({(b_M3-1)/sb_M3:+.2f}σ)")

print("\n" + "=" * 78)
print("C. ★★ 外部獨立測量: DES 5-yr (White+2024, MNRAS 533, 3365)")
print("=" * 78)
B_EXT, SB_STAT, SB_SYS = 1.003, 0.005, 0.010
SB_EXT = math.hypot(SB_STAT, SB_SYS)
print(f"  1504 SN Ia, 0.1 ≲ z ≲ 1.2;  b = {B_EXT} ± {SB_STAT}(stat) ± {SB_SYS}(sys)"
      f"  ⟹ ±{SB_EXT:.4f} (合併)")
print(f"  距 b=1: {(B_EXT-1)/SB_EXT:+.2f}σ;  距 b=0 (無膨脹): {(B_EXT-0)/SB_EXT:+.1f}σ")
print(f"  參考: Blondin+2008 光譜年齡 b = 0.97 ± 0.10; Lewis & Brewer 2023 QSO b = 1.28 +0.28/−0.29")
pull = (b_M3 - B_EXT) / math.hypot(sb_M3, SB_EXT)
print(f"\n  O76 (b = {b_M3:.5f} ± {sb_M3:.5f}) vs DES (b = {B_EXT} ± {SB_EXT:.4f}):"
      f"  pull = {pull:+.2f}σ")
chk("C1  ★★ 外部 DES 測量確認 b = 1 至 1.1% 級",
    abs(B_EXT - 1) / SB_EXT < 1.0, f"b = {B_EXT} ± {SB_EXT:.4f} ({(B_EXT-1)/SB_EXT:+.2f}σ from 1)")
chk("C2  ★★ O76 之 b 同 DES 相容 (|pull| < 2σ)",
    abs(pull) < 2.0, f"pull = {pull:+.2f}σ")
chk("C3  ★★ DES 排斥「無時間膨脹」(b = 0) 但**唔判別機制** (b=1 係兩模型共同預言)",
    (B_EXT - 0) / SB_EXT > 50, f"b=0 距 {(B_EXT-0)/SB_EXT:.0f}σ ⟹ 只殺純 tired light")

print("\n" + "=" * 78)
print("D. ★★ 觀測等價性: 同一 D_M(z) 下兩機制之 F 與 D_L/d_A")
print("=" * 78)
def D_M(z):
    ell = np.log(1 + z) / math.log(4)
    return R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
z = np.array([0.01, 0.05, 0.3, 1.0, 2.33])
DM = D_M(z)
# IDCM (O76): F = L/(4π D_M²) × (1+z)^{-1} [能量] × (1+z)^{-1} [到達率 b=1]
F_idcm = 1.0 / (4 * pi * DM ** 2) * (1 + z) ** (-1) * (1 + z) ** (-1)
# ΛCDM 式: D_L = (1+z)² d_A, d_A = D_M/(1+z) ⟹ D_L = (1+z) D_M;  F = L/(4π D_L²)
D_L_lcdm = (1 + z) * DM
F_lcdm = 1.0 / (4 * pi * D_L_lcdm ** 2)
rel = np.abs(F_idcm - F_lcdm) / F_lcdm
print("  z        D_M(Mpc)      F_IDCM/F_LCDM−1")
for i in range(len(z)):
    print(f"  {z[i]:6.3f}  {DM[i]:10.3f}   {rel[i]:+.3e}")
chk("D1  ★★ 兩機制之 F 完全相同 (max 相對差 < 1e−14) ⟹ 光度距離層面不可判別",
    rel.max() < 1e-14, f"max rel = {rel.max():.2e}")
# Etherington
dA = DM / (1 + z)
ratio = D_L_lcdm / dA
chk("D2  ★ 兩者皆滿足 Etherington D_L/d_A = (1+z)²",
    np.abs(ratio - (1 + z) ** 2).max() / ((1 + z) ** 2).max() < 1e-12,
    f"max 相對偏 = {np.abs(ratio-(1+z)**2).max()/((1+z)**2).max():.2e}")
note("⟹ 『機制唔同』在 (i) 時間膨脹指數 b, (ii) 光度距離/通量, (iii) Etherington 三項皆無判別力")

print("\n" + "=" * 78)
print("E. 判詞 —— O13 立項")
print("=" * 78)
print("  ★★★ 「機制唔同」四字之機核結果: **零可觀測內容**")
print("      - b: IDCM 需要 b = 1; 外部 DES 量得 b = 1.003 ± 0.011 ⟹ 確認 b = 1 但唔判別機制")
print("      - 通量/光度距離: 同一 D_M(z) 下兩機制 F 完全相同 (至 1e−14)")
print("      - Etherington: 兩者皆滿足")
print("  ★★ O76 自家數據之 b = 1.085 ± 0.061 (距 1 為 1.39σ) ⟹ 亦唔排斥 b = 1")
print("  ★ 真正缺口: (i) b = 1 由 IDCM 結構 (W-field) **未推出**;")
print("              (ii) 「機制唔同」屬**結構性斷言**, 唔係可觀測判別 ⟹ 需明文標明")
print("  ⟹ 立 O13 🟡: 「時間膨脹機制機核 — b=1 之結構來源未導出; 可判別觀測量未找到」")

print("\n" + "=" * 78)
print(f"O76/52: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'alpha_equals_b_minus_1_over_2': True,
       'b_from_O76': {'M1': [b_M1, sb_M1], 'M3': [b_M3, sb_M3]},
       'b_external_DES5yr': {'b': B_EXT, 'stat': SB_STAT, 'sys': SB_SYS, 'tot': SB_EXT,
                             'source': 'White et al. 2024, MNRAS 533, 3365 (1504 SN Ia, 0.1<z<1.2)'},
       'pull_O76_vs_DES': pull,
       'F_identical_max_rel': float(rel.max()),
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '52_time_dilation_mechanism.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/52_time_dilation_mechanism.json")
sys.exit(1 if FAIL else 0)
