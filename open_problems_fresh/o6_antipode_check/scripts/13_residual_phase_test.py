#!/usr/bin/env python3
"""
13_residual_phase_test.py — O6 殘留 #1: 「冷色 = 干涉相位」之可測推論檢定 (2026-12-25)
=====================================================================================
殘留 #1 原文: 「冷色 = 干涉相位」嘅完整理論未獨立驗證 — 現有證據只支持弱相關。
本 script 把所有可測推論做正式統計 + 功率分析:
  A. 色–T Pearson r (8 尺度) + 置換檢定 (10^4, 雙尾) + R²
  B. 組合統計 (8 尺度平均 r) 置換檢定
  C. sign 表 Fisher exact (重算) + 二項 p
  D. 色 vs |T| 相關 (相位模型: 色若為相位則應獨立於振幅)
  E. 效應量 → 5σ 所需 n (Fisher z 功率分析)
判讀: 現有 n=60 數據可否支持/否證 phase 模型。

輸出: data/s13_phase_test_20261225.txt
"""
import os
import math
import numpy as np
import healpy as hp
from collections import defaultdict, deque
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
OUT = os.path.join(DATA, "s13_phase_test_20261225.txt")

lines = []


def emit(s=""):
    print(s)
    lines.append(s)


nodes = np.array([tuple(map(float, l.split())) for l in open(NODES_F) if l.strip()])
sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs')
g = sc.galactic
l_deg, b_deg = g.l.deg, g.b.deg

# graph + BFS colour (anchor 0)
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
    u = q.popleft()
    for w in adj[u]:
        if w not in color:
            color[w] = 1 - color[u]
            q.append(w)
col = np.array([color[i] for i in range(60)])

scales = ['0.5', '1.0', '2.0', '3.0', '4.17', '5.0', '7.0', '10.0']
Ts = {}
for s in scales:
    m = hp.read_map(os.path.join(CACHE, f"SMICA_{s}.fits"), field=0)
    ns = hp.get_nside(m)
    pix = hp.ang2pix(ns, l_deg, b_deg, lonlat=True)
    Ts[s] = m[pix] * 1e6

emit("=" * 70)
emit("O6 殘留 #1 — 「冷色=干涉相位」可測推論正式檢定 (2026-12-25)")
emit("=" * 70)

# ---------- A. Pearson r + permutation ----------
emit("\n### A. 色–T Pearson r (8 尺度), 置換 p (10^4, 雙尾), R² ###")
rng = np.random.default_rng(2026)
NP = 10000
obs_r = {}
perm = []
for s in scales:
    obs_r[s] = float(np.corrcoef(col, Ts[s])[0, 1])
perms = np.empty((NP, len(scales)))
for k in range(NP):
    pcol = rng.permutation(col)
    for j, s in enumerate(scales):
        perms[k, j] = np.corrcoef(pcol, Ts[s])[0, 1]
pvals = {}
for j, s in enumerate(scales):
    p = float((np.abs(perms[:, j]) >= abs(obs_r[s])).mean())
    pvals[s] = p
    emit(f"  {s:>5}°: r={obs_r[s]:+.3f}  R²={obs_r[s]**2:.3f}  perm p={p:.4f}")
emit(f"  r range: [{min(obs_r.values()):+.3f}, {max(obs_r.values()):+.3f}]")

# ---------- B. combined mean r ----------
emit("\n### B. 組合統計: 8 尺度平均 r 置換檢定 ###")
obs_mean = float(np.mean([obs_r[s] for s in scales]))
perm_means = perms.mean(axis=1)
p_comb = float((np.abs(perm_means) >= abs(obs_mean)).mean())
emit(f"  mean r = {obs_mean:+.4f}, perm p(combined) = {p_comb:.4f}, "
     f"null sd={perm_means.std():.4f}")

# ---------- C. sign table Fisher + binomial ----------
emit("\n### C. 4.17° sign 表 Fisher exact + 二項 p ###")
T = Ts['4.17']
n_cold_neg = int(np.sum((col == 1) & (T < 0)))
n_cold_pos = int(np.sum((col == 1) & (T > 0)))
n_hot_neg = int(np.sum((col == 0) & (T < 0)))
n_hot_pos = int(np.sum((col == 0) & (T > 0)))
table = [[n_cold_neg, n_cold_pos], [n_hot_neg, n_hot_pos]]
odds, pf = stats.fisher_exact(table)
match = int(np.sum(((col == 1) & (T < 0)) | ((col == 0) & (T > 0))))
pb = stats.binomtest(match, 60, 0.5, alternative='greater').pvalue
emit(f"  table cold: neg={n_cold_neg} pos={n_cold_pos}; hot: neg={n_hot_neg} pos={n_hot_pos}")
emit(f"  Fisher p={pf:.4f} odds={odds:.3f}; match={match}/60={match/60*100:.1f}% binom p(one-sided)={pb:.4f}")

# ---------- D. colour vs |T| ----------
emit("\n### D. 色 vs |T| 相關 (相位模型: 色應與振幅無關) ###")
for s in scales:
    r_abs = float(np.corrcoef(col, np.abs(Ts[s]))[0, 1])
    emit(f"  {s:>5}°: r(color,|T|) = {r_abs:+.3f}")

# ---------- E. power ----------
emit("\n### E. 效應量 → 5σ 所需 n (Fisher z) ###")
for s in ['4.17', '2.0']:
    r = abs(obs_r[s])
    zr = math.atanh(r)
    n_need = (5.0 / zr) ** 2 + 3
    emit(f"  |r|={r:.3f} (scale {s}°): z_r={zr:.3f} → n(5σ)≈{n_need:.0f}")
emit(f"  (現有 n=60; 觀測效應之 5σ 需 n≈{((5.0/math.atanh(abs(obs_mean)))**2+3):.0f})")

emit("\n" + "=" * 70)
emit("DONE")
open(OUT, "w").write("\n".join(lines) + "\n")
print("\n已存:", OUT)
