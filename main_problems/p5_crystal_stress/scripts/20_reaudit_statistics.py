#!/usr/bin/env python3
"""
P5 audit-verify 2026-11-12 — 統計構造 re-audit（P12 11-07 handoff 之驗收 + 本 O 真重算）
========================================================================================
入站 handoff 指控（P12 docs/08, 2026-11-07）需逐條實作驗收（skill §0.00）：
  H-a  2.66σ(混向 Fisher) 無效 → 更正 null p≈0.0308 (1.87σ)
  H-b  3.99σ(能量加權 Fisher, df 錯配) 撤回 → 更正 null p≈0.0152 (2.17σ)
  H-c  Fisher4 3.43σ naive 3.451σ ✓ 但無半徑 LEE → family-wise p≈0.0198 (2.33σ)
  H-d  Fisher5 (+DESI) 5.153–5.160σ naive → 同族 LEE 2.33σ; DESI 3.0° 事前指定 4.22σ
  H-e  數據鏈無漂移 (obs 88/134/140 @4.5°)

方法（獨立實作，同數據同 null）：
  A 各向異性: 109 events, 6 bins, 8/10°, MC 5000 uniform (ra,dec) — 復現原式 + empirical-rank null
  B 星系團: 4 目錄 _cat_*.npz, radii 3.0-8.5 step .5, MC 5000 uniform sphere — Fisher4 + family LEE
  C Fisher5: +DESI 3.0° exact binomial（P5 reverify_desi 之 obs/mc_mean）
輸出: data/reaudit_statistics_20261112.json
"""
import os, json, math, csv
import numpy as np
from scipy.stats import chi2 as chi2_dist, norm, binom

HERE = os.path.dirname(os.path.abspath(__file__))
CS   = os.path.dirname(HERE)
SIB  = os.path.dirname(CS)
DATA = os.path.join(CS, 'data')
CMB  = os.path.join(SIB, 'p4_cmb_cold_spot', 'data')
UHE  = os.path.join(SIB, 'p12_uhecrs', 'data')

nodes = np.loadtxt(os.path.join(CMB, 'a5_nodes.txt'))
def uvec(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
NV = uvec(nodes[:, 0], nodes[:, 1])
def dmin(ra, dec):
    return np.degrees(np.arccos(np.clip(uvec(ra, dec) @ NV.T, -1, 1).max(axis=1)))

RNG = np.random.default_rng(20261112)     # 審計 seed（獨立於原 42）
N_MC = 5000
out = {"p5_reaudit_20261112": {"N_MC": N_MC, "seed": 20261112, "handoff_check": {}}}

# ============ A. 各向異性 (H-a / H-b) ============
ra_l, dec_l, E_l = [], [], []
with open(os.path.join(UHE, 'auger_catalogSD.csv')) as f:
    for row in csv.DictReader(f):
        ra_l.append(float(row['ra'])); dec_l.append(float(row['dec'])); E_l.append(float(row['energy']))
RA = np.array(ra_l); DEC = np.array(dec_l); E = np.array(E_l)
EDGES = np.array([46, 60, 80, 100, 130, 150, 200]); NB = len(EDGES) - 1
MASK = [(E >= EDGES[i]) & (E < EDGES[i+1]) for i in range(NB)]
N = len(E)
d_obs = dmin(RA, DEC)
print(f"[A] events={N} bins={[int(m.sum()) for m in MASK]}")

def counts(d, w):
    return np.array([int((d[m] < w).sum()) for m in MASK])

def run_window(w):
    obs = counts(d_obs, w)
    mc = np.empty((N_MC, NB), dtype=np.int32)
    for i in range(N_MC):
        ra = RNG.uniform(0, 360, N); dec = np.degrees(np.arcsin(RNG.uniform(-1, 1, N)))
        mc[i] = counts(dmin(ra, dec), w)
    mean = mc.mean(axis=0); sd = mc.std(axis=0)
    above = obs >= mean
    def ple(col, v):  # p_deficit with +1
        return (1 + int((col <= v).sum())) / (N_MC + 1)
    def phi(col, v):
        return (1 + int((col >= v).sum())) / (N_MC + 1)
    p_hi = np.array([phi(mc[:, j], obs[j]) for j in range(NB)])
    p_lo = np.array([ple(mc[:, j], obs[j]) for j in range(NB)])
    p_mixed = np.where(above, p_hi, p_lo)
    wts = np.sqrt((EDGES[:-1] + EDGES[1:]) / 2 / EDGES[0])
    F_mixed = -2 * np.log(p_mixed).sum()
    S_w = -2 * (wts * np.log(p_mixed)).sum()
    # 原配置（重現）
    p_mixed_orig = float(chi2_dist.sf(F_mixed, 2*NB))
    p_w_orig = float(chi2_dist.sf(S_w, 2*NB))
    # 更正 null: 每迭代自當 obs 重建 p（empirical rank）
    def rank_col(col):
        s = np.sort(col)
        return (np.searchsorted(s, col, side='left') + 1) / (N_MC + 1)   # #{<v}+1
    p_le = np.column_stack([rank_col(mc[:, j]) for j in range(NB)])
    # p_lo_i = P(mc <= mc_i); p_hi_i = 1 - P(mc < mc_i) + 1/(N+1)
    p_lo_i = np.clip(p_le, 1/(N_MC+1), 1.0)
    p_hi_i = np.clip(1 - p_le + 1/(N_MC+1), 1/(N_MC+1), 1.0)
    pm_i = np.where(above, p_hi_i, p_lo_i)
    F_mix_null = -2 * np.log(pm_i).sum(axis=1)
    S_null = -2 * (np.log(pm_i) * wts).sum(axis=1)
    p_mix_emp = float((F_mix_null >= F_mixed).mean())
    p_w_emp = float((S_null >= S_w).mean())
    z_emp = lambda p: float(norm.isf(max(p, 1/(N_MC+1))))
    z_ana = lambda p: float(norm.isf(max(p, 1e-300)))     # analytic chi2 p 唔受 MC 解像度限制
    return {"window_deg": w, "obs": obs.tolist(), "mc_mean": [round(float(x),1) for x in mean],
            "original_fisher_mixed": {"chi2": round(float(F_mixed),2), "p": p_mixed_orig, "z": round(z_ana(p_mixed_orig),3)},
            "original_weighted": {"S": round(float(S_w),2), "p": p_w_orig, "z": round(z_ana(p_w_orig),3)},
            "corrected_mixed_empirical": {"p": p_mix_emp, "z": round(z_emp(p_mix_emp),3)},
            "corrected_weighted_empirical": {"p": p_w_emp, "z": round(z_emp(p_w_emp),3)}}

A8 = run_window(8); A10 = run_window(10)
for tag, r in (("8°", A8), ("10°", A10)):
    print(f"[A] {tag}: orig mixed p={r['original_fisher_mixed']['p']:.5f} ({r['original_fisher_mixed']['z']:.2f}σ)"
          f" | orig weighted p={r['original_weighted']['p']:.3e} ({r['original_weighted']['z']:.2f}σ)"
          f" | corrected mixed p={r['corrected_mixed_empirical']['p']:.4f} ({r['corrected_mixed_empirical']['z']}σ)"
          f" | corrected weighted p={r['corrected_weighted_empirical']['p']:.4f} ({r['corrected_weighted_empirical']['z']}σ)")
out["p5_reaudit_20261112"]["anisotropy"] = {"8deg": A8, "10deg": A10}
out["p5_reaudit_20261112"]["handoff_check"]["H-a_mixed_fisher"] = {
    "claimed_emp_p": 0.0308, "claimed_z": 1.87, "our_emp_p": A8['corrected_mixed_empirical']['p'],
    "our_z": A8['corrected_mixed_empirical']['z']}
out["p5_reaudit_20261112"]["handoff_check"]["H-b_weighted_fisher"] = {
    "claimed_emp_p": 0.0152, "claimed_z": 2.17, "our_emp_p": A8['corrected_weighted_empirical']['p'],
    "our_z": A8['corrected_weighted_empirical']['z']}

# ============ B. 星系團 Fisher4 + LEE (H-c) ============
CATS = [('PSZ1','plancksz'), ('PSZ2','plancksz2'), ('MCXC','mcxc'), ('Abell','abell')]
RADII = np.arange(3.0, 9.0, 0.5)
obs_counts, mc_counts, ns = {}, {}, {}
for name, key in CATS:
    z = np.load(os.path.join(DATA, f'_cat_{key}.npz'))
    ra, dec = z['ra'], z['dec']; n = len(ra); ns[name] = n
    obs_counts[name] = np.array([int((dmin(ra,dec) < r).sum()) for r in RADII])
    mc = np.empty((N_MC, len(RADII)), dtype=np.int32)
    for i in range(N_MC):
        ra_r = RNG.uniform(0, 360, n); dec_r = np.degrees(np.arcsin(RNG.uniform(-1, 1, n)))
        d = dmin(ra_r, dec_r)
        mc[i] = [int((d < r).sum()) for r in RADII]
    mc_counts[name] = mc
    print(f"[B] {name}: n={n} obs@4.5={int(obs_counts[name][3])}")

def p_deficit_cols(mc, obs):
    """每半徑 p_deficit for obs + per-iteration p_deficit matrix."""
    p_obs = np.array([(1 + int((mc[:, j] <= obs[j]).sum())) / (N_MC+1) for j in range(len(RADII))])
    P = np.empty((N_MC, len(RADII)))
    for j in range(len(RADII)):
        s = np.sort(mc[:, j])
        P[:, j] = (np.searchsorted(s, mc[:, j], side='right') + 1) / (N_MC + 1)
    return p_obs, P

p_obs, P_mc = {}, {}
for name, _ in CATS:
    p_obs[name], P_mc[name] = p_deficit_cols(mc_counts[name], obs_counts[name])

pmin_obs = {n: float(p_obs[n].min()) for n, _ in CATS}
r_best = {n: float(RADII[int(np.argmin(p_obs[n]))]) for n, _ in CATS}
F4_obs = -2 * sum(math.log(pmin_obs[n]) for n, _ in CATS)
p4_naive = float(chi2_dist.sf(F4_obs, 8)); z4_naive = float(norm.isf(p4_naive))
print(f"[B] pmin per cat: " + " ".join(f"{n}={pmin_obs[n]:.4f}@{r_best[n]}°" for n, _ in CATS))
print(f"[B] Fisher4 naive: chi2={F4_obs:.3f} p={p4_naive:.6e} z={z4_naive:.3f}σ")

# LEE null: 每迭代 4 目錄各自 min-p over radii → Fisher4
F4_mc = np.zeros(N_MC)
for name, _ in CATS:
    F4_mc += -2 * np.log(P_mc[name].min(axis=1))
p_lee = float((F4_mc >= F4_obs).mean()); z_lee = float(norm.isf(max(p_lee, 1/(N_MC+1))))
per_cat_lee = {}
for name, _ in CATS:
    m = P_mc[name].min(axis=1)
    per_cat_lee[name] = {"p_min_obs": round(pmin_obs[name], 4), "r_best": r_best[name],
                         "lee_single_p": round(float((m <= pmin_obs[name]).mean()), 4)}
print(f"[B] LEE family (4×12): p={p_lee:.4f} → z={z_lee:.3f}σ")
out["p5_reaudit_20261112"]["cluster_vacuum"] = {
    "catalogs": {n: {"n": ns[n], "pmin": round(pmin_obs[n],4), "r_best_deg": r_best[n],
                     "obs_at_4_5": int(obs_counts[n][3])} for n, _ in CATS},
    "fisher4_naive": {"chi2": round(float(F4_obs),3), "p": p4_naive, "z": round(z4_naive,3)},
    "lee_family": {"p": p_lee, "z": round(z_lee,3), "per_catalog": per_cat_lee},
}
out["p5_reaudit_20261112"]["handoff_check"]["H-c_fisher4_lee"] = {
    "claimed_naive_z": 3.451, "our_naive_z": round(z4_naive,3),
    "claimed_lee_p": 0.0198, "claimed_lee_z": 2.33, "our_lee_p": p_lee, "our_lee_z": round(z_lee,3)}

# ============ C. DESI exact @3.0° + Fisher5 (H-d) ============
desi = json.load(open(os.path.join(DATA, 'reverify_desi_dr2.json')))['desi_5th_vacuum_20261017']
d30 = desi['phaseA_scramble']['3.0']
obs30, mc30 = int(d30['obs']), float(d30['mc_mean'])
Nd = int(desi['N']); p_hat = mc30 / Nd
p_exact = float(binom.cdf(obs30, Nd, p_hat)); z_exact = float(norm.isf(max(p_exact, 1e-300)))
print(f"[C] DESI 3.0°: obs={obs30} N={Nd} p_hat={p_hat:.6f} p_exact={p_exact:.4e} z={z_exact:.3f}σ")
F5_obs = F4_obs + (-2 * math.log(p_exact))
p5_naive = float(chi2_dist.sf(F5_obs, 10)); z5_naive = float(norm.isf(p5_naive))
F5_mc = F4_mc + (-2 * math.log(p_exact))
p_lee5 = float((F5_mc >= F5_obs).mean()); z_lee5 = float(norm.isf(max(p_lee5, 1/(N_MC+1))))
print(f"[C] Fisher5 naive: chi2={F5_obs:.3f} p={p5_naive:.4e} z={z5_naive:.3f}σ | LEE(cluster family): p={p_lee5:.4f} z={z_lee5:.3f}σ")
out["p5_reaudit_20261112"]["fisher5"] = {
    "desi_3_0_exact": {"obs": obs30, "N": Nd, "p_hat": p_hat, "p_exact": p_exact, "z": round(z_exact,3)},
    "fisher5_naive": {"chi2": round(float(F5_obs),3), "p": p5_naive, "z": round(z5_naive,3)},
    "lee_cluster_family": {"p": p_lee5, "z": round(z_lee5,3)}}
out["p5_reaudit_20261112"]["handoff_check"]["H-d_fisher5"] = {
    "claimed_naive_z": 5.153, "our_naive_z": round(z5_naive,3),
    "claimed_lee_p": 0.0198, "our_lee_p": p_lee5, "claimed_desi_z": 4.22, "our_desi_z": round(z_exact,3)}
out["p5_reaudit_20261112"]["handoff_check"]["H-e_data_no_drift"] = {
    "our_obs_4_5": {n: int(obs_counts[n][3]) for n, _ in CATS}, "claimed": {"PSZ1":88,"PSZ2":134,"MCXC":140}}

json.dump(out, open(os.path.join(DATA, 'reaudit_statistics_20261112.json'), 'w'), indent=2)
print(f"\n已存 {os.path.join(DATA,'reaudit_statistics_20261112.json')}")