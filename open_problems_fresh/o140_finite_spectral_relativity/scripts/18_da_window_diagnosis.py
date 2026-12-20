#!/usr/bin/env python3
"""
O140 scripts/18 — 「窗律導致結果全負」診斷
==========================================
問題（調律者 2026-12-05）：改用 O169 窗律後 Pantheon+ 全部變負（Δχ² +4.7 → +75.3）。
本支唔改任何判準，只做**歸因**：把「窗」拆成三個可獨立測的部件，逐個開關。

D_A(ℓ) = R_world(1 − 4^{−ℓ}) · E(ℓ)      （base 因子 = O76 原式，全部變體共用）
待測部件：
  (a) 低-ℓ 形狀      ：線性斜率 2φ⁻¹  vs  1 + ℓ  vs  純 ℓ
  (b) 窗 ⟨sec⟩ 項    ：有無 (⟨sec⟩_{1..K(z)} − 1) 項（K(z) = 7(3+z/17) 由 O169）
  (c) 窗啟用速度 m   ：m = 5, 6, 7（O169 寫 m ∈ {5,6,7}）
  (d) 群延遲 C       ：−0.1697（本 O 舊）vs −φ⁻³（O169 判）

判據：Pantheon+ 1701 SNe 全協方差 χ²，M 為唯一擬合參數（同 scripts/05 管線）。
本支**只報數，不落判詞**（判詞留 docs/06 §診斷）。
"""
import numpy as np
import math
import json

C_LIGHT = 299792.458
R_WORLD = 4129.94
PHI = (1 + math.sqrt(5)) / 2
N = 44
NP_RATIO = 4*math.sin(7*math.pi/88)**2 / (4*math.sin(20*math.pi/88)**2)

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
        if len(parts) < len(header):
            continue
        zs.append(float(parts[col['zCMB']]))
        mb.append(float(parts[col['m_b_corr']]))
zs = np.array(zs); mb = np.array(mb)
Nsn = len(zs)

with open(cov_path) as f:
    n_dim = int(f.readline().strip())
cov = np.loadtxt(cov_path, skiprows=1).reshape(n_dim, n_dim)
cov_inv = np.linalg.inv(cov)
ell = np.log(1+zs)/np.log(4)


def fit_M(mu_model):
    J = np.ones(Nsn)
    return (J @ cov_inv @ (mb - mu_model)) / (J @ cov_inv @ J)


def chi2_of_E(E, alpha=NP_RATIO):
    """給 E(ℓ)，組 D_A、D_L、μ，擬合 M，回 χ²。"""
    Da = R_WORLD*(1 - 4**(-ell))*E
    DL = (1+zs)**(1-alpha)*Da
    mu0 = 5*np.log10(DL*1e6/10)
    M = fit_M(mu0)
    r = mb - (mu0 + M)
    return float(r @ cov_inv @ r), float(M)


# ---------- ⟨sec⟩ 表 ----------
SEC = np.array([1.0/math.cos(math.pi*n/88) for n in range(1, 29)])
SEC_CUM = np.cumsum(np.concatenate(([0.0], SEC)))
def sec_mean(K):
    return SEC_CUM[K]/K

z_of_ell = 4**ell - 1
K_of_ell = np.clip(np.round(7*(3 + z_of_ell/17)), 1, 28).astype(int)
SECM = SEC_CUM[K_of_ell]/K_of_ell          # 逐 SN 的 ⟨sec⟩

print("="*74)
print("O140/18 — 「窗律全負」歸因診斷（Pantheon+ 1701 SNe，全協方差）")
print("="*74)
print(f"SNe N = {Nsn}   z ∈ [{zs.min():.5f}, {zs.max():.4f}]   "
      f"ℓ ∈ [{ell.min():.5f}, {ell.max():.5f}]")
print(f"ℓ 分位：中位 {np.median(ell):.4f}  |  ℓ<0.3 佔 {(ell<0.3).mean()*100:.1f}%  "
      f"|  ℓ<0.5 佔 {(ell<0.5).mean()*100:.1f}%")
print("⟨sec⟩(1..K) 逐 SN：min %.6f  max %.6f （K 範圍 %d–%d）" % (SECM.min(), SECM.max(), K_of_ell.min(), K_of_ell.max()))
print("⟨sec⟩(1..21) = %.9f   ⟨sec⟩(1..28) = %.9f" % (sec_mean(21), sec_mean(28)))
print()

# ---------- 變體 ----------
variants = {}

# V0 本 O 舊式（C = −0.1697，斜率 2φ⁻¹，(1−4^{−ℓ}) 因子）
variants['V0 舊式 C=−0.1697'] = (
    1 + 2/PHI*ell - 0.1697*(ell-0.5)*(1-4**(-ell)))
# V0b 同一結構但 C = −φ⁻³（O169 判的 C 值），隔離「C 值」單一變因
variants['V0b 舊結構 C=−φ⁻³'] = (
    1 + 2/PHI*ell - PHI**-3*(ell-0.5)*(1-4**(-ell)))
# V0c 舊斜率但無 δ
variants['V0c 純 1+2φ⁻¹ℓ'] = 1 + 2/PHI*ell

# V1–V3 O169 窗律，m 掃描（⟨sec⟩ 隨 K(z) 變）
for m in (5, 6, 7):
    variants[f'V{m-4} O169 窗 m={m}'] = 1 + ell + (SECM-1)*(1-4**(-m*ell))

# V4 窗律但 K 固定 21（= 移除 K(z) 的 z 依賴，⟨sec⟩ 常數）
variants['V4 窗 m=6, K≡21'] = 1 + ell + (sec_mean(21)-1)*(1-4**(-6*ell))

# V5 O169 高 ℓ 漸近式（窗關閉）
variants['V5 O169 漸近 ℓ+⟨sec⟩'] = ell + SECM

# V6 純仿射（O169 低 ℓ 端點式）
variants['V6 純仿射 ℓ+1.11911398'] = ell + 1.11911398

# V7 無任何修正
variants['V7 純 1+ℓ'] = 1 + ell

# V8 O169 漸近 + 常數 ⟨sec⟩_{21}
variants['V8 漸近 l+sec21'] = ell + sec_mean(21)

print("-"*74)
print(f"{'變體':<28}{'χ²':>10}{'Δχ² vs ΛCDM':>16}{'M':>10}")
print("-"*74)

CHI2_LCDM = 2002.1   # scripts/05 同管線、同數據（Planck 參數，零擬合距離）
results = {}
for name, E in variants.items():
    c2, M = chi2_of_E(E)
    results[name] = {'chi2': c2, 'M': M, 'dchi2': c2 - CHI2_LCDM}
    print(f"{name:<28}{c2:>10.1f}{c2-CHI2_LCDM:>+16.1f}{M:>10.4f}")

print("-"*74)

# ---------- 低 ℓ 斜率：各變體在 Pantheon+ 樣本內的有效斜率 ----------
print()
print("各變體在小 ℓ 的局部斜率 dE/dℓ（ℓ = 0.01, 0.05, 0.1, 0.2）：")
print(f"{'變體':<28}{'ℓ=0.01':>10}{'0.05':>10}{'0.10':>10}{'0.20':>10}")
probe = np.array([0.01, 0.05, 0.10, 0.20])
for name, E in variants.items():
    vals = []
    for l in probe:
        h = 1e-6
        e1 = np.interp(l-h, ell, E) if np.isscalar(E) else None
        # 直接重算 E 在該 ℓ（以逐 SN 陣列不可用，改解析評估）
        z_p = 4**l - 1
        K_p = int(np.clip(np.round(7*(3+z_p/17)), 1, 28))
        secm_p = sec_mean(K_p)
        if name.startswith('V0 舊式'):
            v = 1 + 2/PHI*l - 0.1697*(l-0.5)*(1-4**(-l))
        elif name.startswith('V0b'):
            v = 1 + 2/PHI*l - PHI**-3*(l-0.5)*(1-4**(-l))
        elif name.startswith('V0c'):
            v = 1 + 2/PHI*l
        elif 'm=' in name and 'K≡21' not in name:
            m = float(name.split('m=')[1])
            v = 1 + l + (secm_p-1)*(1-4**(-m*l))
        elif 'K≡21' in name:
            v = 1 + l + (sec_mean(21)-1)*(1-4**(-6*l))
        elif name.startswith('V5'):
            v = l + secm_p
        elif name.startswith('V6'):
            v = l + 1.11911398
        elif name.startswith('V7'):
            v = 1 + l
        elif name.startswith('V8'):
            v = l + sec_mean(21)
        else:
            v = float('nan')
        h = 1e-6
        # 數值微分（同式重評）
        def Eval(x):
            z_x = 4**x - 1
            K_x = int(np.clip(np.round(7*(3+z_x/17)), 1, 28))
            sx = sec_mean(K_x)
            if name.startswith('V0 舊式'):
                return 1 + 2/PHI*x - 0.1697*(x-0.5)*(1-4**(-x))
            if name.startswith('V0b'):
                return 1 + 2/PHI*x - PHI**-3*(x-0.5)*(1-4**(-x))
            if name.startswith('V0c'):
                return 1 + 2/PHI*x
            if 'm=' in name and 'K≡21' not in name:
                mm = float(name.split('m=')[1])
                return 1 + x + (sx-1)*(1-4**(-mm*x))
            if 'K≡21' in name:
                return 1 + x + (sec_mean(21)-1)*(1-4**(-6*x))
            if name.startswith('V5'):
                return x + sx
            if name.startswith('V6'):
                return x + 1.11911398
            if name.startswith('V7'):
                return 1 + x
            if name.startswith('V8'):
                return x + sec_mean(21)
            return float('nan')
        slope = (Eval(l+h) - Eval(l-h))/(2*h)
        vals.append(slope)
    print(f"{name:<28}" + "".join(f"{v:>10.3f}" for v in vals))

# ---------- 第二層：隔離 D_L 層（Etherington 違反指數 α = 1−n/p）----------
print()
print("="*74)
print("第二層：α 掃描（D_L = (1+z)^(1−α)·D_A）。α=0 ⟹ 標準 Etherington")
print("="*74)
print(f"{'變體':<28}" + "".join(f"{'a=%.2f'%a:>12}" for a in (0.0, 0.0713, 0.142618)))
print("-"*74)
for name, E in variants.items():
    row = ""
    for a in (0.0, 0.0713, 0.142618):
        c2, _ = chi2_of_E(E, alpha=a)
        row += f"{c2:>12.1f}"
    print(f"{name:<28}" + row)
print("-"*74)
print("（a=0 行 = 標準 Etherington；a=0.142618 = 本 O O76 值）")

# ---------- 第三層：α 精掃（檢 α 與 E 斜率之簡併）----------
print()
print("="*74)
print("第三層：α 精掃 —— 檢「Etherington 違反 α」與「E 斜率」是否簡併")
print("="*74)
alphas = np.arange(-0.10, 0.301, 0.02)
hdr = "".join(f"{a:>8.2f}" for a in alphas)
print(f"{'變體':<26}{hdr}")
for name in ('V0 舊式 C=−0.1697', 'V0c 純 1+2φ⁻¹ℓ',
             'V2 O169 窗 m=6', 'V5 O169 漸近 ℓ+⟨sec⟩', 'V7 純 1+ℓ'):
    E = variants[name]
    chis = [chi2_of_E(E, alpha=float(a))[0] for a in alphas]
    best = int(np.argmin(chis))
    print(f"{name:<26}" + "".join(f"{c:>8.0f}" for c in chis))
    print(f"{'  → 最佳':<26}α* = {alphas[best]:+.2f}  χ²_min = {chis[best]:.1f}"
          f"  (vs ΛCDM 2002.1：{chis[best]-2002.1:+.1f})")
print("-"*74)
print("讀法：若 α* 隨 E 斜率單調移動，則兩者簡併，SNe 單獨不可分離。")
print("="*74)

print()
print("="*74)
print("NOTE: 本支只報數。判詞見 docs/06 §「窗律全負」歸因；不落 PASS/FAIL。")
print("="*74)

with open('/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o140_finite_spectral_relativity/data/da_window_diagnosis.json', 'w') as f:
    json.dump({'chi2_lcdm': CHI2_LCDM, 'n_sn': int(Nsn),
               'ell_range': [float(ell.min()), float(ell.max())],
               'sec21': sec_mean(21), 'sec28': sec_mean(28),
               'variants': results}, f, indent=2)
print("saved data/da_window_diagnosis.json")