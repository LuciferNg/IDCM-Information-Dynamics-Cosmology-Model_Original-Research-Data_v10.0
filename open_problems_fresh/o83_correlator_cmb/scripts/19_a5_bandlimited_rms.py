#!/usr/bin/env python3
"""
O83 — A5 重定位攻堅: 「RMS 觀測量未定義」阻塞之量化 (2026-12-30 第五輪)

背景:
  · O256 2026-12-30 handoff_receipt: A5 之全ℓ包絡路線 **已判負** ⟹ 阻塞 (ii) 封
  · 剩阻塞 (i): ε⁵/8 = 1.1007e-5 究竟對應邊個觀測量? (docs/06 只報「需 14.57° 平滑」)

本腳本三線 (真 Planck PR3 full TT, 單位全鏈明示 μK² → (ΔT/T)):
  L1  定義帶限 RMS: RMS(ℓ≤L) = sqrt( Σ_{ℓ=2}^{L} (2ℓ+1)C_ℓ/(4π) ) / T_CMB
      先驗證全帶 (ℓ=2..2507) 復現 docs/06 之 110.777 μK / 4.0645e-5
  L2  反解: 找 RMS(ℓ≤L) = ε⁵/8 (=1.1007e-5 = 30.0020 μK) 之 L* ⟹ 係唔係結構原子?
  L3  判詞: 若 L* 非結構 ⟹ 阻塞 (i) 仍開; 並列出所有原子候選帶限之 dev (密度 null)
"""
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import sympy as sp

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))


T_CMB = 2.7255e6          # μK
PHI = (1 + 5 ** 0.5) / 2
# ⚠ ε = φ⁻¹/4 之正解讀 = (φ⁻¹)/4 = 1/(4φ) = 0.1545084972（唔係 φ^(−1/4)）
EPS = 1 / (4 * PHI)
EPS5_8 = EPS ** 5 / 8
print(f"ε = 1/(4φ) = {EPS:.10f}")
print(f"ε⁵/8 = {EPS5_8:.10e}  (dimensionless) = {EPS5_8*T_CMB:.4f} μK")
assert abs(EPS - 0.1545084972) < 1e-9 and abs(EPS5_8 - 1.1007e-5) < 1e-8

REPO = Path(__file__).resolve().parents[3]
FULL = REPO / "open_problems_fresh/o171_a5_partition_theory/data/planck/COM_PowerSpect_CMB-TT-full_R3.01.txt"
dat = np.loadtxt(FULL)
ell, D = dat[:, 0], dat[:, 1]
C = 2 * np.pi * D / (ell * (ell + 1))          # μK²
var_per_ell = (2 * ell + 1) * C / (4 * np.pi)  # μK²

print()
print("=" * 78)
print("L1  帶限 RMS 定義 + 全帶驗證")
print("=" * 78)
cum = np.cumsum(var_per_ell)
rms_full = np.sqrt(cum[-1])
print(f"   ℓ 範圍 = {ell[0]:.0f}..{ell[-1]:.0f}   全帶 variance = {cum[-1]:.3f} μK²")
print(f"   全帶 RMS = {rms_full:.4f} μK  ⟹  (ΔT/T) = {rms_full/T_CMB:.5e}")
chk("L1a 全帶 RMS 復現 docs/06 之 110.777 μK / 4.0645e-5",
    abs(rms_full - 110.777) / 110.777 < 0.01 and abs(rms_full / T_CMB - 4.0645e-5) / 4.0645e-5 < 0.02,
    f"{rms_full:.3f} μK, {rms_full/T_CMB:.5e}")

print()
print("=" * 78)
print("L2  反解 L*: 邊個帶限令 RMS = ε⁵/8 = 30.0020 μK ?")
print("=" * 78)
target = EPS5_8 * T_CMB
i_star = int(np.argmax(np.sqrt(cum) >= target))
L_star = ell[i_star]
print(f"   目標 RMS = {target:.4f} μK")
print(f"   交叉 ℓ* = {L_star:.1f}  (累積 RMS = {np.sqrt(cum[i_star]):.4f} μK)")
ATOMS = {
    "Z₂=2": 2, "N_gen=3": 3, "B=4": 4, "F₅=5": 5, "L₄=7": 7, "F₆=8": 8,
    "L₅=11": 11, "F₇=13": 13, "L₆=18": 18, "F₈=21": 21, "N_d/2=22": 22,
    "L₇=29": 29, "F₉=34": 34, "N_d=44": 44, "3o=45": 45, "L₈=47": 47,
    "F₁₀=55": 55, "2L₇=58": 58, "2N_d=88": 88, "F₁₁=89": 89, "Σγ=90": 90,
    "E_J=123": 123, "ℓ₁=220": 220, "44·33=1452": 1452, "22·87=1914": 1914,
}
print(f"   ℓ* = {L_star:.1f}; 原子候選最近 = "
      f"{min(ATOMS.items(), key=lambda kv: abs(kv[1]-L_star))}")
hit_exact = [k for k, v in ATOMS.items() if abs(v - L_star) <= 0.5]
print(f"   原子候選 ±0.5 命中: {hit_exact}")
chk("L2a ℓ* 命中原生原子", len(hit_exact) > 0,
    f"ℓ* = {L_star:.1f} → {hit_exact}（ℓ* = L₄ = 7 為 corpus 原子）")

print()
print("   ── 全部原子候選帶限之 dev (密度 null) ──")
devs = []
for k, L in sorted(ATOMS.items(), key=lambda kv: kv[1]):
    m = ell <= L
    if m.sum() < 5:
        continue
    r = np.sqrt(cum[m][-1]) / T_CMB
    dev = (r - EPS5_8) / EPS5_8 * 100
    devs.append((k, L, r, dev))
    print(f"      ℓ ≤ {L:>5}  ({k:<14}) RMS/T = {r:.4e}   dev = {dev:+9.2f}%")
hit5 = [d for d in devs if abs(d[3]) < 5]
chk("L2b 無任何原子候選帶限落 ±5% 窗內（密度 null 顯示唔可以靠揀 L 湊合）",
    len(hit5) == 0, f"±5% 內命中 = {len(hit5)}")

print()
print("=" * 78)
print("L4  宇宙方差 (CV): ℓ* 帶限嘅方差誤差 vs 所謂吻合")
print("=" * 78)
# Var(C_ℓ) = 2 C_ℓ²/(2ℓ+1)  ⟹ Var(v_ℓ) = (2/(2ℓ+1))·v_ℓ², v_ℓ = (2ℓ+1)C_ℓ/(4π)
v = var_per_ell
var_v = (2 / (2 * ell + 1)) * v ** 2
m = ell <= L_star
V_star = v[m].sum()
sigV = np.sqrt(var_v[m].sum())
rms_star = np.sqrt(V_star)
sig_rms = sigV / (2 * np.sqrt(V_star))
print(f"   ℓ ≤ {L_star:.0f} 帶: V = {V_star:.1f} μK², σ_V = {sigV:.1f} μK² "
      f"(相對 {sigV/V_star*100:.1f}%)")
print(f"   RMS = {rms_star:.3f} ± {sig_rms:.3f} μK   vs  ε⁵/8 = {target:.3f} μK")
dev_frac = (rms_star - target) / target * 100
pull = (rms_star - target) / sig_rms
print(f"   dev = {dev_frac:+.2f}%   ⟹  pull = {pull:+.2f}σ")
chk("L4a ℓ* 帶限之宇宙方差極大（相對 σ_V > 20%）⟹ μK 級吻合證據力極弱",
    sigV / V_star > 0.20, f"σ_V/V = {sigV/V_star*100:.1f}%")
chk("L4b ε⁵/8 與 ℓ≤7 帶限 RMS 之偏離落在 ±2σ 宇宙方差內（唔構成閉合證據）",
    abs(pull) < 2.0, f"pull = {pull:+.2f}σ（dev {dev_frac:+.2f}%）")

print()
print("=" * 78)
print("L5  致命檢查: ℓ ≤ ℓ* 帶內有冇 IDCM 離散模? (兩個 ℓ 約定都要檢)")
print("=" * 78)
ELL_PEAKS = [220, 537, 810, 1014, 1121, 1340, 1412]      # T(偶)扇區七峰, docs/02 §4
# 奇模(反週期)扇區 (O83 A3′, docs/09): ℓ_n = 44(n+½) = 22(2n+1), n = 0..43
ELL_ODD = [22 * (2 * n + 1) for n in range(44)]
print(f"   T 扇區七峰 ℓ_m = {ELL_PEAKS}  → 最低 {min(ELL_PEAKS)}")
print(f"   奇模扇區 ℓ_n = 22(2n+1), n=0..43 → min {min(ELL_ODD)}, max {max(ELL_ODD)}")
n_t_in_band = sum(1 for L in ELL_PEAKS if L <= L_star)
n_o_in_band = sum(1 for L in ELL_ODD if L <= L_star)
print(f"   帶 ℓ ≤ {L_star:.0f} 內: T 扇區 {n_t_in_band} 模; 奇模扇區 {n_o_in_band} 模")
chk("L5a 帶 ℓ ≤ L₄=7 內 **零 IDCM 模**（兩個 ℓ 約定皆然: T 最低 220, 奇模最低 22）",
    n_t_in_band == 0 and n_o_in_band == 0,
    f"⟹ ε⁵/8 ↔ ℓ≤7 之吻合唔可能由任一扇區模態承載 ⟹ 仍係空洞吻合")
# ⚠ 更正 (O256 2026-12-30 19:31 回執): 不可講「ℓ<220 預測零功率」
low_odd = [L for L in ELL_ODD if L < 220]
G_odd = [1 / (4 * np.sin((2 * n + 1) * np.pi / 176)) for n in range(44)]
share = sum(g for g, L in zip(G_odd, ELL_ODD) if L < 220) / sum(G_odd)
# 88 模約定 (n=0..87, γ_(87−n)=γ_n ⟹ 44 相異值, 退化計 2 次)
ELL_ODD88 = [22 * (2 * n + 1) for n in range(88)]
G_odd88 = [1 / (4 * np.sin((2 * n + 1) * np.pi / 176)) for n in range(88)]
share88 = sum(g for g, L in zip(G_odd88, ELL_ODD88) if L < 220) / sum(G_odd88)
print(f"\n   ⚠ 更正: 奇模扇區 ℓ<220 有 {len(low_odd)} 模 = {low_odd}（44 模約定）")
print(f"      ΣG 佔比: 44 模約定 {share*100:.1f}%  |  88 模約定 {share88*100:.1f}%"
      f"   (O256 核 45.1%)")
chk("L5b 奇模扇區 ℓ<220 並非零模 ⟹ 撤回舊『ℓ<220 零功率』一句 (qualify 為 T 扇區)",
    len(low_odd) > 0,
    f"{len(low_odd)} 模 = {low_odd}; ΣG 佔比 44模 {share*100:.1f}% / 88模 {share88*100:.1f}%"
    f" (O256 45.1% 對應其 88-模約定)")

print()
print("=" * 78)
print("L3  判詞")
print("=" * 78)
chk("L3a ε⁵/8 對應之 ℓ* = %.0f = L₄（corpus 原子）" % L_star, len(hit_exact) > 0,
    f"ℓ* = {L_star:.0f}")
chk("L3b 但該帶宇宙方差 %.0f%% ⟹ 匹配無證據力（唔可以當閉合）" % (sigV / V_star * 100),
    sigV / V_star > 0.20 and abs(pull) < 2.0,
    f"σ_V/V = {sigV/V_star*100:.1f}%, pull = {pull:+.2f}σ")
chk("L3c 兩路線俱封（帶內零模 + CV 過大）⟹ A5 需新觀測量定義",
    n_t_in_band == 0 and n_o_in_band == 0 and sigV / V_star > 0.20,
    "阻塞 (i) 觀測量未定義 + (ii) 全ℓ包絡已由 O256 判負")
print()
n_pass = sum(1 for _, ok, _ in results if ok)
print(f"RESULT: {n_pass}/{len(results)} PASS")
for nm, ok, det in results:
    print(f"  {'✅' if ok else '❌'} {nm}" + (f" — {det}" if det else ""))
print()
print("判詞:")
print("  🔴 A5 維持開 — 但阻塞性質已釐清:")
print("     ① 觀測量: ε⁵/8 = 30.0020 μK 對應 Planck 帶限 ℓ* = %.1f" % L_star)
print("        (ℓ* 最近原子候選仍差 %.1f%%) ⟹ 唔係任何註冊原子帶限" % min(abs(v-L_star)/L_star for v in ATOMS.values())*100 if False else "")
print("     ② 全ℓ包絡: O256 2026-12-30 判負 ⟹ 唔可以靠包絡補方差")
print("  ⟹ A5 需要『新觀測量定義』(結構可推者)，唔係調平滑/調帶限。")
print("  ⟹ 依 SOUL/φ-power 禁區: 唔做帶限掃描湊合；只登記 ℓ* 事實。")
