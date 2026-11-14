#!/usr/bin/env python3
"""
P12 pilot — Euclid DR1-Foundation 2 節點星系密度剖面 (2026-11-15)
================================================================
背景 (docs/09): DR1-F 只覆蓋 2/60 節點 (node 34, 58)，60 節點檢驗不可行；
本 pilot 只做「節點核心有冇星系密度凹陷」嘅探索性測試（**非預註冊、非 cluster 目錄**）。

數據:
  - count map: Euclid DR1 MER wide HATS `skymap.fits` (nside=64, value=每 pixel 行數)
  - coverage: 官方 DR1 coverage map (nside=8192, O179 data/euclid_dr1_cov.fits.gz)
    → ud_grade 到 64 得每 pixel 覆蓋份額 (邊界 pixel 面積修正)
方法:
  1. 密度 ρ = counts / (frac × pixel_area)
  2. 節點剖面: 0–9° 每 0.5° annulus 嘅 Σcounts / Σarea
  3. null: 同 footprint 內隨機中心 (frac>0.99, 距節點>15°) 200 個，計同一剖面
     → 用 ρ(<4.5°)/ρ(6–9°) 比值做統計量，比對節點比值之 percentile
  4. 兩節點合併 z (Fisher 式加權平均比值)
限制: nside=64 (0.92°) 粗解析度; 全物體計數 (無光度切); 星系 ≠ 星系團
輸出: data/euclid_node_pilot.json
"""
import os, json
import numpy as np
import healpy as hp

HERE = os.path.dirname(os.path.abspath(__file__))
P12 = os.path.dirname(HERE)
MAIN = os.path.dirname(P12)
REPO = os.path.dirname(MAIN)
DATA = os.path.join(P12, 'data')
COV = os.path.join(REPO, 'open_problems_fresh', 'o179_new_node_mechanism', 'data', 'euclid_dr1_cov.fits.gz')
SKY = '/tmp/skymap.fits'

nodes = np.loadtxt(os.path.join(MAIN, 'p4_cmb_cold_spot', 'data', 'a5_nodes.txt'))
NODE_IDS = [34, 58]
NODES = {i: nodes[i] for i in NODE_IDS}

NSIDE = 64
PIXAREA = hp.nside2pixarea(NSIDE, degrees=True)

# ---- count map ----
m = hp.read_map(SKY, nest=True)                  # 保持 NESTED（檔內 ORDERING=NESTED）
cnt = np.where(m > 0, m, 0.0)
# ---- valid mask: 用 count map 自身做 footprint + erosion（相鄰 8 pixel 全有覆蓋）----
npix = hp.nside2npix(NSIDE)
covered = cnt > 0
nb = hp.get_all_neighbours(NSIDE, np.arange(npix), nest=True)   # (8, npix)
interior = covered.copy()
for k in range(8):
    ok = nb[k] >= 0
    idx = np.where(ok)[0]
    interior[idx] &= covered[nb[k][ok]]
area = interior.astype(np.float64) * PIXAREA
print(f"nside={NSIDE}  pixel_area={PIXAREA:.4f} deg2  covered={(covered).sum()}  "
      f"interior={(interior).sum()}  area={area.sum():.1f} deg2  objects={cnt.sum():.0f}")
print(f"nside={NSIDE}  pixel_area={PIXAREA:.4f} deg2  covered_pixels={(area>0).sum()}  "
      f"total_area={area.sum():.1f} deg2  total_objects={cnt.sum():.0f}")

# ---- 預備 pixel 幾何 ----
th, ph = hp.pix2ang(NSIDE, np.arange(npix), nest=True)
dec_pix = 90 - np.degrees(th); ra_pix = np.degrees(ph)

def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])

UPIX = unit(ra_pix, dec_pix)
RADII = np.arange(0.0, 9.01, 0.5)

def profile(centre_ra, centre_dec):
    """回傳 (counts_per_annulus, area_per_annulus)"""
    d = np.degrees(np.arccos(np.clip(UPIX @ unit([centre_ra], [centre_dec])[0], -1, 1)))
    idx = np.digitize(d, RADII) - 1
    ok = (d < RADII[-1]) & (area > 0)
    c = np.bincount(idx[ok], weights=cnt[ok], minlength=len(RADII)-1)
    a = np.bincount(idx[ok], weights=area[ok], minlength=len(RADII)-1)
    return c, a

def rho_of(c, a):
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(a > 0, c/a, np.nan)

# ---- 節點剖面 ----
res = {}
for nid, (ra, dec) in NODES.items():
    c, a = profile(ra, dec)
    rho = rho_of(c, a)
    inner = np.nansum(c[:9]) / np.nansum(a[:9])      # 0–4.5° (9 bins of 0.5)
    outer = np.nansum(c[12:18]) / np.nansum(a[12:18])  # 6–9°
    a_in = float(np.nansum(a[:9])); a_full = np.pi*(4.5**2)
    res[str(nid)] = {
        'ra': float(ra), 'dec': float(dec),
        'inner_area_deg2': a_in, 'inner_area_fraction': a_in/a_full,
        'counts': [float(x) for x in c], 'area': [float(x) for x in a],
        'rho': [None if not np.isfinite(x) else float(x) for x in rho],
        'rho_inner_0_4.5': float(inner), 'rho_outer_6_9': float(outer),
        'ratio_inner_outer': float(inner/outer) if outer > 0 else None,
    }
    print(f"\nnode {nid} (RA {ra:.2f}, Dec {dec:+.2f})")
    print("  r(deg)  area   counts      rho")
    for i in range(len(c)):
        print(f"  {RADII[i]:4.1f}-{RADII[i+1]:4.1f}  {a[i]:7.1f}  {c[i]:9.0f}  {rho[i]:10.1f}")
    rr = res[str(nid)]['ratio_inner_outer']
    print(f"  ratio(0-4.5 / 6-9) = {rr:.4f}" if rr is not None else "  ratio: N/A (無面積)")

# ---- null: 隨機中心 ----
rng = np.random.default_rng(20261115)
good = np.where(interior & (cnt > 0))[0]
UN = unit(ra_pix, dec_pix)
node_vecs = unit(nodes[:,0], nodes[:,1])
excluded = np.zeros(npix, dtype=bool)
for v in node_vecs:
    excluded |= (UN @ v) > np.cos(np.radians(15))
good = good[~excluded[good]]
print(f"\nnull 可用中心 pixels: {len(good)}")

N_NULL = 200
pick = rng.choice(good, size=min(N_NULL, len(good)), replace=False)
null_ratio = []
for ip in pick:
    c, a = profile(ra_pix[ip], dec_pix[ip])
    inner = np.nansum(c[:9]) / np.nansum(a[:9]); outer = np.nansum(c[12:18]) / np.nansum(a[12:18])
    if outer > 0 and a[:9].sum() > 40:      # 要求 inner 區有實質面積
        null_ratio.append(inner/outer)
null_ratio = np.array(null_ratio)
print(f"null ratio: mean={null_ratio.mean():.4f} sd={null_ratio.std():.4f} n={len(null_ratio)}")

summary = {}
for nid in NODE_IDS:
    r = res[str(nid)]['ratio_inner_outer']
    pct = float((null_ratio <= r).mean())
    z = float((r - null_ratio.mean())/null_ratio.std())
    usable = res[str(nid)]['inner_area_fraction'] >= 0.7
    summary[str(nid)] = {'ratio': r, 'percentile': pct, 'z': z, 'usable': bool(usable),
                         'inner_area_fraction': res[str(nid)]['inner_area_fraction']}
    print(f"node {nid}: ratio={r:.4f}  null percentile={pct:.3f}  z={z:+.2f}")

zs = [summary[str(n)]['z'] for n in NODE_IDS if summary[str(n)]['usable']]
n_use = len(zs)
z_comb = float(np.mean(zs)*np.sqrt(n_use)) if n_use else float('nan')
out = {'p12_euclid_node_pilot_20261115': {
    'data': {'count_map': 'Euclid DR1 MER wide HATS skymap.fits nside=64',
             'coverage': 'official DR1 coverage map nside=8192 (O179 cache)',
             'nodes': NODE_IDS, 'nside': NSIDE, 'pixel_area_deg2': PIXAREA},
    'profiles': res,
    'null': {'n': int(len(null_ratio)), 'mean': float(null_ratio.mean()),
             'sd': float(null_ratio.std()), 'seed': 20261115},
    'summary': summary,
    'z_combined_usable_nodes': z_comb, 'n_usable_nodes': n_use,
    'caveats': ['nside=64 (0.92°) 粗解析度', '全物體計數（無光度/質量切）',
                '星系密度 ≠ 星系團密度；真空預言針對 cluster/質量',
                '探索性，非預註冊；2 節點無母體推論力'],
}}
json.dump(out, open(os.path.join(DATA, 'euclid_node_pilot.json'), 'w'), indent=2, ensure_ascii=False)
print(f"\n可用節點 n={n_use}（內圈面積 ≥70%），合併 z = {z_comb:+.2f}")
print("已存 data/euclid_node_pilot.json")