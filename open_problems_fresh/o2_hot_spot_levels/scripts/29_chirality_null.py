#!/usr/bin/env python3
"""29_chirality_null.py — 預註冊執行：手性對照之跨宇宙 null（A2-07）

規格：docs/20_prereg_chirality_null.md（凍結 §二–§四）
      data/prereg_chirality_spec.txt（spec_sha256 / N / seed）

閘門
----
G1 spec hash 閘：重算 §二–§四 正規化 sha256，與凍結檔不一致 ⟹ rc=1
G2 重現閘：真圖之 pct_orig 必須 = 96.1%、pct_mirror 必須 = 63.2%（±0.5 pp）
            ⟹ 即重現 docs/16 之兩格（orig/5.0°、mirror/5.0°），否則 rc=1

統計量（凍結）：T_chi = pct_orig − pct_mirror ｜ p_chi = P(T_chi^GRF ≥ T_chi^obs)

輸出：data/chirality_null.txt
"""
import os
import re
import sys
import hashlib
from collections import deque

import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
SMICA = os.path.join(BASE, 'data', 'maps', 'smica2.fits')
SPEC = os.path.join(BASE, 'data', 'prereg_chirality_spec.txt')
DOC = os.path.join(BASE, 'docs', '20_prereg_chirality_null.md')
OUT = os.path.join(BASE, 'data', 'chirality_null.txt')

L = []
def say(s=''):
    print(s, flush=True); L.append(s)

def dump(rc):
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(rc)

spec = open(SPEC, encoding='utf-8').read()
frozen = re.search(r'spec_sha256\s*=\s*([0-9a-f]{64})', spec).group(1)
N = int(re.search(r'^N\s*=\s*(\d+)', spec, re.M).group(1))
SEED = int(re.search(r'^seed\s*=\s*(\d+)', spec, re.M).group(1))
doc = open(DOC, encoding='utf-8').read()
core = doc[doc.index('## 二、統計量'):doc.index('## 五、明示限制')]
now = hashlib.sha256('\n'.join([l.rstrip() for l in core.splitlines() if l.strip()]).encode()).hexdigest()
say('=' * 96)
say('29 — 預註冊執行：手性對照之跨宇宙 null')
say('=' * 96)
say(f'G1 spec hash：now={now[:24]}… frozen={frozen[:24]}… ⟹ {"✅ 一致" if now == frozen else "🔴 不一致"}')
if now != frozen:
    say('🔴 規格被改動 ⟹ 作廢'); dump(1)
say(f'   凍結：N = {N}｜seed = {SEED}｜FWHM 5.0°｜配置 60 × 360 = 21,600')

# ── 幾何
A = np.loadtxt(os.path.join(P4, 'a5_nodes.txt'), comments='#')
Ve = SkyCoord(ra=A[:, 0] * u.deg, dec=A[:, 1] * u.deg, frame='icrs').cartesian.xyz.value.T
Ve /= np.linalg.norm(Ve, axis=1, keepdims=True)
col_canon = np.loadtxt(os.path.join(P4, 'anchored_coloring.txt'), comments='#', usecols=[0, 3])[:, 1].astype(int)
n = len(Ve)
Gd = np.degrees(np.arccos(np.clip(Ve @ Ve.T, -1, 1)))
adj = [sorted(np.where((Gd[i] < 26.5) & (np.arange(n) != i))[0].tolist()) for i in range(n)]

def bfs(r):
    col = -np.ones(n, dtype=int); col[r] = 0
    dq = deque([r])
    while dq:
        i = dq.popleft()
        for j in adj[i]:
            if col[j] < 0:
                col[j] = 1 - col[i]; dq.append(j)
    return col

SIGN = 1 if (bfs(0) == col_canon).sum() == 60 else -1
W = np.zeros((n, n))
for k in range(n):
    cl = bfs(k) if SIGN > 0 else 1 - bfs(k)
    W[cl == 0, k] += 1.0 / (cl == 0).sum()
    W[cl == 1, k] -= 1.0 / (cl == 1).sum()

c_eq = SkyCoord(l=209.0 * u.deg, b=-57.0 * u.deg, frame='galactic').icrs.cartesian.xyz.value
c_eq /= np.linalg.norm(c_eq)
M_EQ2GAL = SkyCoord(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1], representation_type='cartesian',
                    frame='icrs').galactic.cartesian.xyz.value

def rot_min(a, b):
    v = np.cross(a, b); s = np.linalg.norm(v); cth = float(a @ b)
    if s < 1e-12:
        return np.eye(3) if cth > 0 else -np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * ((1 - cth) / s ** 2)

def rot_axis(ax, ang):
    v = ax / np.linalg.norm(ax)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + np.sin(ang) * vx + (1 - np.cos(ang)) * (vx @ vx)

NAZ = 360
phis = np.radians(np.arange(NAZ) * (360.0 / NAZ))

def build_pix(Vset):
    out = np.empty((n * NAZ, n), dtype=np.int64)
    for k in range(n):
        R0 = rot_min(Vset[k], c_eq)
        for j, phi in enumerate(phis):
            R = rot_axis(c_eq, phi) @ R0
            Pg = (Vset @ R.T) @ M_EQ2GAL.T
            out[k * NAZ + j] = hp.ang2pix(512,
                                          np.degrees(np.arctan2(Pg[:, 1], Pg[:, 0])),
                                          np.degrees(np.arcsin(np.clip(Pg[:, 2], -1, 1))), lonlat=True)
    return out

ROW = np.arange(n * NAZ); ANK = np.repeat(np.arange(n), NAZ)
Vmir = Ve.copy(); Vmir[:, 2] *= -1.0
PIX = {'orig': build_pix(Ve), 'mirror': build_pix(Vmir)}
say('PIX 索引建立（orig / mirror）完成')

SIG = np.radians(5.0) / (2 * np.sqrt(2 * np.log(2)))

def series(m):
    out = {}
    for c, p in PIX.items():
        T = np.asarray(m[p], dtype=np.float64) * 1e6
        out[c] = (T @ W)[ROW, ANK]
    return out

def contrast(m):
    S = series(m)
    pct = {c: 100.0 * float((S[c] <= S[c][0]).mean()) for c in S}
    return pct['orig'] - pct['mirror'], pct

# ── G2 重現閘
m2048 = np.asarray(hp.read_map(SMICA, field=0), dtype=np.float64)
obs_map = np.asarray(hp.remove_dipole(hp.smoothing(hp.ud_grade(m2048, 512), sigma=SIG)), dtype=np.float64)
T_obs, pct_obs = contrast(obs_map)
say(f'G2 重現閘：pct_orig = {pct_obs["orig"]:.1f}%（docs/16 值 96.1）｜'
    f'pct_mirror = {pct_obs["mirror"]:.1f}%（63.2）')
ok = abs(pct_obs['orig'] - 96.1) <= 0.5 and abs(pct_obs['mirror'] - 63.2) <= 0.5
say(f'   ⟹ {"✅ 重現" if ok else "🔴 未重現"}｜T_chi^obs = {T_obs:.1f} pp')
if not ok:
    dump(1)

# ── MC
cl = hp.anafast(hp.ud_grade(m2048, 512), lmax=1023)
np.random.seed(SEED)
Tchi = np.empty(N)
for i in range(N):
    g = np.asarray(hp.synfast(cl, 512, lmax=1023, verbose=False), dtype=np.float64)
    gm = np.asarray(hp.remove_dipole(hp.smoothing(g, sigma=SIG)), dtype=np.float64)
    Tchi[i] = contrast(gm)[0]
    if (i + 1) % 20 == 0:
        say(f'  … {i+1}/{N}：T_chi mean {Tchi[:i+1].mean():+.1f} pp｜max {Tchi[:i+1].max():+.1f}')

k = int((Tchi >= T_obs).sum()); p_chi = k / N
say('')
say(f'T_chi^GRF：mean {Tchi.mean():+.1f} pp｜SD {Tchi.std(ddof=1):.1f}｜min {Tchi.min():+.1f}｜max {Tchi.max():+.1f}'
    f'｜分位 50/90/95/99% = {np.percentile(Tchi,50):+.1f}/{np.percentile(Tchi,90):+.1f}/'
    f'{np.percentile(Tchi,95):+.1f}/{np.percentile(Tchi,99):+.1f}')
say(f'**p_chi = {k}/{N} = {p_chi:.3f}**（T_chi^obs = {T_obs:+.1f} pp）')
say('')
say('── 依凍結判決規則（docs/20 §三）')
if p_chi >= 0.05:
    say(f'  🔴 p_chi = {p_chi:.3f} ≥ 0.05 ⟹ 手性對照差可由 GRF 平凡產生 ⟹ **docs/16 之手性線索不得再引用為機制證據**。')
elif p_chi >= 0.01:
    say(f'  🟡 0.01 ≤ p_chi = {p_chi:.3f} < 0.05 ⟹ 弱相容（只報 p）。')
else:
    say(f'  🟢 p_chi = {p_chi:.3f} < 0.01 ⟹ 手性對照差異常，可作預註冊假設提出。')
say('')
say('── 明示限制（docs/20 §五）')
say('  1. FWHM 固定 5.0° ｜2. 錨點固定冷斑方向（不測錨點特殊性）')
say('  3. C_ℓ 為觀測譜 ｜4. mirror 係對照組，非競爭模型')
say(f'  5. p 解析度 = 1/N = {1.0/N:.3f}')
dump(0)