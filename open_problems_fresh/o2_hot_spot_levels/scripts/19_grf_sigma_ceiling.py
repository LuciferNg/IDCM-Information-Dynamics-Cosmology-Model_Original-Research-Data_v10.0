#!/usr/bin/env python3
"""19_grf_sigma_ceiling.py — 宇宙方差 null 與 σ 天花板（2026-11-06）
====================================================================
目的
----
1. 用觀測 C_ℓ 建 60 節點協方差 C_ij，計出**正確 GRF null** 下 GAP 統計量之 σ。
2. 對照 permutation null（O2 舊法：固定 60 個溫度、重排顏色）之 σ。
3. 由 Neyman–Pearson 上界給出「同 Δ 下達 3σ/5σ 需幾多個獨立讀數」。
4. 給出「單一 anomaly 振幅」之永久上限（1 dof 硬牆）。

零新假設：σ_node 由 SMICA 觀測 C_ℓ（5° FWHM 平滑後）直接積分；節點/著色用上游正典檔。
輸出：data/grf_sigma_ceiling.txt
"""
import os
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
OUT = os.path.join(BASE, 'data', 'grf_sigma_ceiling.txt')
MAP = os.path.join(BASE, 'data', 'maps', 'smica2.fits')
NSIDE = 512
FWHM_DEG = 5.0
LMAX = 3 * NSIDE - 1

import healpy as hp
from scipy.special import eval_legendre

lines = []
def say(s=''):
    print(s)
    lines.append(s)

# ── 1. 節點與著色（正典：RID + anchored_coloring）
A = np.loadtxt(os.path.join(P4, 'a5_nodes.txt'), comments='#')
lon = np.radians(A[:, 0]); lat = np.radians(A[:, 1])
V = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], 1)
V /= np.linalg.norm(V, axis=1, keepdims=True)
col = np.loadtxt(os.path.join(P4, 'anchored_coloring.txt'), comments='#', usecols=[0, 3])[:, 1]
T = np.loadtxt(os.path.join(BASE, 'data', 'all_node_temps_smoothed.txt'), comments='#')[:, 3]
n = len(T)
sign = np.where(col == 0, 1.0, -1.0)          # hot = +1, cold = -1
n_hot = int((col == 0).sum()); n_cold = int((col == 1).sum())

say('=' * 74)
say('19 — 宇宙方差 null 與 σ 天花板')
say('=' * 74)
say(f'節點 {n}（hot {n_hot} / cold {n_cold}）| 地圖 SMICA nside {NSIDE} | 平滑 {FWHM_DEG}° FWHM')

# ── 2. 觀測 C_ℓ（平滑後全日圖；nside 512）
m = hp.read_map(MAP, verbose=False) * 1e6                # K → μK
m = hp.ud_grade(m, NSIDE)
ms = hp.smoothing(m, fwhm=np.radians(FWHM_DEG), verbose=False)
cl = hp.anafast(ms, lmax=LMAX)
ell = np.arange(len(cl))
leff = float((ell * (2 * ell + 1) * cl).sum() / ((2 * ell + 1) * cl).sum())
say(f'地圖 rms(平滑後) = {ms.std():.2f} μK | ℓ_eff = {leff:.1f} | 節點樣本 std(T) = {T.std(ddof=1):.2f} μK')

# ── 3. 節點協方差 C_ij = Σ (2ℓ+1) C_ℓ P_ℓ(cos γ) / 4π
G = np.degrees(np.arccos(np.clip(V @ V.T, -1, 1)))
C = np.empty((n, n))
for i in range(n):
    ci = np.cos(np.radians(G[i]))
    C[i] = [np.sum((2 * ell + 1) * cl * eval_legendre(ell, ci[j])) / (4 * np.pi) for j in range(n)]
sig = np.sqrt(np.diag(C))
w = sign / (n / 2)                                       # mean_hot − mean_cold = w·T
sd_grf = float(np.sqrt(w @ C @ w))
obs = float(w @ T)
z_grf = obs / sd_grf
say(f'σ_node(GRF) = {sig.mean():.2f} μK（diag 全同 {sig.min():.2f}–{sig.max():.2f}）')
rho = C / np.outer(sig, sig)
rbar = (rho.sum() - n) / (n * (n - 1))
say(f'節點平均非對角相關 = {rbar:+.4f} ⟹ N_eff ≈ {n / (1 + (n - 1) * rbar):.1f} / {n}')

# ── 4. GRF null vs permutation null
rng = np.random.default_rng(42)
NP = 20000
perm = np.empty(NP)
for k in range(NP):
    p = rng.permutation(sign)
    perm[k] = (p / (n / 2)) @ T
sd_perm = float(perm.std())
z_perm = obs / sd_perm
p_perm = float((perm >= obs).mean())
say('')
say(f'觀測 GAP = {obs:+.3f} μK')
say(f'GRF null          SD = {sd_grf:.2f} μK  ⟹ z = {z_grf:+.2f}σ')
say(f'permutation null  SD = {sd_perm:.2f} μK  ⟹ z = {z_perm:+.2f}σ  (p={p_perm:.4f}, {NP} 次)')
say(f'兩者差異 = {(sd_grf / sd_perm - 1) * 100:+.1f}%  '
    f'（方向隨統計量而變：permutation 繼承觀測樣本肥尾，GRF 用先驗）')

# ── 5. σ 天花板：同 Δ 下達 3σ / 5σ 所需獨立讀數
say('')
say('── Neyman–Pearson 上界：z = Δ·√N_total / (2 σ_node)（兩類等量、讀數獨立）')
say('   N_total    z（Δ=%.2f, σ_node=%.2f）' % (obs, sig.mean()))
z_of = lambda N: obs * np.sqrt(N) / (2 * sig.mean())
for N in (60, 120, 180, 242, 300, 480, 960):
    say(f'   {N:5d}      {z_of(N):.2f}σ')
for tg in (3.0, 5.0):
    Nreq = (2 * tg * sig.mean() / obs) ** 2
    say(f'   達 {tg:.0f}σ 需 N_total ≈ {Nreq:.0f} 個獨立讀數（現況 {n}）')

# ── 6. 天空容量：獨立 patch 數
c0 = np.sum((2 * ell + 1) * cl) / (4 * np.pi)
tv = np.radians(np.linspace(0, 180, 721))
Cc = np.array([np.sum((2 * ell + 1) * cl * eval_legendre(ell, np.cos(t))) / (4 * np.pi) for t in tv])
omega_c = float(2 * np.pi * np.trapezoid((Cc / c0) ** 2 * np.sin(tv), tv))
say('')
say(f'相關立體角 Ω_c = {omega_c:.4f} sr ⟹ 全天獨立 patch ≈ {4 * np.pi / omega_c:.0f}'
    f'（f_sky 0.75 → {0.75 * 4 * np.pi / omega_c:.0f}）')
say('   ⟹ 容量唔係瓶頸；瓶頸係「結構釘死幾多個讀數」')

# ── 7. 單一 anomaly 之硬牆
say('')
ida = int(np.argmax(np.abs(T)))
say('── 單一 anomaly（1 dof）永久上限')
say(f'   最極端節點 |T| = {abs(T[ida]):.2f} μK（node {ida}）⟹ z = '
    f'{abs(T[ida]) / sig.mean():.2f}σ < 5σ（僅 1 個自由度，宇宙方差封死）')
say(f'   冷斑深度 |−134.19| μK / σ_node = {134.19 / sig.mean():.2f}σ（@4.17° 口徑）')

# ── 8. 結論
say('')
say('── 結論')
say('   1. 宇宙方差唔係懲罰，佢就係分母；固定 pattern + 單一地圖下任何統計量受 NP 上界約束。')
say(f'   2. 本 O 現行 GAP 統計量：z_GRF = {z_grf:+.2f}σ（permutation {z_perm:+.2f}σ）。')
say(f'   3. 5σ 需 ~{(2 * 5 * sig.mean() / obs) ** 2:.0f} 個由結構釘死嘅獨立讀數（或 Δ 升 {5 / z_grf:.2f}×）。')
say('   4. 單一 anomaly 振幅永遠 5σ 不到；高σ 只能來自「多讀數構型」。')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print(f'\n✅ Saved: {OUT}')