#!/usr/bin/env python3
"""27_frame_joint_null.py — 預註冊執行：frame × GRF 聯合 null（2026-11-06）

規格：docs/15_prereg_frame_joint.md（凍結範圍 §二–§四）
      data/prereg_frame_joint_spec.txt（spec_sha256 + N + seed + 門檻）

閘門
----
G1 spec hash 閘：執行時重算 §二–§四 正規化 sha256，與凍結檔不一致 ⟹ rc=1（不得出數）
G2 管線可比閘：SMICA 降 nside 512 + 同管線之 S_V(0,0) 與正典 +20.590 差 ≤ 0.5 μK，否則 rc=1
    （理由：GRF 在 nside 512 生成，需確認 512 管線與 2048 正典可比；此為有效性前提，唔改判決規則）

統計量（凍結）：M = max over 21,600 配置之 S_V；p_joint = #{M_GRF ≥ 20.593} / N

輸出：data/frame_joint_null.txt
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
SPEC = os.path.join(BASE, 'data', 'prereg_frame_joint_spec.txt')
DOC = os.path.join(BASE, 'docs', '15_prereg_frame_joint.md')
OUT = os.path.join(BASE, 'data', 'frame_joint_null.txt')

L = []
def say(s=''):
    print(s, flush=True); L.append(s)

def dump(rc):
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(rc)

# ══ G1 spec hash 閘
spec_txt = open(SPEC, encoding='utf-8').read()
frozen = re.search(r'spec_sha256\s*=\s*([0-9a-f]{64})', spec_txt).group(1)
N = int(re.search(r'^N\s*=\s*(\d+)', spec_txt, re.M).group(1))
SEED = int(re.search(r'^seed\s*=\s*(\d+)', spec_txt, re.M).group(1))
doc = open(DOC, encoding='utf-8').read()
core = doc[doc.index('## 二、統計量'):doc.index('## 五、明示限制')]
norm = '\n'.join([l.rstrip() for l in core.splitlines() if l.strip()])
now = hashlib.sha256(norm.encode('utf-8')).hexdigest()
say('=' * 96)
say('27 — 預註冊執行：frame × GRF 聯合 null')
say('=' * 96)
say(f'G1 spec hash：now={now[:24]}… frozen={frozen[:24]}… ⟹ {"✅ 一致" if now == frozen else "🔴 不一致"}')
if now != frozen:
    say('🔴 規格已被改動 ⟹ 本支作廢，不得出數')
    dump(1)
say(f'   凍結參數：N = {N}｜seed = {SEED}｜判決門檻 p_joint ≥ 0.05 🔴 / 0.01–0.05 🟡 / < 0.01 🟢')

# ══ 幾何 / 著色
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
M_eq2gal = SkyCoord(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1], representation_type='cartesian',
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

NSIDE = 512
NAZ = 360
phis = np.radians(np.arange(NAZ) * (360.0 / NAZ))
PIX = np.empty((n * NAZ, n), dtype=np.int64)
for k in range(n):
    R0 = rot_min(Ve[k], c_eq)
    for j, phi in enumerate(phis):
        R = rot_axis(c_eq, phi) @ R0
        Pg = (Ve @ R.T) @ M_eq2gal.T
        PIX[k * NAZ + j] = hp.ang2pix(NSIDE,
                                      np.degrees(np.arctan2(Pg[:, 1], Pg[:, 0])),
                                      np.degrees(np.arcsin(np.clip(Pg[:, 2], -1, 1))), lonlat=True)
ROW = np.arange(n * NAZ); ANK = np.repeat(np.arange(n), NAZ)
say(f'配置 {n} × {NAZ} = {n*NAZ}（nside {NSIDE}）｜著色 BFS 錨定（k=0 vs 正典：{"同" if SIGN>0 else "補"}）')

SIG = np.radians(5.0) / (2 * np.sqrt(2 * np.log(2)))

def sv_map(m):
    """回傳 21,600 配置之 S_V"""
    T = np.asarray(m[PIX], dtype=np.float64) * 1e6
    return (T @ W)[ROW, ANK]

def prep(m):
    return np.asarray(hp.remove_dipole(hp.smoothing(np.asarray(m, dtype=np.float64), sigma=SIG)),
                      dtype=np.float64)

# ══ G2 管線可比閘
m2048 = np.asarray(hp.read_map(SMICA, field=0), dtype=np.float64)
m512 = hp.ud_grade(m2048, NSIDE)
obs512 = float(sv_map(prep(m512))[0])
say(f'G2 管線可比閘：SMICA@nside{NSIDE} S_V(0,0) = {obs512:+.3f} μK（正典 +20.590，Δ={obs512-20.590:+.3f}）')
if abs(obs512 - 20.590) > 0.5:
    say('🔴 512 管線與正典不可比 ⟹ 不得出數')
    dump(1)
say('   ✅ 可比')

# ══ C_ℓ（觀測譜，與 scripts/19 同法）
cl = hp.anafast(m512, lmax=1023)
say(f'C_ℓ：lmax = {len(cl)-1}｜C_ℓ[10] = {cl[10]:.3e} K²｜C_ℓ[100] = {cl[100]:.3e} K²')

# ══ MC
np.random.seed(SEED)
M = np.empty(N)
for i in range(N):
    g = hp.synfast(cl, NSIDE, lmax=1023, verbose=False)
    M[i] = float(sv_map(prep(g)).max())
    if (i + 1) % 25 == 0:
        say(f'  … {i+1}/{N}：M 目前 mean {M[:i+1].mean():+.2f}｜max {M[:i+1].max():+.2f}')

OBS = 20.593
k_hit = int((M >= OBS).sum())
p_joint = k_hit / N
say('')
say(f'M_GRF（每 realization 之 21,600 配置最大值）：mean {M.mean():+.2f}｜SD {M.std(ddof=1):.2f}'
    f'｜min {M.min():+.2f}｜max {M.max():+.2f}｜分位 50/90/99% = '
    f'{np.percentile(M,50):+.2f}/{np.percentile(M,90):+.2f}/{np.percentile(M,99):+.2f}')
say(f'觀測分母 OBS = {OBS:+.3f} μK')
say(f'**p_joint = {k_hit}/{N} = {p_joint:.4f}**')
say('')
say('── 依凍結判決規則（docs/15 §四）')
if p_joint >= 0.05:
    say(f'  🔴 p_joint = {p_joint:.3f} ≥ 0.05 ⟹ 節點族訊號在全域 look-elsewhere（GRF × frame）下**不可宣稱**。')
elif p_joint >= 0.01:
    say(f'  🟡 0.01 ≤ p_joint = {p_joint:.3f} < 0.05 ⟹ 弱相容（只報 p，不作 σ 宣稱）。')
else:
    say(f'  🟢 p_joint = {p_joint:.4f} < 0.01 ⟹ 節點族主張可保留，並須標明為 O2 唯一存活統計主張。')
say('')
say('── 明示限制（docs/15 §五，必須一併引用）')
say('  1. GRF 用觀測 C_ℓ（含真實 realization 偶然低功率）⟹ 數據為先驗之 null')
say('  2. 手性固定（反手性見 scripts/26）｜3. 尺度固定 5.0°（見 scripts/26）｜4. nside 512 不覆蓋 ℓ>1023')
say(f'  5. p 解析度 = 1/N = {1.0/N:.4f}')

dump(0)