#!/usr/bin/env python3
"""09c_cross_map_fast.py — 三地圖交叉驗證（等效快速版）
========================================================
取代 09_cross_map.py（3000s timeout）與 09b_save_results.py（>70min/run）。

兩處純效率改動（零數值邏輯改動）：
  1. 09b 原碼：每個「位置」都重新 hp.smoothing 同一地圖
     ⟹ 3 位置 × 3 地圖 = 9 次 smoothing/尺度（實際只需 3 次）—— 3× 冗餘
  2. 改用 map2alm 一次 + almxfl/alm2map 逐尺度（SHT 只做一次，非每尺度重做）

等價性：smoothing = alm 乘 Gaussian beam filter 再 alm2map；remove_dipole 在 map 域做，
        與 09b 的 remove_dipole(hp.smoothing(m)) 次序完全一致。

輸出格式與 09b 完全相同（12_independent_doc_verify 可直讀）。
"""
import os, numpy as np
import healpy as hp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPS = os.path.join(BASE, 'data', 'maps')
OUT = os.path.join(BASE, 'data', 'cross_map_validation.txt')
NODES = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data/a5_nodes.txt'

nside = 2048
LMAX = 3 * nside - 1
POSITIONS = {'F6_hotspot': (157.8, -70.3),
             'F7_hotspot': (0.2, -37.9),
             'Cold_spot': (209.0, -57.0)}
SCALES = [0.0, 0.5, 1.0, 1.5, 3.0, 5.0]

print('=' * 70)
print('O2 09c: CROSS-MAP VALIDATION (fast, alm-based)')
print('=' * 70)

# ── 讀 3 地圖 ─────────────────────────────────────────────
print('\n[1/4] Reading 3 maps...')
m_sm = hp.read_map(os.path.join(MAPS, 'smica2.fits'), field=0)
m_nc = hp.reorder(hp.read_map(os.path.join(MAPS, 'nilc.fits'), field=0, nest=True), n2r=True)
m_cd = hp.reorder(hp.read_map(os.path.join(MAPS, 'commander.fits'), field=0, nest=True), n2r=True)
maps = {'SMICA': m_sm, 'NILC': m_nc, 'Commander': m_cd}
for k, v in maps.items():
    print(f'  {k}: nside={hp.get_nside(v)} npix={len(v)}')

pix_pos = {p: hp.ang2pix(nside, l, b, lonlat=True) for p, (l, b) in POSITIONS.items()}

# ── map2alm 一次 ─────────────────────────────────────────
print('\n[2/4] map2alm (one SHT per map)...')
alms = {}
for k, v in maps.items():
    alms[k] = hp.map2alm(v, lmax=LMAX)
    print(f'  {k}: alm done')

ell = np.arange(LMAX + 1, dtype=float)

def beam(fwhm_deg):
    sig = np.radians(fwhm_deg) / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    return np.exp(-0.5 * ell * (ell + 1) * sig * sig)

# ── 逐尺度 ───────────────────────────────────────────────
print('\n[3/4] Per-scale temperatures...')
rows = {}
lines = ['# Cross-map validation results',
         '# Maps: SMICA, NILC, Commander',
         '# All maps NSIDE=2048, RING ordering after processing',
         '',
         '# Key positions (T in uK)']
smoothed3 = {}
for FWHM in SCALES:
    smap = {}
    if FWHM == 0.0:
        for k, v in maps.items():
            smap[k] = hp.remove_dipole(v)
        tag = f'{FWHM}deg raw'
    else:
        fl = beam(FWHM)
        for k in maps:
            smap[k] = hp.remove_dipole(hp.alm2map(hp.almxfl(alms[k], fl), nside, lmax=LMAX))
        tag = f'{FWHM}deg smoothed'
    print(f'  Scale {FWHM} ({tag})')
    lines.append(f'# {tag}')
    for pos, pix in pix_pos.items():
        vals = {k: float(smap[k][pix] * 1e6) for k in maps}
        rows[(FWHM, pos)] = vals
        s = f'{FWHM} {pos} ' + ' '.join(f'{k}={v:.1f}' for k, v in vals.items()) + ' '
        lines.append(s)
        print(f'    {pos}: ' + '  '.join(f'{k}={v:.1f}' for k, v in vals.items()))
    if FWHM == 3.0:
        smoothed3 = smap

# ── 60 節點相關矩陣（3° 平滑）───────────────────────────
print('\n[4/4] 60-node correlation matrix (3 deg)...')
nodes = np.loadtxt(NODES)
import astropy.units as u
from astropy.coordinates import SkyCoord
gal = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs').galactic
pixn = hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)
vec = {k: smoothed3[k][pixn] for k in maps}
lines.append('')
lines.append('# 60-node correlation matrix (3 deg smoothing)')
pairs = [('SMICA', 'NILC'), ('SMICA', 'Commander'), ('NILC', 'Commander')]
for a, b in pairs:
    c = float(np.corrcoef(vec[a], vec[b])[0, 1])
    print(f'  corr_{a}_{b} = {c:.6f}')
    lines.append(f'corr_{a}_{b} {c:.6f}')

with open(OUT, 'w') as f:
    f.write('\n'.join(lines) + '\n')

print(f'\n✅ Saved: {OUT} ({os.path.getsize(OUT)} B, {len(lines)} lines)')
print('O2 STEP 9C COMPLETE')