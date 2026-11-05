#!/usr/bin/env python3
"""
100 — 為何 N=60 下不能出 5σ：可計算之答辯材料
=================================================
回應「用貝葉斯強先驗／組合精確 p／正交特徵融合可在 N=60 硬造 5σ」之主張。
本檔只做計算，不引用任何未經 P4 實測之數字。

產出:
  T1 貝葉斯因子下界（Sellke–Bayarri–Berger）vs z
  T2 BF = 10^6 所需之先驗寬度 L/σ
  T3 5σ 所需節點數 / 信號增幅
  T4 正交化上限：實測相關矩陣 → 聯合 z vs 單獨 z
  T5 定向自由度：300 平面掃描之 LEE 校正
輸出: data/why_no_5sigma.txt
"""
import math, os
import numpy as np
from scipy.stats import norm, chi2

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
L = []


def p_hat(s):
    L.append(s); print(s)


p_hat("# 100 — 為何 N=60 下不能出 5σ（可計算答辯）\n")

# ---------- T1 BF 下界 ----------
p_hat("## T1 貝葉斯因子下界 BF_min(p) = −1/(e·p·ln p)（Sellke–Bayarri–Berger 2001）\n")
p_hat("| z | 單尾 p | BF_min | Jeffreys |")
p_hat("|--:|--:|--:|:--|")


def jeffreys(bf):
    if bf < 1: return "支持 H0"
    if bf < 3.2: return "不值一提"
    if bf < 10: return "弱"
    if bf < 30: return "強"
    if bf < 100: return "很強"
    return "決定性"


T1 = []
for z in [1.08, 1.49, 1.84, 2.39, 2.75, 3.0, 3.61, 4.0, 5.0]:
    p = 1-norm.cdf(z)
    bf = -1/(math.e*p*math.log(p)) if p < 1/math.e else float("nan")
    T1.append((z, p, bf))
    p_hat(f"| {z:.2f} | {p:.2e} | {bf:.2f} | {jeffreys(bf)} |")
p_hat("")

# ---------- T2 L/σ ----------
p_hat("\n## T2 BF = 10^6 所需先驗寬度（z = 1.84）\n")
p_hat("BF ≈ (L/σ)·exp(−z²/2)/√(2π)\n")
p_hat("| L/σ | BF |")
p_hat("|--:|--:|")
z0 = 1.84
T2 = []
for lr in [1, 10, 100, 1e3, 1e4, 1e6]:
    bf = lr*math.exp(-z0*z0/2)/math.sqrt(2*math.pi)
    T2.append((lr, bf))
    p_hat(f"| {lr:.0e} | {bf:.3e} |")
need_L = 1e6*math.sqrt(2*math.pi)/math.exp(-z0*z0/2)
p_hat(f"\n⟹ 需 L/σ ≈ **{need_L:.2e}** —— 先驗寬度為測量誤差之一億倍，等同無先驗。\n")

# ---------- T3 節點數 ----------
p_hat("\n## T3 5σ 所需樣本 / 信號\n")
p_hat("| 現況 | 值 |")
p_hat("|:--|--:|")
T3 = []
for z_now, n_now in [(1.84, 60), (2.39, 46)]:
    need = n_now*(5/z_now)**2
    amp = 5/z_now
    T3.append((z_now, n_now, need, amp))
    p_hat(f"| z={z_now} @ N={n_now} ⟹ 5σ 需 N | {need:.0f}（×{need/n_now:.1f}）|")
    p_hat(f"| 同上 ⟹ 或信號增幅 | ×{amp:.2f} |")
p_hat("\n群論鎖死 N=60 ⟹ 樣本路線不可行；只剩信號增幅（需新儀器）。\n")

# ---------- T4 正交化上限 ----------
p_hat("\n## T4 正交化上限（P4 實測，docs/63）\n")
r2 = 0.451      # S7 vs SFD_pent（docs/63 實測）
z1, z3 = 1.84, 1.49
z_mid = 0.83
# 有向合併（IDCM **預先**指定方向）：z_c = Σz / √(k + 2Σr)
z_dir_corr = (z1+z3)/math.sqrt(2+2*r2)
z_dir_indep = (z1+z_mid)/math.sqrt(2)
# 無向 2D（不假設方向，chi²）
dM2_corr = (z1**2 - 2*r2*z1*z3 + z3**2)/(1-r2**2)
z_und_corr = float(np.sqrt(chi2.isf(chi2.sf(dM2_corr, 2), 1)))
p_hat("| 組合 | r | 無向 2D | 有向（預先指定方向）|")
p_hat("|:--|--:|--:|--:|")
p_hat(f"| S7 + 中點（真 r=−0.005）| {0.83 and -0.005} | — | {z_dir_indep:.2f}σ |")
p_hat(f"| S7 + SFD_pent（r=0.451）| {r2} | {z_und_corr:.2f}σ | **{z_dir_corr:.2f}σ** |")
p_hat(f"| S7 + SCD（r=0.907）| 0.907 | — | 同一維度，無增益 |")
p_hat(f"\n有向合併為最有利情形（方向已事前指定）⟹ 上限 **{z_dir_corr:.2f}σ**。")
p_hat("三通道若真正交且各 1.5σ：有向合併 = 1.5×√3 = 2.6σ；要 5σ 需各通道 ≈2.9σ。\n")

# ---------- T5 定向自由度 ----------
p_hat("\n## T5 定向自由度之 LEE 校正（docs/57，300 平面掃描）\n")
frac, z_obs, nplanes = 0.083, 2.75, 300
p_hat(f"| 量 | 值 |")
p_hat(f"|:--|--:|")
p_hat(f"| 單平面 z | {z_obs} |")
p_hat(f"| 300 平面中 \\|D\\| ≥ 觀測值之比例 | {frac:.3f} |")
p_hat(f"| 校正後判讀 | **不顯著** |")
p_hat("\n⟹ 定向由冷斑錨定（O182 docs/10、O137 docs/28 §4）⟹ 該自由度已用掉，不可再算入證據。\n")

# ---------- 綜合 ----------
p_hat("\n## 綜合：三條『加顯著性』之路的實測上限\n")
p_hat("| 路 | 上限 | 依據 |")
p_hat("|:--|:--|:--|")
p_hat("| 換統計量（正交化）| ≤ 1.9σ | docs/63（信息守恆）|")
p_hat("| 加取樣點（邊中點）| ≤ 1.9σ | docs/65（獨立但無信號）|")
p_hat("| 貝葉斯強先驗 | BF ≤ 3.3 | T1（z=1.84）|")
p_hat("| 組合精確 p | 撤回 | docs/48（30 代表元）|")
p_hat("| 更多數據 | N 443 或信號 ×2.72 | T3 |")

open(os.path.join(DATA, "why_no_5sigma.txt"), "w").write("\n".join(L)+"\n")
print("\nwrote data/why_no_5sigma.txt")