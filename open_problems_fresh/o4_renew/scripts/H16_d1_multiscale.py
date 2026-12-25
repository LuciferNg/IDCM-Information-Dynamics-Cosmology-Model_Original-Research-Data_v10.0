#!/usr/bin/env python3
"""
H16_d1_multiscale.py — O4-3 / O4-4 攻堅 (2026-12-26)
====================================================
O4-3 剩餘：0.5° 平滑 d1/d0 = 0.593 ≈ φ⁻¹ (4.5%) 但只有 2 個尺度、n=4 小樣本。
O4-4：截斷點 d≥2 是否真統一（d=2 理論 57.3 μK 仍可分辨）。

做法：SMICA 4.17° 之外，多尺度 {0.25,0.5,1,2,3,4.17,6,8}° 各算節點溫度，
      報每層 (d=0..max) 均值、d1/d0、以及「d≥2 統一」之 F 檢定。
節點 = a5_nodes.txt（正典 RID），BFS 由 node 0 起。
"""
import numpy as np
import healpy as hp
import json, os
from astropy.coordinates import SkyCoord
import astropy.units as astro_u
from collections import deque

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
P4 = f'{BASE}/main_problems/p4_cmb_cold_spot/data'
OUT = f'{BASE}/open_problems_fresh/o4_renew/data'
MAP = f'{BASE}/open_problems_fresh/o4_renew/data/maps/smica2.fits'
PHI_INV = (5 ** 0.5 - 1) / 2
FWHM = [0.25, 0.5, 1.0, 2.0, 3.0, 4.17, 6.0, 8.0]

def load_nodes():
    rows = []
    for ln in open(f'{P4}/a5_nodes.txt', encoding='utf-8'):
        s = ln.strip()
        if not s or s.startswith('#'):
            continue
        a = s.replace(',', ' ').split()
        rows.append((float(a[0]), float(a[1])))
    return np.array(rows)

def bfs_layers(X, src=0):
    D = np.degrees(np.arccos(np.clip(X @ X.T, -1, 1)))
    np.fill_diagonal(D, 999)
    thr = D.min(axis=1).max() * 1.01
    A = (D < thr)
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for v in np.where(A[u])[0]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    layers = {}
    for k, v in dist.items():
        layers.setdefault(v, []).append(k)
    return layers

def main():
    print("=" * 74)
    print("H16: 多尺度 d1/d0 + 層結構 (O4-3 / O4-4)")
    print("=" * 74)
    nodes = load_nodes()
    vec = np.array([[np.cos(np.radians(d))*np.cos(np.radians(r)),
                     np.cos(np.radians(d))*np.sin(np.radians(r)),
                     np.sin(np.radians(d))] for r, d in nodes])
    layers = bfs_layers(vec)
    prof = [len(layers[k]) for k in sorted(layers)]
    print(f"BFS layers (由 node0): {prof}  直徑 {max(layers)}")
    print(f"φ⁻¹ = {PHI_INV:.15f}")

    m = hp.read_map(MAP, field=0, verbose=False)
    nside = hp.get_nside(m)
    print(f"SMICA nside={nside}; 讀入完成")

    res = {}
    for fw in FWHM:
        ms = hp.smoothing(m, sigma=np.radians(fw) / (2 * np.sqrt(2 * np.log(2))), verbose=False) if fw > 0 else m
        if fw > 0:
            ms = hp.remove_dipole(ms)          # 對齊 14_d1_layer.py（必做）
        theta, phi = hp.vec2ang(vec)
        sc = SkyCoord(ra=nodes[:, 0] * astro_u.deg, dec=nodes[:, 1] * astro_u.deg, frame='icrs')
        gal = sc.galactic
        pix = hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)   # Planck map = Galactic!
        T = ms[pix] * 1e6                      # K -> μK（對齊 14_d1_layer.py）
        lmeans = {}
        for k in sorted(layers):
            Ts = np.abs(T[layers[k]])          # O4 定義用 |T|
            lmeans[k] = (float(Ts.mean()), float(Ts.std()), len(Ts))
        d0 = abs(float(T[0]))                  # 冷斑節點取絕對值
        d1 = lmeans[1][0]
        ratio = d1 / d0 if d0 > 1e-12 else float('nan')
        # d>=2 統一性（F 檢定：層間變異 vs 層內）
        d2p = [np.abs(T[layers[k]]) for k in sorted(layers) if k >= 2]
        flat = np.concatenate(d2p) if d2p else np.array([])
        # one-way ANOVA over layers >=2
        groups = d2p
        if len(groups) >= 3:
            gm = flat.mean()
            ssb = sum(len(g) * (g.mean() - gm) ** 2 for g in groups)
            ssw = sum(((g - g.mean()) ** 2).sum() for g in groups)
            dfb = len(groups) - 1; dfw = len(flat) - len(groups)
            F = (ssb / dfb) / (ssw / dfw) if ssw > 0 else float('inf')
        else:
            F = float('nan')
        res[fw] = {'layer_means': {str(k): lmeans[k] for k in lmeans},
                   'd1_over_d0': ratio, 'F_dge2': F, 'n_d0': lmeans[0][2], 'n_d1': lmeans[1][2]}
        print(f"\nFWHM {fw:5.2f}°: d0={d0:8.2f} (n={lmeans[0][2]})  d1={d1:8.2f} (n={lmeans[1][2]})  "
              f"d1/d0={ratio:7.4f}  |Δ/φ⁻¹|={abs(ratio-PHI_INV)*100:5.2f}%  F(d≥2)={F:7.2f}")
        print(f"          層均值: " + " ".join(f"d{k}={lmeans[k][0]:7.2f}(n={lmeans[k][2]})" for k in sorted(lmeans)))

    ratios = [v['d1_over_d0'] for v in res.values() if not math_isnan(v['d1_over_d0'])]
    print(f"\n=== 總結 ===")
    print(f"  d1/d0 跨 {len(ratios)} 尺度: min={min(ratios):.4f} max={max(ratios):.4f} mean={np.mean(ratios):.4f}")
    print(f"  φ⁻¹ = {PHI_INV:.4f}；最接近尺度 = " + str(min(res.items(), key=lambda kv: abs(kv[1]['d1_over_d0']-PHI_INV) if not math_isnan(kv[1]['d1_over_d0']) else 9)[0]) + "°")
    # 單調性
    mono = all(ratios[i] >= ratios[i+1] - 0.05 for i in range(len(ratios)-1))
    print(f"  d1/d0 隨 FWHM 增大而下降（單調±0.05）: {'✅' if mono else '❌'}")
    with open(f'{OUT}/H16_d1_multiscale.json', 'w') as f:
        json.dump({'profile': prof, 'phi_inv': PHI_INV, 'by_fwhm': res}, f, indent=2, ensure_ascii=False)
    print(f"\n✅ 已存 data/H16_d1_multiscale.json")
    return 0

def math_isnan(x):
    return x != x

if __name__ == '__main__':
    raise SystemExit(main())