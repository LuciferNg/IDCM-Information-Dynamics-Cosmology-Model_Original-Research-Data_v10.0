#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O182 scripts/30 — EG1 規格 (II): 不變統計量 + ΛCDM GRF null
============================================================
回應 P4 ①③：
  ① EG1-T / EG1-P / EG1-U（皆 root-free；T/P = 120 邊的兩個 I-不變類）
  ③ ΛCDM GRF null：用**地圖自身 C_ℓ**（anafast）→ synfast GRF → 同一平滑 → 同一點位採樣

統計量: M1 = mean|T − mean(T)| / A,  A = 134.2 μK（與 O182 全部結果同一定義）

管道檢查: root-0 之 88 點 M1 必須重現 0.29771 (SMICA 4.17°) / 0.28297 (5.0°)
輸出: data/30_eg1_stats.json
"""
import numpy as np, json
from pathlib import Path
import networkx as nx
import healpy as hp
from astropy.coordinates import SkyCoord

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh")
OUT  = ROOT / "o182_88grid_geometry/data"
A, NSIDE_NULL, NREAL, LMAX_NULL = 134.2, 256, 2000, 500
SMOOTHS = [4.17, 5.0]

MAPS = {
    "SMICA":     ROOT/"o175_entropy_theorem/data/planck/COM_CMB_IQU-smica_2048_R3.00_full.fits",
    "Commander": ROOT/"data_gated_unlock/COM_CMB_IQU-commander_2048_R3.00_full.fits",
    "SEVEM":     ROOT/"o42_independent_measurement_A/data/bands/sevem_final.fits",
}

# ── 幾何 ──
a5 = np.loadtxt(ROOT/"cmb_cold_spot/data/a5_nodes.txt")
ra, dec = np.radians(a5[:,0]), np.radians(a5[:,1])
V = np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
V /= np.linalg.norm(V, axis=1, keepdims=True)
D = np.degrees(np.arccos(np.clip(V@V.T, -1, 1)))
G = nx.Graph(); G.add_nodes_from(range(60))
for i in range(60):
    for j in range(i+1,60):
        if D[i,j] < 28.0: G.add_edge(i,j)
E = set(tuple(sorted(e)) for e in G.edges())
tri = set()
for a,b,c in __import__("itertools").combinations(range(60),3):
    if G.has_edge(a,b) and G.has_edge(b,c) and G.has_edge(a,c):
        tri |= {tuple(sorted(e)) for e in [(a,b),(b,c),(a,c)]}
T_edges, P_edges = sorted(tri & E), sorted(E - (tri & E))

def mid_lb(es):
    M = np.array([(V[u]+V[v])/2 for u,v in es]); M /= np.linalg.norm(M, axis=1, keepdims=True)
    sc = SkyCoord(x=M[:,0], y=M[:,1], z=M[:,2], representation_type='cartesian', frame='icrs').galactic
    return np.column_stack([sc.l.deg, sc.b.deg]), M

LB_T, _ = mid_lb(T_edges); LB_P, _ = mid_lb(P_edges)
LB_U, _ = mid_lb(sorted(E))

# root-0 88 (管道檢查)
reps = {}
for r in range(60):
    d0 = nx.single_source_shortest_path_length(G, r)
    c = {v: d0[v] % 2 for v in range(60)}
    S = frozenset(tuple(sorted((u,v))) for u,v in G.edges() if c[u] != c[v])
    reps.setdefault(S, r)
root88 = [S for S,r in reps.items() if r == 0][0]
LB_88, _ = mid_lb(sorted(root88))
LB_A = [mid_lb(sorted(S))[0] for S in reps.keys()]
print(f"T={len(T_edges)} P={len(P_edges)} U={len(E)} 88={len(root88)} reps={len(reps)}")

def m1(T):
    T = np.asarray(T, float)
    return float(np.mean(np.abs(T - T.mean()))/A)

def sample(lb, m, nside):
    pix = hp.ang2pix(nside, lb[:,0], lb[:,1], lonlat=True)
    return m[pix]*1e6

# ── 觀測值 ──
sm_ref = hp.read_map(str(MAPS["SMICA"]), field=0).astype(np.float64)
prep = {}
for name, path in MAPS.items():
    m = hp.read_map(str(path), field=0).astype(np.float64)
    sel = np.arange(0, len(m), 3000)
    c0 = np.corrcoef(m[sel], sm_ref[sel])[0,1]; mr = hp.reorder(m, n2r=True); c1 = np.corrcoef(mr[sel], sm_ref[sel])[0,1]
    prep[name] = (m if c0 >= c1 else mr)
    print(f"{name}: {'as-is' if c0>=c1 else 'reorder'}")

obs, cls_store = {}, {}
for name, m in prep.items():
    cls_store[name] = hp.anafast(hp.remove_dipole(m, verbose=False), lmax=LMAX_NULL)
    for fwhm in SMOOTHS:
        ms = hp.remove_dipole(hp.smoothing(m, fwhm=np.radians(fwhm), verbose=False), verbose=False)
        nside = hp.get_nside(ms)
        row = {k: m1(sample(lb, ms, nside)) for k, lb in
               [("T", LB_T), ("P", LB_P), ("U", LB_U), ("R88", LB_88)]}
        row["A"] = float(np.mean([m1(sample(lb, ms, nside)) for lb in LB_A]))
        obs[(fwhm, name)] = row
        check = ""
        if fwhm == 4.17 and name == "SMICA":
            check = f"   ← 管道檢查: R88 應 = 0.29771, 實得 {row['R88']:.5f}"
        print(f"  {fwhm}° {name:10s} T={row['T']:.5f} P={row['P']:.5f} U={row['U']:.5f} "
              f"A(30rep)={row['A']:.5f} R88={row['R88']:.5f}{check}")

# ── GRF null（地圖自身 C_ℓ）──
print(f"\nGRF null: nside={NSIDE_NULL}, lmax={LMAX_NULL}, {NREAL} realizations/map")
null = {}
rng = np.random.default_rng(20261106)
for name, cls in cls_store.items():
    cls = np.array(cls); cls[:2] = 0.0            # 單極/偶極移除（與觀測同）
    acc = {f: {"T": [], "P": [], "U": []} for f in SMOOTHS}
    for i in range(NREAL):
        np.random.seed(int(rng.integers(2**31-1)))
        g = hp.synfast(cls, nside=NSIDE_NULL, new=True, verbose=False)
        g = hp.remove_dipole(g, verbose=False)
        for fwhm in SMOOTHS:
            gs = hp.smoothing(g, fwhm=np.radians(fwhm), verbose=False)
            for k, lb in [("T", LB_T), ("P", LB_P), ("U", LB_U)]:
                acc[fwhm][k].append(m1(sample(lb, gs, NSIDE_NULL)))
    for fwhm in SMOOTHS:
        for k in ("T","P","U"):
            a = np.array(acc[fwhm][k]); null[(fwhm,name,k)] = (float(a.mean()), float(a.std()))
    print(f"  {name} 完成")

print("\n=== 結果表: 觀測 vs GRF null (z) ===")
rows = []
for fwhm in SMOOTHS:
    for name in MAPS:
        for k in ("T","P","U"):
            mu, sd = null[(fwhm,name,k)]; o = obs[(fwhm,name)][k]
            z = (o-mu)/sd; rows.append((fwhm,name,k,o,mu,sd,z))
            print(f"{fwhm}° {name:10s} EG1-{k}: obs {o:.5f}  null {mu:.5f}±{sd:.5f}  z = {z:+.2f}σ")

json.dump({"A": A, "nside_null": NSIDE_NULL, "nreal": NREAL,
           "obs": {f"{f}_{n}": v for (f,n),v in obs.items()},
           "null": {f"{f}_{n}_{k}": list(v) for (f,n,k),v in null.items()},
           "z": [{"fwhm":r[0],"map":r[1],"stat":r[2],"obs":r[3],"null_mean":r[4],"null_sd":r[5],"z":r[6]} for r in rows]},
          open(OUT/"30_eg1_stats.json","w"), indent=1)
print("\n已存 data/30_eg1_stats.json")
print("RESULT: EG1 stats + GRF null 完成")