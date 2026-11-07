#!/usr/bin/env python3
"""
P12 全鏈審計 — 星系團節點真空鏈離線重算 + Fisher4 LEE 校正 (2026-10-20)
======================================================================
動機 (審計發現):
  scripts/10-17 全部硬編碼死路徑 (/home/wsl/Projects/IDCM/IDCM-v10.0/...), 不能重跑;
  目錄 XML (/tmp/psz_all.xml 等) 已失; 但 P5 有 _cat_*.npz 快取 (read-only 可用)。
  另外 docs/05 嘅 Fisher4=3.43σ 由「每目錄 12 個半徑取最顯著」組合而成 ——
  從未做 look-elsewhere 校正 (docs/05 局限已自認)。

本 script (P12-local 重現 + 新校正):
  (1) 由 P5 npz 重算 4 目錄節點真空掃描 (3.0-8.5° step 0.5, N_MC=5000, uniform sphere)
      → 對照 docs/05 記錄值 (0.0048 / 0.0560 / 0.0280 / 0.0627)
  (2) Fisher4 (最顯著半徑) → 對照 3.43σ
  (3) ★ family-wise max-statistic LEE: null 內每迭代重建「4 目錄各自 12 半徑取 min-p → Fisher4」
      → p_LEE; 另報每目錄個別 LEE
  (4) Fisher5 = 4 目錄 best-p + DESI exact@3.0° (由 reverify_desi_exact_p.json 讀) → 對照 5.153σ
輸出: data/cluster_vacuum_reverify.json
"""
import os, json, math, time
import numpy as np
from scipy.stats import chi2 as chi2_dist

HERE = os.path.dirname(os.path.abspath(__file__))
P12 = os.path.dirname(HERE); MAIN = os.path.dirname(P12)
DATA = os.path.join(P12, 'data')
P5 = os.path.join(MAIN, 'p5_crystal_stress', 'data')
CMB = os.path.join(MAIN, 'p4_cmb_cold_spot', 'data')

nodes = np.loadtxt(os.path.join(CMB, 'a5_nodes.txt'))
def uvec(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
NV = uvec(nodes[:, 0], nodes[:, 1])

CATS = [('PSZ1', 'plancksz', 0.0048), ('PSZ2', 'plancksz2', 0.0560),
        ('MCXC', 'mcxc', 0.0280), ('Abell', 'abell', 0.0627)]
RADII = np.arange(3.0, 9.0, 0.5)
N_MC = 5000
rng = np.random.default_rng(42)

def dmin(u):
    return np.degrees(np.arccos(np.clip((u @ NV.T).max(axis=1), -1, 1)))

def counts_at(d, radii):
    return np.array([int((d < r).sum()) for r in radii])

t0 = time.time()
res = {}
mc_counts = {}
for name, key, doc_p in CATS:
    z = np.load(os.path.join(P5, f'_cat_{key}.npz'))
    ra, dec = z['ra'], z['dec']
    u = uvec(ra, dec); d = dmin(u)
    obs = counts_at(d, RADII)
    n = len(ra)
    mc = np.empty((N_MC, len(RADII)), dtype=np.int32)
    chunk = 250
    for i0 in range(0, N_MC, chunk):
        k = min(chunk, N_MC - i0)
        ra_r = np.radians(rng.uniform(0, 360, (k, n)))
        dec_r = np.radians(np.degrees(np.arcsin(rng.uniform(-1, 1, (k, n)))))
        uu = np.stack([np.cos(dec_r)*np.cos(ra_r), np.cos(dec_r)*np.sin(ra_r), np.sin(dec_r)], axis=-1)
        cos = (uu.reshape(-1, 3) @ NV.T).reshape(k, n, -1).max(axis=2)
        dd = np.degrees(np.arccos(np.clip(cos, -1, 1)))
        for j, r in enumerate(RADII):
            mc[i0:i0+k, j] = (dd < r).sum(axis=1)
    p = np.array([(mc[:, j] <= obs[j]).mean() for j in range(len(RADII))])
    jbest = int(np.argmin(p))
    res[name] = {
        'n': n,
        'scan': {f'{RADII[j]:.1f}deg': {'obs': int(obs[j]), 'obs_pct': round(100*obs[j]/n, 2),
                                        'mc_mean': round(float(mc[:, j].mean()), 1),
                                        'p_deficit': round(float(p[j]), 4)} for j in range(len(RADII))},
        'p_best': round(float(p[jbest]), 4), 'r_best': float(RADII[jbest]),
        'doc_p_recorded': doc_p,
        'abs_diff_from_doc': round(abs(float(p[jbest]) - doc_p), 4),
    }
    mc_counts[name] = mc
    print(f"{name}: n={n}  best r={RADII[jbest]:.1f}°  p={p[jbest]:.4f} (docs 記錄 {doc_p})")

# ---------- Fisher4 (best-radius, 照 docs/05 方法) ----------
def fisher(pvals):
    chi2 = -2.0 * sum(math.log(max(p, 1e-300)) for p in pvals)
    df = 2 * len(pvals)
    return float(chi2), df, float(chi2_dist.sf(chi2, df)), float(np.sqrt(chi2_dist.isf(chi2_dist.sf(chi2, df), 1))**2)

pbest = [res[n]['p_best'] for n, _, _ in CATS]
chi2_4, df4, p_f4, _ = fisher(pbest)
z4_naive = float(np.sqrt(chi2_dist.isf(p_f4, 1))) if 0 < p_f4 < 1 else 99.0
print(f"\nFisher4 (best-radius): χ²={chi2_4:.2f} df={df4} p={p_f4:.6g} → 1-dof z≈{z4_naive:.3f}")

# ---------- LEE: max-statistic null ----------
# 每迭代 i: 每目錄用 rank-based p_ij (自身納入, 偏保守方向中性), 取 min over radii → F_i
F_mc = np.empty(N_MC)
rankp = {}
for name in mc_counts:
    mc = mc_counts[name]
    # rank p: (#{mc_kj <= mc_ij}) / N_MC  (含自身, 最小 1/N_MC)
    rp = np.empty_like(mc, dtype=float)
    for j in range(mc.shape[1]):
        col = mc[:, j]
        order = np.argsort(col, kind='mergesort')
        ranks = np.empty(N_MC, dtype=float)
        sorted_col = col[order]
        # 用 searchsorted 取「≤」位置 (右側)
        ranks[order] = np.searchsorted(sorted_col, col[order], side='right') / N_MC
        rp[:, j] = ranks
    rankp[name] = rp
# Fisher per iteration: 每目錄 min_j rp → ln
mins = np.column_stack([rankp[n].min(axis=1) for n, _, _ in CATS])  # (N_MC, 4)
F_mc = -2.0 * np.log(np.maximum(mins, 1e-300)).sum(axis=1)
F_obs = -2.0 * sum(math.log(max(p, 1e-300)) for p in pbest)
p_lee = float((F_mc >= F_obs).mean())
z_lee = float(np.sqrt(chi2_dist.isf(p_lee, 1))) if 0 < p_lee < 1 else 99.0
print(f"LEE (family=max, 12 半徑 × 4 目錄): p_LEE={p_lee:.4f} → z_LEE≈{z_lee:.3f}")

# 每目錄個別 LEE
per_cat_lee = {}
for name in mc_counts:
    obs_pmin = res[name]['p_best']
    pm = rankp[name].min(axis=1)
    per_cat_lee[name] = {'p_min_obs': obs_pmin,
                         'p_lee_single': round(float((pm <= obs_pmin).mean()), 4)}
    print(f"  {name}: p_min={obs_pmin:.4f} 單目錄 LEE p={per_cat_lee[name]['p_lee_single']:.4f}")

# ---------- Fisher5 (+ DESI exact) ----------
d_desi = json.load(open(os.path.join(DATA, 'reverify_desi_exact_p.json')))['p12_exact_binom_validation_20261018']
p_desi = d_desi['exact']['3.0']['p_exact_binom']
chi2_5, df5, p_f5, _ = fisher(pbest + [p_desi])
z5 = float(np.sqrt(chi2_dist.isf(p_f5, 1)))
print(f"Fisher5 (+DESI exact p={p_desi:.3e}): χ²={chi2_5:.2f} df={df5} p={p_f5:.6g} → z≈{z5:.3f} (docs/06 5.153σ)")

# Fisher5 之 LEE (只校正 4 目錄半徑族; DESI 3.0° 係事前指定)
F5_mc = -2.0 * (np.log(np.maximum(mins, 1e-300)).sum(axis=1) + math.log(p_desi))
F5_obs = -2.0 * (sum(math.log(max(p, 1e-300)) for p in pbest) + math.log(p_desi))
p_lee5 = float((F5_mc >= F5_obs).mean())
z_lee5 = float(np.sqrt(chi2_dist.isf(p_lee5, 1))) if 0 < p_lee5 < 1 else 99.0
print(f"Fisher5 LEE (cluster radii family): p_LEE={p_lee5:.4f} → z_LEE≈{z_lee5:.3f}")

out = {'p12_cluster_vacuum_reverify_20261020': {
    'method': 'P5 npz 快取離線重算;uniform sphere MC;N_MC=5000;seed=42;radii 3.0-8.5 step 0.5',
    'catalogs': res,
    'fisher4_best_radius': {'pvals': pbest, 'chi2': chi2_4, 'df': df4, 'p': p_f4, 'z_naive': z4_naive},
    'lee': {'family': '4 目錄 × 12 半徑 max-statistic', 'p_lee': p_lee, 'z_lee': z_lee,
            'F_obs': F_obs, 'F_null_mean': round(float(F_mc.mean()), 2),
            'F_null_sd': round(float(F_mc.std()), 2), 'per_catalog': per_cat_lee},
    'fisher5_with_desi': {'pvals': pbest + [p_desi], 'chi2': chi2_5, 'df': df5, 'p': p_f5, 'z': z5,
                          'p_lee_cluster_family': p_lee5, 'z_lee_cluster_family': z_lee5},
    'runtime_s': round(time.time() - t0, 1),
}}
json.dump(out, open(os.path.join(DATA, 'cluster_vacuum_reverify.json'), 'w'), indent=2, ensure_ascii=False)
print(f"\n已存 data/cluster_vacuum_reverify.json  ({time.time()-t0:.0f}s)")