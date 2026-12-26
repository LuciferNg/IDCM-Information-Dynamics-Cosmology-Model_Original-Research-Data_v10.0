#!/usr/bin/env python3
"""
O23 10_sa1_power_reexam.py — 殘留 SA1：功效再核（自我否證）
============================================================
凍結判準（先寫死，後算）
-----------------------
R-SA1  SA1 原判（🔴 永久 underpowered，需 ~248 節點）係基於 **Fisher 2×2 二分化**
       檢定（12 vs 48，四分表）。本支問：該判詞係**信息論硬界**抑或**統計量選擇 artifact**？

  判準 L1  若連續統計量（Spearman ρ / Welch t）在 n=60 下功效 ≥ 0.5 ⟹ SA1 為
           統計量 artifact，必須由 🔴 降 🟡（並撤回「永久」字眼）
  判準 L2  若 n=60 下功效 < 0.2 ⟹ SA1 為真（信息論硬界），維持 🔴
  判準 L3  二分化的功效損失：比對 Fisher 2×2 功效 vs 同一效應量下連續統計量功效
           （此為「把連續信號斬成兩格」之量化代價）

方法
----
① Fisher exact 2×2 功效：monte-carlo 精確模擬（10^5 replicates, 原假設 p1=0.75, p2=0.58333）
   ＋ 掃 n 求達 80% 功效所需樣本量
② Spearman ρ 功效：解析（Fisher z）＋ 對照 i.i.d. 虛無 sd（1/√(n−1)）與
   ★旋轉虛無 sd（09 實測 0.1127 —— A₅ 剛性令有效樣本量增大）
③ Welch t 功效：非中心 t 解析 ＋ 模擬
④ **有效樣本量**：n_eff = 1/sd² + 1（由旋轉虛無 sd 反推）⟹ 量化 A₅ 組態之信息增益
⑤ 情境表：n = 60 / 103 / 120（A₅ 全軌道）/ 137 / 248

seed 固定；全部功效值用 MC 標準誤報（√(p(1−p)/N)）。
"""
import numpy as np
from scipy import stats
import json
import os

OUTDIR = ('/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/'
          'open_problems_fresh/o23_zeroE_sign_match/data')
os.makedirs(OUTDIR, exist_ok=True)
SEED = 20261226
N_MC = 200_000
ALPHA = 0.05

rng = np.random.default_rng(SEED)

# ============ 觀測效應量（來自 01/09，非重新擬合） ============
P1_OBS = 9 / 12          # ΔE=0 匹配率 0.75
P2_OBS = 28 / 48         # 非 ΔE=0 匹配率 0.583333…
RHO_OBS = 0.2405960306   # Spearman ρ
SD_RHO_ROT = 0.112729    # 09 旋轉虛無實測 sd @ n=60
SD_RHO_IID = 0.130123    # 09 i.i.d. 虛無實測 sd @ n=60（≈1/√59=0.130189）
TSTAT_OBS = -1.912597    # Welch t
COLD_MEAN, HOT_MEAN = -12.4067, 9.9077
DT_OBS = COLD_MEAN - HOT_MEAN   # −22.3144 μK
# 合併 sd：由 t 與 ΔT 反推（t = ΔT/se, se=√(s²/30+s²/30)=s√(2/30)）
SE_OBS = abs(DT_OBS / TSTAT_OBS)
S_POOL = SE_OBS / np.sqrt(2 / 30)

print('=' * 78)
print('O23 10_sa1_power_reexam — 殘留 SA1 功效再核（自我否證）')
print('=' * 78)
print(f'  觀測效應量：p1={P1_OBS:.6f}  p2={P2_OBS:.6f}  ρ={RHO_OBS:.6f}  '
      f'ΔT={DT_OBS:.4f} μK  s_pool={S_POOL:.4f} μK')
print(f'  MC N={N_MC}  α={ALPHA}  SEED={SEED}')

def se_p(p, N=N_MC):
    return float(np.sqrt(p * (1 - p) / N))

# ============================================================
# ① Fisher exact 2×2 功效
# ============================================================
print(f'\n{"="*78}')
print('① Fisher exact 2×2 功效（ΔE=0 n1 vs 非 n2，兩側 α=0.05）')
print('=' * 78)

def fisher_power_mc(n1, n2, p1, p2, n_mc=N_MC, alt='two-sided'):
    """每 replicate 生成 2×2 表，用 fisher_exact 計 p。向量化近似：用超幾何尾。"""
    k1 = rng.binomial(n1, p1, n_mc)
    k2 = rng.binomial(n2, p2, n_mc)
    sig = np.zeros(n_mc, dtype=bool)
    # 只在可能出現顯著之格子算 exact（其餘必然不顯著）
    cand = np.where(
        ((k1 / n1 - k2 / n2) > 0) &
        (k1 > 0) & (k1 < n1) & (k2 < n2)
    )[0]
    for i in cand:
        a, b = int(k1[i]), int(k2[i])
        _, pv = stats.fisher_exact([[a, n1 - a], [b, n2 - b]])
        sig[i] = pv < ALPHA
    return float(sig.mean())

t_pow_obs = fisher_power_mc(12, 48, P1_OBS, P2_OBS)
print(f'  n1=12, n2=48（觀測配置）功效 = {t_pow_obs:.4f} ± {se_p(t_pow_obs):.4f}'
      f'   ⟹ {"≥0.5" if t_pow_obs>=0.5 else "<0.5"}')

# 掃 n（維持 12:48 = 1:4 比例，即 n1 = n/5）
print(f'\n  掃 n（維持 n1:n2 = 1:4 比例）求 80% 功效：')
scan_n = [60, 80, 100, 120, 160, 200, 248, 300, 400, 500]
scan_rows = []
n80 = None
for n_tot in scan_n:
    n1 = max(2, round(n_tot / 5))
    n2 = n_tot - n1
    pw = fisher_power_mc(n1, n2, P1_OBS, P2_OBS, n_mc=40_000)
    scan_rows.append(dict(n_total=n_tot, n1=n1, n2=n2, power=pw, se=se_p(pw, 40_000)))
    print(f'    n={n_tot:>4} (n1={n1:>3}, n2={n2:>3})  功效={pw:.4f} ± {se_p(pw,40000):.4f}')
    if n80 is None and pw >= 0.8:
        n80 = n_tot
print(f'  ⟹ Fisher 2×2 達 80% 功效所需 n ≈ {n80}')

# ============================================================
# ② Spearman ρ 功效（解析 ＋ 雙虛無）
# ============================================================
print(f'\n{"="*78}')
print('② Spearman ρ 功效（解析 Fisher-z ＋ 對照兩種虛無 sd）')
print('=' * 78)

def rho_power(n, rho, sd, alpha=ALPHA, two_sided=True):
    """以 null sd（實測）為尺度之常態近似功效"""
    z = abs(rho) / sd
    if two_sided:
        zc = stats.norm.ppf(1 - alpha / 2)
        return float(stats.norm.cdf(z - zc) + stats.norm.cdf(-z - zc))
    zc = stats.norm.ppf(1 - alpha)
    return float(stats.norm.cdf(z - zc))

def sd_scale(sd_at60, n):
    """null sd ∝ 1/√(n_eff−1)；由 n=60 之實測 sd 反推 n_eff 後外推"""
    n_eff60 = 1.0 / sd_at60 ** 2 + 1.0
    n_eff = n_eff60 * (n / 60.0)
    return float(1.0 / np.sqrt(n_eff - 1.0)), float(n_eff60)

neff_iid = 1.0 / SD_RHO_IID ** 2 + 1.0
neff_rot = 1.0 / SD_RHO_ROT ** 2 + 1.0
print(f'  有效樣本量（由 null sd 反推 n_eff = 1/sd² + 1）：')
print(f'    i.i.d. 虛無  n_eff = {neff_iid:.4f}  @ n=60  （理論 1/√59 ⟹ n_eff=60）')
print(f'    ★旋轉虛無  n_eff = {neff_rot:.4f}  @ n=60  ⟹ 信息增益 {neff_rot/60:.4f}×'
      f'（A₅ 剛性：組態方向自由度少於 60 個獨立點）')

for tag, sd60 in [('iid', SD_RHO_IID), ('rot', SD_RHO_ROT)]:
    p2s = rho_power(60, RHO_OBS, sd60, two_sided=True)
    p1s = rho_power(60, RHO_OBS, sd60, two_sided=False)
    z = abs(RHO_OBS) / sd60
    print(f'  [{tag}] n=60：z = {z:.4f}  功效(兩側) = {p2s:.4f}  功效(單側) = {p1s:.4f}')

print(f'\n  達 80% 功效所需 n（兩側）：')
for tag, sd60 in [('iid', SD_RHO_IID), ('rot', SD_RHO_ROT)]:
    for n in range(60, 601):
        sd_n, _ = sd_scale(sd60, n)
        if rho_power(n, RHO_OBS, sd_n, two_sided=True) >= 0.8:
            print(f'    [{tag}]  n ≈ {n}  （sd@n = {sd_n:.6f}）')
            break

# ============================================================
# ③ Welch t 功效
# ============================================================
print(f'\n{"="*78}')
print('③ Welch t 功效（30 cold vs 30 hot，非中心 t 解析 ＋ 模擬）')
print('=' * 78)
ncp = abs(DT_OBS) / SE_OBS
df_welch = 30 + 30 - 2
zc = stats.t.ppf(1 - ALPHA / 2, df_welch)
t_power = float(stats.nct.cdf(-zc, df_welch, ncp) + (1 - stats.nct.cdf(zc, df_welch, ncp)))
print(f'  觀測 t = {TSTAT_OBS:.6f}（|t| = {abs(TSTAT_OBS):.6f}）  ncp = |ΔT|/se = {ncp:.4f}')
print(f'  n=60（30/30）功效（兩側）= {t_power:.4f}')

# MC 交叉核
Tc = rng.normal(COLD_MEAN, S_POOL, (40_000, 30))
Th = rng.normal(HOT_MEAN, S_POOL, (40_000, 30))
tt, pt = stats.ttest_ind(Tc, Th, axis=1, equal_var=False)
t_pow_mc = float((pt < ALPHA).mean())
print(f'  MC 交叉核（N=40000）= {t_pow_mc:.4f} ± {se_p(t_pow_mc, 40000):.4f}  '
      f'（解析 {t_power:.4f}，差 {abs(t_pow_mc-t_power):.4f}）')

print(f'\n  達 80% 功效所需每組 n（平衡設計 2n）：')
for n_grp in range(10, 1001):
    dfn = 2 * n_grp - 2
    zcn = stats.t.ppf(1 - ALPHA / 2, dfn)
    se_n = S_POOL * np.sqrt(2 / n_grp)
    ncp_n = abs(DT_OBS) / se_n
    pw = float(stats.nct.cdf(-zcn, dfn, ncp_n) + (1 - stats.nct.cdf(zcn, dfn, ncp_n)))
    if pw >= 0.8:
        print(f'    每組 n ≈ {n_grp} ⟹ 總 n ≈ {2*n_grp}')
        n_t_total = 2 * n_grp
        break

# ============================================================
# ④ 二分化的信息損失（核心）
# ============================================================
print(f'\n{"="*78}')
print('④ 二分化代價：Fisher 2×2 vs 連續統計量（同一 n=60）')
print('=' * 78)
print(f'  Fisher 2×2 （12 vs 48，斬成四格）  功效 = {t_pow_obs:.4f}')
for tag, sd60 in [('iid', SD_RHO_IID), ('rot', SD_RHO_ROT)]:
    print(f'  Spearman ρ（用盡序數信息）[{tag}] 功效 = {rho_power(60, RHO_OBS, sd60):.4f}')
print(f'  Welch t（用盡連續幅度）            功效 = {t_power:.4f}')
print(f'  ⟹ 二分化令功效由 {min(rho_power(60,RHO_OBS,SD_RHO_ROT), t_power):.4f}'
      f'–{max(rho_power(60,RHO_OBS,SD_RHO_IID), t_power):.4f} 跌到 {t_pow_obs:.4f}'
      f'（損失 {1 - t_pow_obs/max(rho_power(60,RHO_OBS,SD_RHO_IID), t_power):.1%}）')

# ============================================================
# ⑤ 情境表
# ============================================================
print(f'\n{"="*78}')
print('⑤ 情境表（現有 A₅ 資源）')
print('=' * 78)
scen = []
for n_tot, label in [(60, 'O3 正典 60 節點（對蹠歸約）'),
                     (120, 'A₅ 全軌道 120 元素（若可用）'),
                     (248, 'SA1 原判所需 Fisher n')]:
    n1 = max(2, round(n_tot / 5))
    n2 = n_tot - n1
    pw_f = fisher_power_mc(n1, n2, P1_OBS, P2_OBS, n_mc=40_000) if n_tot <= 250 else None
    sd_iid_n, _ = sd_scale(SD_RHO_IID, n_tot)
    sd_rot_n, _ = sd_scale(SD_RHO_ROT, n_tot)
    r = dict(n_total=n_tot, label=label,
             fisher2x2_power=pw_f,
             rho_power_iid=rho_power(n_tot, RHO_OBS, sd_iid_n),
             rho_power_rot=rho_power(n_tot, RHO_OBS, sd_rot_n),
             rho_sd_iid=sd_iid_n, rho_sd_rot=sd_rot_n)
    scen.append(r)
    print(f'  {label}')
    print(f'    n={n_tot}: Fisher 2×2 = {pw_f if pw_f is not None else float("nan"):.4f}  '
          f'ρ[iid] = {r["rho_power_iid"]:.4f}  ρ[rot] = {r["rho_power_rot"]:.4f}')

# ============================================================
# ⑥ 現有 n 之最小可檢效應（核 04 Q7「≥92% 級」主張）
# ============================================================
print(f'\n{"="*78}')
print('⑥ 現有 n=12/48 之最小可檢效應（k2 固定 28，掃 k1）')
print('=' * 78)
mde = []
for k1 in range(8, 13):
    _, pv = stats.fisher_exact([[k1, 12 - k1], [28, 20]])
    mde.append(dict(k1=k1, rate=k1 / 12, p=pv, significant=bool(pv < ALPHA)))
    print(f'  k1={k1:>2}/12 = {k1/12*100:6.2f}%  Fisher p = {pv:.6f}  '
          f'{"✅ 顯著" if pv < ALPHA else "❌ 不顯著"}')
k1_min = next((r['k1'] for r in mde if r['significant']), None)
if k1_min is not None:
    print(f'  ⟹ 最小可檢 k1 = {k1_min}/12 = {k1_min/12*100:.2f}%'
          f'  （04 Q7 原稱「≥92% 級」= {11/12*100:.2f}%）')
else:
    print('  ⟹ 12/12 亦不顯著（不應發生）')

# ============================================================
# ⑦ 不平衡設計之樣本量公式（核 04 Q7 之 124/組 → 248 總）
# ============================================================
print(f'\n{"="*78}')
print('⑦ 不平衡設計樣本量（k = n2/n1 = 4）— 核 04 Q7 之算術')
print('=' * 78)
p1, p2 = P1_OBS, P2_OBS
n1_unb = n2_unb = None
for k_ratio, tag in [(1.0, '平衡設計（04 Q7 所用）'), (4.0, '實際 1:4 不平衡')]:
    pbar = (p1 + k_ratio * p2) / (1 + k_ratio)
    qbar = 1 - pbar
    n1 = ((stats.norm.ppf(0.975) * np.sqrt(pbar * qbar * (1 + 1 / k_ratio)) +
           stats.norm.ppf(0.8) * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2) / k_ratio))
          / (p1 - p2)) ** 2
    if k_ratio == 4.0:
        n1_unb, n2_unb = float(n1), float(n1 * k_ratio)
    print(f'  {tag}：k={k_ratio:g}  p̄={pbar:.6f}  n1≈{n1:.2f}  n2≈{n1*k_ratio:.2f}'
          f'  總 n≈{n1*(1+k_ratio):.1f}')
print(f'  ⟹ 04 Q7 之「124/組 ⟹ 248 總」係**平衡設計**數字；實際 1:4 設計需'
      f' n1≈{n1_unb:.0f} + n2≈{n2_unb:.0f} ≈ {n1_unb+n2_unb:.0f} 總'
      f'（MC 交叉核見 ① 之掃描表）')

# ============================================================
# 判詞
# ============================================================
print(f'\n{"="*78}')
print('R-SA1 判詞（依凍結判準）')
print('=' * 78)
best_cont = max(t_power, rho_power(60, RHO_OBS, SD_RHO_ROT), rho_power(60, RHO_OBS, SD_RHO_IID))
print(f'  n=60 下連續統計量最佳功效 = {best_cont:.4f}')
if best_cont >= 0.5:
    verdict = 'L1'
    print(f'  ⟹ 判準 L1 觸發（功效 ≥ 0.5）：SA1 為**統計量選擇 artifact**，')
    print(f'     必須由 🔴 降 🟡，並撤回「永久 underpowered」字眼。')
    print(f'     正確表述：「Fisher 2×2 二分化在 n=60 下功效僅 {t_pow_obs:.3f}；')
    print(f'     連續統計量功效 {best_cont:.3f}，屬中等，非信息論硬界。」')
elif best_cont < 0.2:
    verdict = 'L2'
    print(f'  ⟹ 判準 L2 觸發（功效 < 0.2）：SA1 為真信息論硬界，維持 🔴。')
else:
    verdict = 'MID'
    print(f'  ⟹ 介於 L1/L2 之間（0.2 ≤ 功效 < 0.5）：SA1 由 🔴 降 🟡（部分可檢）。')

out = dict(
    config=dict(SEED=SEED, N_MC=N_MC, ALPHA=ALPHA),
    observed_effect=dict(p1=P1_OBS, p2=P2_OBS, rho=RHO_OBS, dT=DT_OBS,
                         s_pool=S_POOL, tstat=TSTAT_OBS, se=SE_OBS),
    fisher_power_at_60=t_pow_obs,
    fisher_scan=scan_rows,
    fisher_n80=n80,
    neff_iid=neff_iid, neff_rot=neff_rot, neff_gain=neff_rot / 60.0,
    rho_power_at_60=dict(iid_two=rho_power(60, RHO_OBS, SD_RHO_IID),
                         iid_one=rho_power(60, RHO_OBS, SD_RHO_IID, two_sided=False),
                         rot_two=rho_power(60, RHO_OBS, SD_RHO_ROT),
                         rot_one=rho_power(60, RHO_OBS, SD_RHO_ROT, two_sided=False)),
    welch_power_at_60=t_power, welch_power_mc=t_pow_mc, welch_ncp=ncp,
    scenarios=scen,
    best_continuous_power_at_60=float(best_cont),
    verdict_branch=verdict,
)
with open(f'{OUTDIR}/10_sa1_power_reexam.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print(f'\n  → {OUTDIR}/10_sa1_power_reexam.json')