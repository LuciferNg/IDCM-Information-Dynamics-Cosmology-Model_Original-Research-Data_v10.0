#!/usr/bin/env python3
"""
O23 08_ck1_leave_one_out.py — 殘留 CK1：留一法影響力審計
========================================================
問題（源自 06_derivation_coloring_structure.md）：
  「剔除 node 0 後匹配率回落多少」從未量測。
延伸（本輪凍結判準）：
  R-CK1  任一單節點（尤其 node 0 = 冷斑中心, hop=0, T=−134.19 μK）
         係否足以獨力支撐 ρ=0.2406 / Welch t=−1.913
  判死線：若 |Δρ| 中位數 < 0.02 且全部 LOO Fisher p > 0.05
          ⟹ 信號非單點 artifact（可以講「唔係靠一粒節點」）

方法：
  ① 基線（全 60）四統計量：match / Fisher / Spearman ρ / Welch t
  ② 刪一節點（60 次）→ 全部重算 → LOO 分佈
  ③ 影響力排序：|Δρ|、|Δt|
  ④ ΔE=0 子集留一（12 次）→ 9/12 → 8/11 之變化
  ⑤ 累進刪除（按 |Δρ| 由大到小）→ 信號崩塌點

三地圖（SMICA/NILC/Commander）全跑，確保 CK1 判詞非單圖 artifact。
"""
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy import stats
import os
import json

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
NODES_FILE = f'{BASE}/cmb_cold_spot/data/a5_nodes.txt'
NODE_TEMPS = f'{BASE}/o3_node_temperatures/data/node_temps.txt'
SMOOTH_CACHE = f'{BASE}/o5_catalog_compare/data/smooth_cache'
OUTDIR = f'{BASE}/o23_zeroE_sign_match/data'
os.makedirs(OUTDIR, exist_ok=True)

N_ROT = 0  # 本支不做旋轉

# ============ 載入（與 03 完全相同之 convention） ============
nodes_radec = np.loadtxt(NODES_FILE)
sc = SkyCoord(ra=nodes_radec[:, 0] * u.deg, dec=nodes_radec[:, 1] * u.deg, frame='icrs')
gal = sc.galactic
node_l, node_b = gal.l.deg, gal.b.deg

nd = np.loadtxt(NODE_TEMPS, comments='#')
node_idx = nd[:, 0].astype(int)
node_color = nd[:, 1].astype(int)  # 1 = cold, 0 = hot
node_hop = nd[:, 5].astype(int)

assert len(node_idx) == 60 and len(node_l) == 60
# 座標一致性核（同 03）：node_temps 內 l,b 只存 2 位小數（捨入），
# 與 a5_nodes ICRS→Galactic 精確值差 ≤ 0.00499°（0.3 arcmin）。
# ⚠️ C6（2026-12-26 溯源）：該捨入令 9/60 節點落喺相鄰 nside2048 pixel
#    （pixel = 1.718 arcmin），最大 ΔT = 0.4388 μK、RMS 0.0752 μK，
#    但符號匹配 37/60 **完全不變**。node_temps 嘅 T 欄係用**精確座標**抽，
#    故本支一律用 node_l/node_b（精確）作 canonical，與 03 及 O3 一致。
_dl = np.abs((nd[:, 3] - node_l + 180) % 360 - 180)
_db = np.abs(nd[:, 4] - node_b)
assert _dl.max() < 0.01, f'l 座標差異過大: {_dl.max():.6f}°'
assert _db.max() < 0.01, f'b 座標差異過大: {_db.max():.6f}°'
print(f'  [座標核] l,b 捨入差 max = {_dl.max():.6f}° / {_db.max():.6f}° '
      f'(< 0.01°，屬 2dp 捨入，非不一致)')

ZERO_E = {10, 12, 19, 22, 23, 25, 28, 32, 37, 40, 45, 46}
is_zeroE = np.array([i in ZERO_E for i in node_idx])

maps = {
    'SMICA': f'{SMOOTH_CACHE}/smica2_smooth4.17.fits',
    'NILC': f'{SMOOTH_CACHE}/nilc2_smooth4.17.fits',
    'Commander': f'{SMOOTH_CACHE}/commander_smooth4.17.fits',
}

def load_T(fpath):
    m = hp.read_map(fpath, verbose=False)
    nside = hp.get_nside(m)
    pix = hp.ang2pix(nside, node_l, node_b, lonlat=True)
    return m[pix] * 1e6  # μK

def sign_match(T, color):
    return np.where(color == 1, T < 0, T > 0)

def stats_all(T, color, zE, keep=None):
    """回傳單一配置之四統計量。keep = bool mask（None = 全 60）"""
    if keep is None:
        keep = np.ones(len(T), dtype=bool)
    t_, c_, z_ = T[keep], color[keep], zE[keep]
    n = int(keep.sum())
    mt = sign_match(t_, c_)
    n_match = int(mt.sum())
    ze_n, ze_k = int(z_.sum()), int(mt[z_].sum())
    ne_n, ne_k = int((~z_).sum()), int(mt[~z_].sum())
    # Fisher（2×2，兩側）
    if ze_n > 0 and ne_n > 0 and 0 < ze_k < ze_n and 0 < ne_k < ne_n:
        _, p_f = stats.fisher_exact([[ze_k, ze_n - ze_k], [ne_k, ne_n - ne_k]])
    else:
        p_f = float('nan')
    # Spearman：pred_sign vs T（color=1(cold) 期待 T<0 ⟹ pred = -1）
    pred = np.where(c_ == 1, -1.0, 1.0)
    rho, p_rho = stats.spearmanr(pred, t_)
    # Welch：cold vs hot
    cold, hot = t_[c_ == 1], t_[c_ == 0]
    if len(cold) > 1 and len(hot) > 1:
        tstat, p_t = stats.ttest_ind(cold, hot, equal_var=False)
    else:
        tstat, p_t = float('nan'), float('nan')
    return dict(n=n, n_match=n_match, rate=n_match / n if n else float('nan'),
                zeroE_k=ze_k, zeroE_n=ze_n, nonE_k=ne_k, nonE_n=ne_n,
                fisher_p=p_f,
                rho=rho, p_rho=p_rho,
                tstat=tstat, p_t=p_t,
                cold_mean=float(cold.mean()) if len(cold) else float('nan'),
                hot_mean=float(hot.mean()) if len(hot) else float('nan'),
                dT=float(cold.mean() - hot.mean()) if len(cold) and len(hot) else float('nan'))

print('=' * 78)
print('O23 08_ck1_leave_one_out — 殘留 CK1 留一法影響力審計')
print('=' * 78)

results = {}

for mname, fpath in maps.items():
    T = load_T(fpath)
    base = stats_all(T, node_color, is_zeroE)
    print(f'\n{"="*78}')
    print(f'地圖 {mname} — 基線（全 60）')
    print(f'{"="*78}')
    print(f'  match      {base["n_match"]}/{base["n"]} = {base["rate"]*100:.4f}%')
    print(f'  ΔE=0       {base["zeroE_k"]}/{base["zeroE_n"]} = {base["zeroE_k"]/base["zeroE_n"]*100:.2f}%')
    print(f'  非 ΔE=0    {base["nonE_k"]}/{base["nonE_n"]} = {base["nonE_k"]/base["nonE_n"]*100:.2f}%')
    print(f'  Fisher p   {base["fisher_p"]:.6f}')
    print(f'  Spearman ρ {base["rho"]:.6f}  (p = {base["p_rho"]:.6f})')
    print(f'  Welch t    {base["tstat"]:.6f}  (p = {base["p_t"]:.6f})')
    print(f'  ΔT         {base["dT"]:.4f} μK  (cold {base["cold_mean"]:.4f}, hot {base["hot_mean"]:.4f})')

    # ---------- ② 全 LOO ----------
    loo = []
    for i in range(60):
        keep = np.ones(60, dtype=bool)
        keep[i] = False
        s = stats_all(T, node_color, is_zeroE, keep)
        s['removed'] = int(node_idx[i])
        s['d_rho'] = s['rho'] - base['rho']
        s['d_tstat'] = s['tstat'] - base['tstat']
        s['d_rate'] = s['rate'] - base['rate']
        loo.append(s)

    drho = np.array([abs(s['d_rho']) for s in loo])
    dt = np.array([abs(s['d_tstat']) for s in loo])
    fr_p = np.array([s['fisher_p'] for s in loo])
    rho_arr = np.array([s['rho'] for s in loo])

    print(f'\n  --- 全 60 次 LOO ---')
    print(f'  |Δρ|      中位數 {np.median(drho):.6f}  最大 {drho.max():.6f}')
    print(f'  |Δt|      中位數 {np.median(dt):.6f}  最大 {dt.max():.6f}')
    print(f'  ρ 範圍    [{rho_arr.min():.6f}, {rho_arr.max():.6f}]')
    print(f'  LOO Fisher p < 0.05 之次數    {int((fr_p < 0.05).sum())}/60')
    print(f'  LOO Fisher p 最小值           {np.nanmin(fr_p):.6f}')

    # ---------- ③ 影響力排序 ----------
    order = np.argsort(-drho)
    print(f'\n  --- |Δρ| 影響力 Top 8 ---')
    print(f'  {"節點":>4} {"hop":>4} {"色":>3} {"T(μK)":>10} {"Δρ":>11} {"Δρ%":>8} {"Fisher p":>10} {"match":>7}')
    for k in order[:8]:
        s = loo[k]
        i = s['removed']
        idx60 = int(np.where(node_idx == i)[0][0])
        print(f'  {i:>4} {node_hop[idx60]:>4} {"冷" if node_color[idx60]==1 else "熱":>3} '
              f'{T[idx60]:>10.4f} {s["d_rho"]:>11.6f} '
              f'{s["d_rho"]/base["rho"]*100:>7.2f}% {s["fisher_p"]:>10.6f} '
              f'{s["n_match"]:>3}/{s["n"]}')

    # ---------- ⑤ 累進刪除 ----------
    kept = np.ones(60, dtype=bool)
    path = []
    for step in range(1, 11):
        drop_i = int(np.where(node_idx == loo[order[step - 1]]['removed'])[0][0])
        kept[drop_i] = False
        s = stats_all(T, node_color, is_zeroE, kept)
        path.append(dict(step=step, dropped=int(node_idx[drop_i]),
                         kept=int(kept.sum()), rho=s['rho'], p_rho=s['p_rho'],
                         tstat=s['tstat'], p_t=s['p_t'],
                         rate=s['rate'], fisher_p=s['fisher_p']))
    print(f'\n  --- 累進刪除（按 |Δρ| 由大到小，刪 1..10 個） ---')
    print(f'  {"步":>3} {"刪":>4} {"餘":>3} {"ρ":>10} {"p_ρ":>10} {"t":>10} {"p_t":>10} {"rate%":>8} {"Fisher p":>10}')
    for r in path:
        print(f'  {r["step"]:>3} {r["dropped"]:>4} {r["kept"]:>3} {r["rho"]:>10.6f} {r["p_rho"]:>10.6f} '
              f'{r["tstat"]:>10.6f} {r["p_t"]:>10.6f} {r["rate"]*100:>8.4f} {r["fisher_p"]:>10.6f}')

    # ---------- node 0 專項 ----------
    i0 = int(np.where(node_idx == 0)[0][0])
    keep0 = np.ones(60, dtype=bool)
    keep0[i0] = False
    s0 = stats_all(T, node_color, is_zeroE, keep0)
    print(f'\n  --- node 0 專項（冷斑中心, hop=0, T={T[i0]:.4f} μK, 色={"冷" if node_color[i0]==1 else "熱"}）---')
    print(f'  剔除後 match   {s0["n_match"]}/{s0["n"]} = {s0["rate"]*100:.4f}%'
          f'   （Δ = {(s0["rate"]-base["rate"])*100:+.4f} pt）')
    print(f'  剔除後 ΔE=0    {s0["zeroE_k"]}/{s0["zeroE_n"]}'
          f'   （Δ = {s0["zeroE_k"]-base["zeroE_k"]:+d}）')
    print(f'  剔除後 ρ       {s0["rho"]:.6f}   （Δ = {s0["rho"]-base["rho"]:+.6f}）')
    print(f'  剔除後 t       {s0["tstat"]:.6f}   （Δ = {s0["tstat"]-base["tstat"]:+.6f}，p={s0["p_t"]:.6f}）')
    print(f'  剔除後 Fisher  p = {s0["fisher_p"]:.6f}')

    # ---------- ④ ΔE=0 子集留一 ----------
    ze_idx = np.where(is_zeroE)[0]
    print(f'\n  --- ΔE=0 子集留一（12 次） ---')
    ze_loo = []
    for gi in ze_idx:
        keep = np.ones(60, dtype=bool)
        keep[gi] = False
        s = stats_all(T, node_color, is_zeroE, keep)
        ze_loo.append(dict(removed=int(node_idx[gi]), zeroE_k=s['zeroE_k'],
                           zeroE_n=s['zeroE_n'], fisher_p=s['fisher_p']))
        print(f'    刪 {int(node_idx[gi]):>2} → ΔE=0 {s["zeroE_k"]}/{s["zeroE_n"]}'
              f' = {s["zeroE_k"]/s["zeroE_n"]*100:.2f}%   Fisher p={s["fisher_p"]:.6f}')
    ze_p = np.array([z['fisher_p'] for z in ze_loo])
    print(f'    ΔE=0 LOO Fisher p < 0.05 之次數  {int((ze_p < 0.05).sum())}/12')

    results[mname] = dict(base=base, loo=loo, path=path, node0=s0, ze_loo=ze_loo,
                          diag=dict(med_drho=float(np.median(drho)),
                                    max_drho=float(drho.max()),
                                    n_fisher_sig=int((fr_p < 0.05).sum()),
                                    min_fisher_p=float(np.nanmin(fr_p)),
                                    rho_min=float(rho_arr.min()),
                                    rho_max=float(rho_arr.max())))

# ============ 判詞 ============
print(f'\n{"="*78}')
print('R-CK1 判詞')
print('=' * 78)
verdicts = {}
for mname, r in results.items():
    d = r['diag']
    cond1 = d['med_drho'] < 0.02
    cond2 = d['n_fisher_sig'] == 0
    verdicts[mname] = dict(cond_med_drho_lt_002=bool(cond1), cond_no_fisher_sig=bool(cond2),
                           pass_both=bool(cond1 and cond2),
                           med_drho=d['med_drho'], max_drho=d['max_drho'],
                           n_fisher_sig=d['n_fisher_sig'], min_fisher_p=d['min_fisher_p'])
    print(f'  {mname:<10} |Δρ|中位={d["med_drho"]:.6f} (<0.02? {cond1})  '
          f'LOO Fisher 顯著次數={d["n_fisher_sig"]}/60 (=0? {cond2})  ⟹ '
          f'{"✅ 非單點 artifact" if cond1 and cond2 else "🔴 存在單點主導"}')

all_ok = all(v['pass_both'] for v in verdicts.values())
# 最大影響力節點，跨圖一致性
top_nodes = {}
for mname, r in results.items():
    order = sorted(range(60), key=lambda k: -abs(r['loo'][k]['d_rho']))
    top_nodes[mname] = [int(r['loo'][k]['removed']) for k in order[:5]]
print(f'\n  Top-5 |Δρ| 節點（跨圖）:')
for mname, tn in top_nodes.items():
    print(f'    {mname:<10} {tn}')
same_top = len(set(map(tuple, top_nodes.values()))) == 1
print(f'  三圖 Top-5 完全一致: {same_top}')
print(f'\n  ★ 綜合判詞: {"✅ R-CK1 通過 — 信號非單點 artifact" if all_ok else "🔴 R-CK1 存在單點主導"}')

out = dict(
    convention='nearest-pixel hp.ang2pix(nside2048, l, b, lonlat=True), map value ×1e6 → μK; 與 03 完全相同',
    zeroE=sorted(ZERO_E),
    verdicts=verdicts, top_nodes=top_nodes, top5_identical_across_maps=same_top,
    combined_pass=bool(all_ok),
    per_map={m: dict(base=r['base'], diag=r['diag'], node0=r['node0'],
                     path=r['path'], ze_loo=r['ze_loo'],
                     loo=[{k: v for k, v in s.items()} for s in r['loo']])
             for m, r in results.items()},
)
with open(f'{OUTDIR}/08_ck1_leave_one_out.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print(f'\n  → {OUTDIR}/08_ck1_leave_one_out.json')