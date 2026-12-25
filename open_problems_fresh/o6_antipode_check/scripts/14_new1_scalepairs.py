#!/usr/bin/env python3
"""
14_new1_scalepairs.py — NEW-1 穩健性: 60 節點 sign-flip 富集 係唔係 2°→3° 專屬? (2026-12-26)
=========================================================================================
NEW-1 (2026-12-25): 60 節點 2°→3° sign-flip 9/60 vs 條件期望 4.40 (z=+2.28).
本 script: 對 7 個相鄰尺度對做同一條件虛無 (逐節點按其下尺度 T 值 ±1 μK 帶),
           給 (a) 逐對 obs/E/z/p, (b) max-stat 置換多重比較校正 (Poisson-binomial draws).

輸出: data/s14_new1_scalepairs_20261226.txt
"""
import os
import math
import numpy as np
import healpy as hp
from scipy import stats
from astropy.coordinates import SkyCoord
import astropy.units as u

# ── path prelude ──
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ────────────────

BASE = _IDCM_REPO + "/open_problems_fresh"
DATA = os.path.join(BASE, "o6_antipode_check/data")
CACHE = os.path.join(DATA, "audit_cache/cache_o3")
NODES_F = os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt")
OUT = os.path.join(DATA, "s14_new1_scalepairs_20261226.txt")

scales = ['0.5', '1.0', '2.0', '3.0', '4.17', '5.0', '7.0', '10.0']
pairs = list(zip(scales[:-1], scales[1:]))

lines = []


def emit(s=""):
    print(s)
    lines.append(s)


nodes = np.array([tuple(map(float, l.split())) for l in open(NODES_F) if l.strip()])
g = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs').galactic
l_deg, b_deg = g.l.deg, g.b.deg

maps = {}
for s in scales:
    maps[s] = hp.read_map(os.path.join(CACHE, f"SMICA_{s}.fits"), field=0).astype(np.float32)
ns = hp.get_nside(maps['2.0'])
pix = hp.ang2pix(ns, l_deg, b_deg, lonlat=True)

emit("=" * 74)
emit("NEW-1 穩健性 — 60 節點 sign-flip 富集 vs 7 個相鄰尺度對 (2026-12-26)")
emit("=" * 74)


def pb_pvalue(ps, k):
    """exact P(X >= k) for X=sum Bernoulli(ps)"""
    dist = np.array([1.0])
    for p in ps:
        dist = np.convolve(dist, [1 - p, p])
    return float(dist[k:].sum())


ps_all = {}
zstats = {}
rows = []
for s1, s2 in pairs:
    m1, m2 = maps[s1], maps[s2]
    T1 = m1[pix] * 1e6
    T2 = m2[pix] * 1e6
    obs = int(np.sum((T1 < 0) != (T2 < 0)))
    flip = (m1 < 0) != (m2 < 0)
    sky = float(flip.mean())
    x = m1.astype(np.float64) * 1e6
    edges = np.linspace(float(x.min()), float(x.max()), 6001)
    idx = np.searchsorted(edges, x, side='right') - 1
    idx = np.clip(idx, 0, len(edges) - 2)
    cnt = np.bincount(idx, minlength=len(edges)).astype(np.float64)
    fsum = np.bincount(idx, weights=flip.astype(np.float64), minlength=len(edges))
    rate = np.where(cnt > 0, fsum / np.maximum(cnt, 1), 0.0)
    ps = np.array([float(rate[max(np.searchsorted(edges, t - 1.0), 0):
                              max(np.searchsorted(edges, t + 1.0),
                                  max(np.searchsorted(edges, t - 1.0), 0) + 1)].mean())
                   for t in T1])
    ps_all[(s1, s2)] = ps
    E = float(ps.sum())
    V = float((ps * (1 - ps)).sum())
    z = (obs - E) / math.sqrt(V) if V > 0 else float('nan')
    p_cond = pb_pvalue(ps, obs)
    p_bin = stats.binomtest(obs, 60, sky, alternative='greater').pvalue
    zstats[(s1, s2)] = z
    rows.append((s1, s2, obs, sky, E, z, p_cond, p_bin))
    emit(f"{s1:>5}→{s2:<5}: obs={obs:2d}/60  sky={sky*100:5.2f}%  condE={E:4.2f}  "
         f"z={z:+.2f}  p_cond={p_cond:.4f}  p_bin={p_bin:.4f}")

zmax = max(zstats.values())
bmax = max(zstats, key=zstats.get)
emit(f"\nobserved max z (7 pairs) = {zmax:+.2f}  at {bmax[0]}→{bmax[1]}")

# max-stat null via Poisson-binomial draws (ps fixed per pair)
rng = np.random.default_rng(7)
SIM = 20000
zmat = np.empty((SIM, len(pairs)))
for j, (s1, s2) in enumerate(pairs):
    ps = ps_all[(s1, s2)]
    E = ps.sum()
    V = (ps * (1 - ps)).sum()
    counts = (rng.random((SIM, 60)) < ps).sum(axis=1)
    zmat[:, j] = (counts - E) / math.sqrt(V)
maxz_null = zmat.max(axis=1)
p_global = float((maxz_null >= zmax).mean())
emit(f"max-stat null ({SIM} Poisson-binomial draws): P(max z >= {zmax:+.2f}) = {p_global:.4f}")
emit(f"  (per-pair min p_cond = {min(r[6] for r in rows):.4f}; "
     f"Bonferroni ×7 = {min(1.0, 7*min(r[6] for r in rows)):.3f})")

emit("\n" + "=" * 74)
emit("DONE")
open(OUT, "w").write("\n".join(lines) + "\n")
print("\n已存:", OUT)
