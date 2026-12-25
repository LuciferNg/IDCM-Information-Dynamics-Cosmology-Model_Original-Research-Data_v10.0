#!/usr/bin/env python3
"""37_max3_location_vs_skeleton.py — M(3.0°) 極大點之天空位置 vs A₅ 骨架（A2-09 殘留之可算部分）

背景：O2 四族全死；單尺度巧合已於 docs/27 判死。餘下唯一「位置」問題 = A2-09（位置預言之結構來源，
      屬上游：全 v10 無 a_ℓm 相位機制）。本支只做 O2 可自行判定之部分：
      **單尺度極大點（SMICA, 3.0° 平滑, 150.17 μK @ gal (171.10°, −45.98°)）之位置，
        相對 A5 骨架（60 節點 / 120 邊中點 / 62 面心）是否特殊？**

統計：觀測點到最近骨架元素之角距；null = 均勻球面 |b| ≥ 25° 之隨機點（N = 20000, seed 20261225）。
      三個 p 值（節點 / 邊中點 / 面心）各自報，不合併（look-elsewhere 精神）。

閘門
    G1 管線重現：SMICA@512 M(3.0°) = 150.17 μK（±0.5）
    G2 骨架：62 面 = 20 三角 + 30 四邊 + 12 五邊（Euler 2）

輸入（只讀）：data/maps/smica2.fits｜main_problems/p4_cmb_cold_spot/data/a5_nodes.txt
輸出：data/max3_location.txt
"""
import os
import sys

import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.spatial import ConvexHull

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = ('/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/'
      'main_problems/p4_cmb_cold_spot/data')
OUT = os.path.join(BASE, 'data', 'max3_location.txt')

L = []


def say(s=''):
    print(s, flush=True)
    L.append(s)


def dump(rc):
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(rc)


NSIDE = 512
BMIN = 25.0
S = 3.0
SEED = 20261225
NRAND = 20000

A = np.loadtxt(os.path.join(P4, 'a5_nodes.txt'), comments='#')
V = SkyCoord(ra=A[:, 0] * u.deg, dec=A[:, 1] * u.deg, frame='icrs').cartesian.xyz.value.T
V = V / np.linalg.norm(V, axis=1, keepdims=True)

M = np.asarray(hp.read_map(os.path.join(BASE, 'data', 'maps', 'smica2.fits'), field=0), dtype=np.float64)
M = hp.ud_grade(M, NSIDE) * 1e6
lon, lat = hp.pix2ang(NSIDE, np.arange(12 * NSIDE * NSIDE), lonlat=True)
mk = np.abs(lat) >= BMIN

say('=' * 96)
say('37 — M(3.0°) 極大點之天空位置 vs A₅ 骨架（A2-09 可算部分）')
say('=' * 96)

sig = np.radians(S) / (2 * np.sqrt(2 * np.log(2)))
sm = np.asarray(hp.remove_dipole(hp.smoothing(M, sigma=sig)), dtype=np.float64)
i = int(np.argmax(np.where(mk, sm, -1e9)))
m3 = float(sm[i])
say(f'M(3.0°) max = {m3:.2f} μK @ gal ({lon[i]:.2f}°, {lat[i]:.2f}°)')
say(f'G1 管線重現閘（150.17 ± 0.5）：{"✅ 通過" if abs(m3 - 150.17) <= 0.5 else "🔴 失敗"}')
if abs(m3 - 150.17) > 0.5:
    dump(1)

v = SkyCoord(l=lon[i] * u.deg, b=lat[i] * u.deg, frame='galactic').icrs.cartesian.xyz.value
v = v / np.linalg.norm(v)

# 骨架：邊中點 + 62 面心
F = ConvexHull(V).simplices
def nrm(t):
    n = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
    return n / np.linalg.norm(n)

N = np.array([nrm(t) for t in F])
from collections import defaultdict
edf = defaultdict(list)
for i2, t in enumerate(F):
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        edf[(min(a, b), max(a, b))].append(i2)
par = list(range(len(F)))
def find(x):
    while par[x] != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def uni(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        par[ra] = rb
for e, fs in edf.items():
    if len(fs) == 2 and np.degrees(np.arccos(min(1.0, abs(float(N[fs[0]] @ N[fs[1]]))))) < 10.0:
        uni(fs[0], fs[1])
g = defaultdict(set)
for i2 in range(len(F)):
    g[find(i2)] |= set(int(x) for x in F[i2])
groups = [sorted(x) for x in g.values()]
C = np.array([V[x].mean(axis=0) / np.linalg.norm(V[x].mean(axis=0)) for x in groups])
kinds = sorted(len(x) for x in groups)
# 真邊 = 兩個相鄰三角片分屬不同「合併面」之邊（排除四邊／五邊面內之對角線）
ed = set()
for (a, b), fs in edf.items():
    if len(fs) == 2 and find(fs[0]) != find(fs[1]):
        ed.add((a, b))
E = np.array([(V[a] + V[b]) / np.linalg.norm(V[a] + V[b]) for a, b in sorted(ed)])
say(f'G2 骨架：{len(groups)} 面（{dict((k, kinds.count(k)) for k in set(kinds))}）｜節點 {len(V)}｜真邊 {len(ed)}'
    f'｜邊中點 {len(E)}｜Euler {len(V) - len(ed) + len(groups)}')
if sorted(set(kinds)) != [3, 4, 5] or len(groups) != 62 or len(ed) != 120:
    say('🔴 G2 失敗'); dump(1)

dN = float(np.degrees(np.arccos(np.clip(V @ v, -1, 1))).min())
dE = float(np.degrees(np.arccos(np.clip(E @ v, -1, 1))).min())
dC = float(np.degrees(np.arccos(np.clip(C @ v, -1, 1))).min())
jC = int(np.argmin(np.degrees(np.arccos(np.clip(C @ v, -1, 1)))))
jN = int(np.argmin(np.degrees(np.arccos(np.clip(V @ v, -1, 1)))))
say('')
say(f'觀測極大點：最近節點 #{jN} = {dN:.3f}°｜最近邊中點 = {dE:.3f}°｜最近面心 #{jC}（{len(groups[jC])}-邊）= {dC:.3f}°')

rng = np.random.default_rng(SEED)
x = rng.uniform(-1, 1, NRAND)
x = x[np.abs(np.degrees(np.arcsin(x))) >= BMIN]
phi = rng.uniform(0, 2 * np.pi, x.size)
rr = np.sqrt(1 - x * x)
W = np.c_[rr * np.cos(phi), rr * np.sin(phi), x]
nN = np.degrees(np.arccos(np.clip(W @ V.T, -1, 1))).min(axis=1)
nE = np.degrees(np.arccos(np.clip(W @ E.T, -1, 1))).min(axis=1)
nC = np.degrees(np.arccos(np.clip(W @ C.T, -1, 1))).min(axis=1)
say('')
say(f'Null（均勻球面 |b| ≥ {BMIN}°，N = {int(x.size)}，seed {SEED}）：')
for nm, obs, arr in (('節點', dN, nN), ('邊中點', dE, nE), ('面心', dC, nC)):
    say(f'  {nm}: 中位 {np.median(arr):.2f}°｜5% 分位 {np.percentile(arr, 5):.2f}°｜觀測 {obs:.3f}°'
        f' ⟹ p = {np.mean(arr <= obs):.4f}')
say('')
say('── 判定（各自報 p，不合併）')
pN = float(np.mean(nN <= dN)); pE = float(np.mean(nE <= dE)); pC = float(np.mean(nC <= dC))
if min(pN, pE, pC) >= 0.05:
    say(f'  🔴 三個 p 皆 ≥ 0.05（{pN:.4f} / {pE:.4f} / {pC:.4f}）⟹ M(3.0°) 極大點之位置')
    say('     相對 A5 骨架**不特殊**（與隨機點無異）；A2-09 之「位置」側在本 O 可算範圍內 = 無結構。')
else:
    say(f'  🟡 至少一個 p < 0.05（{pN:.4f} / {pE:.4f} / {pC:.4f}）— 個別報，不作合成，須獨立數據覆核。')
say('')
say('── 附：同管線對照（F6 / F7 / 冷斑）之最近節點距離（用以核 docs/06 T4 是否仍成立）')
for nm, l, b in (('F6', 157.8, -70.3), ('F7', 0.2, -37.9), ('冷斑', 209.0, -57.0)):
    vv = SkyCoord(l=l * u.deg, b=b * u.deg, frame='galactic').icrs.cartesian.xyz.value
    vv = vv / np.linalg.norm(vv)
    dd = np.degrees(np.arccos(np.clip(V @ vv, -1, 1)))
    say(f'  {nm}: 最近節點 #{int(dd.argmin())} = {dd.min():.3f}°')
dump(0)
