#!/usr/bin/env python3
"""26_frame_robustness.py — frame look-elsewhere 之穩健性表（尺度 × 手性）· 2026-11-06

定位：**探索性穩健性檢查**（非預註冊、不作宣稱）。正典判定仍以 `docs/13`（5.0°、原手性）為準。

掃描
----
· FWHM ∈ {3.0, 4.0, 5.0, 6.0, 7.0}°（正典 5.0 為 fiducial，其餘僅供穩健性）
· 手性 ∈ {原 orbit, 鏡像 orbit}（鏡像 = z 分量反號；BFS 著色與圖拓撲不變 ⟹ 同一組 30 著色）
· 每個 (FWHM, 手性)：60 錨點 × 360 方位角 = 21,600 配置之 S_V 全掃

輸出（每個 cell）
----------------
S_V^obs（錨點 0 / φ=0）｜p_frame = P(S_V ≥ S_V^obs)｜max_cfg（該 cell 之最大值）｜百分位

自我校驗（硬）
-------------
錨點 0 / φ=0 / FWHM 5.0 / 原手性 必須重現 S_V = +20.590 ± 0.05 μK，否則 rc=1。

輸出：data/frame_robustness.txt
"""
import os
import sys
from collections import deque

import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
SMICA = os.path.join(BASE, 'data', 'maps', 'smica2.fits')
OUT = os.path.join(BASE, 'data', 'frame_robustness.txt')
EDGE_DEG, NAZ = 26.5, 360
FWHMS = [3.0, 4.0, 5.0, 6.0, 7.0]
GAP_CANON = 20.5900

L = []
def say(s=''):
    print(s); L.append(s)

A = np.loadtxt(os.path.join(P4, 'a5_nodes.txt'), comments='#')
Ve = SkyCoord(ra=A[:, 0] * u.deg, dec=A[:, 1] * u.deg, frame='icrs').cartesian.xyz.value.T
Ve /= np.linalg.norm(Ve, axis=1, keepdims=True)
col_canon = np.loadtxt(os.path.join(P4, 'anchored_coloring.txt'), comments='#', usecols=[0, 3])[:, 1].astype(int)
n = len(Ve)
Gd = np.degrees(np.arccos(np.clip(Ve @ Ve.T, -1, 1)))
adj = [sorted(np.where((Gd[i] < EDGE_DEG) & (np.arange(n) != i))[0].tolist()) for i in range(n)]

def bfs(root):
    col = -np.ones(n, dtype=int); col[root] = 0
    dq = deque([root])
    while dq:
        i = dq.popleft()
        for j in adj[i]:
            if col[j] < 0:
                col[j] = 1 - col[i]; dq.append(j)
    return col

c0 = bfs(0)
SIGN = 1 if (c0 == col_canon).sum() == 60 else -1
COL = {}
for k in range(n):
    cl = bfs(k)
    COL[k] = cl if SIGN > 0 else 1 - cl
if SIGN < 0:
    # 確保 k=0 之 hot 集合與正典一致（正典：1=cold, 0=hot）
    pass
# 權重矩陣：S = T @ W，W[:,k] = hot(k)/30 − cold(k)/30
W = np.zeros((n, n))
for k in range(n):
    cl = COL[k]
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

phis = np.radians(np.arange(NAZ) * (360.0 / NAZ))

def build_pix(Vset):
    """回傳 (n*NAZ, n) 之 pixel 索引，供不同平滑圖重用"""
    nside = 2048
    out = np.empty((n * NAZ, n), dtype=np.int64)
    for k in range(n):
        R0 = rot_min(Vset[k], c_eq)
        for j, phi in enumerate(phis):
            R = rot_axis(c_eq, phi) @ R0
            Pg = (Vset @ R.T) @ M_eq2gal.T
            lon = np.degrees(np.arctan2(Pg[:, 1], Pg[:, 0]))
            lat = np.degrees(np.arcsin(np.clip(Pg[:, 2], -1, 1)))
            out[k * NAZ + j] = hp.ang2pix(nside, lon, lat, lonlat=True)
    return out

_ROW = np.arange(n * NAZ)
_ANK = np.repeat(np.arange(n), NAZ)

Vmir = Ve.copy(); Vmir[:, 2] *= -1.0

say('=' * 92)
say('26 — frame look-elsewhere 穩健性（尺度 × 手性）· 探索性，非預註冊、不作宣稱')
say('=' * 92)
say(f'節點 {n}｜著色 BFS 錨定（k=0 vs 正典：{"同" if SIGN>0 else "補"}）｜配置 {n}×{NAZ} = {n*NAZ}')
say('')
PIX = {'orig': build_pix(Ve), 'mirror': build_pix(Vmir)}
say('旋轉/pixel 索引建立完成')

m = np.asarray(hp.read_map(SMICA, field=0), dtype=np.float64)
nside = hp.get_nside(m)
rows = []
hdr = f'{"手性":<8}{"FWHM":>6}{"S_V^obs":>10}{"p_frame":>10}{"max_cfg":>10}{"百分位":>9}'
say('')
say(hdr)
say('-' * len(hdr))
for ch in ('orig', 'mirror'):
    for fw in FWHMS:
        sig = np.radians(fw) / (2 * np.sqrt(2 * np.log(2)))
        ms = np.asarray(hp.remove_dipole(hp.smoothing(m, sigma=sig)), dtype=np.float64)
        Tall = np.asarray(ms[PIX[ch]], dtype=np.float64) * 1e6      # (21600, 60)
        Sall = Tall @ W                                             # [config, anchor]
        S = Sall[_ROW, _ANK]                                        # 只取該 config 所屬錨點之欄
        obs = float(S[0])
        p = float((S >= obs - 1e-9).mean())
        pct = 100.0 * float((S <= obs).mean())
        rows.append((ch, fw, obs, p, S.max(), pct))
        say(f'{ch:<8}{fw:>6.1f}{obs:>+10.3f}{p:>10.4f}{S.max():>+10.3f}{pct:>8.1f}%')

# ── 自我校驗
ref = [r for r in rows if r[0] == 'orig' and r[1] == 5.0][0]
ok = abs(ref[2] - GAP_CANON) <= 0.05
say('')
say(f'自我校驗：orig/5.0° → S_V = {ref[2]:+.3f} μK（正典 {GAP_CANON:+.3f}）⟹ {"✅" if ok else "🔴"}')
if not ok:
    say('🔴 校驗失敗 ⟹ 不出數')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(1)

say('')
say('── 判定（穩健性，唔改 `docs/13` 之 fiducial 判詞）')
po = [r[3] for r in rows if r[0] == 'orig']
pm = [r[3] for r in rows if r[0] == 'mirror']
say(f'  原手性 p_frame 範圍（3–7°）：{min(po):.4f} – {max(po):.4f}')
say(f'  鏡像手性 p_frame 範圍（3–7°）：{min(pm):.4f} – {max(pm):.4f}')
allp = po + pm
say(f'  全部 10 個 cell：p_frame ∈ [{min(allp):.4f}, {max(allp):.4f}]；fiducial（orig/5.0°）= {ref[3]:.4f}')
if max(allp) < 0.05:
    say('  🟡 所有 cell 之 p_frame 皆 < 0.05 ⟹ 節點族訊號對尺度/手性選擇不敏感（仍屬 p 值，非 σ 宣稱）')
elif min(allp) < 0.05 <= max(allp):
    say('  🟡 部分 cell p < 0.05、部分 ≥ 0.05 ⟹ 對尺度/手性敏感，須明示 fiducial 為唯一依據')
else:
    say('  🔴 所有 cell p ≥ 0.05 ⟹ 訊號可能為尺度/手性選擇效應')

open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(f'\n✅ Saved: {OUT}')