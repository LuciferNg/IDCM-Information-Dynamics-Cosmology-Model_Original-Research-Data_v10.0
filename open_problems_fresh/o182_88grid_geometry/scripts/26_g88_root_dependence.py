#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O182 scripts/26 — G88 根依賴性 (30 個 88-邊集代表元)
=====================================================
觸發: P4 docs/48 (2026-11-05) — 承認「飽和 2-著色非唯一 (60 BFS 根 → 30 個相異 88-邊集)」
      並撤回全部依賴著色之結果。O182 嘅 G88 亦係 30 選 1 (root 0) → 必須報分佈。

管道完全複製 scripts/02b:
  read_map(field 0) → ordering 驗證 → smoothing(FWHM) → remove_dipole
  → ang2pix 最近像素 (l,b) 採樣 → T×1e6 μK → M1 = mean|T−mean(T)| / A, A = 134.2 μK

輸出: data/26_root_dependence.json + 控制台表
"""
import numpy as np, json, itertools
from pathlib import Path
import networkx as nx
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh")
OUT  = ROOT / "o182_88grid_geometry/data"
A    = 134.2
T11  = 11/45

MAPS = {
    "SMICA":     ROOT / "o175_entropy_theorem/data/planck/COM_CMB_IQU-smica_2048_R3.00_full.fits",
    "Commander": ROOT / "data_gated_unlock/COM_CMB_IQU-commander_2048_R3.00_full.fits",
    "SEVEM":     ROOT / "o42_independent_measurement_A/data/bands/sevem_final.fits",
}
SMOOTHS = [4.17, 5.0]

# ── 節點 → 圖 ──
a5 = np.loadtxt(ROOT/"cmb_cold_spot/data/a5_nodes.txt")
ra, dec = np.radians(a5[:,0]), np.radians(a5[:,1])
V = np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
D = np.degrees(np.arccos(np.clip(V@V.T, -1, 1)))
G = nx.Graph(); G.add_nodes_from(range(60))
for i in range(60):
    for j in range(i+1,60):
        if D[i,j] < 28.0: G.add_edge(i,j)
print(f"G: {G.number_of_edges()} 邊, 度 {sorted(set(dict(G.degree()).values()))}")

# ── 30 個相異 88-邊集 (60 BFS 根, dedupe) ──
reps = {}          # key = frozenset(edges) → root
for r in range(60):
    d0 = nx.single_source_shortest_path_length(G, r)
    c = {v: d0[v] % 2 for v in range(60)}
    E88 = frozenset(tuple(sorted((u,v))) for u,v in G.edges() if c[u] != c[v])
    reps.setdefault(E88, r)
print(f"60 BFS 根 → {len(reps)} 個相異 88-邊集")
assert len(reps) == 30 and all(len(k) == 88 for k in reps)

# ── 中點 (unit vectors → l,b) ──
def to_lb(v):
    sc = SkyCoord(x=v[:,0], y=v[:,1], z=v[:,2], representation_type='cartesian', frame='icrs').galactic
    return np.column_stack([sc.l.deg, sc.b.deg])

rep_list = sorted(reps.items(), key=lambda kv: kv[1])   # (edge_set, root) sorted by root
mid_lb = []
for E, root in rep_list:
    M = np.array([(V[u]+V[v])/2 for u,v in E]); M /= np.linalg.norm(M, axis=1, keepdims=True)
    mid_lb.append(to_lb(M))
mid_lb = np.array(mid_lb)          # (30, 88, 2)
print(f"中點陣列 {mid_lb.shape}")

# root-0 代表元 (同 O182 g88_nodes.txt) 核對
g88 = np.loadtxt(OUT/"g88_nodes.txt")
g88_gal = to_lb(np.column_stack([np.cos(np.radians(g88[:,1]))*np.cos(np.radians(g88[:,0])),
                                 np.cos(np.radians(g88[:,1]))*np.sin(np.radians(g88[:,0])),
                                 np.sin(np.radians(g88[:,1]))]))
i0 = [i for i,(E,root) in enumerate(rep_list) if root == 0][0]
dev0 = max(float(np.min(np.arccos(np.clip(
    np.column_stack([np.cos(np.radians(mid_lb[i0][:,1]))*np.cos(np.radians(mid_lb[i0][:,0])),
                     np.cos(np.radians(mid_lb[i0][:,1]))*np.sin(np.radians(mid_lb[i0][:,0])),
                     np.sin(np.radians(mid_lb[i0][:,1]))]) @ w, -1, 1))))
    for w in np.column_stack([np.cos(np.radians(g88_gal[:,1]))*np.cos(np.radians(g88_gal[:,0])),
                              np.cos(np.radians(g88_gal[:,1]))*np.sin(np.radians(g88_gal[:,0])),
                              np.sin(np.radians(g88_gal[:,1]))]))
print(f"root-0 代表元 vs g88_nodes.txt: max dev = {np.degrees(dev0):.6f}°")

# ── 溫度採樣 ──
def m1(T):
    T = np.asarray(T, float)
    return float(np.mean(np.abs(T - T.mean())) / A)

sm_ref = hp.read_map(str(MAPS["SMICA"]), field=0).astype(np.float64)
sel = np.arange(0, len(sm_ref), 3000)
prepared = {}
for name, path in MAPS.items():
    m = hp.read_map(str(path), field=0).astype(np.float64)
    c0 = np.corrcoef(m[sel], sm_ref[sel])[0,1]
    mr = hp.reorder(m, n2r=True)
    c1 = np.corrcoef(mr[sel], sm_ref[sel])[0,1]
    prepared[name] = m if c0 >= c1 else mr
    print(f"  {name}: as-is={c0:+.4f} reorder={c1:+.4f} → {'as-is' if c0>=c1 else 'reorder'}")

results = {}
for fwhm in SMOOTHS:
    print(f"\n=== {fwhm}° ===")
    for name, m in prepared.items():
        ms = hp.remove_dipole(hp.smoothing(m, fwhm=np.radians(fwhm), verbose=False), verbose=False)
        nside = hp.get_nside(ms)
        vals = []
        for i in range(len(rep_list)):
            pix = hp.ang2pix(nside, mid_lb[i][:,0], mid_lb[i][:,1], lonlat=True)
            vals.append(m1(ms[pix]*1e6))
        vals = np.array(vals)
        results[(fwhm, name)] = vals.tolist()
        print(f"  {name:10s}: mean {vals.mean():.5f} ± {vals.std():.5f}  "
              f"range [{vals.min():.5f}, {vals.max():.5f}]  "
              f"root0 {vals[i0]:.5f}  >11/45 {100*(vals>T11).mean():.1f}%  "
              f"within1% of 11/45 {100*(np.abs(vals/T11-1)<0.01).mean():.1f}%")

# ── 匯總 (3 圖 × 2 平滑) ──
print("\n=== 匯總: 每代表元跨圖跨平滑平均 M1 ===")
allv = np.array([results[(f,n)] for f in SMOOTHS for n in MAPS])   # (6, 30)
mean_rep = allv.mean(axis=0)
print(f"  30 代表元: mean {mean_rep.mean():.5f} ± {mean_rep.std():.5f}  "
      f"range [{mean_rep.min():.5f}, {mean_rep.max():.5f}]")
print(f"  root-0: {mean_rep[i0]:.5f}   dev vs 11/45: {(mean_rep[i0]/T11-1)*100:+.1f}%")
print(f"  全部代表元 dev vs 11/45: min {(mean_rep.min()/T11-1)*100:+.1f}%  max {(mean_rep.max()/T11-1)*100:+.1f}%")
print(f"  命中 11/45 嘅代表元數 (|dev|<1%): {int((np.abs(mean_rep/T11-1)<0.01).sum())}/30")

json.dump({
  "note": "G88 root-dependence: 30 distinct 88-edge sets from 60 BFS roots",
  "roots": {str(i): root for i,(E,root) in enumerate(rep_list)},
  "per_map_smooth": {f"{f}_{n}": v for (f,n), v in results.items()},
  "mean_over_maps": mean_rep.tolist(),
  "root0_index": i0,
  "T11": T11,
}, open(OUT/"26_root_dependence.json","w"), indent=1)
print("\n已存 data/26_root_dependence.json")
print("RESULT: G88 root-dependence 完成")