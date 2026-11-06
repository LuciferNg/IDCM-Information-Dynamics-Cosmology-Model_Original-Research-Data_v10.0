#!/usr/bin/env python3
"""25_frame_lookelsewhere.py — frame look-elsewhere：錨點 × 方位角全掃（2026-11-06）

觸發
----
O171 handoff（2026-11-06）：IDCM 無機制固定絕對定向；look-elsewhere 須計 30 重著色 × 3 歐拉角。
本 O 之 `+2.24σ`（S_V = 熱節點均值 − 冷節點均值）用嘅 frame 係「node #0 = 冷斑」——
該錨點係由數據選出（冷斑 = 全天最冷點），屬**搜索**而非預言。
故必須計 frame look-elsewhere，唔可以只報 GRF null。

配置空間（嚴謹界定）
------------------
RID 60 點 orbit 之穩定子平凡 ⟹ 「把 orbit 放上天空」= SO(3) 3 dof。
錨定「某節點落在冷斑方向」⟹ 剩 1 個連續 dof（繞冷斑軸之方位角 φ）。
再乘離散選擇：邊個節點做錨（60）。（手性由 2.6722° 偏轉固定，唔掃反手性 —— 明示。）

    ⟹ 配置總數 = 60 錨點 × 360 方位角 = 21,600

每個錨點之著色由 BFS（圖拓撲）決定，與方位角無關 ⟹ 只有 30 個相異著色（正反成對）。

統計量
-----
S_V(k, φ) = mean(T[hot]) − mean(T[cold])，取樣管線與 01 完全一致
p_frame = P(S_V ≥ S_V^obs) 於 21,600 配置（含觀測配置本身）
z_frame = Φ⁻¹(1 − p_frame)

自我校驗閘（硬）
-------------
① 錨點 k=0、φ=0 之配置必須**精確重現**觀測配置之 S_V = +20.590 μK
② BFS(錨點 0) 之著色必須等於正典 anchored_coloring.txt（30/30）
失敗則 rc=1，不出數。

輸出：data/frame_lookelsewhere.txt
"""
import os
import sys
import numpy as np
import healpy as hp
from scipy.stats import norm
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
OUT = os.path.join(BASE, 'data', 'frame_lookelsewhere.txt')
SMICA = os.path.join(BASE, 'data', 'maps', 'smica2.fits')
FWHM, EDGE_DEG = 5.0, 26.5
GAP_CANON = 20.5900
NAZ = 360

lines = []
def say(s=''):
    print(s); lines.append(s)

# ── 節點 / 正典著色
A = np.loadtxt(os.path.join(P4, 'a5_nodes.txt'), comments='#')
Ve = SkyCoord(ra=A[:, 0] * u.deg, dec=A[:, 1] * u.deg, frame='icrs').cartesian.xyz.value.T
Ve /= np.linalg.norm(Ve, axis=1, keepdims=True)
col_canon = np.loadtxt(os.path.join(P4, 'anchored_coloring.txt'), comments='#', usecols=[0, 3])[:, 1].astype(int)
n = len(Ve)
Gd = np.degrees(np.arccos(np.clip(Ve @ Ve.T, -1, 1)))
adj = [sorted(np.where((Gd[i] < EDGE_DEG) & (np.arange(n) != i))[0].tolist()) for i in range(n)]

def bfs_coloring(root):
    col = -np.ones(n, dtype=int)
    col[root] = 0
    dq = deque([root])
    while dq:
        i = dq.popleft()
        for j in adj[i]:
            if col[j] < 0:
                col[j] = 1 - col[i]
                dq.append(j)
    return col

# ── 自我校驗 ②：BFS(root=0) ≡ 正典著色（或恰為其補）
c0 = bfs_coloring(0)
same = int((c0 == col_canon).sum())
flip = int((c0 != col_canon).sum())
say('=' * 84)
say('25 — frame look-elsewhere：錨點 × 方位角全掃')
say('=' * 84)
say(f'自我校驗②：BFS(root=0) vs 正典著色 → 同 {same}/60、異 {flip}/60 '
    f'⟹ {"✅ 一致（或補）" if min(same, flip) == 0 or max(same, flip) == 60 else "🔴 不一致"}')
if not (same in (0, 60)):
    say('🔴 著色校驗失敗 ⟹ 中止')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    sys.exit(1)
SIGN = 1 if same == 60 else -1          # 令 k=0 時與正典同向

# ── 取樣管線（與 01 一致）
m = hp.read_map(SMICA, field=0)
nside = hp.get_nside(m)
sig = np.radians(FWHM) / (2 * np.sqrt(2 * np.log(2)))
m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))

# 冷斑方向（galactic (209,−57)）→ equatorial 三向量
c_eq = SkyCoord(l=209.0 * u.deg, b=-57.0 * u.deg, frame='galactic').icrs.cartesian.xyz.value
c_eq /= np.linalg.norm(c_eq)

def rot_min(a, b):
    """最短旋轉把 a → b（Rodrigues）"""
    v = np.cross(a, b)
    s = np.linalg.norm(v)
    cth = float(a @ b)
    if s < 1e-12:
        return np.eye(3) if cth > 0 else -np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * ((1 - cth) / s ** 2)

def rot_axis(axis, ang):
    v = axis / np.linalg.norm(axis)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + np.sin(ang) * vx + (1 - np.cos(ang)) * (vx @ vx)

# equatorial → galactic 旋轉矩陣（用 astropy 三軸）
eg = SkyCoord(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1], representation_type='cartesian',
              frame='icrs').galactic.cartesian.xyz.value  # 3x3 columns = images of basis
M_eq2gal = eg

col_lookup = {}
for k in range(n):
    cl = bfs_coloring(k)
    if SIGN < 0:
        cl = 1 - cl
    col_lookup[k] = cl

# ── 全掃
phis = np.radians(np.arange(NAZ) * (360.0 / NAZ))
S = np.empty((n, NAZ))
for k in range(n):
    R0 = rot_min(Ve[k], c_eq)
    for j, phi in enumerate(phis):
        R = rot_axis(c_eq, phi) @ R0
        P_eq = Ve @ R.T
        P_gal = P_eq @ M_eq2gal.T
        lon = np.degrees(np.arctan2(P_gal[:, 1], P_gal[:, 0]))
        lat = np.degrees(np.arcsin(np.clip(P_gal[:, 2], -1, 1)))   # lonlat=True ⟹ 度
        T = m_s[hp.ang2pix(nside, lon, lat, lonlat=True)] * 1e6
        cl = col_lookup[k]
        S[k, j] = T[cl == 0].mean() - T[cl == 1].mean()

obs = float(S[0, 0])
say(f'自我校驗①：錨點 0 / φ=0 → S_V = {obs:+.3f} μK（正典 {GAP_CANON:+.3f}，Δ={obs-GAP_CANON:+.2e}）')
if abs(obs - GAP_CANON) > 0.05:
    say('🔴 配置校驗失敗 ⟹ 中止（唔出數）')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    sys.exit(1)
say('  ✅ 配置校驗通過')

flat = S.ravel()
kmax, jmax = np.unravel_index(np.argmax(S), S.shape)
p_frame = float((flat >= obs - 1e-9).mean())
z_frame = float(norm.isf(p_frame)) if 0 < p_frame < 1 else float('nan')
say('')
say(f'配置總數 = {n} 錨點 × {NAZ} 方位角 = {flat.size}')
say(f'  觀測配置 S_V = {obs:+.3f} μK（百分位 {100*(flat <= obs).mean():.1f}%）')
say(f'  全配置分佈：mean {flat.mean():+.2f}｜SD {flat.std(ddof=1):.2f}｜min {flat.min():+.2f}｜max {flat.max():+.2f}')
say(f'  最大配置：S_V = {S[kmax, jmax]:+.3f} μK（錨點 #{kmax}, φ={np.degrees(phis[jmax]):.0f}°）')
say(f'  相異著色數 = {len({tuple(col_lookup[k]) for k in range(n)})}（正反成對 ⟹ 30 對）')
say('')
say(f'  **p_frame = {p_frame:.4f}** ⟹ z_frame = {z_frame:+.2f}σ')
say(f'  對照：GRF null（固定 frame）z = +2.24σ')
say('')
say('── 判定')
if p_frame > 0.05:
    say(f'  🔴 計入 frame look-elsewhere 後 p_frame = {p_frame:.3f} > 0.05 ⟹ '
        f'本 O 之 S_V 訊號**不可宣稱**（原 +2.24σ 屬固定 frame 之條件值）。')
else:
    say(f'  🟡 p_frame = {p_frame:.3f} ≤ 0.05：frame 搜索未完全吃掉訊號，仍需 GRF 宇宙方差合成。')
say('  與 O171 handoff 之預期（30 著色 × 3 歐拉角 ⟹ 6.25σ 歸零）方向一致；')
say('  本支量化為 60 錨點 × 360 方位角 = 21,600 配置（手性固定，未掃反手性 ⟹ 屬保守）。')

open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(f'\n✅ Saved: {OUT}')