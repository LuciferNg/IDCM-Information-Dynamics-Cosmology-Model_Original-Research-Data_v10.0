#!/usr/bin/env python3
"""座標/pixel 一致性探針 2（唯讀）— 核捨入 0.005° 是否改變 nside2048 pixel"""
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
nr = np.loadtxt(f'{BASE}/cmb_cold_spot/data/a5_nodes.txt')
nd = np.loadtxt(f'{BASE}/o3_node_temperatures/data/node_temps.txt', comments='#')
g = SkyCoord(ra=nr[:, 0] * u.deg, dec=nr[:, 1] * u.deg, frame='icrs').galactic
lc, bc = g.l.deg, g.b.deg
lo, bo = nd[:, 3], nd[:, 4]

NSIDE = 2048
pix_calc = hp.ang2pix(NSIDE, lc, bc, lonlat=True)
pix_orig = hp.ang2pix(NSIDE, lo, bo, lonlat=True)
diff = pix_calc != pix_orig
print('=== nside 2048 pixel 一致性 ===')
print(f'  pixel 不同之節點數: {int(diff.sum())}/60')
if diff.sum():
    ids = nd[diff, 0].astype(int)
    print(f'  受影響節點: {ids.tolist()}')
    for k in np.where(diff)[0]:
        print(f'    idx={int(nd[k,0]):>2}  pix_calc={pix_calc[k]:>9}  pix_orig={pix_orig[k]:>9}')
print(f'  pixel size @nside2048 = {hp.nside2resol(NSIDE, arcmin=True):.4f} arcmin')
print(f'  最大座標偏移 = {np.abs(lc-lo).max()*60:.4f} arcmin (l), {np.abs(bc-bo).max()*60:.4f} arcmin (b)')

# 兩組 pixel 之 map 值差
SMOOTH = f'{BASE}/o5_catalog_compare/data/smooth_cache'
m = hp.read_map(f'{SMOOTH}/smica2_smooth4.17.fits', verbose=False)
Tc = m[pix_calc] * 1e6
To = m[pix_orig] * 1e6
d = Tc - To
print('\n=== SMICA T 差（calc vs orig 座標）===')
print(f'  max|ΔT| = {np.abs(d).max():.6f} μK')
print(f'  RMS     = {np.sqrt((d**2).mean()):.6f} μK')
print(f'  n(|ΔT|>0) = {int((np.abs(d)>0).sum())}/60')
print(f'  T range   = [{Tc.min():.4f}, {Tc.max():.4f}] μK')

# 符號有無變
sc = np.where(nd[:, 1] == 1, Tc < 0, Tc > 0)
so = np.where(nd[:, 1] == 1, To < 0, To > 0)
print(f'\n=== 符號匹配（color 判準）===')
print(f'  calc 座標: {int(sc.sum())}/60 匹配')
print(f'  orig 座標: {int(so.sum())}/60 匹配')
print(f'  兩者相同? {bool((sc == so).all())}   不同之節點: {nd[sc != so, 0].astype(int).tolist()}')

# node_temps 內 T 欄 vs 兩者
T_nt = nd[:, 2]
print(f'\n=== node_temps 內 T 欄 vs 重算 ===')
print(f'  max|T_nt - T_calc| = {np.abs(T_nt - Tc).max():.6f} μK')
print(f'  max|T_nt - T_orig| = {np.abs(T_nt - To).max():.6f} μK')
print(f'  RMS(T_nt - T_calc) = {np.sqrt(((T_nt-Tc)**2).mean()):.6f} μK')
print(f'  RMS(T_nt - T_orig) = {np.sqrt(((T_nt-To)**2).mean()):.6f} μK')