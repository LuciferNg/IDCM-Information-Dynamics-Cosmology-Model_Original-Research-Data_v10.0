#!/usr/bin/env python3
"""32_single_scale_struct.py — 預註冊執行（AMENDMENT v2）：以**結構目標值**測單尺度巧合

規格：docs/22 §七（凍結於 data/prereg_single_scale_struct_spec.txt）

目標值（零 CMB 輸入）
    F₅^struct = 5ε⁵/8·T_CMB，ε = φ⁻¹/4，T_CMB = 2.72548 K
統計量（與 docs/22 §二 逐字相同）
    d₅^min = min over s of |M_s − F₅^struct| / F₅^struct
    p₅ = P(d₅^min,GRF ≤ d₅^min,obs)       N = 300, seed = 20261112

閘門
    G1 凍結 §七.2–§七.3 之正規化 sha256
    G2 觀測 M(3.0°) / M(5.0°) 重現 150.23 / 119.92（±0.5 μK）

輸出：data/single_scale_struct.txt
"""
import os
import re
import sys
import hashlib

import numpy as np
import healpy as hp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SMICA = os.path.join(BASE, 'data', 'maps', 'smica2.fits')
SPEC = os.path.join(BASE, 'data', 'prereg_single_scale_struct_spec.txt')
DOC = os.path.join(BASE, 'docs', '22_prereg_single_scale.md')
OUT = os.path.join(BASE, 'data', 'single_scale_struct.txt')

L = []
def say(s=''):
    print(s, flush=True); L.append(s)

def dump(rc):
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(rc)

SCALES = [0.5, 1.0, 3.0, 5.0, 10.0]
CANON = {0.5: 353.42, 1.0: 277.58, 3.0: 150.23, 5.0: 119.92, 10.0: 83.40}
NSIDE = 512
BMIN = 25.0

PHI = (1 + 5 ** 0.5) / 2
EPS = (1 / PHI) / 4                 # φ⁻¹/4
T_CMB = 2.72548                     # K
F5S = EPS ** 5 / 8 * T_CMB * 1e6 * 5   # μK，零 CMB 輸入
F5_REG = 150.20                     # L2 登記值（v1 之四捨五入版本）

spec = open(SPEC, encoding='utf-8').read()
frozen = re.search(r'spec_sha256_v2\s*=\s*([0-9a-f]{64})', spec).group(1)
N = int(re.search(r'N\s*=\s*(\d+)', spec).group(1))
SEED = int(re.search(r'seed\s*=\s*(\d+)', spec).group(1))
doc = open(DOC, encoding='utf-8').read()
core = doc[doc.index('### 七.2'):doc.index('### 七.3')]
now = hashlib.sha256('\n'.join([l.rstrip() for l in core.splitlines() if l.strip()]).encode()).hexdigest()

say('=' * 96)
say('32 — 預註冊執行（AMENDMENT v2）：結構目標值之單尺度 null')
say('=' * 96)
say(f'G1 spec hash：now={now[:24]}… frozen={frozen[:24]}… ⟹ {"✅ 一致" if now == frozen else "🔴 不一致"}')
if now != frozen:
    say('🔴 規格被改動 ⟹ 作廢'); dump(1)
say(f'   凍結：N = {N}｜seed = {SEED}｜nside {NSIDE}｜尺度 0.5/1.0/3.0/5.0/10.0°')
say(f'   目標值：F₅^struct = 5ε⁵/8·T_CMB = {F5S:.4f} μK（ε = φ⁻¹/4 = {EPS:.9f}，T_CMB = {T_CMB} K）')
say(f'   對照：v1 之登記值 F₅ = {F5_REG}（捨入變體，不合併計 p）')

def bmask(ns, chunk=8_000_000):
    npix = hp.nside2npix(ns)
    out = np.empty(npix, dtype=bool)
    for i0 in range(0, npix, chunk):
        idx = np.arange(i0, min(i0 + chunk, npix))
        _, lat = hp.pix2ang(ns, idx, lonlat=True)
        out[i0:i0 + len(idx)] = np.abs(lat) >= BMIN
    return out

MK = {}

def maxes(m, ns):
    """凍結管線（docs/22 §四）：remove_dipole → 高斯平滑（hp.smoothing, sigma=FWHM/2√(2ln2)）→ |b|≥25° 最大像素。
    ★ 2026-11-06 記錄：曾試以 harm 域（1×map2alm + 5×alm2map）加速，實測與 hp.smoothing 相差達 11.5 μK（map maxdiff）
    ⟹ 不等價，已撤回；一律用凍結管線本體（G2 閘驗證）。"""
    if ns not in MK:
        MK[ns] = bmask(ns)
    mk = MK[ns]
    out = {}
    for s in SCALES:
        sig = np.radians(s) / (2 * np.sqrt(2 * np.log(2)))
        sm = np.asarray(hp.remove_dipole(hp.smoothing(m, sigma=sig)), dtype=np.float64) * 1e6
        out[s] = float(sm[mk].max())
    return out

def dmin(M, target):
    return min(abs(M[s] - target) / target for s in SCALES)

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

D_obs = dmin(Mobs, F5S)
D_obs_reg = dmin(Mobs, F5_REG)
best = min(SCALES, key=lambda s: abs(Mobs[s] - F5S) / F5S)
say('')
say(f'PRIMARY d₅^min（結構值）= {D_obs:.6f}（{D_obs*100:.4f}%），最佳尺度 {best:.1f}°')
say(f'對照 d₅^min（登記值 150.20）= {D_obs_reg:.6f}（{D_obs_reg*100:.4f}%）')

cl = hp.anafast(m512, lmax=1023)
say('')
say(f'Null（nside {NSIDE}, lmax 1023, N = {N}, seed = {SEED}）：')
np.random.seed(SEED)
Dg = np.empty(N)
Dg_reg = np.empty(N)
for i in range(N):
    g = np.asarray(hp.synfast(cl, NSIDE, lmax=1023, verbose=False), dtype=np.float64)
    Mg = maxes(g, NSIDE)
    Dg[i] = dmin(Mg, F5S)
    Dg_reg[i] = dmin(Mg, F5_REG)
    if (i + 1) % 50 == 0:
        say(f'  … {i+1}/{N}：d₅ mean {Dg[:i+1].mean()*100:.3f}%｜min {Dg[:i+1].min()*100:.3f}%')

k = int((Dg <= D_obs).sum())
p = k / N
say('')
say(f'd₅^GRF（結構值）：mean {Dg.mean()*100:.3f}%｜SD {Dg.std(ddof=1)*100:.3f}%｜min {Dg.min()*100:.3f}%'
    f'｜分位 1/5/50% = {np.percentile(Dg,1)*100:.3f}/{np.percentile(Dg,5)*100:.3f}/{np.percentile(Dg,50)*100:.3f}%')
say(f'**p₅^struct = {k}/{N} = {p:.4f}**（觀測 d₅ = {D_obs*100:.4f}%）')
k2 = int((Dg_reg <= D_obs_reg).sum())
say(f'（登記值變體，僅供對照，不合併計 p）：p₅^reg = {k2}/{N} = {k2/N:.4f}')
say('')
say('── 依凍結判決規則（docs/22 §七.2，PRIMARY_B = 結構值）')
if p >= 0.05:
    say(f'  🔴 p₅^struct = {p:.4f} ≥ 0.05 ⟹ 0.11% 之吻合可平凡由 GRF 產生 ⟹ **O2 再無任何殘餘數值巧合**。')
elif p >= 0.01:
    say(f'  🟡 0.01 ≤ p₅^struct = {p:.4f} < 0.05 ⟹ 弱相容（只報 p，不得寫 σ，不得宣稱機制）。')
else:
    say(f'  🟢 p₅^struct = {p:.4f} < 0.01 ⟹ 結構值吻合異常，只可作預註冊假設（明示：階梯族已死、5 尺度 look-elsewhere 已含、需獨立數據確認）。')
say('')
say('── 明示限制（docs/22 §五 + §七.4）')
say(f'  1. C_ℓ 為觀測譜｜2. 統計量已含 5 尺度 look-elsewhere｜3. p 解析度 = 1/N = {1.0/N:.4f}')
say('  4. v1（目標 150.20, seed 20261111）結果已見 ⟹ 本輪用新 seed 獨立重跑，不合併計 p')
dump(0)