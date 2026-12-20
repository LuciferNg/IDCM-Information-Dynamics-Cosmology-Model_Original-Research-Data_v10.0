#!/usr/bin/env python3
"""
O179 — Script 09: Euclid DR1-Foundation 覆蓋 vs A₅ 60 節點 (2026-11-14)
======================================================================
用戶問: DR1-Foundation 已發佈 (2026-11-12, ~1900 deg²), O179 原先阻塞
        (P1/P3/P4/P5 等 Euclid 寬場) 是否變得可推?
方法: 官方 DR1 input HEALPix coverage map (ESA, cgv_map_dr1input_o13.fits.gz)
      直接查 60 個 A₅ 節點嘅覆蓋 fraction — 零假設。
輸出: data/09_euclid_coverage.json
"""
import numpy as np, healpy as hp, json, os, math

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
DATA = f'{BASE}/open_problems_fresh/cmb_cold_spot/data'
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/data'
COV = '/tmp/euclid_dr1_cov.fits.gz'

results = []
def ck(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")

print("="*74)
print("O179 Script 09 — Euclid DR1-Foundation coverage vs A₅ nodes")
print("="*74)

# ---- 1. 讀 coverage map ----
m = hp.read_map(COV, verbose=False)
nside = hp.get_nside(m)
npix = len(m)
print(f"map: nside={nside}, npix={npix}, dtype={m.dtype}")
finite = m[np.isfinite(m)]
print(f"value range (finite): min={finite.min():.6f}, max={finite.max():.6f}")
# UNSEEN 用 -1.6375e30; 我哋用 >0 判斷覆蓋 (coverage fraction)
cov_mask = np.isfinite(m) & (m > 0)
cov_area = cov_mask.sum() * hp.nside2pixarea(nside, degrees=True)
print(f"coverage pixels = {cov_mask.sum()} / {npix}, area = {cov_area:.1f} deg²")

# ---- 2. 60 節點 ----
nodes = np.loadtxt(f'{DATA}/a5_nodes.txt')
N = len(nodes)
theta = np.radians(90.0 - nodes[:,1])   # colat
phi = np.radians(nodes[:,0])
pix = hp.ang2pix(nside, theta, phi)
val = np.array([m[p] if np.isfinite(m[p]) else 0.0 for p in pix])
covered = val > 0

print(f"\n=== A₅ 節點覆蓋 (value>0) ===")
rows = []
for i in range(N):
    rows.append({'node': i, 'ra': float(nodes[i,0]), 'dec': float(nodes[i,1]),
                 'pix': int(pix[i]), 'cov_frac': float(val[i]), 'covered': bool(covered[i])})
n_cov = int(covered.sum())
print(f"覆蓋節點數: {n_cov}/{N}")
for r in rows:
    if r['covered']:
        print(f"  node {r['node']:2d}: RA={r['ra']:7.2f} Dec={r['dec']:+6.2f}  cov_frac={r['cov_frac']:.3f}")

# ---- 3. 完全覆蓋 vs 部分覆蓋 ----
full = val >= 0.999
partial = (val > 0) & (val < 0.999)
print(f"\n完全覆蓋 (frac≥0.999): {int(full.sum())}  部分覆蓋: {int(partial.sum())}")
ck("coverage map 讀取成功", npix > 0, f"nside={nside}")
ck("coverage 面積 ~1900 deg²", 1600 < cov_area < 2300, f"{cov_area:.1f} deg²")
ck("有 A₅ 節點被覆蓋", n_cov > 0, f"{n_cov}/{N}")

# ---- 4. O179 阻塞項評估所需 ----
# P1: 節點間密度比 ∝ W 比 — 需要 ≥2 個完全覆蓋節點 (最好多啲)
# P4: LRD 位置-節點距離 — 任何覆蓋節點都做得
# P5: N(z) 分層 — 需要 PHZ
print(f"\n=== O179 阻塞可行性 ===")
print(f"P1 (節點密度 ∝ W): 需要 ≥2 完全覆蓋節點 → 有 {int(full.sum())} 個")
print(f"P4 (無節點外凝聚): 需要覆蓋節點 + LRD 位置 → 有 {n_cov} 個")
print(f"P5 (高 z 分層): 需要 PHZ → DR1 有 PHZ wide catalogue")

out = {
    'map': {'nside': int(nside), 'npix': int(npix), 'area_deg2': float(cov_area),
            'coverage_pixels': int(cov_mask.sum())},
    'nodes_covered': n_cov, 'nodes_full': int(full.sum()), 'nodes_partial': int(partial.sum()),
    'rows': rows,
    'checks': [{'name': n, 'pass': p, 'detail': d} for n, p, d in results]}
with open(f'{OUT}/09_euclid_coverage.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(f"\nSaved: {OUT}/09_euclid_coverage.json")
ok = sum(1 for _, p, _ in results if p)
print(f"checks: {ok}/{len(results)}  " + ("PASS" if ok == len(results) else "FAIL"))
