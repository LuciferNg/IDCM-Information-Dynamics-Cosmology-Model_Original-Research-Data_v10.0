#!/usr/bin/env python3
"""30_single_scale_null.py — 預註冊執行：單尺度振幅巧合之專屬 null（docs/22）

統計量（凍結）
    d_n^min = min over s of |M_s − F_n| / F_n
    p_n     = P(d_n^min,GRF ≤ d_n^min,obs)          PRIMARY n=5

閘門
    G1 凍結 §二–§四 之正規化 sha256 必須等於 spec 檔
    G2 觀測 M(3.0°) / M(5.0°) 必須重現 150.23 / 119.92（±0.5 μK）

輸出：data/single_scale_null.txt
"""
import os
import re
import sys
import hashlib

import numpy as np
import healpy as hp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SMICA = os.path.join(BASE, 'data', 'maps', 'smica2.fits')
SPEC = os.path.join(BASE, 'data', 'prereg_single_scale_spec.txt')
DOC = os.path.join(BASE, 'docs', '22_prereg_single_scale.md')
OUT = os.path.join(BASE, 'data', 'single_scale_null.txt')

L = []
def say(s=''):
    print(s, flush=True); L.append(s)

def dump(rc):
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(rc)

SCALES = [0.5, 1.0, 3.0, 5.0, 10.0]
FN = {5: 150.20, 6: 240.32, 7: 390.52, 8: 630.84}
CANON = {0.5: 353.42, 1.0: 277.58, 3.0: 150.23, 5.0: 119.92, 10.0: 83.40}
NSIDE = 512
BMIN = 25.0

spec = open(SPEC, encoding='utf-8').read()
frozen = re.search(r'spec_sha256\s*=\s*([0-9a-f]{64})', spec).group(1)
N = int(re.search(r'N\s*=\s*(\d+)', spec).group(1))
SEED = int(re.search(r'seed\s*=\s*(\d+)', spec).group(1))
doc = open(DOC, encoding='utf-8').read()
core = doc[doc.index('## 二、統計量'):doc.index('## 五、明示限制')]
now = hashlib.sha256('\n'.join([l.rstrip() for l in core.splitlines() if l.strip()]).encode()).hexdigest()

say('=' * 96)
say('30 — 預註冊執行：單尺度振幅巧合之專屬 null（F₅ ↔ 3.0°，殘餘唯一數值巧合）')
say('=' * 96)
say(f'G1 spec hash：now={now[:24]}… frozen={frozen[:24]}… ⟹ {"✅ 一致" if now == frozen else "🔴 不一致"}')
if now != frozen:
    say('🔴 規格被改動 ⟹ 作廢'); dump(1)
say(f'   凍結：N = {N}｜seed = {SEED}｜nside {NSIDE}｜尺度 0.5/1.0/3.0/5.0/10.0°')
say(f'   階梯：F₅={FN[5]}｜F₆={FN[6]}｜F₇={FN[7]}｜F₈={FN[8]} μK')

def bmask(ns, chunk=8_000_000):
    """|b| ≥ 25°。Planck 圖 pixel 座標本身係 galactic ⟹ pix2ang 之 latitude 即 b。"""
    npix = hp.nside2npix(ns)
    out = np.empty(npix, dtype=bool)
    for i0 in range(0, npix, chunk):
        idx = np.arange(i0, min(i0 + chunk, npix))
        _, lat = hp.pix2ang(ns, idx, lonlat=True)
        out[i0:i0 + len(idx)] = np.abs(lat) >= BMIN
    return out

MK = {}

def maxes(m, ns):
    if ns not in MK:
        MK[ns] = bmask(ns)
    mk = MK[ns]
    out = {}
    for s in SCALES:
        sig = np.radians(s) / (2 * np.sqrt(2 * np.log(2)))
        sm = np.asarray(hp.remove_dipole(hp.smoothing(m, sigma=sig)), dtype=np.float64) * 1e6
        out[s] = float(sm[mk].max())
    return out

def dmin(M):
    return {n: min(abs(M[s] - FN[n]) / FN[n] for s in SCALES) for n in FN}

m2048 = np.asarray(hp.read_map(SMICA, field=0), dtype=np.float64)
m512 = hp.ud_grade(m2048, NSIDE)
Mobs = maxes(m512, NSIDE)
say('')
say(f'觀測側（SMICA 降 nside {NSIDE}, |b| ≥ {BMIN}°）：')
for s in SCALES:
    say(f'  M({s:>4.1f}°) = {Mobs[s]:8.2f} μK（正典@2048 {CANON[s]:8.2f}，Δ {Mobs[s]-CANON[s]:+.2f}）')
bad = [(s, Mobs[s], CANON[s]) for s in (3.0, 5.0) if abs(Mobs[s] - CANON[s]) > 0.5]
say(f'G2 管線重現閘（3.0° 與 5.0° ≤ 0.5 μK）：{"✅ 通過" if not bad else "🔴 偏差 " + str(bad)}')
if bad:
    dump(1)

Dobs = dmin(Mobs)
say('')
say('觀測側逐級最佳配對：')
for n in FN:
    best = min(SCALES, key=lambda s: abs(Mobs[s] - FN[n]) / FN[n])
    say(f'  F_{n} = {FN[n]:7.2f} μK ↔ 最佳尺度 {best:>4.1f}°（M = {Mobs[best]:7.2f}）'
        f'⟹ d_{n} = {Dobs[n]*100:6.3f}%')
say(f'PRIMARY d₅^min = {Dobs[5]:.6e}')

cl = hp.anafast(m512, lmax=1023)
say('')
say(f'Null（nside {NSIDE}, lmax 1023, N = {N}, seed = {SEED}）：')
np.random.seed(SEED)
Dg = {n: np.empty(N) for n in FN}
for i in range(N):
    g = np.asarray(hp.synfast(cl, NSIDE, lmax=1023, verbose=False), dtype=np.float64)
    d = dmin(maxes(g, NSIDE))
    for n in FN:
        Dg[n][i] = d[n]
    if (i + 1) % 25 == 0:
        say(f'  … {i+1}/{N}：d₅ mean {Dg[5][:i+1].mean()*100:.3f}%｜min {Dg[5][:i+1].min()*100:.3f}%')

say('')
for n in FN:
    k = int((Dg[n] <= Dobs[n]).sum())
    say(f'F_{n}：d^GRF mean {Dg[n].mean()*100:.3f}%｜SD {Dg[n].std(ddof=1)*100:.3f}%｜min {Dg[n].min()*100:.3f}%'
        f'｜分位 1/5/50% = {np.percentile(Dg[n],1)*100:.3f}/{np.percentile(Dg[n],5)*100:.3f}/{np.percentile(Dg[n],50)*100:.3f}%')
    say(f'    p_{n} = {k}/{N} = {k/N:.4f}（觀測 d_{n} = {Dobs[n]*100:.3f}%）')
say('')
say('── 依凍結判決規則（docs/22 §三，PRIMARY = F₅）')
p5 = float((Dg[5] <= Dobs[5]).sum()) / N
if p5 >= 0.05:
    say(f'  🔴 p₅ = {p5:.4f} ≥ 0.05 ⟹ 0.02% 巧合可平凡產生 ⟹ **O2 再無任何殘餘數值巧合**。')
elif p5 >= 0.01:
    say(f'  🟡 0.01 ≤ p₅ = {p5:.4f} < 0.05 ⟹ 弱相容（只報 p，不得寫 σ）。')
else:
    say(f'  🟢 p₅ = {p5:.4f} < 0.01 ⟹ 單尺度巧合異常，只可作預註冊假設（明示：階梯族已死、5 候選之一、無結構來源）。')
say('')
say('── 明示限制（docs/22 §五）')
say('  1. C_ℓ 為觀測譜｜2. 統計量已含 5 尺度 look-elsewhere｜3. 不測 5ε⁵/8 之內部算術')
say('  4. 只測頂點振幅｜5. p 解析度 = 1/N = %.4f' % (1.0 / N))
dump(0)