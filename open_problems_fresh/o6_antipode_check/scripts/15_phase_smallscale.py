#!/usr/bin/env python3
"""
15_phase_smallscale.py — 殘留 #1 延伸: 小尺度 (0.1–0.4° + raw) 色–T 相關 (2026-12-26)
====================================================================================
已知 8 尺度 (0.5–10°) r = −0.244..−0.275 (弱 ~2σ); 本 script 問:
  (A) 更小尺度 (0.1–0.4°) 相關會否轉強 (相位模型應更局部)?
  (B) bootstrap (10^4, 節點重抽) 給 r 之 95% CI 及 P(r>=0)
  (C) 小尺度 sign-match 率
輸出: data/s15_smallscale_20261226.txt
"""
import os
import math
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import defaultdict, deque

# path prelude
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up

BASE = _IDCM_REPO + "/open_problems_fresh"
DATA = os.path.join(BASE, "o6_antipode_check/data")
RAWMAP = os.path.join(BASE, "o26_node57_region/data/smica_iqu_2048.fits")
NODES_F = os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt")
OUT = os.path.join(DATA, "s15_smallscale_20261226.txt")

lines = []


def emit(s=""):
    print(s)
    lines.append(s)


nodes = np.array([tuple(map(float, l.split())) for l in open(NODES_F) if l.strip()])
g = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs').galactic
l_deg, b_deg = g.l.deg, g.b.deg

vecs = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
                  math.cos(math.radians(d)) * math.sin(math.radians(r)),
                  math.sin(math.radians(d))] for r, d in nodes])
adj = defaultdict(set)
for i in range(60):
    for j in range(i + 1, 60):
        if math.degrees(math.acos(np.clip(np.dot(vecs[i], vecs[j]), -1, 1))) < 28.0:
            adj[i].add(j)
            adj[j].add(i)
color = {0: 1}
q = deque([0])
while q:
    uu = q.popleft()
    for w in adj[uu]:
        if w not in color:
            color[w] = 1 - color[uu]
            q.append(w)
col = np.array([color[i] for i in range(60)])

emit("=" * 74)
emit("殘留 #1 延伸 — 小尺度 0.1–0.4° + raw 之色–T 相關 (2026-12-26)")
emit("=" * 74)

raw = hp.read_map(RAWMAP, field=0).astype(np.float32)
ns = hp.get_nside(raw)
pix = hp.ang2pix(ns, l_deg, b_deg, lonlat=True)

# NOTE: at tiny scales apply same pipeline: smooth→remove_dipole
rng = np.random.default_rng(11)
scales = [0.1, 0.2, 0.3, 0.4]
rows = []
for s in scales:
    sig = np.radians(s) / (2 * np.sqrt(2 * np.log(2)))
    ms = hp.remove_dipole(hp.smoothing(raw, sigma=sig))
    T = ms[pix] * 1e6
    r = float(np.corrcoef(col, T)[0, 1])
    # permutation p
    cnt = 0
    for _ in range(2000):
        pc = rng.permutation(col)
        if abs(np.corrcoef(pc, T)[0, 1]) >= abs(r):
            cnt += 1
    p = (cnt + 1) / 2001
    match = int(np.sum(((col == 1) & (T < 0)) | ((col == 0) & (T > 0))))
    rows.append((s, r, p, match))
    emit(f"  s={s:.1f}°: r={r:+.3f}  perm p≈{p:.4f}  sign-match={match}/60")
    del ms

emit("\n### A. 併原 8 尺度對照 (先前結果) ###")
emit("  0.5°: r=-0.244 | 1.0°: -0.265 | 2.0°: -0.275 | 3.0°: -0.259 | "
     "4.17°: -0.244 | 5.0°: -0.235 | 7.0°: -0.214 | 10.0°: -0.181")

# ---------- B. bootstrap CI (2.0° and 4.17°) ----------
emit("\n### B. bootstrap CI (節點重抽 10^4; 描述性) ###")
cache = os.path.join(DATA, "audit_cache/cache_o3")
for s in ['2.0', '4.17']:
    m = hp.read_map(os.path.join(cache, f"SMICA_{s}.fits"), field=0)
    ns2 = hp.get_nside(m)
    pix2 = hp.ang2pix(ns2, l_deg, b_deg, lonlat=True)
    T = m[pix2] * 1e6
    rs = []
    idx = np.arange(60)
    for _ in range(10000):
        ii = rng.integers(0, 60, 60)
        if col[ii].std() == 0 or T[ii].std() == 0:
            continue
        rs.append(np.corrcoef(col[ii], T[ii])[0, 1])
    rs = np.array(rs)
    lo, hi = np.percentile(rs, [2.5, 97.5])
    emit(f"  {s}°: r={np.corrcoef(col,T)[0,1]:+.3f}  bootstrap 95% CI [{lo:+.3f}, {hi:+.3f}]  P(r>=0)={np.mean(rs>=0):.4f}")

emit("\n" + "=" * 74)
emit("DONE")
open(OUT, "w").write("\n".join(lines) + "\n")
print("\n已存:", OUT)
