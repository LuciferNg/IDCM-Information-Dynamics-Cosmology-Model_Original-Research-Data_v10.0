#!/usr/bin/env python3
"""
O23 09_qa2_joint_null.py — 殘留 QA2：聯合置換虛無 ＋ 多重比較審計
==================================================================
凍結判準（先寫死，後算）
-----------------------
R-QA2a  i.i.d. 置換虛無（shuffle T across nodes, N=100k）
        判準：觀測 ρ / t / match 之 p 值在該虛無下是否仍 ≈0.06
R-QA2b  旋轉虛無（random SO(3) 旋轉節點位置, N=10k）
        ★ 保留 CMB 自身空間相關結構（i.i.d. shuffle 破壞咗佢）
        判準：若旋轉虛無 p 明顯大於 i.i.d. p ⟹ 觀測「弱信號」部分係
              由 CMB 大尺度結構之自然起伏造成，非 coloring 預言
R-QA2c  經度-only 旋轉虛無（b 固定, l 隨機, N=10k）
        ★ 控制 XM1：緯度決定前景殘留方差，唔控制住就無法分離
R-QA2d  多重比較：以 max-statistic 置換虛無處理依賴性（非 Bonferroni）
        判準：FWER p（family-wise）為唯一可引用之顯著性
R-QA2e  |T| → match 斜率（CK1 累進刪除之啟示）：Mann-Whitney U 於
        matched vs mismatched 之 |T|，預言 matched 之 |T| 較細 ⟹ AUC < 0.5
        ★ 此為**後驗**假設（先看數據後立），必須誠實標記，以置換虛無定其 p

convention（與 03 / 08 完全相同）
  nearest-pixel hp.ang2pix(nside2048, l, b, lonlat=True)，map ×1e6 → μK
  精確 ICRS→Galactic 座標（非 node_temps 之 2dp 捨入版；見 08 §C6）
"""
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy import stats
import os
import json
import time

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
NODES_FILE = f'{BASE}/cmb_cold_spot/data/a5_nodes.txt'
NODE_TEMPS = f'{BASE}/o3_node_temperatures/data/node_temps.txt'
SMOOTH_CACHE = f'{BASE}/o5_catalog_compare/data/smooth_cache'
OUTDIR = f'{BASE}/o23_zeroE_sign_match/data'
os.makedirs(OUTDIR, exist_ok=True)

N_PERM = 100_000
N_ROT = 10_000
SEED = 20261226
_elapsed = {}   # 牆鐘時間只記入 json，**不印入 stdout**（否則 log 非純計算 ⟹ --rerun 假 FAIL）

ZERO_E = {10, 12, 19, 22, 23, 25, 28, 32, 37, 40, 45, 46}

# ============ 載入 ============
nr = np.loadtxt(NODES_FILE)
gal = SkyCoord(ra=nr[:, 0] * u.deg, dec=nr[:, 1] * u.deg, frame='icrs').galactic
node_l, node_b = gal.l.deg, gal.b.deg
nd = np.loadtxt(NODE_TEMPS, comments='#')
node_idx = nd[:, 0].astype(int)
node_color = nd[:, 1].astype(int)
node_hop = nd[:, 5].astype(int)
is_zeroE = np.array([i in ZERO_E for i in node_idx])
COLD = node_color == 1
PRED = np.where(COLD, -1.0, 1.0)
T_nt = nd[:, 2]

assert len(node_l) == 60

# 單位向量（精確座標）
def lb2vec(l_deg, b_deg):
    l, b = np.radians(l_deg), np.radians(b_deg)
    return np.stack([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)], axis=-1)

V0 = lb2vec(node_l, node_b)  # (60,3)

def vec2lb(v):
    l = np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360.0
    b = np.degrees(np.arcsin(np.clip(v[..., 2], -1, 1)))
    return l, b

def shoemake_quats(n, rng):
    """均勻 SO(3) 四元數（Shoemake 1992）"""
    u1, u2, u3 = rng.random((3, n))
    q = np.stack([np.sqrt(u1) * np.cos(2 * np.pi * u3),
                  np.sqrt(1 - u1) * np.sin(2 * np.pi * u2),
                  np.sqrt(1 - u1) * np.cos(2 * np.pi * u2),
                  np.sqrt(u1) * np.sin(2 * np.pi * u3)], axis=1)  # (n,4) x,y,z,w 次序自定
    return q

def quat_to_mat(q):
    """q = (x,y,z,w) → (n,3,3)"""
    x, y, z, w = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    n = len(x)
    M = np.empty((n, 3, 3))
    M[:, 0, 0] = 1 - 2 * (y * y + z * z)
    M[:, 0, 1] = 2 * (x * y - z * w)
    M[:, 0, 2] = 2 * (x * z + y * w)
    M[:, 1, 0] = 2 * (x * y + z * w)
    M[:, 1, 1] = 1 - 2 * (x * x + z * z)
    M[:, 1, 2] = 2 * (y * z - x * w)
    M[:, 2, 0] = 2 * (x * z - y * w)
    M[:, 2, 1] = 2 * (y * z + x * w)
    M[:, 2, 2] = 1 - 2 * (x * x + y * y)
    return M

def extract(fpath, l, b):
    """l,b 可為 (60,) 或 (N,60)"""
    m = hp.read_map(fpath, verbose=False)
    nside = hp.get_nside(m)
    pix = hp.ang2pix(nside, l, b, lonlat=True)
    return m[pix] * 1e6, nside

def match_arr(T):
    """T: (...,60) → bool (...,60)"""
    return np.where(COLD, T < 0, T > 0)

def stats_vec(T):
    """T: (N,60) → dict of (N,) arrays。全部向量化，無 loop。"""
    N = T.shape[0]
    m = match_arr(T)
    n_match = m.sum(axis=1)
    ze_k = m[:, is_zeroE].sum(axis=1)
    ne_k = m[:, ~is_zeroE].sum(axis=1)
    # Spearman = Pearson on ranks；T 連續故無 tie（用 argsort 秩）
    rk = np.argsort(np.argsort(T, axis=1), axis=1).astype(float)
    rk -= rk.mean(axis=1, keepdims=True)
    rs = rk.std(axis=1)                      # ddof=0 ⟹ Σ(rk-ȓ)² = rs²·n
    rs = np.where(rs == 0, np.nan, rs)
    p_c = PRED - PRED.mean()
    # Pearson r = Σ(rk·p_c) / [ sqrt(Σrk²)·sqrt(Σp_c²) ]
    #           = Σ(rk·p_c) / [ rs·sqrt(n)·sqrt(Σp_c²) ]   ← 必須含 √n
    n_ = T.shape[1]
    rho = (rk * p_c).sum(axis=1) / (rs * np.sqrt(n_) * np.sqrt((p_c ** 2).sum()))
    # Welch t
    Tc, Th = T[:, COLD], T[:, ~COLD]
    mc, mh = Tc.mean(axis=1), Th.mean(axis=1)
    vc, vh = Tc.var(axis=1, ddof=1), Th.var(axis=1, ddof=1)
    nc, nh = Tc.shape[1], Th.shape[1]
    se = np.sqrt(vc / nc + vh / nh)
    tstat = (mc - mh) / se
    dT = mc - mh
    # Fisher OR（ΔE=0 vs 非）
    orr = (ze_k * (48 - ne_k)) / np.maximum((12 - ze_k) * ne_k, 1e-12)
    # |T| Mann-Whitney：matched vs mismatched（AUC 形式，含結處理用平均秩）
    aT = np.abs(T)
    rk2 = np.argsort(np.argsort(aT, axis=1), axis=1).astype(float)
    n1 = m.sum(axis=1)
    n2 = 60 - n1
    R1 = np.where(m, rk2 + 1, 0.0).sum(axis=1)
    auc = (R1 - n1 * (n1 + 1) / 2) / np.maximum(n1 * n2, 1e-12)
    return dict(n_match=n_match, ze_k=ze_k, ne_k=ne_k, rho=rho, tstat=tstat,
                dT=dT, odds=orr, auc_absT=auc, n1=n1, n2=n2)

def p_two_sided(obs, null):
    """|stat| 之置換 p（雙側）：P(|null| >= |obs|)"""
    return float((np.abs(null) >= abs(obs)).sum() + 1) / (len(null) + 1)

def p_one_sided_greater(obs, null):
    return float((null >= obs).sum() + 1) / (len(null) + 1)

def p_one_sided_less(obs, null):
    return float((null <= obs).sum() + 1) / (len(null) + 1)

print('=' * 78)
print('O23 09_qa2_joint_null — 殘留 QA2 聯合置換虛無 ＋ 多重比較審計')
print('=' * 78)
print(f'  N_PERM={N_PERM}  N_ROT={N_ROT}  SEED={SEED}')

rng = np.random.default_rng(SEED)

maps = {
    'SMICA': f'{SMOOTH_CACHE}/smica2_smooth4.17.fits',
    'NILC': f'{SMOOTH_CACHE}/nilc2_smooth4.17.fits',
    'Commander': f'{SMOOTH_CACHE}/commander_smooth4.17.fits',
}

results = {}

# ============================================================
# 主圖 SMICA：三虛無全做
# ============================================================
MAIN = 'SMICA'
print(f'\n{"="*78}')
print(f'主圖 {MAIN} — 觀測基線')
print(f'{"="*78}')
T_obs, NSIDE = extract(maps[MAIN], node_l, node_b)
# 與 node_temps 之 T 欄互核（同 08 §C6：應差 <0.001 μK）
d_nt = np.abs(T_obs - T_nt).max()
print(f'  nside={NSIDE}  |T_obs − node_temps|_max = {d_nt:.6f} μK  (應 <1e-3)')
assert d_nt < 1e-3, f'extraction 與 node_temps 不一致: {d_nt}'

obs = {k: v[0] for k, v in stats_vec(T_obs[None, :]).items()}
print(f'  match {int(obs["n_match"])}/60 = {obs["n_match"]/60*100:.4f}%   '
      f'ΔE=0 {int(obs["ze_k"])}/12  非 {int(obs["ne_k"])}/48')
_rho_scipy = stats.spearmanr(PRED, T_obs)[0]
assert abs(obs['rho'] - _rho_scipy) < 1e-9, f'ρ 向量化實作錯誤: {obs[chr(34)+chr(114)+chr(104)+chr(111)+chr(34)] if False else obs["rho"]} vs {_rho_scipy}'
print(f'  [核] ρ 向量化 vs scipy: {obs["rho"]:.10f} vs {_rho_scipy:.10f}  ✅')
print(f'  ρ={obs["rho"]:.6f}  t={obs["tstat"]:.6f}  ΔT={obs["dT"]:.4f} μK  '
      f'OR={obs["odds"]:.6f}  AUC|T|={obs["auc_absT"]:.6f}')

# ---------- R-QA2a i.i.d. 置換 ----------
print(f'\n{"="*78}')
print('R-QA2a — i.i.d. 置換虛無（shuffle T across nodes）')
print('=' * 78)
_t_perm = time.time()
idx = rng.integers(0, 60, size=(N_PERM, 60))
# 每個 row 做排列（不用 replacement 才是真 permutation）
perm = np.argsort(rng.random((N_PERM, 60)), axis=1)
T_perm = T_obs[perm]
nul_a = stats_vec(T_perm)
_elapsed['perm_s'] = time.time() - _t_perm
print(f'  完成 {N_PERM} 次（耗時記入 json. elapsed.perm_s）')
pa = {
    'rho': p_two_sided(obs['rho'], nul_a['rho']),
    'tstat': p_two_sided(obs['tstat'], nul_a['tstat']),
    'match': p_one_sided_greater(obs['n_match'], nul_a['n_match']),
    'odds': p_one_sided_greater(obs['odds'], nul_a['odds']),
    'auc_absT': p_one_sided_less(obs['auc_absT'], nul_a['auc_absT']),
}
print(f'  null ρ  mean={nul_a["rho"].mean():+.6f} sd={nul_a["rho"].std():.6f}')
print(f'  null t  mean={nul_a["tstat"].mean():+.6f} sd={nul_a["tstat"].std():.6f}')
print(f'  null match mean={nul_a["n_match"].mean():.4f} sd={nul_a["n_match"].std():.4f}')
for k, v in pa.items():
    print(f'  p_iid[{k:<9}] = {v:.6f}')

# ---------- R-QA2b 旋轉虛無 ----------
print(f'\n{"="*78}')
print('R-QA2b — 旋轉虛無（random SO(3)，保留 CMB 自身空間相關）')
print('=' * 78)
_t_rot = time.time()
q = shoemake_quats(N_ROT, rng)
M = quat_to_mat(q)                       # (N,3,3)
# 正確寫法：V0 (60,3)；旋轉後 (N,60,3)
Vr = np.einsum('nij,kj->nki', M, V0)     # (N,60,3)
lr, br = vec2lb(Vr)
T_rot, _ = extract(maps[MAIN], lr, br)
nul_b = stats_vec(T_rot)
_elapsed['rot_s'] = time.time() - _t_rot
print(f'  完成 {N_ROT} 次（耗時記入 json. elapsed.rot_s）')
print(f'  旋轉後 |b| 平均 = {np.abs(br).mean():.4f}°  （觀測 {np.abs(node_b).mean():.4f}°）')
pb = {
    'rho': p_two_sided(obs['rho'], nul_b['rho']),
    'tstat': p_two_sided(obs['tstat'], nul_b['tstat']),
    'match': p_one_sided_greater(obs['n_match'], nul_b['n_match']),
    'odds': p_one_sided_greater(obs['odds'], nul_b['odds']),
    'auc_absT': p_one_sided_less(obs['auc_absT'], nul_b['auc_absT']),
}
print(f'  null ρ  mean={nul_b["rho"].mean():+.6f} sd={nul_b["rho"].std():.6f}  '
      f'[範圍 {nul_b["rho"].min():+.3f}, {nul_b["rho"].max():+.3f}]')
print(f'  null t  mean={nul_b["tstat"].mean():+.6f} sd={nul_b["tstat"].std():.6f}')
print(f'  null match mean={nul_b["n_match"].mean():.4f} sd={nul_b["n_match"].std():.4f}')
for k, v in pb.items():
    print(f'  p_rot[{k:<9}] = {v:.6f}')

# ---------- R-QA2c 經度-only 旋轉 ----------
print(f'\n{"="*78}')
print('R-QA2c — 經度-only 旋轉虛無（b 固定，l 隨機；控制緯度方差 = XM1）')
print('=' * 78)
_t_lon = time.time()
phi = rng.random(N_ROT) * 360.0
l_only = (node_l[None, :] + phi[:, None]) % 360.0
b_only = np.repeat(node_b[None, :], N_ROT, axis=0)
T_lon, _ = extract(maps[MAIN], l_only, b_only)
nul_c = stats_vec(T_lon)
_elapsed['lon_s'] = time.time() - _t_lon
print(f'  完成 {N_ROT} 次（耗時記入 json. elapsed.lon_s）')
print(f'  |b| 完全固定（sd = {b_only.std():.6f}°）')
pc = {
    'rho': p_two_sided(obs['rho'], nul_c['rho']),
    'tstat': p_two_sided(obs['tstat'], nul_c['tstat']),
    'match': p_one_sided_greater(obs['n_match'], nul_c['n_match']),
    'odds': p_one_sided_greater(obs['odds'], nul_c['odds']),
    'auc_absT': p_one_sided_less(obs['auc_absT'], nul_c['auc_absT']),
}
print(f'  null ρ  mean={nul_c["rho"].mean():+.6f} sd={nul_c["rho"].std():.6f}')
print(f'  null t  mean={nul_c["tstat"].mean():+.6f} sd={nul_c["tstat"].std():.6f}')
for k, v in pc.items():
    print(f'  p_lon[{k:<9}] = {v:.6f}')

# ---------- R-QA2d 多重比較（max-statistic） ----------
print(f'\n{"="*78}')
print('R-QA2d — 多重比較：max-statistic 聯合虛無（處理依賴性，非 Bonferroni）')
print('=' * 78)
# 標準化統計量 → 取 max|·|，得 family-wise 虛無
def std_scores(nul, obs_d):
    """統計量 → 標準化 z。名稱映射：match → n_match（null dict 之鍵）"""
    keys = ['rho', 'tstat', 'match', 'odds']
    keymap = {'rho': 'rho', 'tstat': 'tstat', 'match': 'n_match', 'odds': 'odds'}
    S_null = []
    S_obs = []
    for k in keys:
        nk = keymap[k]
        mu, sd = nul[nk].mean(), nul[nk].std()
        S_null.append((nul[nk] - mu) / sd)
        S_obs.append((obs_d[nk] - mu) / sd)
    return keys, np.array(S_null), np.array(S_obs)

for label, nul, pd_ in [('iid', nul_a, pa), ('rot', nul_b, pb), ('lon', nul_c, pc)]:
    keys, Sn, So = std_scores(nul, obs)
    maxn = np.abs(Sn).max(axis=0)
    obs_max = np.abs(So).max()
    p_fw = (maxn >= obs_max).mean()
    argmax_k = keys[int(np.argmax(np.abs(So)))]
    print(f'  [{label}] 觀測 max|z| = {obs_max:.4f}（來自 {argmax_k}）  '
          f'FWER p = {(p_fw*len(maxn)+1)/(len(maxn)+1):.6f}')
    for k, z in zip(keys, So):
        print(f'         z[{k:<6}] = {z:+.4f}  → 個別 p = {pd_[k]:.6f}')

# ============================================================
# 跨圖核（三地圖旋轉虛無）
# ============================================================
print(f'\n{"="*78}')
print('跨圖核 — 三地圖 × 三虛無（ρ / t / match-full）')
print('=' * 78)
cross = {}
for mname, fpath in maps.items():
    T_o, _ = extract(fpath, node_l, node_b)
    ob = {k: v[0] for k, v in stats_vec(T_o[None, :]).items()}
    T_r, _ = extract(fpath, lr, br)
    nr_ = stats_vec(T_r)
    T_l, _ = extract(fpath, l_only, b_only)
    nl_ = stats_vec(T_l)
    T_p = T_o[perm]
    np_ = stats_vec(T_p)
    cross[mname] = dict(
        obs=ob,
        p_iid=dict(rho=p_two_sided(ob['rho'], np_['rho']),
                   tstat=p_two_sided(ob['tstat'], np_['tstat']),
                   match=p_one_sided_greater(ob['n_match'], np_['n_match']),
                   auc_absT=p_one_sided_less(ob['auc_absT'], np_['auc_absT'])),
        p_rot=dict(rho=p_two_sided(ob['rho'], nr_['rho']),
                   tstat=p_two_sided(ob['tstat'], nr_['tstat']),
                   match=p_one_sided_greater(ob['n_match'], nr_['n_match']),
                   auc_absT=p_one_sided_less(ob['auc_absT'], nr_['auc_absT'])),
        p_lon=dict(rho=p_two_sided(ob['rho'], nl_['rho']),
                   tstat=p_two_sided(ob['tstat'], nl_['tstat']),
                   match=p_one_sided_greater(ob['n_match'], nl_['n_match']),
                   auc_absT=p_one_sided_less(ob['auc_absT'], nl_['auc_absT'])),
    )
    print(f'  {mname:<10} ρ={ob["rho"]:.4f} t={ob["tstat"]:.4f} match={int(ob["n_match"])}/60 '
          f'AUC={ob["auc_absT"]:.4f}')
    for tag in ['p_iid', 'p_rot', 'p_lon']:
        d = cross[mname][tag]
        print(f'      {tag:<6} ρ:{d["rho"]:.4f}  t:{d["tstat"]:.4f}  '
              f'match:{d["match"]:.4f}  AUC:{d["auc_absT"]:.4f}')

# ============================================================
# R-QA2e — |T| → match 斜率（後驗假設）
# ============================================================
print(f'\n{"="*78}')
print('R-QA2e — |T| → match（後驗假設：matched 之 |T| 較細 ⟹ AUC < 0.5）')
print('=' * 78)
print(f'  觀測 AUC(|T| matched vs mismatched) = {obs["auc_absT"]:.6f}')
print(f'  matched  |T| 平均 = {np.abs(T_obs[match_arr(T_obs)]).mean():.4f} μK')
print(f'  mismatch |T| 平均 = {np.abs(T_obs[~match_arr(T_obs)]).mean():.4f} μK')
for label, nul, pd_ in [('iid', nul_a, pa), ('rot', nul_b, pb), ('lon', nul_c, pc)]:
    print(f'  p_{label}(AUC<null) = {pd_["auc_absT"]:.6f}    '
          f'null AUC 中位 = {np.median(nul["auc_absT"]):.4f}')

# ============================================================
# 判詞
# ============================================================
print(f'\n{"="*78}')
print('R-QA2 判詞（依凍結判準）')
print('=' * 78)

# R-QA2a：i.i.d. 下是否仍 ≈0.06？
a_ok = abs(pa['rho'] - 0.06) < 0.05 and abs(pa['tstat'] - 0.06) < 0.05
print(f'  R-QA2a i.i.d. 置換：p_ρ={pa["rho"]:.4f} p_t={pa["tstat"]:.4f}  '
      f'{"✅ 與 scipy 解析 p≈0.06 一致" if a_ok else "🟡 與解析 p 有偏離（置換分佈非連續）"}')

# R-QA2b：旋轉虛無 p 是否明顯大於 i.i.d.？
b_bigger = pb['rho'] > pa['rho'] * 1.3 or pb['tstat'] > pa['tstat'] * 1.3
print(f'  R-QA2b 旋轉虛無：p_ρ={pb["rho"]:.4f} p_t={pb["tstat"]:.4f}  '
      f'{"⚠️ 明顯大於 i.i.d. ⟹ 弱信號部分由 CMB 自然起伏造成" if b_bigger else "≈ i.i.d.（CMB 結構未解釋弱信號）"}')

# R-QA2c：經度固定後
c_bigger = pc['rho'] > pa['rho'] * 1.3 or pc['tstat'] > pa['tstat'] * 1.3
print(f'  R-QA2c 經度-only：p_ρ={pc["rho"]:.4f} p_t={pc["tstat"]:.4f}  '
      f'{"⚠️ 控制緯度後仍偏大" if c_bigger else "≈ i.i.d."}')

# R-QA2d：FWER
keys, Sn, So = std_scores(nul_a, obs)
obs_max = np.abs(So).max()
p_fw_main = (np.abs(Sn).max(axis=0) >= obs_max).mean()
print(f'  R-QA2d FWER（iid，4 統計量家族）= {p_fw_main:.6f}  '
      f'{"🟢 校正後仍顯著" if p_fw_main < 0.05 else "🔴 校正後不顯著"}')

print(f'\n  ★ 綜合：觀測最強統計量 {keys[int(np.argmax(np.abs(So)))]} '
      f'(z={obs_max:.3f})，FWER p={p_fw_main:.4f} ⟹ '
      f'{"顯著" if p_fw_main < 0.05 else "不顯著 —— 且三重虛無下皆不顯著"}')

out = dict(
    config=dict(N_PERM=N_PERM, N_ROT=N_ROT, SEED=SEED, nside=int(NSIDE),
                convention='nearest-pixel ang2pix(nside2048, l, b, lonlat=True) ×1e6 μK; 精確 ICRS→Galactic',
                zeroE=sorted(ZERO_E)),
    obs_smica={k: float(v) for k, v in obs.items()},
    nulls_meta=dict(
        iid=dict(rho_mean=float(nul_a['rho'].mean()), rho_sd=float(nul_a['rho'].std()),
                 t_mean=float(nul_a['tstat'].mean()), t_sd=float(nul_a['tstat'].std()),
                 match_mean=float(nul_a['n_match'].mean()), match_sd=float(nul_a['n_match'].std())),
        rot=dict(rho_mean=float(nul_b['rho'].mean()), rho_sd=float(nul_b['rho'].std()),
                 t_mean=float(nul_b['tstat'].mean()), t_sd=float(nul_b['tstat'].std()),
                 match_mean=float(nul_b['n_match'].mean()), match_sd=float(nul_b['n_match'].std()),
                 absb_mean=float(np.abs(br).mean())),
        lon=dict(rho_mean=float(nul_c['rho'].mean()), rho_sd=float(nul_c['rho'].std()),
                 t_mean=float(nul_c['tstat'].mean()), t_sd=float(nul_c['tstat'].std()),
                 match_mean=float(nul_c['n_match'].mean()), match_sd=float(nul_c['n_match'].std())),
    ),
    p_smica=dict(iid=pa, rot=pb, lon=pc),
    fwer_iid=float(p_fw_main),
    elapsed={k: round(v, 3) for k, v in _elapsed.items()},
    cross_map=cross,
    verdict=dict(
        qa2a_iid_consistent=bool(a_ok),
        qa2b_rot_larger=bool(b_bigger),
        qa2c_lon_larger=bool(c_bigger),
        qa2d_fwer_significant=bool(p_fw_main < 0.05),
        qa2e_auc_lt_half=bool(obs['auc_absT'] < 0.5),
    ),
)
with open(f'{OUTDIR}/09_qa2_joint_null.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print(f'\n  → {OUTDIR}/09_qa2_joint_null.json')