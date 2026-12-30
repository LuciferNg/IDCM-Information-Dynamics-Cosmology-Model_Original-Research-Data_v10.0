#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/53: ★★ O13 續攻 — docs/03 §A.4 之口徑衝突 (第 31 輪, 2026-12-30)
================================================================
docs/03 §A.4 寫:
  IDCM: τ ∝ 1/E ⟹ Δt ∝ (1+z) ⟹ b = 1 EXACT ⟹ α = 0
  對照: 「ΛCDM 有效 b = 3 ⟹ α = +1 ⟹ D_L = D_A (1+z)²」
但 docs/09 已更正: O76 之「D_A」其實係 **comoving D_M** (唔係 angular-diameter d_A)。
本輪: 同一個 ΛCDM, 在兩個口徑下 α 各幾多? ⟹ 「機制唔同」是否只係口徑 artifact?
  (i)  D_A ≡ D_M (O76 口徑):      D_L = (1+z) D_M
  (ii) D_A ≡ d_A = D_M/(1+z):     D_L = (1+z)² d_A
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
print("O76/53 - O13: docs/03 §A.4 之口徑衝突 (第 31 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
def D_M(z):
    ell = np.log(1 + z) / math.log(4)
    return R * (1 - 4.0 ** (-ell)) * (ell + b_spec)

Z = np.array([0.01, 0.05, 0.3, 1.0, 2.33])
DM = D_M(Z); dA = DM / (1 + Z)

print("\n" + "=" * 78)
print("A. ΛCDM 之 D_L 在三種寫法下 (用 O76 自己之 D_M(z) 作 comoving 距離)")
print("=" * 78)
DL_lcdm = (1 + Z) ** 2 * dA          # 標準 ΛCDM: D_L = (1+z)² d_A
print("  ΛCDM: D_L = (1+z)² d_A = (1+z) D_M")
print("    z      d_A(Mpc)   D_M(Mpc)   D_L(Mpc)   D_L/((1+z)D_M)−1")
for i in range(len(Z)):
    rel = DL_lcdm[i] / ((1 + Z[i]) * DM[i]) - 1
    print(f"  {Z[i]:6.3f} {dA[i]:9.3f} {DM[i]:10.3f} {DL_lcdm[i]:10.3f}   {rel:+.2e}")
chk("A1  ΛCDM 之 D_L 恰等於 (1+z)·D_M (恒等式)",
    np.abs(DL_lcdm / ((1 + Z) * DM) - 1).max() < 1e-14,
    f"max 相對差 = {np.abs(DL_lcdm/((1+Z)*DM)-1).max():.2e}")

print("\n" + "=" * 78)
print("B. ★★★ 同一 ΛCDM, 兩個口徑下之 α (α 由 D_L = D_A (1+z)^{1+α} 定義)")
print("=" * 78)
# 口徑 (i): D_A ≡ D_M
e1 = np.log(DL_lcdm / DM) / np.log(1 + Z) - 1     # = α
# 口徑 (ii): D_A ≡ d_A
e2 = np.log(DL_lcdm / dA) / np.log(1 + Z) - 1
print("  口徑 (i)  D_A ≡ D_M (O76 更正後):")
print("     α =", np.array2string(e1, precision=6), " ⟹ b = 1+2α =", np.array2string(1 + 2 * e1, precision=6))
print("  口徑 (ii) D_A ≡ d_A (angular-diameter):")
print("     α =", np.array2string(e2, precision=6), " ⟹ b = 1+2α =", np.array2string(1 + 2 * e2, precision=6))
chk("B1  ★★★ 口徑 (i): ΛCDM 之 α = 0 (b = 1) —— 同 IDCM **完全一樣**",
    np.abs(e1).max() < 1e-12 and np.abs(1 + 2 * e1 - 1).max() < 1e-12,
    f"max|α| = {np.abs(e1).max():.2e}")
chk("B2  ★★★ 口徑 (ii): ΛCDM 之 α = +1 (b = 3) —— 即 docs/03 §A.4 所引之值",
    np.abs(e2 - 1).max() < 1e-12, f"max|α−1| = {np.abs(e2-1).max():.2e}")
note("★★ ⟹ docs/03 §A.4 之「ΛCDM b = 3 ⟹ α = +1」**只在 angular-diameter 口徑成立**")
note("   O76 自己 docs/09 已更正 D_A ≡ comoving D_M ⟹ 用同一口徑, ΛCDM 亦係 b=1, α=0")
note("   ⟹ 「IDCM 與 ΛCDM 之 α 分別由膨脹 vs 靜態決定」= **口徑 artifact, 唔係物理分別**")

print("\n" + "=" * 78)
print("C. ★★ IDCM 之 b 是否真的被 DES 測量所選? (兩個 sub-mechanism)")
print("=" * 78)
# 機制 B (IDCM 採用): 速率隨能量標尺 ⟹ b = 1 ⟹ α = 0
# 機制 A (另一可能: 只有能量損失, 到達率不變): b = 0 ⟹ α = −1/2
B_DES, SB_DES = 1.003, 0.0112
for lbl, b_mod in [('機制 B (b=1, IDCM 採用)', 1.0), ('機制 A (b=0, 純能量損失)', 0.0)]:
    pull = (B_DES - b_mod) / SB_DES
    print(f"  {lbl:28s}:  b = {b_mod:.2f}   DES 偏離 = {pull:+.1f}σ   α = {(b_mod-1)/2:+.1f}")
chk("C1  ★★ DES 排斥 b = 0 (機制 A) 於 >50σ ⟹ 在 IDCM 自身機制空間內選出 b = 1",
    (B_DES - 0) / SB_DES > 50, f"{(B_DES-0)/SB_DES:.1f}σ")
chk("C2  ★★ DES 同 b = 1 (機制 B) 相容於 <1σ",
    abs(B_DES - 1) / SB_DES < 1.0, f"{(B_DES-1)/SB_DES:+.2f}σ")

print("\n" + "=" * 78)
print("D. 判詞 —— O13 更正")
print("=" * 78)
print("  ★★★ 「機制唔同」經口徑更正後只剩一層意思:")
print("      (a) 兩模型之 **b = 1, α = 0, F(z), Etherington** 全部相同 ⟹ 無判別力 (第 30 輪 + 本輪)")
print("      (b) docs/03 §A.4 之「ΛCDM α = +1」係用 angular-diameter 口徑 ⟹ **同 docs/09 更正衝突** ⟹ 須撤回")
print("  ★★ 但 O13 唔係全空洞: DES 之 b 測量在 **IDCM 自身機制空間內**排除 b=0 變體 (90σ),")
print("      即 W-field 能量損失**必須同時改變時鐘速率** (τ ∝ 1/E) —— 呢點係真約束")
print("  ⟹ O13 收窄: 缺口唔再係『未機核』, 而係『τ ∝ 1/E 係輸入(input)而非導出』")
print("     —— 要由 W-field 動力學導出『時鐘速率 ∝ 1/能量』, 而唔係假設")

print("\n" + "=" * 78)
print(f"O76/53: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'alpha_LCDM_D_M_convention': float(np.abs(e1).max()),
       'alpha_LCDM_dA_convention': float(np.mean(e2)),
       'b_DES': [B_DES, SB_DES],
       'pull_b0': float((B_DES - 0) / SB_DES),
       'pull_b1': float((B_DES - 1) / SB_DES),
       'correction': 'docs/03 §A.4 之 ΛCDM α=+1 只在 angular-diameter 口徑成立; docs/09 更正後 (D_A≡D_M) ΛCDM 亦 α=0/b=1',
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '53_caliber_conflict.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/53_caliber_conflict.json")
sys.exit(1 if FAIL else 0)
