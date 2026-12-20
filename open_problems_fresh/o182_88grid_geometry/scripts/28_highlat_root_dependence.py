#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O182 scripts/28 — |b|>20 高緯子集之根依賴性
============================================
觸發: docs/04 §6 殘留「G88 高緯殘餘超額 (+14% @|b|>20)」— 該數值同樣取自 root-0，
      未按 30 代表元分佈檢驗（docs/09 教訓）。

管道 = scripts/02b（read_map → ordering → smoothing → remove_dipole → ang2pix → μK），
      對每個代表元取 |b| > 20° 嘅中點子集（n 每代表元唔同），算 M1。
輸出: data/28_highlat.json + 控制台
"""
import numpy as np, json
from pathlib import Path
import networkx as nx
import healpy as hp
from astropy.coordinates import SkyCoord

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh")
OUT  = ROOT / "o182_88grid_geometry/data"
A, T11, BCUT = 134.2, 11/45, 20.0

MAPS = {
    "SMICA":     ROOT/"o175_entropy_theorem/data/planck/COM_CMB_IQU-smica_2048_R3.00_full.fits",
    "Commander": ROOT/"data_gated_unlock/COM_CMB_IQU-commander_2048_R3.00_full.fits",
    "SEVEM":     ROOT/"o42_independent_measurement_A/data/bands/sevem_final.fits",
}
SMOOTHS = [4.17, 5.0]

a5 = np.loadtxt(ROOT/"cmb_cold_spot/data/a5_nodes.txt")
ra, dec = np.radians(a5[:,0]), np.radians(a5[:,1])
V = np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
D = np.degrees(np.arccos(np.clip(V@V.T, -1, 1)))
G = nx.Graph(); G.add_nodes_from(range(60))
for i in range(60):
    for j in range(i+1,60):
        if D[i,j] < 28.0: G.add_edge(i,j)

reps = {}
for r in range(60):
    d0 = nx.single_source_shortest_path_length(G, r)
    c = {v: d0[v] % 2 for v in range(60)}
    E = frozenset(tuple(sorted((u,v))) for u,v in G.edges() if c[u] != c[v])
    reps.setdefault(E, r)
rep_list = sorted(reps.items(), key=lambda kv: kv[1])
i0 = [i for i,(E,root) in enumerate(rep_list) if root == 0][0]
print(f"30 代表元; root-0 index = {i0}")

mid_lb, nsub = [], []
for E, root in rep_list:
    M = np.array([(V[u]+V[v])/2 for u,v in E]); M /= np.linalg.norm(M, axis=1, keepdims=True)
    sc = SkyCoord(x=M[:,0], y=M[:,1], z=M[:,2], representation_type='cartesian', frame='icrs').galactic
    lb = np.column_stack([sc.l.deg, sc.b.deg])
    sel = np.abs(lb[:,1]) > BCUT
    mid_lb.append(lb[sel]); nsub.append(int(sel.sum()))
print(f"|b|>{BCUT} 子集大小: {min(nsub)}–{max(nsub)} (root-0 = {nsub[i0]})")

sm_ref = hp.read_map(str(MAPS["SMICA"]), field=0).astype(np.float64)
sel_pts = np.arange(0, len(sm_ref), 3000)
prepared = {}
for name, path in MAPS.items():
    m = hp.read_map(str(path), field=0).astype(np.float64)
    c0 = np.corrcoef(m[sel_pts], sm_ref[sel_pts])[0,1]
    mr = hp.reorder(m, n2r=True)
    c1 = np.corrcoef(mr[sel_pts], sm_ref[sel_pts])[0,1]
    prepared[name] = m if c0 >= c1 else mr

def m1(T):
    return float(np.mean(np.abs(T - T.mean()))/A)

res = {}
for fwhm in SMOOTHS:
    for name, m in prepared.items():
        ms = hp.remove_dipole(hp.smoothing(m, fwhm=np.radians(fwhm), verbose=False), verbose=False)
        nside = hp.get_nside(ms)
        vals = []
        for i in range(len(rep_list)):
            pix = hp.ang2pix(nside, mid_lb[i][:,0], mid_lb[i][:,1], lonlat=True)
            vals.append(m1(ms[pix]*1e6))
        vals = np.array(vals); res[(fwhm,name)] = vals.tolist()
        print(f"  {fwhm}° {name:10s}: mean {vals.mean():.5f} ± {vals.std():.5f}  "
              f"[{vals.min():.5f}, {vals.max():.5f}]  root0 {vals[i0]:.5f}  "
              f">11/45 {100*(vals>T11).mean():.0f}%")

allv = np.array([res[(f,n)] for f in SMOOTHS for n in MAPS])
mean_rep = allv.mean(axis=0)
print(f"\n匯總 30 代表元: mean {mean_rep.mean():.5f} ± {mean_rep.std():.5f}  "
      f"range [{mean_rep.min():.5f}, {mean_rep.max():.5f}]")
print(f"root-0 = {mean_rep[i0]:.5f}  (dev vs 11/45 {(mean_rep[i0]/T11-1)*100:+.1f}%; "
      f"vs 30-rep mean {(mean_rep[i0]/mean_rep.mean()-1)*100:+.1f}%)")
print(f"全部代表元 dev vs 11/45: [{(mean_rep.min()/T11-1)*100:+.1f}%, {(mean_rep.max()/T11-1)*100:+.1f}%]")
print(f"高於 11/45 之代表元: {int((mean_rep>T11).sum())}/30")

json.dump({"bcut": BCUT, "n_subset": nsub, "root0_index": i0,
           "per_map_smooth": {f"{f}_{n}": v for (f,n),v in res.items()},
           "mean_over_maps": mean_rep.tolist()},
          open(OUT/"28_highlat.json","w"), indent=1)
print("\n已存 data/28_highlat.json")
print("RESULT: |b|>20 root-dependence 完成")