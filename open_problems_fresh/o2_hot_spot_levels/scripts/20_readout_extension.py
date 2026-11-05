#!/usr/bin/env python3
"""20_readout_extension.py — 讀數擴展：60 節點 → vertex+edge+face（2026-11-06）

目的
----
O2 現行只讀 60 個頂點 = 可被結構釘死容量的一小部分。本支擴展到三族：

  ① 60 頂點：hot/cold 2-著色（anchored_coloring，正典）
  ② 120 邊中點：結構標籤 wall（兩端同色 = 阻挫 = 相滑）/ non-wall（異色）
  ③ 62 面心：多數色（2-2 平手之正方形面剔除 ⟹ 32 個可用）

標籤全部**先於取溫度**由 RID 結構 + 錨定著色決定（零數據依賴）。
符號公約（先驗）：
  S_V = mean(hot) − mean(cold)                  > 0
  S_W = mean(non-wall) − mean(wall)             > 0（wall = 阻挫 = 相滑 ⟹ 較冷，O7）
  S_F = mean(面多數 hot) − mean(面多數 cold)     > 0

★ 取樣管線與 `01_hot_node_mean.py` **逐字節一致**：read_map(field=0) → remove_dipole →
  smoothing(σ=FWHM/2√2ln2) → ICRS→Galactic → ang2pix 最近像素。
  自我校驗閘：S_V 必須重現正典 GAP +20.590 μK（否則即中止，不出數）。

null：三族聯合 GRF 協方差（觀測 C_ℓ, 5° 平滑），解析 SD；GLS 聯合最優權重。
輸出：data/readout_extension.txt
"""
import os
import numpy as np
import healpy as hp
from scipy.special import eval_legendre
from astropy.coordinates import SkyCoord
import astropy.units as u

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
OUT = os.path.join(BASE, 'data', 'readout_extension.txt')
SMICA = os.path.join(BASE, 'data', 'maps', 'smica2.fits')
FWHM = 5.0
EDGE_DEG = 26.5
LMAX_CL = 1023
GAP_CANON = 20.5900          # data/hot_node_temps.txt 之正典值

lines = []
def say(s=''):
    print(s); lines.append(s)

# ── 1. 節點（ICRS RA/Dec）與正典著色
A = np.loadtxt(os.path.join(P4, 'a5_nodes.txt'), comments='#')
ra, dec = A[:, 0], A[:, 1]
V = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame='icrs').cartesian.xyz.value.T
V /= np.linalg.norm(V, axis=1, keepdims=True)
col = np.loadtxt(os.path.join(P4, 'anchored_coloring.txt'), comments='#', usecols=[0, 3])[:, 1].astype(int)
n = len(V)
Gd = np.degrees(np.arccos(np.clip(V @ V.T, -1, 1)))

# ── 2. 圖：120 邊 + 62 面（平面嵌入面追蹤）
adj = [sorted(np.where((Gd[i] < EDGE_DEG) & (np.arange(n) != i))[0].tolist()) for i in range(n)]
E = [(i, j) for i in range(n) for j in adj[i] if i < j]
deg = sorted({len(a) for a in adj})

rot = {}
for i in range(n):
    nrm = V[i]
    e1 = np.cross(nrm, [0.0, 0.0, 1.0])
    if np.linalg.norm(e1) < 1e-8:
        e1 = np.cross(nrm, [1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1); e2 = np.cross(nrm, e1)
    lst = []
    for j in adj[i]:
        w = V[j] - (V[j] @ nrm) * nrm
        lst.append((np.arctan2(w @ e2, w @ e1) % (2 * np.pi), j))
    lst.sort()
    rot[i] = [j for _, j in lst]

visited, faces = set(), []
for (a, b) in E:
    for start in ((a, b), (b, a)):
        if start in visited:
            continue
        cyc, cur = [], start
        while cur not in visited:
            visited.add(cur); cyc.append(cur[0])
            i, j = cur
            ring = rot[j]
            cur = (j, ring[(ring.index(i) + 1) % len(ring)])
            if cur == start:
                break
        if len(cyc) >= 3:
            faces.append(cyc)
uniq = {}
for f in faces:
    uniq[tuple(sorted(f))] = f
faces = list(uniq.values())
sizes = {}
for f in faces:
    sizes[len(f)] = sizes.get(len(f), 0) + 1

say('=' * 74)
say('20 — 讀數擴展（vertex + edge-midpoint + face-center），RID 正典')
say('=' * 74)
say(f'頂點 {n} | 邊 {len(E)} | 面 {len(faces)}（{dict(sorted(sizes.items()))}）| degree {deg} | χ = {n - len(E) + len(faces)}')

# ── 3. 結構標籤（先定）
lab_v = col.copy()                                  # 1 = cold, 0 = hot
mid_idx, lab_e = [], []
for (i, j) in E:
    mid_idx.append((i, j))
    lab_e.append(1 if lab_v[i] == lab_v[j] else 0)   # 1 = wall（同色 = 阻挫 = 相滑）
lab_e = np.array(lab_e)
mid_pts = V[[i for i, _ in mid_idx]] + V[[j for _, j in mid_idx]]
mid_pts /= np.linalg.norm(mid_pts, axis=1, keepdims=True)

face_idx, lab_f = [], []
for f in faces:
    cs = lab_v[list(f)]
    nc, nh = int((cs == 1).sum()), int((cs == 0).sum())
    if nc == nh:
        continue
    c = V[list(f)].mean(0); c /= np.linalg.norm(c)
    face_idx.append(f); lab_f.append(1 if nc > nh else 0)
lab_f = np.array(lab_f)
face_pts = np.array([V[list(f)].mean(0) / np.linalg.norm(V[list(f)].mean(0)) for f in face_idx])
say(f'標籤：頂點 cold/hot = {int((lab_v==1).sum())}/{int((lab_v==0).sum())} | '
    f'邊 wall(阻挫)/non-wall = {int(lab_e.sum())}/{int((lab_e==0).sum())} | '
    f'面 cold多數/hot多數 = {int(lab_f.sum())}/{int((lab_f==0).sum())}（2-2 平手剔除 {len(faces)-len(lab_f)}）')

# ── 4. 取樣（與 01 逐字節同一管線）
m = hp.read_map(SMICA, field=0)
nside = hp.get_nside(m)
sigma_rad = np.radians(FWHM) / (2 * np.sqrt(2 * np.log(2)))
m_s = hp.remove_dipole(hp.smoothing(m, sigma=sigma_rad))

def sample(P_eq):
    """P_eq: ICRS 直角單位向量 → galactic 最近像素溫度（μK）"""
    sc = SkyCoord(x=P_eq[:, 0], y=P_eq[:, 1], z=P_eq[:, 2], representation_type='cartesian', frame='icrs')
    g = sc.galactic
    l, b = g.l.deg, g.b.deg
    pix = hp.ang2pix(nside, l, b, lonlat=True)
    return m_s[pix] * 1e6

T_v = sample(V)
T_e = sample(mid_pts)
T_f = sample(face_pts)

# ── 5. GRF 協方差（觀測 C_ℓ；點集幾何用 galactic 角距，與取樣一致）
def to_gal(P_eq):
    sc = SkyCoord(x=P_eq[:, 0], y=P_eq[:, 1], z=P_eq[:, 2], representation_type='cartesian', frame='icrs')
    g = sc.galactic.cartesian.xyz.value.T
    return g / np.linalg.norm(g, axis=1, keepdims=True)

Vg, Eg, Fg = to_gal(V), to_gal(mid_pts), to_gal(face_pts)
cl = hp.anafast(hp.smoothing(hp.ud_grade(m, 512), sigma=sigma_rad), lmax=LMAX_CL) * 1e12   # K²→μK²
ell = np.arange(len(cl))
def cov(P):
    Gm = np.degrees(np.arccos(np.clip(P @ P.T, -1, 1)))
    Cm = np.empty((len(P), len(P)))
    for i in range(len(P)):
        ci = np.cos(np.radians(Gm[i]))
        Cm[i] = [np.sum((2 * ell + 1) * cl * eval_legendre(ell, ci[j])) / (4 * np.pi) for j in range(len(P))]
    return Cm

def rep(name, T, w, P, expect_sign, Cm=None):
    Cm = cov(P) if Cm is None else Cm
    val = float(w @ T); sd = float(np.sqrt(w @ Cm @ w)); z = val / sd
    say(f'  {name:<24} 值={val:+8.3f} μK   null SD={sd:6.3f}   z={z:+6.2f}σ   '
        f'{"✅同向" if z * expect_sign > 0 else "❌反向"}')
    return val, sd, z, Cm

say('')
say('觀測（SMICA 5.0° FWHM + remove_dipole + ICRS→Galactic + ang2pix，與 01 同管線）')
nH, nC = int((lab_v == 0).sum()), int((lab_v == 1).sum())
wV = np.where(lab_v == 0, 1.0 / nH, -1.0 / nC)
vV = rep('S_V 頂點 hot−cold', T_v, wV, Vg, +1)
if abs(vV[0] - GAP_CANON) > 0.05:
    say(f'🔴 自我校驗失敗：S_V={vV[0]:+.3f} ≠ 正典 {GAP_CANON:+.3f} ⟹ 中止，不出數')
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    raise SystemExit(1)
say(f'  ✅ 自我校驗：S_V 重現正典 GAP {GAP_CANON:+.3f} μK（Δ={vV[0]-GAP_CANON:+.2e}）')

nW, nN = int(lab_e.sum()), int((lab_e == 0).sum())
wW = np.where(lab_e == 0, 1.0 / nN, -1.0 / nW)
vW = rep('S_W 非牆−牆（中點）', T_e, wW, Eg, +1)
nFC, nFH = int((lab_f == 1).sum()), int((lab_f == 0).sum())
wF = np.where(lab_f == 0, 1.0 / nFH, -1.0 / nFC)
vF = rep('S_F 面心 hot−cold', T_f, wF, Fg, +1)

# ── 6. 聯合（GLS，用 null 下相關矩陣）
zs = np.array([vV[2], vW[2], vF[2]])
def cross_corr(w1, P1, w2, P2):
    P = np.vstack([P1, P2]); Cm = cov(P)
    a = np.concatenate([w1, np.zeros(len(P2))]); b = np.concatenate([np.zeros(len(P1)), w2])
    return float((a @ Cm @ b) / np.sqrt((a @ Cm @ a) * (b @ Cm @ b)))
rVW, rVF, rWF = cross_corr(wV, Vg, wW, Eg), cross_corr(wV, Vg, wF, Fg), cross_corr(wW, Eg, wF, Fg)
R = np.array([[1, rVW, rVF], [rVW, 1, rWF], [rVF, rWF, 1]])
wopt = np.linalg.inv(R) @ np.ones(3)
zcomb = float((wopt @ zs) / np.sqrt(wopt @ R @ wopt))
say('')
say(f'三族 z = [{zs[0]:+.2f}, {zs[1]:+.2f}, {zs[2]:+.2f}]σ')
say(f'  null 下相關 r(V,W)={rVW:+.3f}  r(V,F)={rVF:+.3f}  r(W,F)={rWF:+.3f}')
say(f'  naive 聯合 z/√3 = {zs.sum()/np.sqrt(3):+.2f}σ')
say(f'  GLS 聯合（最優權重 {np.round(wopt,3)}）= {zcomb:+.2f}σ')

N_total = n + len(mid_pts) + len(face_pts)
sdV = vV[1]
say('')
say(f'讀數總數 = {n} + {len(mid_pts)} + {len(face_pts)} = **{N_total}**')
say(f'  若全部同向同振幅：樂觀 z ≈ Δ√N/(2σ_node) = {vV[0]*np.sqrt(N_total)/(2*np.sqrt(np.mean(np.diag(vV[3])))):+.2f}σ')
say('')
say('誠實標註：')
say('  · 標籤在取溫度前由 RID 結構 + 錨定著色決定；wall 沿用 P4 docs/34 之「阻挫」= 同色慣例。')
say('  · S_W 之符號（牆較冷）為先驗假設（O7 相滑），非由數據推得；反向則該族作廢。')
say('  · 三族 look-elsewhere 由 GLS 用 null 相關矩陣處理；2-2 平手面剔除屬結構性，非數據選擇。')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print(f'\n✅ Saved: {OUT}')