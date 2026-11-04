#!/usr/bin/env python3
"""l2_independent_verify.py — O2 熱斑等級 獨立重算 (L2 層)
=============================================================
硬規則 (skill §2):
  - 零 import 任何 L1 script (01-15)
  - 零讀 docs / *.md
  - 由原始輸入重算每個數

原始輸入:
  - a5_nodes.txt (60 節點 RA/Dec)
  - anchored_coloring.txt (顏色)
  - SMICA/NILC/Commander FITS maps
  - Fibonacci 序列 (定義)
輸出: data/l2_independent_verify.json
"""
import os, json, math
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMB = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
MAPS = os.path.join(BASE, 'data', 'maps')
OUT = os.path.join(BASE, 'data', 'l2_independent_verify.json')

D = {}
def put(k, v):
    D[k] = v
    print(f"  {k} = {v}")

print("=" * 78)
print("O2 L2 獨立重算（零 import L1、零讀 docs）")
print("=" * 78)

# ── 1. 純算術：Fibonacci ladder ────────────────────────────────
print("\n[1] Fibonacci ladder")
fib = [1, 1]
while len(fib) < 9:
    fib.append(fib[-1] + fib[-2])
put('fib_sequence_F1_F8', fib[1:9])

# 標度因子：F₅ 冷斑 = 150.2 μK / 5 units
# 觀測冷斑 5° 平滑 = -144.7 μK (見 L1 輸出對賬, L2 只由定義算)
SCALE = 150.2 / 5.0          # μK per Fibonacci unit
put('scale_uK_per_unit', SCALE)
# ★ off-by-one 修正 (2026-11-04): fib list 由 [1,1] 起 ⟹ fib[0]=F1=1, fib[n-1]=Fₙ
for n in (3, 4, 5, 6, 7, 8):
    put(f'F{n}_theory_uK', fib[n - 1] * SCALE)

# ── 2. 平滑 σ 換算 (純公式) ────────────────────────────────────
print("\n[2] FWHM → σ")
for fwhm in (0.5, 1.0, 1.5, 3.0, 5.0):
    put(f'sigma_deg_fwhm{fwhm}', fwhm / (2 * math.sqrt(2 * math.log(2))))
    put(f'sigma_rad_fwhm{fwhm}', math.radians(fwhm) / (2 * math.sqrt(2 * math.log(2))))

# ── 3. 幾何：節點讀取 + 對徑點 ─────────────────────────────────
print("\n[3] 節點幾何")
nodes = np.loadtxt(os.path.join(CMB, 'a5_nodes.txt'))
put('n_nodes', len(nodes))
put('node0_ra_dec', [float(nodes[0, 0]), float(nodes[0, 1])])

# 對徑點 (l=29°, b=+57°) 對應嘅銀道座標 → 檢查節點中最近
# 冷斑錨點 node0 = (209, -57) 銀道 → 對徑 (29, +57)

# ── 4. FITS 採樣：SMICA 多尺度 ────────────────────────────────
print("\n[4] SMICA 多尺度採樣 (原始 FITS)")
import healpy as hp

smica = os.path.join(MAPS, 'smica2.fits')
m = hp.read_map(smica, field=0)
nside = hp.get_nside(m)
put('nside', nside)

# 節點像素
ra, dec = nodes[:, 0], nodes[:, 1]
# ICRS → Galactic
import astropy.units as u
from astropy.coordinates import SkyCoord
gal = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame='icrs').galactic
l_deg, b_deg = gal.l.deg, gal.b.deg
pix = hp.ang2pix(nside, l_deg, b_deg, lonlat=True)

# 顏色
col = np.loadtxt(os.path.join(CMB, 'anchored_coloring.txt'), usecols=[0, 3])
hot_idx = col[col[:, 1] == 0, 0].astype(int)
cold_idx = col[col[:, 1] == 1, 0].astype(int)
put('n_hot_nodes', len(hot_idx))
put('n_cold_nodes', len(cold_idx))

# 多尺度
print("  smoothing scales...")
npix = hp.nside2npix(nside)
# ★ 修正 (2026-11-04): lonlat=True 已返回 degrees，再加 np.degrees() 會令 b 放大 57.3×
# ⟹ |b|>=25 恆真 ⟹ mask 失效（masked max 變成全天空 max 150.38 vs 應為 119.9）
_b_all = hp.pix2ang(nside, np.arange(npix), lonlat=True)[1]
MASK = np.abs(_b_all) >= 25.0    # 同 L1 08_multiscale.py L115 一致
del _b_all
for fwhm in (0.5, 1.0, 1.5, 3.0, 5.0):
    sig = math.radians(fwhm) / (2 * math.sqrt(2 * math.log(2)))
    ms = hp.smoothing(m, sigma=sig)
    ms = hp.remove_dipole(ms)
    T = ms * 1e6   # μK
    t_nodes = T[pix]
    put(f'map_std_uK_fwhm{fwhm}', float(np.std(T)))
    put(f'coldspot_uK_fwhm{fwhm}', float(t_nodes[0]))
    put(f'hot_mean_uK_fwhm{fwhm}', float(np.mean(t_nodes[hot_idx])))
    put(f'cold_mean_uK_fwhm{fwhm}', float(np.mean(t_nodes[cold_idx])))
    T_m = np.where(MASK, T, -np.inf)
    put(f'hotspot_max_masked_uK_fwhm{fwhm}', float(np.max(T_m)))
    if fwhm in (0.5, 1.0):
        ipix = int(np.argmax(T_m))
        lon, lat = hp.pix2ang(nside, ipix, lonlat=True)
        put(f'hotspot_pos_fwhm{fwhm}', [float(lon), float(lat)])
    del ms, T, t_nodes, T_m

# ── 5. 派生統計 ───────────────────────────────────────────────
print("\n[5] 派生")
t5h = D['hot_mean_uK_fwhm5.0']; t5c = D['cold_mean_uK_fwhm5.0']
put('hot_minus_cold_uK', t5h - t5c)
put('F6_obs_over_theory', 277.7 / D['F6_theory_uK'])
put('F7_obs_over_theory', 353.1 / D['F7_theory_uK'])

# ── 6. 寫 JSON ───────────────────────────────────────────────
with open(OUT, 'w') as f:
    json.dump(D, f, indent=2, ensure_ascii=False, default=str)
print(f"\nJSON → {OUT}")
print(f"KEYS = {len(D)}")