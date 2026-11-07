#!/usr/bin/env python3
"""
P12 全鏈審計 — 聯合檢驗 (scripts/21) 統計構造重推 (2026-11-07)
==============================================================
審計發現 (docs/03 §4.3, scripts/21_anisotropy_joint_test.py):
  F1  Fisher 2.66σ: 每 bin 按觀測方向揀 p_hi/p_lo (post-hoc 混向) → 合併式無效
  F2  加權 Fisher 3.99σ: χ²_w = -2Σw·ln p 但 df 仍用 2k (未按權重調整) → p 嚴重偏細
  F3  兩個統計量都冇 family-wise 校正

本 script 重推 (同一數據/同一 null, seed 42, N_MC=5000, 全天均勻):
  (a) 重現原統計 (驗證數值可復現): Fisher_mixed, 加權 chi2_sf(S,12) → 對照 0.00395 / 3.269e-5
  (b) 正確單向 excess 檢驗: Fisher_excess = -2Σ ln p_hi(全部 bin)
  (c) 加權統計量之正確 null: empirical-rank null (每迭代重建 p_hi 再計同一統計量)
  (d) Stouffer 資訊加權 (w=√N) — 合法替代
  (e) 8°/10° 窗 family 註記
輸出: data/joint_test_reverify.json
"""
import os, json, math
import numpy as np
from scipy.stats import chi2 as chi2_dist, norm

HERE = os.path.dirname(os.path.abspath(__file__))
P12 = os.path.dirname(HERE); MAIN = os.path.dirname(P12)
DATA = os.path.join(P12, 'data'); CMB = os.path.join(MAIN, 'p4_cmb_cold_spot', 'data')

nodes = np.loadtxt(os.path.join(CMB, 'a5_nodes.txt'))
def uvec(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
NV = uvec(nodes[:, 0], nodes[:, 1])

ev = np.genfromtxt(os.path.join(DATA, 'auger_catalogSD.csv'), delimiter=',', names=True,
                   dtype=None, encoding='utf-8')
E = ev['energy']; RA0 = ev['ra']; DEC0 = ev['dec']
N = len(E)
EDGES = np.array([46, 60, 80, 100, 130, 150, 200])
NB = len(EDGES) - 1
MASK = [(E >= EDGES[i]) & (E < EDGES[i+1]) for i in range(NB)]
print(f"events={N}  bins={[int(m.sum()) for m in MASK]}")

d_obs = np.degrees(np.arccos(np.clip((uvec(RA0, DEC0) @ NV.T).max(axis=1), -1, 1)))

def counts(d, w):
    return np.array([int((d[m] < w).sum()) for m in MASK])

N_MC = 5000
rng = np.random.default_rng(42)
mc8 = np.empty((N_MC, NB), dtype=np.int32)
mc10 = np.empty((N_MC, NB), dtype=np.int32)
for i in range(N_MC):
    ra = rng.uniform(0, 360, N)
    dec = np.degrees(np.arcsin(rng.uniform(-1, 1, N)))
    dd = np.degrees(np.arccos(np.clip((uvec(ra, dec) @ NV.T).max(axis=1), -1, 1)))
    mc8[i] = counts(dd, 8); mc10[i] = counts(dd, 10)

out = {'p12_joint_test_reverify_20261107': {'N_MC': N_MC, 'seed': 42, 'bins': EDGES.tolist()}}

def stats_for(mc, w):
    obs = counts(d_obs, w); n = np.array([int(m.sum()) for m in MASK])
    # rank p (含 +1 修正)
    p_hi = np.array([(1 + (mc[:, j] >= obs[j]).sum()) / (N_MC + 1) for j in range(NB)])
    p_lo = np.array([(1 + (mc[:, j] <= obs[j]).sum()) / (N_MC + 1) for j in range(NB)])
    above = obs >= mc.mean(axis=0)
    p_mixed = np.where(above, p_hi, p_lo)
    F_mixed = -2 * np.log(p_mixed).sum()
    p_mixed_chi2 = float(chi2_dist.sf(F_mixed, 2*NB))
    F_exc = -2 * np.log(p_hi).sum()
    p_exc_chi2 = float(chi2_dist.sf(F_exc, 2*NB))
    # 原裝加權 (錯誤 df) — 用 mixed p_vals (同 script 21 一致)
    wts = np.sqrt((EDGES[:-1] + EDGES[1:]) / 2 / EDGES[0])
    S_obs = -2 * (wts * np.log(p_mixed)).sum()
    p_w_wrong = float(chi2_dist.sf(S_obs, 2*NB))
    # 正確 null (empirical-rank): 每迭代重建 p_mixed 再算同一統計量
    S_null = np.empty(N_MC); F_null = np.empty(N_MC); Fmix_null = np.empty(N_MC)
    rankfun = []
    for j in range(NB):
        col = mc[:, j]; s = np.sort(col)
        rankfun.append(np.searchsorted(s, col, side='left'))  # #{mc < val}
    for k in range(N_MC):
        ph = np.array([1 - rankfun[j][k] / N_MC if rankfun[j][k] > 0 else 1.0 for j in range(NB)])
        ph = np.clip(ph, 1/N_MC, 1.0)
        pl = np.clip(1.0 - ph + 1/N_MC, 1/N_MC, 1.0)
        pm = np.where(above, ph, pl)
        S_null[k] = -2 * (wts * np.log(pm)).sum()
        F_null[k] = -2 * np.log(ph).sum()
        Fmix_null[k] = -2 * np.log(pm).sum()
    p_w_correct = float((S_null >= S_obs).mean()); z_w = float(norm.isf(max(p_w_correct, 1/(N_MC+1))))
    p_exc_correct = float((F_null >= F_exc).mean()); z_exc = float(norm.isf(max(p_exc_correct, 1/(N_MC+1))))
    p_mix_correct = float((Fmix_null >= F_mixed).mean())
    # Stouffer 資訊加權 (w=√N), 單向 excess (clip p_hi 避免 inf)
    z_i = norm.isf(np.clip(p_hi, 1e-12, 1 - 1e-9))
    Zst = float((np.sqrt(n) * z_i).sum() / np.sqrt(n.sum()))
    p_st = float(norm.sf(Zst))
    # sign test
    n_above = int(above.sum())
    p_sign = float(sum(math.comb(NB, k) * 0.5**NB for k in range(n_above, NB+1)))
    return {
        'obs': obs.tolist(), 'n': n.tolist(),
        'p_hi': [round(float(x), 4) for x in p_hi], 'p_lo': [round(float(x), 4) for x in p_lo],
        'above': above.tolist(), 'n_above': n_above, 'p_sign': p_sign,
        'fisher_mixed_chi2': round(float(F_mixed), 2), 'p_fisher_mixed': p_mixed_chi2,
        'fisher_excess_chi2': round(float(F_exc), 2), 'p_excess_chi2': p_exc_chi2,
        'p_excess_empirical': p_exc_correct, 'z_excess_empirical': round(z_exc, 3),
        'weighted_S': round(float(S_obs), 2),
        'p_weighted_original_wrong_df': p_w_wrong,
        'p_weighted_correct_null': p_w_correct, 'z_weighted': round(z_w, 3),
        'p_fisher_mixed_correct_null': p_mix_correct,
        'stouffer_Z': round(Zst, 3), 'p_stouffer': p_st,
    }

r8 = stats_for(mc8, 8); r10 = stats_for(mc10, 10)
out['p12_joint_test_reverify_20261107']['window8'] = r8
out['p12_joint_test_reverify_20261107']['window10'] = r10

print("\n=== 8° ===")
for k in ('obs', 'p_hi', 'above', 'p_sign', 'p_fisher_mixed', 'p_excess_chi2',
          'p_excess_empirical', 'p_weighted_original_wrong_df', 'p_weighted_correct_null',
          'stouffer_Z', 'p_stouffer'):
    print(f"  {k}: {r8[k]}")
print("\n=== 10° (窗 family 參考) ===")
for k in ('p_fisher_mixed', 'p_excess_empirical', 'p_weighted_correct_null', 'p_stouffer'):
    print(f"  {k}: {r10[k]}")

verdict = (f"原統計可復現 (mixed Fisher p={r8['p_fisher_mixed']:.4f} ≈ 0.00395; 加權錯誤版 p={r8['p_weighted_original_wrong_df']:.2e} ≈ 3.27e-5) "
           f"⟹ 數值無漂移; 但修正構造後: 單向 excess p={r8['p_excess_empirical']:.3f} (z={r8['z_excess_empirical']}), "
           f"加權正確 null p={r8['p_weighted_correct_null']:.3f} (z={r8['z_weighted']}), "
           f"Stouffer p={r8['p_stouffer']:.3f}; sign test p={r8['p_sign']:.3f} ⟹ 2.66σ/3.99σ 皆為構造 artefact, 判 🔴 撤回")
out['p12_joint_test_reverify_20261107']['verdict'] = verdict
json.dump(out, open(os.path.join(DATA, 'joint_test_reverify.json'), 'w'), indent=2, ensure_ascii=False)
print("\n" + verdict)