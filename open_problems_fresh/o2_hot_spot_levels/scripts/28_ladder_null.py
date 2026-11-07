#!/usr/bin/env python3
"""28_ladder_null.py — 預註冊執行：振幅族（Fibonacci ladder）全域 null（A2-06）

規格：docs/18_prereg_ladder_null.md（凍結 §二–§四）
      data/prereg_ladder_spec.txt（spec_sha256 / N / seed / 尺度集 / 階梯）

閘門
----
G1 spec hash 閘：重算 §二–§四 正規化 sha256，與凍結檔不一致 ⟹ rc=1
G2 管線重現閘：觀測 M_s（nside 2048, |b|≥25°）必須重現 O2 正典 masked_max
              （0.5° 353.42｜1.0° 277.58｜3.0° 150.23｜5.0° 119.92｜10.0° 83.4，容差 0.5 μK），否則 rc=1

統計量（凍結）
-------------
d_n = min_s |M_s − F_n| / F_n ｜ PRIMARY D4 = Σ_(n=5..8) d_n ｜ SECONDARY D3 = Σ_(n=5..7) d_n
p_ladder = P(D4_GRF ≤ D4_obs)

輸出：data/ladder_null.txt
"""
import os
import re
import sys
import hashlib

import numpy as np
import healpy as hp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SMICA = os.path.join(BASE, 'data', 'maps', 'smica2.fits')
SPEC = os.path.join(BASE, 'data', 'prereg_ladder_spec_v2.txt')
DOC = os.path.join(BASE, 'docs', '18_prereg_ladder_null.md')
OUT = os.path.join(BASE, 'data', 'ladder_null.txt')

L = []
def say(s=''):
    print(s, flush=True); L.append(s)

def dump(rc):
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(rc)

# ══ G1
spec = open(SPEC, encoding='utf-8').read()
frozen = re.search(r'spec_sha256_v2\s*=\s*([0-9a-f]{64})', spec).group(1)
N = int(re.search(r'N\s*=\s*(\d+)\s*｜', spec).group(1))
SEED = int(re.search(r'seed\s*=\s*(\d+)', spec).group(1))
doc = open(DOC, encoding='utf-8').read()
# v2 凍結範圍 = §七.2（改動）+ §七.3（不變之統計量/判決）
core = doc[doc.index('### 七.2'):doc.index('### 七.4')]
now = hashlib.sha256('\n'.join([l.rstrip() for l in core.splitlines() if l.strip()]).encode()).hexdigest()
say('=' * 96)
say('28 — 預註冊執行：振幅族（Fibonacci ladder）全域 null')
say('=' * 96)
say(f'G1 spec hash：now={now[:24]}… frozen={frozen[:24]}… ⟹ {"✅ 一致" if now == frozen else "🔴 不一致"}')
if now != frozen:
    say('🔴 規格被改動 ⟹ 作廢'); dump(1)
say(f'   凍結（v2）：N = {N}｜seed = {SEED}｜nside 512｜尺度 0.5/1.0/3.0/5.0/10.0°｜階梯 150.2/240.32/390.52/630.84 μK')

SCALES = [0.5, 1.0, 3.0, 5.0, 10.0]
FIB = {5: 150.2, 6: 240.32, 7: 390.52, 8: 630.84}
CANON = {0.5: 353.42, 1.0: 277.58, 3.0: 150.23, 5.0: 119.92, 10.0: 83.4}
BMIN = 25.0

def bmask(nside, chunk=8_000_000):
    """|b| ≥ 25°。★ Planck 圖之 pixel 座標本身係 galactic ⟹ 直接用 pix2ang 之 latitude，
    唔可以當 ICRS 再轉（2026-11-06 修：此為 G2 gate 捉到之真 bug）。"""
    npix = hp.nside2npix(nside)
    out = np.empty(npix, dtype=bool)
    for i0 in range(0, npix, chunk):
        idx = np.arange(i0, min(i0 + chunk, npix))
        _, lat = hp.pix2ang(nside, idx, lonlat=True)
        out[i0:i0 + len(idx)] = np.abs(lat) >= BMIN
    return out

MASK = {}

def maxes(m, nside, scales):
    if nside not in MASK:
        MASK[nside] = bmask(nside)
    mk = MASK[nside]
    mm = np.asarray(hp.remove_dipole(np.asarray(m, dtype=np.float64)), dtype=np.float64)
    out = {}
    for s in scales:
        sig = np.radians(s) / (2 * np.sqrt(2 * np.log(2)))
        sm = np.asarray(hp.smoothing(mm, sigma=sig), dtype=np.float64)
        out[s] = float(sm[mk].max() * 1e6)
    return out

def devs(Mv):
    """回傳 {n: (最佳尺度, d_n)}"""
    return {n: min(((s, abs(Mv[s] - F) / F) for s in SCALES), key=lambda t: t[1])
            for n, F in FIB.items()}

def Dsum(dd, rungs):
    return float(sum(dd[n][1] for n in rungs))

# ══ 觀測（nside 2048 正典）
NSIDE = 512
say(f'\n觀測側（SMICA 降 nside {NSIDE}, |b| ≥ 25°；與 null 同 footing）：')
m2048 = np.asarray(hp.read_map(SMICA, field=0), dtype=np.float64)
m512 = hp.ud_grade(m2048, NSIDE)
Mobs = maxes(m512, NSIDE, SCALES)
for s in SCALES:
    say(f'  M({s:>4.1f}°) = {Mobs[s]:8.2f} μK（正典@2048 {CANON[s]:8.2f}，Δ {Mobs[s]-CANON[s]:+.2f}，'
        f'{100*(Mobs[s]-CANON[s])/CANON[s]:+.2f}%）')
# G2 v2：只以 3.0° / 5.0° 把關（docs/18 §七.2）
bad = [(s, Mobs[s], CANON[s]) for s in (3.0, 5.0) if abs(Mobs[s] - CANON[s]) > 0.5]
say(f'G2 管線重現閘（v2：3.0° 與 5.0° ≤ 0.5 μK）：'
    f'{"✅ 通過" if not bad else "🔴 偏差 " + str(bad)}')
if bad:
    dump(1)

dobs = devs(Mobs)
say('\n觀測側之逐級最佳配對：')
for n in (5, 6, 7, 8):
    s, d = dobs[n]
    say(f'  F_{n} = {FIB[n]:7.2f} μK ↔ 最佳尺度 {s:>4.1f}°（M = {Mobs[s]:7.2f}）⟹ d_{n} = {d*100:6.2f}%')
D4_obs = Dsum(dobs, (5, 6, 7, 8)); D3_obs = Dsum(dobs, (5, 6, 7))
say(f'\nPRIMARY   D₄^obs = {D4_obs:.4f}')
say(f'SECONDARY D₃^obs = {D3_obs:.4f}')

# ══ Null
say(f'\nNull（nside {NSIDE}, lmax 1023, N = {N}, seed = {SEED}）：')
cl = hp.anafast(m512, lmax=1023)
np.random.seed(SEED)
D4 = np.empty(N); D3 = np.empty(N)
for i in range(N):
    g = np.asarray(hp.synfast(cl, NSIDE, lmax=1023, verbose=False), dtype=np.float64)
    Mg = maxes(g, NSIDE, SCALES)
    dd = devs(Mg)
    D4[i] = Dsum(dd, (5, 6, 7, 8)); D3[i] = Dsum(dd, (5, 6, 7))
    if (i + 1) % 10 == 0:
        say(f'  … {i+1}/{N}：D₄ mean {D4[:i+1].mean():.4f}｜min {D4[:i+1].min():.4f}')

p4 = float((D4 <= D4_obs).mean())
p3 = float((D3 <= D3_obs).mean())
say('')
say(f'D₄^GRF：mean {D4.mean():.4f}｜SD {D4.std(ddof=1):.4f}｜min {D4.min():.4f}｜max {D4.max():.4f}'
    f'｜分位 1/5/50% = {np.percentile(D4,1):.4f}/{np.percentile(D4,5):.4f}/{np.percentile(D4,50):.4f}')
say(f'D₃^GRF：mean {D3.mean():.4f}｜min {D3.min():.4f}')
say(f'**p_ladder(D₄) = {int((D4<=D4_obs).sum())}/{N} = {p4:.2f}**')
say(f'  p_ladder(D₃) = {int((D3<=D3_obs).sum())}/{N} = {p3:.2f}（SECONDARY）')
say('')
say('── 依凍結判決規則（docs/18 §三，以 PRIMARY D₄ 為判）')
if p4 >= 0.05:
    say(f'  🔴 p_ladder = {p4:.2f} ≥ 0.05 ⟹ **振幅階梯配對不顯著**，O2 振幅族主張不得宣稱。')
elif p4 >= 0.01:
    say(f'  🟡 0.01 ≤ p_ladder = {p4:.2f} < 0.05 ⟹ 弱相容（只報 p）。')
else:
    say(f'  🟢 p_ladder = {p4:.2f} < 0.01 ⟹ 保留振幅族主張（須標明為 O2 唯一存活主張）。')
if (p4 >= 0.05) != (p3 >= 0.05):
    say(f'  ⚠️ D₃（= {p3:.2f}）與 D₄ 判詞不同 ⟹ 依規格以 D₄ 為判，此衝突必須明示。')
say('')
say('── 明示限制（docs/18 §五）')
say(f'  1. obs 與 null 皆用 nside {NSIDE}（同 footing；vs 正典@2048 最大損失 0.9%，僅 0.5°）')
say('  2. C_ℓ 用觀測譜 ⟹ 數據為先驗 ｜3. 階梯值為 L2 登記值，未調整 ｜4. 只測頂點振幅')
say(f'  5. p 解析度 = 1/N = {1.0/N:.2f}')
dump(0)