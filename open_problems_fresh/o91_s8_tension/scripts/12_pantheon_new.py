#!/usr/bin/env python3
"""
O91/12: Pantheon+ 重算 (O169 新式距離律)
==========================================
取代 scripts/10 (該腳本用已證偽嘅 E_OLD = 1+2φ⁻¹ℓ, C_DELAY=-0.1697)。

新式 (O76 權威, 已於 scripts/11 獨立重驗 20/20):
  D_A(ℓ) = R_world(1−4^{−ℓ})·(ℓ + b),  b = 1/⟨v_g⟩_{1..22} = 1.1191139820348
  D_L    = (1+z)·D_A                    (α = 0, b_DES = 1 EXACT)

交叉核對目標: O76 final_result 宣稱 IDCM χ² = 1989.9 vs ΛCDM 2002.1 (勝)

與 scripts/10 (舊式) 對比:
  舊: IDCM 2006.8 vs ΛCDM 2001.8  (δχ² = +5.1, IDCM 略差)
  新: 待算
"""
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
import math
import json
import numpy as np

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

# ============ 結構常數 ============
PHI = (1 + math.sqrt(5)) / 2
PHI_INV = PHI - 1
R_WORLD = 4129.94
C_LIGHT = 299792.458
OMEGA_RING = 72.59
ND = 44

# b = 1/⟨v_g⟩_{1..22} 精確值 (scripts/11 已驗)
B_SPEC = sum(math.cos(n * math.pi / 88) for n in range(1, 23)) / 22
B_SPEC = 1.0 / B_SPEC

# ΛCDM (Planck 2018)
H0_LCDM, OM_LCDM, OL_LCDM = 67.4, 0.315, 0.685

print("=" * 72)
print("  O91/12: Pantheon+ 重算 (O169 新式距離律)")
print("=" * 72)
print(f"  b = 1/⟨v_g⟩_(1..22) = {B_SPEC:.15f}")

# ============ 1. 載入 Pantheon+ ============
print("\n--- 1. 載入 Pantheon+ ---")
data_dir = _IDCM_REPO + "/open_problems_fresh/o76_z_redshift_translation/data/pantheon/"
data_path = data_dir + "Pantheon+SH0ES.dat"
cov_path = data_dir + "Pantheon+SH0ES_STAT+SYS.cov"

with open(data_path) as f:
    header = f.readline().split()
col = {name: i for i, name in enumerate(header)}
zs, mb = [], []
with open(data_path) as f:
    f.readline()
    for line in f:
        parts = line.split()
        if len(parts) < len(header):
            continue
        zs.append(float(parts[col['zCMB']]))
        mb.append(float(parts[col['m_b_corr']]))
zs = np.array(zs); mb = np.array(mb)
N = len(zs)

with open(cov_path) as f:
    n_dim = int(f.readline().strip())
cov = np.loadtxt(cov_path, skiprows=1).reshape(n_dim, n_dim)
cov_inv = np.linalg.inv(cov)

check(f"Pantheon+ 載入 {N} SNe", N == 1701, f"N={N}, cov {n_dim}x{n_dim}")
print(f"  z ∈ [{zs.min():.4f}, {zs.max():.4f}]")

# ============ 2. IDCM 新式距離 ============
print("\n--- 2. IDCM 新式 D_A / D_L ---")
ell_arr = np.log1p(zs) / np.log(4.0)
E_arr = ell_arr + B_SPEC                       # E(ℓ) = ℓ + b
DA_idcm = R_WORLD * (1.0 - 4.0**(-ell_arr)) * E_arr
DL_idcm = (1.0 + zs) * DA_idcm                 # α = 0 (O76)

mu_idcm = 5.0 * np.log10(DL_idcm * 1e6 / 10.0)

def fit_M(mu_model):
    J = np.ones(N)
    return (J @ cov_inv @ (mb - mu_model)) / (J @ cov_inv @ J)

M_idcm = fit_M(mu_idcm)
res_idcm = mb - (mu_idcm + M_idcm)
chi2_idcm = float(res_idcm @ cov_inv @ res_idcm)
print(f"  M = {M_idcm:.6f}")
print(f"  χ² = {chi2_idcm:.4f} / {N} dof")
print(f"  χ²/dof = {chi2_idcm/(N-1):.4f}")

# ============ 3. ΛCDM 對照 ============
print("\n--- 3. ΛCDM (Planck 2018) ---")
def chi_lcdm_scalar(z):
    n = 4000
    zz = np.linspace(0, z, n)
    integrand = 1.0 / np.sqrt(OM_LCDM * (1 + zz)**3 + OL_LCDM)
    return C_LIGHT / H0_LCDM * np.trapezoid(integrand, zz)

chi_arr = np.array([chi_lcdm_scalar(z) for z in zs])
DL_lcdm = (1.0 + zs) * chi_arr
mu_lcdm = 5.0 * np.log10(DL_lcdm * 1e6 / 10.0)
M_lcdm = fit_M(mu_lcdm)
res_lcdm = mb - (mu_lcdm + M_lcdm)
chi2_lcdm = float(res_lcdm @ cov_inv @ res_lcdm)
print(f"  M = {M_lcdm:.6f}")
print(f"  χ² = {chi2_lcdm:.4f} / {N} dof")
print(f"  χ²/dof = {chi2_lcdm/(N-1):.4f}")

# ============ 4. 舊式重現 (供對比, 確認 scripts/10 數字來源) ============
print("\n--- 4. 舊式 (已證偽) 重現, 供對比 ---")
C_DELAY_OLD = -0.1697
proj_old = 1.0 + 2.0 * PHI_INV * ell_arr
delta_old = C_DELAY_OLD * (ell_arr - 0.5) * (1.0 - 4.0**(-ell_arr))
DA_old = R_WORLD * (1.0 - 4.0**(-ell_arr)) * (proj_old + delta_old)
NP_RATIO = (4 * math.sin(7 * math.pi / 88)**2) / (4 * math.sin(20 * math.pi / 88)**2)
DL_old = (1.0 + zs)**(1.0 - NP_RATIO) * DA_old
mu_old = 5.0 * np.log10(DL_old * 1e6 / 10.0)
M_old = fit_M(mu_old)
res_old = mb - (mu_old + M_old)
chi2_old = float(res_old @ cov_inv @ res_old)
print(f"  舊式 χ² = {chi2_old:.4f}  (scripts/10 記錄 2006.8)")
check("舊式 χ² 可重現 2006.8", abs(chi2_old - 2006.8) < 1.0, f"{chi2_old:.2f}")

# ============ 5. 比較 ============
print("\n--- 5. 新式 vs ΛCDM vs 舊式 ---")
delta = chi2_lcdm - chi2_idcm     # 正 = IDCM 勝
print(f"  IDCM(新) χ² = {chi2_idcm:.4f}")
print(f"  ΛCDM     χ² = {chi2_lcdm:.4f}")
print(f"  舊式     χ² = {chi2_old:.4f}")
print(f"  δχ² = ΛCDM − IDCM(新) = {delta:+.4f}   {'(IDCM 勝)' if delta > 0 else '(IDCM 負)'}")

# 交叉核對 O76 宣稱值
check("交叉核 O76: IDCM(新) χ² ≈ 1989.9", abs(chi2_idcm - 1989.9) < 3.0,
      f"本 O 得 {chi2_idcm:.2f}; O76 final_result 宣稱 1989.9")
check("交叉核 O76: ΛCDM χ² ≈ 2002.1", abs(chi2_lcdm - 2002.1) < 3.0,
      f"本 O 得 {chi2_lcdm:.2f}; O76 final_result 宣稱 2002.1")
check("IDCM(新) 優於 ΛCDM", delta > 0, f"δχ² = {delta:+.2f}")
check("新式優於舊式", chi2_idcm < chi2_old, f"{chi2_idcm:.2f} < {chi2_old:.2f}")

# ============ 6. 分 bin 殘差 ============
print("\n--- 6. 分紅移 bin 殘差 (new vs lcdm) ---")
print(f"  {'z bin':>14} | {'N':>4} | {'IDCM(新)':>10} | {'ΛCDM':>10} | {'diff':>8}")
bins = [(0.0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 0.7), (0.7, 1.0), (1.0, 2.3)]
bin_rows = []
for lo, hi in bins:
    m = (zs >= lo) & (zs < hi)
    if not m.any():
        continue
    ri = float(res_idcm[m].mean()); rl = float(res_lcdm[m].mean())
    print(f"  [{lo:4.1f},{hi:4.1f}) | {int(m.sum()):4d} | {ri:10.5f} | {rl:10.5f} | {ri-rl:+8.5f}")
    bin_rows.append({"bin": [lo, hi], "n": int(m.sum()), "idcm": ri, "lcdm": rl, "diff": ri-rl})

# ============ 7. z=0.5-0.7 (弱透鏡關鍵) 專項 ============
print("\n--- 7. 弱透鏡關鍵 bin (z=0.5-0.7) ---")
m_key = (zs >= 0.5) & (zs < 0.7)
r_key_idcm = float(res_idcm[m_key].mean())
r_key_lcdm = float(res_lcdm[m_key].mean())
print(f"  N = {int(m_key.sum())}")
print(f"  IDCM(新) 平均殘差 = {r_key_idcm:+.5f}")
print(f"  ΛCDM    平均殘差 = {r_key_lcdm:+.5f}")
print(f"  |IDCM| < |ΛCDM| ? {abs(r_key_idcm) < abs(r_key_lcdm)}")
check("z=0.5-0.7 IDCM 殘差細於 ΛCDM", abs(r_key_idcm) < abs(r_key_lcdm),
      f"|{r_key_idcm:.5f}| vs |{r_key_lcdm:.5f}|")

# ============ 8. 輸出 JSON ============
out = {
    "b_spec": B_SPEC,
    "n_sne": N,
    "chi2_idcm_new": chi2_idcm,
    "chi2_lcdm": chi2_lcdm,
    "chi2_old_falsified": chi2_old,
    "M_idcm": M_idcm,
    "M_lcdm": M_lcdm,
    "delta_chi2_lcdm_minus_idcm": delta,
    "chi2_per_dof_idcm": chi2_idcm/(N-1),
    "chi2_per_dof_lcdm": chi2_lcdm/(N-1),
    "bin_residuals": bin_rows,
    "key_bin_0.5_0.7": {"n": int(m_key.sum()), "idcm": r_key_idcm, "lcdm": r_key_lcdm},
    "pass": PASS, "fail": FAIL, "total": PASS+FAIL,
}
outdir = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))) + "/data"
_os.makedirs(outdir, exist_ok=True)
with open(outdir + "/12_pantheon_new.json", "w") as f:
    json.dump(out, f, indent=2, default=str)
print(f"\n  → data/12_pantheon_new.json")

print(f"\n{'='*72}")
print(f"  判：O169 新式 Pantheon+ 重算 ⟹ {PASS}/{PASS+FAIL} PASS")
print(f"{'='*72}")
