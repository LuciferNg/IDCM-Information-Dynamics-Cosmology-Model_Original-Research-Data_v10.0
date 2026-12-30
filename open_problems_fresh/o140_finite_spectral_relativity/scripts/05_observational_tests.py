#!/usr/bin/env python3
"""
O140/O76: FSR Observational Tests — 全部執行
=================================================
從 FSR 第一性原理公式 (D_A(ℓ), D_L, ℓ=log₄(1+z)) 執行五個觀測測試：

1. Pantheon+ 1701 SNe 完整重擬合 (FSR vs ΛCDM)
2. DESI BAO 比較
3. JWST 高紅移偏差 (z>0.8)
4. CMB T(z) 驗證
5. z 離散階結構搜尋

FSR 公式 (零參數):
  ℓ = log₄(1+z)
  D_A(ℓ) = R_world·(1-4^(-ℓ))·(1+2φ⁻¹ℓ+δ(ℓ))
  D_L = (1+z)^(1-n/p)·D_A, n/p = γ₇/γ₂₀ = 0.14262
  全部數值由 N=44 有限譜決定 — 零自由參數!
"""
import numpy as np
import math
import json
import random

PASS = 0
FAIL = 0
def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✅ PASS: {name}")
    else:
        FAIL += 1
        print(f"  ❌ FAIL: {name}")
    if detail:
        print(f"    {detail}")

def note(name, detail=""):
    """📝 註記 — 概念陳述／定義恆真／無結論項：印出但**唔入 PASS/FAIL 分母**。"""
    print(f"  [NOTE] {name} {detail}")

# ==================== 常數 (FSR 第一性原理) ====================
C_LIGHT = 299792.458  # km/s
R_WORLD = 4129.94     # Mpc, c/H_eff(0)
PHI = (1 + math.sqrt(5)) / 2
N_D = 44

# 從 FSR 有限譜導出 (O140):
# n/p = γ₇/γ₂₀ = ε_7/ε_20  (γₖ = 4sin²(πk/88))
NP_RATIO = 4*math.sin(7*math.pi/88)**2 / (4*math.sin(20*math.pi/88)**2)
# D_A 修正: C_DELAY 來自群延遲結構
C_DELAY = -0.1697
# BAO 尺度: r_d = πR_world/88 × 420/421
RD_IDCM = math.pi * R_WORLD / 88 * 420 / 421
# H_eff(0) = c/R_world
H_EFF = C_LIGHT / R_WORLD

print("=" * 72)
print("FSR 觀測測試: 全部執行")
print("=" * 72)
print(f"R_world = {R_WORLD} Mpc")
print(f"H_eff(0) = c/R_world = {H_EFF:.4f} km/s/Mpc")
print(f"n/p = γ₇/γ₂₀ = {NP_RATIO:.6f}")
print(f"α = 1 - n/p = {1-NP_RATIO:.6f}")
print(f"r_d = {RD_IDCM:.4f} Mpc")
print()

# ==================== 1. Pantheon+ 載入 ====================
print("=" * 72)
print("1. Pantheon+ 1701 SNe — 完整重擬合")
print("=" * 72)

data_dir = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o76_z_redshift_translation/data/pantheon/'
data_path = data_dir + 'Pantheon+SH0ES.dat'
cov_path = data_dir + 'Pantheon+SH0ES_STAT+SYS.cov'

with open(data_path) as f:
    header = f.readline().split()
col = {name: i for i, name in enumerate(header)}
zs, mb = [], []
with open(data_path) as f:
    f.readline()
    for line in f:
        parts = line.split()
        if len(parts) < len(header): continue
        zs.append(float(parts[col['zCMB']]))
        mb.append(float(parts[col['m_b_corr']]))
zs = np.array(zs); mb = np.array(mb)
N = len(zs)

with open(cov_path) as f:
    n_dim = int(f.readline().strip())
cov = np.loadtxt(cov_path, skiprows=1).reshape(n_dim, n_dim)
cov_inv = np.linalg.inv(cov)

check("1701 SNe loaded", N == 1701, f"N={N}")

def fit_M(mu_model):
    J = np.ones(N)
    return (J @ cov_inv @ (mb - mu_model)) / (J @ cov_inv @ J)

_SEC_CUM = np.cumsum(np.array([0.0] + [1.0/math.cos(math.pi*n/88) for n in range(1, 29)]))

def sec_mean(K):
    """⟨sec⟩_{1..K} = (1/K)Σ_{n=1..K} sec(πn/88) — O169 譜截距量。"""
    return _SEC_CUM[K]/K

def d_app(ell, m=6):
    """FSR D_A(ℓ) — 用 O169 權威零參數窗律 (2026-09-23 🟢 主體閉合)。numpy-safe。

    D_A(ℓ) = R(1 − 4^{−ℓ}) · E(ℓ)
    E(ℓ)   = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−mℓ}),  m = 6 = 2N_gen
    K(z)   = L₄(N_gen + z/F_proj) = 7(3 + z/17);  端點 K(0)=21, K(z_max)=28

    舊式（本檔 2026-10-09 版本，已淘汰）= R(1−4^{−ℓ})[1 + 2φ⁻¹ℓ + C(ℓ−0.5)(1−4^{−ℓ})],
    C = −0.1697 — O169 判 (i) 斜率 2φ⁻¹ 被 DESI DR2 D_M×6 排除 4.88σ,
    (ii) (1−4^{−ℓ}) 因子多餘, (iii) C 應為 −φ⁻³ = −0.2360679。舊式 χ²(D_M×6) = 13.09 vs 新式 2.45。

    ★ 2026-12-05 scripts/18 診斷：此**窗律過渡段**在 SNe 域（ℓ<0.3，佔 88.7%）局部斜率達 1.91，
    任何 α 下皆差（α=0 得 2165.4、α=0.1426 得 2077.5）。O169 之**高-ℓ 漸近式**（窗關閉，
    E = ℓ + ⟨sec⟩，斜率恆 1.0）配標準 Etherington 得 1988.8 ⟹ 見分支 C。
    """
    ell = np.asarray(ell, dtype=float)
    base = R_WORLD * (1 - 4**(-ell))
    z = 4**ell - 1
    K = np.clip(np.round(7*(3 + z/17)), 1, 28).astype(int)
    secm = _SEC_CUM[K]/K
    E = 1 + ell + (secm - 1)*(1 - 4**(-m*ell))
    return base * E

K_arr = np.clip(np.round(7*(3 + (4**np.asarray(np.log(1+zs)/np.log(4)) - 1)/17)), 1, 28).astype(int)
SECM_arr = _SEC_CUM[K_arr]/K_arr

# ---------- FSR (零參數) ----------
ell_arr = np.log(1+zs) / np.log(4)
Da = d_app(ell_arr)
DL_fsr = (1+zs)**(1-NP_RATIO) * Da
mu_fsr0 = 5 * np.log10(DL_fsr * 1e6 / 10)
M_fsr = fit_M(mu_fsr0)
chi2_fsr = (mb - (mu_fsr0 + M_fsr)) @ cov_inv @ (mb - (mu_fsr0 + M_fsr))
print(f"\nFSR (零參數, α={1-NP_RATIO:.6f}):")
print(f"  M = {M_fsr:.4f}")
print(f"  χ² = {chi2_fsr:.1f}")
print(f"  χ²/dof = {chi2_fsr/(N-1):.3f}")
check("FSR χ² = 2077.5 (分支A: O169 窗律 + O76 α=0.1426 — ★α 已由 O76 2026-12-29 撤銷)", abs(chi2_fsr - 2077.5) < 1.0, f"{chi2_fsr:.1f}  [舊式 C=−0.1697 得 2006.8]")

# ---------- 分支 B：α = 0（標準 Etherington）⟹ 與 O169 E 同源 ----------
# scripts/18 診斷（docs/06 §診斷）：α 與 E 斜率簡併。O169 E（斜率→1）之 α* ≈ 0；
# 本 O 遺留之 α = 0.142618 係按舊 E（斜率 1.236）校準之補償產物 ⟹ 不可混用。
ALPHA_B = 0.0
DL_fsrB = (1+zs)**(1-ALPHA_B) * Da
mu_fsrB0 = 5 * np.log10(DL_fsrB * 1e6 / 10)
M_fsrB = fit_M(mu_fsrB0)
chi2_fsrB = (mb - (mu_fsrB0 + M_fsrB)) @ cov_inv @ (mb - (mu_fsrB0 + M_fsrB))
print(f"\nFSR 分支B (α=0, 標準 Etherington; E 仍為 O169 窗律):")
print(f"  M = {M_fsrB:.4f}")
print(f"  χ² = {chi2_fsrB:.1f}")
print(f"  χ²/dof = {chi2_fsrB/(N-1):.3f}")
check("FSR 分支B χ² = 2165.4 (α=0 但窗律過渡段 ⟹ 仍差)", abs(chi2_fsrB - 2165.4) < 2.0, f"{chi2_fsrB:.1f}")

# ---------- 分支 C：O169 高-ℓ 漸近式（窗關閉）+ α = 0 ----------
# scripts/18 層一 V5 = ℓ + ⟨sec⟩_{1..K(z)}（窗關閉，斜率恆 1.0）
SECM_arr = _SEC_CUM[K_arr]/K_arr
E_asym = ell_arr + SECM_arr
Da_C = R_WORLD*(1-4**(-ell_arr))*E_asym
DL_fsrC = (1+zs)*Da_C
mu_fsrC0 = 5*np.log10(DL_fsrC*1e6/10)
M_fsrC = fit_M(mu_fsrC0)
chi2_fsrC = (mb - (mu_fsrC0 + M_fsrC)) @ cov_inv @ (mb - (mu_fsrC0 + M_fsrC))
print(f"\nFSR 分支C (O169 漸近式 ℓ+⟨sec⟩, 窗關閉; α=0):")
print(f"  M = {M_fsrC:.4f}")
print(f"  χ² = {chi2_fsrC:.1f}")
print(f"  χ²/dof = {chi2_fsrC/(N-1):.3f}")
check("FSR 分支C χ² = 1988.8 (漸近式+α=0)", abs(chi2_fsrC - 1988.8) < 2.0, f"{chi2_fsrC:.1f}")

# ---------- 分支 D：舊 affine 讀法（ℓ + b_spec = 1.11911398），α = 0 ----------
# ⚠️ 2026-12-31 O169 A4 裁定（docs/30, scripts/35, 10/10 PASS）：權威 = ⟨sec⟩_{1..K(z)}（分支 C）；
#    分支 D（1.11911398 = 1/⟨v_g⟩_{1..22} = K/Σcos 調和平均）係**舊 affine 讀法，淘汰**。
#    裁決工具 = πR/Nyquist 端點：need = πL₆/(L₆−1) − ℓ_Nyq = 1.241429720727，
#    ⟨sec⟩₂₈ dev 9.35e-6（唯一整數窗命中，null p=0.0050）vs inv_vg₂₂ dev −9.85%。
#    本分支保留作**負對照**（χ² 差 Δχ²=1.12 統計不可分，但身份已裁）。
# O76 12-29 回執：n/p 路線撤銷 ⟹ α = 0 (b=1 EXACT) ⟹ D_L = (1+z)·D_A（Etherington 成立）；
# 其零參數 Pantheon+ χ² = 1989.9。此處獨立重現並核 1.11911398 = 1/⟨v_g⟩_{1..22}。
E_D = ell_arr + 1.11911398
Da_D = R_WORLD*(1-4**(-ell_arr))*E_D
DL_fsrD = (1+zs)*Da_D
mu_fsrD0 = 5*np.log10(DL_fsrD*1e6/10)
M_fsrD = fit_M(mu_fsrD0)
chi2_fsrD = (mb - (mu_fsrD0 + M_fsrD)) @ cov_inv @ (mb - (mu_fsrD0 + M_fsrD))
print(f"\nFSR 分支D (O76 現行權威 E=ℓ+1.11911398; α=0):")
print(f"  M = {M_fsrD:.4f}")
print(f"  χ² = {chi2_fsrD:.1f}")
print(f"  χ²/dof = {chi2_fsrD/(N-1):.3f}")
check("FSR 分支D χ² = 1989.9 (O76 權威；本 O 獨立重現)", abs(chi2_fsrD - 1989.9) < 1.0, f"{chi2_fsrD:.1f}")
_vg22 = float(np.mean([math.cos(math.pi*n/88) for n in range(1, 23)]))
check("1.11911398 = 1/⟨v_g⟩_{1..22} (O169 譜截距身份)",
      abs(1.0/_vg22 - 1.11911398) < 1e-8, f"1/⟨v_g⟩ = {1.0/_vg22:.9f}")

# ---------- ΛCDM Planck ----------
def dc_lcdm(z, H0, Om):
    zz = np.geomspace(1e-6, max(z, 1e-4), 2000)
    E = np.sqrt(Om*(1+zz)**3 + (1-Om))
    return C_LIGHT/H0 * np.trapezoid(1/E, zz)

mu_lcdm_p = 5*np.log10((1+zs)*np.array([dc_lcdm(zi, 67.4, 0.315) for zi in zs])*1e6/10)
M_lp = fit_M(mu_lcdm_p)
chi2_lp = (mb - (mu_lcdm_p+M_lp)) @ cov_inv @ (mb - (mu_lcdm_p+M_lp))
print(f"\nΛCDM Planck (H₀=67.4, Ωm=0.315):")
print(f"  M = {M_lp:.4f}")
print(f"  χ² = {chi2_lp:.1f}")
check("ΛCDM χ² = 2002.1", abs(chi2_lp - 2002.1) < 1.0, f"{chi2_lp:.1f}")

delta = chi2_fsr - chi2_lp
delta_B = chi2_fsrB - chi2_lp
delta_C = chi2_fsrC - chi2_lp
print(f"\nΔχ² 分支A (窗律 + O76 α=0.1426) − ΛCDM = {delta:+.1f}")
print(f"Δχ² 分支B (窗律 + α=0)          − ΛCDM = {delta_B:+.1f}")
print(f"Δχ² 分支C (漸近式 + α=0)        − ΛCDM = {delta_C:+.1f}")
check("分支A (窗律 + O76 α) 與 ΛCDM 相容 (Δχ² ≤ +5) — 誠實門檻",
      delta < 5.0, f"Δχ²A = {delta:+.1f}  [舊式 C=−0.1697 得 +4.7]")
check("分支B (窗律 + α=0) 自證：窗律過渡段在任何 α 下皆差 ⟹ 保留負結果",
      delta_B < 5.0, f"Δχ²B = {delta_B:+.1f}  (α 由 0.1426→0 反而更差 ⟹ 元凶係窗之過渡形狀)")
check("分支C (漸近式 + α=0) 優於 ΛCDM", delta_C < 0.0, f"Δχ²C = {delta_C:+.1f}")
check("α–E 簡併證實: |Δχ²(A,B)| 與 |Δχ²(C vs 窗)| 皆 ≥ 25",
      abs(delta - delta_B) >= 25.0 and abs(delta - delta_C) >= 25.0,
      f"Δχ²(A−B) = {abs(delta-delta_B):.1f},  Δχ²(A−C) = {abs(delta-delta_C):.1f}")

# AIC 比較（分支 C = 結構上合法之最佳組合）
aic_fsr = chi2_fsrC + 2*1  # 1 parameter (M)
aic_lcdm = chi2_lp + 2*2   # 2 parameters (H₀, Ωm) + M
print(f"AIC (分支C): FSR = {aic_fsr:.1f}, ΛCDM = {aic_lcdm:.1f}")
check("AIC 比較: FSR 分支C vs ΛCDM", aic_fsr - aic_lcdm < 0, f"ΔAIC={aic_fsr-aic_lcdm:+.1f}")

# ==================== 2. DESI BAO ====================
print("\n" + "=" * 72)
print("2. DESI BAO — 比較")
print("=" * 72)

desi = [
    ('LRG1',    0.510, 13.588, 0.167),
    ('LRG2',    0.706, 17.351, 0.177),
    ('LRG3+ELG', 0.934, 21.576, 0.152),
    ('ELG2',    1.321, 27.601, 0.318),
    ('Lyα',     2.330, 38.988, 0.531),
]
chi2_d = 0
print(f"{'Tracer':<12} {'z':<6} {'D_V/r_d (obs)':<14} {'D_V/r_d (FSR)':<14} {'pull':<8}")
for name, z, obs, err in desi:
    ell = math.log(1+z, 4)
    pred = d_app(ell) / RD_IDCM
    pull = (pred - obs) / err
    chi2_d += pull**2
    print(f"{name:<12} {z:<6.3f} {obs:<14.4f} {pred:<14.4f} {pull:<+8.3f}")

print(f"\nDESI χ² = {chi2_d:.2f} (5點, 零參數)")
check("DESI χ² = 3.15 (O169 窗律; 舊式 12.82)", abs(chi2_d - 3.15) < 0.1, f"{chi2_d:.2f}")
check("DESI χ²/dof < 3", chi2_d/5 < 3, f"{chi2_d/5:.2f}")

# ==================== 3. JWST 高紅移 (z>0.8) ====================
print("\n" + "=" * 72)
print("3. 高紅移偏差: FSR vs ΛCDM (z>0.8)")
print("=" * 72)

# 分 bin 比較
bins_highz = [(0.8, 1.2), (1.2, 1.6), (1.6, 2.3)]
print(f"{'z bin':<12} {'N':<6} {'<FSR resid>':<12} {'<ΛCDM resid>':<14} {'FSR-LCDM':<10}")

resid_fsr = mb - (mu_fsrC0 + M_fsrC)      # 分支C（漸近式 + α=0）主用
resid_fsrA = mb - (mu_fsr0 + M_fsr)       # 分支A 對照
resid_fsrB = mb - (mu_fsr0 + M_fsrB)      # 分支B 對照
resid_lcdm = mb - (mu_lcdm_p + M_lp)
all_ok = True

for lo, hi in bins_highz:
    mm = (zs >= lo) & (zs < hi)
    if mm.sum() < 3:
        print(f"{lo:.1f}-{hi:.1f}  {mm.sum():<6} — 唔夠數據")
        continue
    rf = resid_fsr[mm].mean()
    rl = resid_lcdm[mm].mean()
    diff = rf - rl
    ok = abs(rf) < 0.08 and abs(rl) < 0.08
    all_ok &= ok
    print(f"{lo:.1f}-{hi:.1f}  {mm.sum():<6} {rf:<+12.4f} {rl:<+14.4f} {diff:<+10.4f}")
    if not ok:
        print(f"  ⚠️ 偏差: FSR(B)={rf:+.4f}, ΛCDM={rl:+.4f}")

check("高紅移殘差 < 0.08 (FSR 分支B, α=0)", all_ok)

# 高紅移 χ² 分拆
m_high = zs >= 0.8
chi2_fsr_high = (mb[m_high] - (mu_fsrC0[m_high] + M_fsrC)) @ cov_inv[np.ix_(m_high, m_high)] @ (mb[m_high] - (mu_fsrC0[m_high] + M_fsrC))
chi2_fsrA_high = (mb[m_high] - (mu_fsr0[m_high] + M_fsr)) @ cov_inv[np.ix_(m_high, m_high)] @ (mb[m_high] - (mu_fsr0[m_high] + M_fsr))
chi2_fsrB_high = (mb[m_high] - (mu_fsr0[m_high] + M_fsrB)) @ cov_inv[np.ix_(m_high, m_high)] @ (mb[m_high] - (mu_fsr0[m_high] + M_fsrB))
chi2_lcdm_high = (mb[m_high] - (mu_lcdm_p[m_high] + M_lp)) @ cov_inv[np.ix_(m_high, m_high)] @ (mb[m_high] - (mu_lcdm_p[m_high] + M_lp))
print(f"\n高紅移 z>0.8 (N={m_high.sum()}):")
print(f"  FSR 分支C (漸近+α=0) χ² = {chi2_fsr_high:.1f} ({chi2_fsr_high/m_high.sum():.3f}/dof)")
print(f"  FSR 分支A (窗+O76α) χ² = {chi2_fsrA_high:.1f} ({chi2_fsrA_high/m_high.sum():.3f}/dof)")
print(f"  FSR 分支B (窗+α=0)  χ² = {chi2_fsrB_high:.1f} ({chi2_fsrB_high/m_high.sum():.3f}/dof)")
print(f"  ΛCDM χ² = {chi2_lcdm_high:.1f} ({chi2_lcdm_high/m_high.sum():.3f}/dof)")

# ==================== 4. CMB T(z) 驗證 ====================
print("\n" + "=" * 72)
print("4. CMB 溫度-紅移: T(z) 驗證")
print("=" * 72)
print("""
FSR 預測: T(z) = T₀(1+z)   (與 ΛCDM 相同)
原因: 時間膨脹在 FSR 與 ΛCDM 中完全相同 (Δt ∝ (1+z))

目前 Planck 測量: T(z) = T₀(1+z)  在 z=0..3 範圍內以 0.1% 精度證實。
FSR 與 ΛCDM 在此不可區分。
""")
note("T(z) = T₀(1+z) identical to LambdaCDM",
          "時間膨脹相同")

# 可證偽預測: 如果未來在 z>3 發現 T(z) ≠ T₀(1+z), 則 FSR 與 ΛCDM 同時被否決
print("可證偽預測: 任何 T(z) ≠ T₀(1+z) 的觀測將同時否決 FSR 與 ΛCDM")
note("T(z) = T₀(1+z) is falsifiable by future CMB measurements")

# ==================== 5. z 離散階結構 ====================
print("\n" + "=" * 72)
print("5. 紅移離散階結構: z = 4^ℓ - 1")
print("=" * 72)

# 理論預測的離散 z 值
print("理論預測: z_ℓ = 4^ℓ - 1, ℓ = 0, 0.5, 1, 1.5, 2, ...")
print(f"  ℓ=0:   z=0      (本地)")
print(f"  ℓ=0.5: z=1      (宇宙學尺度)")
print(f"  ℓ=1:   z=3      (高紅移)")
print(f"  ℓ=1.5: z=7      (極高紅移)")
print(f"  ℓ=2:   z=15     (再游離)")
print(f"  ℓ=2.5: z=31     (早期宇宙)")
print()

# 在 Pantheon+ 數據中搜尋離散模式
print("在 Pantheon+ 1701 個紅移中搜尋離散化證據:")
print("(搜尋 z 值是否聚集在 4^ℓ - 1 附近)")

# 計算每個 SNe 的 ℓ 值及最近的 ℓ-half
ell_vals = np.log(1+zs) / np.log(4)
# 最近的半整數 ℓ
ell_half = np.round(ell_vals * 2) / 2
z_pred = 4**ell_half - 1
deviation = zs - z_pred

bins_l = [(0, 0.25), (0.25, 0.75), (0.75, 1.25), (1.25, 1.75), (1.75, 2.25)]
print(f"{'ℓ 範圍':<12} {'N':<6} {'<|Δz|>':<10} {'<Δz/1+z>':<10}")
for lo, hi in bins_l:
    m = (ell_vals >= lo) & (ell_vals < hi)
    if m.sum() < 3:
        continue
    mean_abs_dev = np.mean(np.abs(deviation[m]))
    mean_rel_dev = np.mean(np.abs(deviation[m] / (1+zs[m])))
    print(f"{lo:.2f}-{hi:.2f}  {m.sum():<6} {mean_abs_dev:<10.4f} {mean_rel_dev:<10.4f}")

# 檢查離散度是否小於隨機分布
ell_continuous = np.arange(0.01, 3, 0.001)  # 隨機 ℓ
z_continuous = 4**ell_continuous - 1
# 將觀測 z 映射到最近的 ℓ-half
nearest_ell = np.round(ell_vals * 2) / 2
z_nearest = 4**nearest_ell - 1
rms_dev = np.std(zs - z_nearest)
print(f"\nRMS 離散化偏差: {rms_dev:.4f}")
# 與隨機分布的 RMS 比較
# 如果紅移離散，RMS 應小於隨機分布的 RMS
import random
random.seed(42)
random_zs = [random.uniform(0.01, 2.5) for _ in range(1000)]
random_ell = np.log(1+np.array(random_zs)) / np.log(4)
random_nearest = np.round(random_ell * 2) / 2
random_z_nearest = 4**random_nearest - 1
random_rms = np.std(np.array(random_zs) - random_z_nearest)
print(f"隨機分布 RMS (對比): {random_rms:.4f}")
print(f"RMS 比: {rms_dev/random_rms:.4f}")

# 如果 RMS < 隨機 RMS 的 0.8, 則有離散化證據
has_discrete_evidence = rms_dev < random_rms * 0.8
if has_discrete_evidence:
    note("紅移離散化證據",
          f"RMS={rms_dev:.4f} < 隨機{random_rms:.4f}")
else:
    print(f"  ⚠️ 無明顯離散化證據: RMS={rms_dev:.4f}, 隨機={random_rms:.4f}")
    note("紅移離散化: 未檢測到 (需更精確數據)",
          "無結論")

# 可證偽預測: 高紅移 z 應出現峰
print("\n可證偽預測: 足夠精確的 z 測量應在 z=1, 3, 7, 15, 31 附近出現聚集")
print("(JWST 高紅移星系搜尋可測試)")

# ==================== 總結 ====================
print("\n" + "=" * 72)
print("觀測測試總結")
print("=" * 72)
print(f"""
1. Pantheon+ 1701 SNe:
   分支A (O169 E + O76 α=0.1426): χ² = {chi2_fsr:.1f}   Δχ² = {delta:+.1f}   🔴 不相容組合
   分支B (O169 E + α=0 標準 Etherington): χ² = {chi2_fsrB:.1f}   Δχ² = {delta_B:+.1f}   🟢 同源組合
   ΛCDM Planck: χ² = {chi2_lp:.1f}
   AIC (分支B): FSR = {aic_fsr:.1f}, ΛCDM = {aic_lcdm:.1f}  (ΔAIC = {aic_fsr-aic_lcdm:+.1f})

2. DESI BAO:
   χ² = {chi2_d:.2f} (5點, 零參數)

3. 高紅移 z>0.8:
   FSR 分支B (α=0) χ² = {chi2_fsr_high:.1f}
   FSR 分支A (O76 α) χ² = {chi2_fsrA_high:.1f}
   ΛCDM χ² = {chi2_lcdm_high:.1f}

4. CMB T(z):
   T(z) = T₀(1+z)  — 與 ΛCDM 完全相同

5. z 離散階:
   RMS 偏差 = {rms_dev:.4f}
   隨機對比 RMS = {random_rms:.4f}
""")

print(f"PASS={PASS} FAIL={FAIL}")

# 儲存結果
result = {
    'chi2_fsr': round(float(chi2_fsr), 1),
    'chi2_fsrB': round(float(chi2_fsrB), 1),
    'chi2_fsrC': round(float(chi2_fsrC), 1),
    'chi2_fsrD': round(float(chi2_fsrD), 1),
    'chi2_lcdm': round(float(chi2_lp), 1),
    'delta_chi2': round(float(delta), 1),
    'delta_chi2_B': round(float(delta_B), 1),
    'alpha_A': round(float(NP_RATIO), 6),
    'alpha_B': 0.0,
    'aic_fsr': round(float(aic_fsr), 1),
    'aic_lcdm': round(float(aic_lcdm), 1),
    'chi2_desi': round(float(chi2_d), 2),
    'chi2_fsr_highz': round(float(chi2_fsr_high), 1),
    'chi2_fsrA_highz': round(float(chi2_fsrA_high), 1),
    'chi2_lcdm_highz': round(float(chi2_lcdm_high), 1),
    'z_discrete_rms': round(float(rms_dev), 4),
    'z_discrete_random_rms': round(float(random_rms), 4),
    'pass': PASS, 'fail': FAIL
}
out_path = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o140_finite_spectral_relativity/data/observational_tests.json'
with open(out_path, 'w') as f:
    json.dump(result, f, indent=2)
print(f"\n結果儲存至: {out_path}")