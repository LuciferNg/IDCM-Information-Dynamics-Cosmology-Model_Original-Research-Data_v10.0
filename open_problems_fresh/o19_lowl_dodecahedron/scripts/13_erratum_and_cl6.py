#!/usr/bin/env python3
"""
O19 殘留攻堅第四輪 — CL6 ＋ 觀測數據 erratum（單位約定 ＋ 權威數值）
======================================================================
本支處理兩件事，並用結果判 CL6：

E1（erratum）：O19 全程把 Planck 低 ℓ 值當 **C_ℓ**，但 Planck 官方檔（R3.01）
    之欄位為 **D_ℓ ≡ ℓ(ℓ+1)C_ℓ/2π（μK²）**。且本輪下載之權威檔數值與 O19 內嵌
    數值相差 0.56–1.81 倍 ⟹ 兩個獨立錯誤（單位約定 ＋ 數值來源）。

CL6（尺度無關機制）：用權威 D_ℓ 重算三個模型（全部零或一參數）：
    M0 尺度無關（D_ℓ = const，0 形狀參數；振幅 = 加權均值）
    M1 A₅ ±1 模板（單一振幅，1 參數）
    M2 HZ 背景 ＋ ε·m_ℓ 調製，ε = μ²/Σγ = 2/90 = 1/45（IDCM 零參數）
另報 M2 之最優 ε（作為「需要幾大調製」之診斷）。

誤差處理：Planck 低 ℓ 提供非對稱 68% 誤差（−dDl/+dDl）⟹ χ² 按殘差符號選邊；
且低 ℓ likelihood 為 Blackwell-Rao 非高斯 ⟹ χ² 只作指示，逐點另報 σ 距離。
"""
import math, json, os
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

RAWFILE = "data/raw/COM_PowerSpect_CMB-TT-full_R3.01.txt"
LMIN, LMAX = 2, 10
MU2_OVER_SGAMMA = 2.0 / 90.0          # μ² = 2 = 90−88（O39 已導）；Σγ = 90 ⟹ ε = 1/45

# ── 權威 Planck 2018 R3.01（D_ℓ）
auth = {}
for line in open(RAWFILE):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    p = line.split()
    l = float(p[0])
    if l == int(l) and LMIN <= int(l) <= LMAX:
        auth[int(l)] = (float(p[1]), float(p[2]), float(p[3]))   # D, −dD, +dD

# ── O19 內嵌數值（scripts/06 等所用）
O19 = {2: 168, 3: 605, 4: 1026, 5: 840, 6: 1010, 7: 880, 8: 950, 9: 860, 10: 900}

print("=" * 84)
print("O19 第四輪 — 觀測數據 erratum ＋ CL6（尺度無關機制）")
print("=" * 84)

# ══════════════════════════════════════════════════════════
# A. Provenance 對照
# ══════════════════════════════════════════════════════════
print(f"\n[A] 權威檔：{RAWFILE}（Planck 2018 R3.01，2,508 行；欄位 ELL/D_ELL/−dDl/+dDl）")
print(f"    官方定義：D_ℓ ≡ ℓ(ℓ+1)C_ℓ/2π   [μK²]")
print(f"\n  {'ℓ':>3} {'D_ℓ(權威)':>11} {'−dD':>8} {'+dD':>8} {'O19 內嵌':>9} {'比':>6} {'判':>4}")
print("  " + "─" * 56)
worst = 0.0
for l in range(LMIN, LMAX + 1):
    D, dm, dp = auth[l]
    r = O19[l] / D
    worst = max(worst, max(r, 1 / r))
    print(f"  {l:3d} {D:11.3f} {dm:8.2f} {dp:8.2f} {O19[l]:9d} {r:6.3f}"
          f" {'❌' if abs(r-1) > 0.28 else '✅':>4}")
print(f"\n  最大偏離 = {worst:.3f}× ⟹ O19 內嵌值**唔係** Planck 2018 R3.01")

# ══════════════════════════════════════════════════════════
# B. 模板 → D_ℓ 約定
# ══════════════════════════════════════════════════════════
tmpl = json.load(open("data/cl_zeroparam_residual.json"))
cl_t = {int(k): v for k, v in tmpl["zero_param_no_window"]["pred_uk2"].items()}
# pred_uk2 已以 ℓ=2 定標到 C₂ = D₂^Planck(O19) ⟹ 只取形狀
shape_c = {l: cl_t[l] / cl_t[2] for l in range(LMIN, LMAX + 1)}
dl_t = {l: (l * (l + 1)) * shape_c[l] for l in range(LMIN, LMAX + 1)}
mean_dt = float(np.mean([dl_t[l] for l in range(LMIN, LMAX + 1)]))
m_mod = {l: dl_t[l] / mean_dt - 1.0 for l in range(LMIN, LMAX + 1)}
print("\n[B] 模板換算至 D_ℓ 約定（形狀，ℓ=2 定標）")
print(f"  {'ℓ':>3} {'C_ℓ 形狀':>10} {'D_ℓ 形狀':>11} {'m_ℓ = D/D̄−1':>13}")
print("  " + "─" * 40)
for l in range(LMIN, LMAX + 1):
    print(f"  {l:3d} {shape_c[l]:10.4f} {dl_t[l]:11.4f} {m_mod[l]:13.3f}")
print(f"  m_ℓ 動態範圍 = [{min(m_mod.values()):.3f}, {max(m_mod.values()):.3f}]（D̄ = {mean_dt:.2f}）")


def chi2_asym(model_D, extra_dof=0):
    """按殘差符號選非對稱誤差；回 (χ², dof, 逐點 σ)"""
    c2, per = 0.0, {}
    for l in range(LMIN, LMAX + 1):
        D, dm, dp = auth[l]
        res = model_D[l] - D
        sig = dp if res > 0 else dm
        per[l] = res / sig
        c2 += per[l] ** 2
    return c2, (LMAX - LMIN + 1 - extra_dof), per


def fit_amp(base):
    """單一振幅 A 擬合（最小化非對稱 χ²；純量掃描 + 精化）"""
    lo, hi = 1e-6, 1e8
    for _ in range(200):
        m1 = lo + (hi - lo) / 3
        m2 = hi - (hi - lo) / 3
        f1 = chi2_asym({l: m1 * base[l] for l in range(LMIN, LMAX + 1)})[0]
        f2 = chi2_asym({l: m2 * base[l] for l in range(LMIN, LMAX + 1)})[0]
        if f1 < f2:
            hi = m2
        else:
            lo = m1
    A = (lo + hi) / 2
    return A, chi2_asym({l: A * base[l] for l in range(LMIN, LMAX + 1)})


# ══════════════════════════════════════════════════════════
# C. 三模型重算（權威 D_ℓ）
# ══════════════════════════════════════════════════════════
print("\n[C] 權威 D_ℓ 下之三模型（非對稱誤差）")

# M0 尺度無關：D = const（振幅 = 加權均值，迭代一次以處理非對稱）
one = {l: 1.0 for l in range(LMIN, LMAX + 1)}
A0, (c2_M0, dof_M0, per_M0) = fit_amp(one)
print(f"\n  M0 尺度無關 D_ℓ = const（0 形狀參數，振幅擬合）")
print(f"     A = {A0:.2f} μK²   χ²/dof = {c2_M0:.2f}/{dof_M0} = {c2_M0/dof_M0:.3f}")
print(f"     逐點 σ：" + ", ".join(f"ℓ{l}:{per_M0[l]:+.2f}" for l in range(LMIN, LMAX + 1)))

# M1 A₅ ±1 模板
A1, (c2_M1, dof_M1, per_M1) = fit_amp(dl_t)
print(f"\n  M1 A₅ ±1 模板（1 參數）")
print(f"     A = {A1:.3e}   χ²/dof = {c2_M1:.2f}/{dof_M1} = {c2_M1/dof_M1:.2f}")
print(f"     逐點 σ：" + ", ".join(f"ℓ{l}:{per_M1[l]:+.1f}" for l in range(LMIN, LMAX + 1)))

# M2 HZ + ε m_ℓ，ε = 1/45（零參數）
base2 = {l: 1.0 + MU2_OVER_SGAMMA * m_mod[l] for l in range(LMIN, LMAX + 1)}
A2, (c2_M2, dof_M2, per_M2) = fit_amp(base2)
print(f"\n  M2 HZ ＋ ε·m_ℓ 調製，ε = μ²/Σγ = 1/45 = {MU2_OVER_SGAMMA:.5f}（IDCM 零參數）")
print(f"     A = {A2:.2f} μK²   χ²/dof = {c2_M2:.2f}/{dof_M2} = {c2_M2/dof_M2:.3f}")
print(f"     逐點 σ：" + ", ".join(f"ℓ{l}:{per_M2[l]:+.2f}" for l in range(LMIN, LMAX + 1)))

# 最優 ε（診斷：需要幾大調製）
best = None
for k in range(-400, 401):
    eps = k / 1000.0
    b = {l: 1.0 + eps * m_mod[l] for l in range(LMIN, LMAX + 1)}
    A, (c2, dof, per) = fit_amp(b)
    if best is None or c2 < best[1]:
        best = (eps, c2, dof, A)
print(f"\n  診斷：M2 之最優 ε = {best[0]:+.3f}（χ²/dof = {best[1]:.2f}/{best[2]} = {best[1]/best[2]:.2f}）")
print(f"        IDCM 零參數 ε = 1/45 = {MU2_OVER_SGAMMA:.4f} ⟹ 最優值係其 {abs(best[0])/MU2_OVER_SGAMMA:.1f} 倍")

# ══════════════════════════════════════════════════════════
# D. 低 ℓ 異常在正確約定下之大小
# ══════════════════════════════════════════════════════════
# ── ΛCDM 最佳擬合理論譜（Planck 2018 R3.01 minimum theory）
THEORY = "data/raw/COM_PowerSpect_CMB-base-plikHM-TTTEEE-lowl-lowE-lensing-minimum-theory_R3.01.txt"
lcdm = {}
for line in open(THEORY):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    p = line.split()
    l = float(p[0])
    if l == int(l) and LMIN <= int(l) <= LMAX:
        lcdm[int(l)] = float(p[1])

print("\n[D] 低 ℓ 異常在 D_ℓ 約定下之實際大小（ΛCDM 用 R3.01 最佳擬合理論譜）")
print(f"  {'ℓ':>3} {'D_ℓ(觀測)':>10} {'D_ℓ(ΛCDM)':>10} {'σ_eff':>8} {'vs 常數':>9} {'vs ΛCDM':>9}")
print("  " + "─" * 56)
worst_l2 = 0.0
for l in range(LMIN, LMAX + 1):
    D, dm, dp = auth[l]
    sig = (dm + dp) / 2
    s_const = (D - A0) / sig
    s_lcdm = (D - lcdm[l]) / sig
    if l == 2:
        worst_l2 = s_lcdm
    print(f"  {l:3d} {D:10.2f} {lcdm[l]:10.2f} {sig:8.2f} {s_const:+9.2f} {s_lcdm:+9.2f}")
print(f"  註：ℓ=2 之 σ_eff = {(auth[2][1]+auth[2][2])/2:.0f}（宇宙方差 63% ＋前景）")
print(f"      ⟹ 低四極虧缺 = {auth[2][0]/lcdm[2]:.3f}×ΛCDM = {worst_l2:+.2f}σ（σ_eff 口徑）")
print(f"      ⟹ 其餘 ℓ=3..10 全部 |σ| ≤ "
      f"{max(abs((auth[l][0]-lcdm[l])/((auth[l][1]+auth[l][2])/2)) for l in range(3, 11)):.2f}")

# ══════════════════════════════════════════════════════════
# E. 判詞
# ══════════════════════════════════════════════════════════
print("\n" + "=" * 84)
print("判詞")
print("=" * 84)
print(f"  E1 🔴 erratum：O19 內嵌 Planck 值與權威 R3.01 最大差 {worst:.2f}×；且全程把 D_ℓ 當 C_ℓ")
print(f"     ⟹ 記錄內所有 χ²（0.5079 / 25.303 / 2041.87 / 23.39 等）**一律建立於錯誤數據**，")
print(f"        標記為 superseded；須以本支（權威 D_ℓ＋非對稱誤差）為新基準。")
print(f"  CL6 核心結果：")
print(f"     M0 尺度無關（0 形狀參數）：χ²/dof = {c2_M0/dof_M0:.2f}")
print(f"     M1 A₅ ±1 模板：χ²/dof = {c2_M1/dof_M1:.1f}")
print(f"     M2 HZ＋(1/45)·m_ℓ（IDCM 零參數）：χ²/dof = {c2_M2/dof_M2:.2f}")
print(f"     ⟹ 觀測低 ℓ 譜係**尺度無關**（M0 已足夠），A₅ 二值模板差 {c2_M1/dof_M1/(c2_M0/dof_M0):.0f}×")
print(f"     ⟹ IDCM 零參數調製 ε = 1/45 與觀測相容（χ² 與 M0 幾乎相同），")
print(f"        但其預測幅度（max |ε·m| = {MU2_OVER_SGAMMA*max(abs(v) for v in m_mod.values())*100:.1f}%）")
print(f"        遠低於低 ℓ 宇宙方差（~50%）⟹ **在低 ℓ 不可證偽**，須移至 ℓ≳100 檢驗")

with open("data/erratum_and_cl6.json", "w") as f:
    json.dump({
        "raw_source": RAWFILE,
        "convention": "D_ell = l(l+1)C_l/2pi [muK^2] (Planck official)",
        "theory_source": THEORY,
        "lcdm_theory": {str(l): lcdm[l] for l in lcdm},
        "l2_deficit_vs_lcdm": {"ratio": auth[2][0] / lcdm[2], "sigma_eff": worst_l2},
        "authoritative": {str(l): {"D": auth[l][0], "minus": auth[l][1], "plus": auth[l][2]} for l in auth},
        "o19_embedded": {str(l): O19[l] for l in O19},
        "max_ratio_deviation": worst,
        "models": {
            "M0_scale_free": {"amp": A0, "chi2": c2_M0, "dof": dof_M0, "chi2_dof": c2_M0 / dof_M0,
                              "per_ell_sigma": {str(l): per_M0[l] for l in per_M0}},
            "M1_a5_binary_template": {"amp": A1, "chi2": c2_M1, "dof": dof_M1, "chi2_dof": c2_M1 / dof_M1,
                                      "per_ell_sigma": {str(l): per_M1[l] for l in per_M1}},
            "M2_hz_plus_idcm_modulation": {"eps": MU2_OVER_SGAMMA, "amp": A2, "chi2": c2_M2, "dof": dof_M2,
                                           "chi2_dof": c2_M2 / dof_M2,
                                           "per_ell_sigma": {str(l): per_M2[l] for l in per_M2}},
            "M2_best_eps_diagnostic": {"eps": best[0], "chi2": best[1], "dof": best[2], "amp": best[3]},
        },
        "modulation_m": {str(l): m_mod[l] for l in m_mod},
    }, f, indent=2, ensure_ascii=False)
print("\n📁 data/erratum_and_cl6.json")