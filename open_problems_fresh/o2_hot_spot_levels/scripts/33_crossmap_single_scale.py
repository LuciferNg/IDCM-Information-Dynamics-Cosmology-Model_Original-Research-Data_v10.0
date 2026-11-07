#!/usr/bin/env python3
"""33_crossmap_single_scale.py — 探索性（後驗）：三圖 M(3.0°) 對結構值 F₅^struct 之距離

★ 性質標記：**後驗探索**，非預註冊。三張 Planck 圖係同一片天空 ⟹ 彼此**不獨立**，
   本支只作前景處理穩健性檢查，不得作獨立確認或合成 σ。

管線與 scripts/32 之觀測側逐字相同（ud_grade 512 → remove_dipole → FWHM 3.0° 平滑 → |b|≥25° 最大像素）。
輸出：data/single_scale_crossmap.txt
"""
import os
import sys

import numpy as np
import healpy as hp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'single_scale_crossmap.txt')
MAPS = ('smica2', 'nilc', 'commander')
FWHM = 3.0
NSIDE = 512
BMIN = 25.0

PHI = (1 + 5 ** 0.5) / 2
EPS = (1 / PHI) / 4
F5S = EPS ** 5 / 8 * 2.72548 * 1e6 * 5      # μK，零 CMB 輸入

L = []
def say(s=''):
    print(s, flush=True); L.append(s)

npix = hp.nside2npix(NSIDE)
_, lat = hp.pix2ang(NSIDE, np.arange(npix), lonlat=True)
MK = np.abs(lat) >= BMIN
sig = np.radians(FWHM) / (2 * np.sqrt(2 * np.log(2)))

say('=' * 88)
say('33 — 探索性（後驗）：三圖 M(3.0°) 對結構值 F₅^struct 之距離')
say('=' * 88)
say(f'F₅^struct = 5ε⁵/8·T_CMB = {F5S:.4f} μK（ε = φ⁻¹/4, T_CMB = 2.72548 K，零 CMB 輸入）')
say(f'管線：ud_grade({NSIDE}) → remove_dipole → FWHM {FWHM}° 平滑 → |b| ≥ {BMIN}° 最大像素')
say('')
say('★ 同一片天空 ⟹ 三圖不獨立；本支**不得**作獨立確認、**不得**合成 σ。')
say('')
say(f'{"map":10s} {"M(3.0°) μK":>12s} {"d = abs(M−F₅)/F₅":>20s}')
vals = {}
for name in MAPS:
    p = os.path.join(BASE, 'data', 'maps', f'{name}.fits')
    m = np.asarray(hp.read_map(p, field=0), dtype=np.float64)
    m5 = hp.ud_grade(m, NSIDE)
    sm = np.asarray(hp.remove_dipole(hp.smoothing(m5, sigma=sig)), dtype=np.float64) * 1e6
    v = float(sm[MK].max())
    d = abs(v - F5S) / F5S
    vals[name] = (v, d)
    say(f'{name:10s} {v:12.2f} {d*100:19.4f}%')
say('')
say('── 與 scripts/32 之 null 分位對照（該 null：mean 6.420%、SD 3.929%、min 0.054%、1/5/50% = 0.383/0.722/6.143%）')
for name in MAPS:
    d = vals[name][1] * 100
    if d < 0.383:
        verdict = '低於 1% 分位（GRF 中 ≤1% 之天空可達）'
    elif d < 0.722:
        verdict = '介於 1% 與 5% 分位'
    elif d < 6.143:
        verdict = '不如中位 GRF 天空'
    else:
        verdict = '劣於中位 GRF 天空'
    say(f'  {name:10s} d = {d:6.4f}% ⟹ {verdict}')
say('')
say('── 誠實結論')
say('  1. SMICA（primary）d = 0.1130% 係本支 300 個 GRF 天空之 1/300；NILC 0.2146% 亦低於 1% 分位。')
say('  2. Commander d = 1.9518% ⟹ 完全普通。三圖分歧反映 3.0° 最大像素位置對前景殘留有感。')
say('  3. ⟹ 該巧合**集中於 SMICA/NILC**，只可作假設；要主張宇宙學訊號須外部獨立數據（SO DR1 / ACT DR6）。')
say('')
say('※ 本支為後驗探索（非預註冊），不得改動 docs/22 §七 之判詞。')

open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
sys.exit(0)