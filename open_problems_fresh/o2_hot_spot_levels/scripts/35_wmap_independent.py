#!/usr/bin/env python3
"""35_wmap_independent.py — A2-08 殘留攻堅：WMAP 9yr ILC v5（第 4 幅圖，獨立儀器）重測單尺度巧合

背景（docs/14 §G.1 殘留 1）：
    單尺度巧合 F₅^struct = 5ε⁵/8·T_CMB = 149.9978 μK ↔ M(3.0°) = 150.17 μK（SMICA，d = 0.1130%，
    p₅ = 1/300 = 0.0033，docs/25）。三幅 Planck 圖（SMICA/NILC/Commander）同一天空 ⟹ 不獨立；
    Commander d = 1.9518% 普通。殘留要求「須 SO DR1 / ACT DR6 獨立重測」。

本支：加入第 4 幅圖 —— WMAP 9yr ILC v5（全天空、nside 512、獨立儀器／獨立噪音，非 Planck 資料）
    來源：https://lambda.gsfc.nasa.gov/data/map/dr5/dfp/ilc/wmap_ilc_9yr_v5.fits（25 MB，存 data/maps/）
    註：WMAP ILC v5 單位 = mK（×1000 → μK）；WMAP 與 Planck 同一天空 ⟹ **對宇宙方差仍不獨立**
        （只對 Planck 之儀器噪音／波束獨立）—— 本支會實測 r(SMICA, WMAP) 以量化此點。

統計量（與 docs/22 §二 凍結管線逐字相同）
    remove_dipole → hp.smoothing(FWHM, σ = FWHM/2√(2ln2)) → |b| ≥ 25° 之最大像素
    M(s) for s ∈ {0.5, 1.0, 3.0, 5.0, 10.0}°；d₅^min = min_s |M(s) − F₅^struct| / F₅^struct

閘門
    G1 管線重現（docs/22 凍結）：SMICA@512 M(3.0°) = 150.17、M(5.0°) = 119.89（±0.5 μK）
    G2 WMAP 身份：npix = 12·512²、nside = 512、單位 = mK（std ∈ [50,100] μK）

Null
    GRF：hp.synfast(cl_SMICA, nside 512, lmax 1023)，N = 300，seed 基底 = 20261225
    ★ 每個 realization 用其自身種子（20261225 + i），故可並行且與次序無關（deterministic）
    分位 d₅^GRF → p₅^WMAP = P(d₅^GRF ≤ d₅^WMAP)；另報 p₅^SMICA 作交叉核（應 ≈ 0.0033）

輸出：data/wmap_independent.txt
"""
import os
import sys
import multiprocessing as mp

import numpy as np
import healpy as hp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPS = os.path.join(BASE, 'data', 'maps')
SMICA = os.path.join(MAPS, 'smica2.fits')
WMAP = os.path.join(MAPS, 'wmap_ilc_9yr_v5.fits')
OUT = os.path.join(BASE, 'data', 'wmap_independent.txt')

L = []
def say(s=''):
    print(s, flush=True); L.append(s)

def dump(rc):
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(rc)

SCALES = [0.5, 1.0, 3.0, 5.0, 10.0]
CANON = {0.5: 350.15, 1.0: 276.47, 3.0: 150.17, 5.0: 119.89, 10.0: 83.38}
NSIDE = 512
BMIN = 25.0
PHI = (1 + 5 ** 0.5) / 2
EPS = (1 / PHI) / 4
T_CMB = 2.72548
F5S = EPS ** 5 / 8 * T_CMB * 1e6 * 5     # μK，零 CMB 輸入
N = 300
SEED = 20261225
LMAX = 1023

SIG = {s: np.radians(s) / (2 * np.sqrt(2 * np.log(2))) for s in SCALES}

def bmask(ns, chunk=8_000_000):
    npix = hp.nside2npix(ns)
    out = np.empty(npix, dtype=bool)
    for i0 in range(0, npix, chunk):
        idx = np.arange(i0, min(i0 + chunk, npix))
        _, lat = hp.pix2ang(ns, idx, lonlat=True)
        out[i0:i0 + len(idx)] = np.abs(lat) >= BMIN
    return out

MK = bmask(NSIDE)

def maxes(m):
    out = {}
    for s in SCALES:
        sm = np.asarray(hp.remove_dipole(hp.smoothing(m, sigma=SIG[s])), dtype=np.float64)
        out[s] = float(sm[MK].max())
    return out

def dmin(M, target):
    return min(abs(M[s] - target) / target for s in SCALES)

def _one(i):
    """一個 GRF realization 之 d₅（自身種子 ⟹ 次序無關、可並行）"""
    np.random.seed(SEED + i)
    g = np.asarray(hp.synfast(CL_G, NSIDE, lmax=LMAX), dtype=np.float64)
    return dmin(maxes(g), F5S)

say('=' * 96)
say('35 — A2-08 殘留：WMAP 9yr ILC v5（獨立儀器）重測單尺度巧合 F₅ ↔ M(3.0°)')
say('=' * 96)
say(f'目標值 F₅^struct = 5ε⁵/8·T_CMB = {F5S:.4f} μK（ε = φ⁻¹/4 = {EPS:.9f}，T_CMB = {T_CMB} K）')
say(f'管線（同 docs/22 §二 凍結）：remove_dipole → smoothing → |b| ≥ {BMIN}° 最大像素；nside {NSIDE}')

# ── G1：管線重現（SMICA@512 正典）
mS = hp.ud_grade(np.asarray(hp.read_map(SMICA, field=0), dtype=np.float64), NSIDE)
sS = np.nanstd(mS)
if sS < 1.0:
    mS = mS * 1e6
say('')
say(f'〔G1〕SMICA@512：std = {np.nanstd(mS):.2f} μK')
MS = maxes(mS)
for s in SCALES:
    say(f'   M_SMICA({s:>4.1f}°) = {MS[s]:8.2f} μK（正典 {CANON[s]:8.2f}，Δ {MS[s]-CANON[s]:+.2f}）')
bad1 = [(s, MS[s], CANON[s]) for s in (3.0, 5.0) if abs(MS[s] - CANON[s]) > 0.5]
say(f'   G1 管線重現閘：{"✅ 通過" if not bad1 else "🔴 偏差 " + str(bad1)}')
if bad1:
    dump(1)

# ── G2：WMAP 身份閘
say('')
raw = np.asarray(hp.read_map(WMAP, field=0), dtype=np.float64)
nside_w = hp.npix2nside(raw.size)
sr = np.nanstd(raw)
mW = raw * 1000.0 if sr < 1.0 else raw      # mK → μK（ILC v5 單位 mK）
say(f'〔G2〕WMAP 9yr ILC v5：npix = {raw.size}｜nside = {nside_w}｜raw std = {sr:.6f} → {np.nanstd(mW):.2f} μK')
ok2 = (raw.size == 12 * NSIDE * NSIDE) and (nside_w == NSIDE) and (50.0 <= np.nanstd(mW) <= 100.0)
say(f'   G2 身份閘（nside 512、12·512²、單位 mK→μK 後 std ∈ [50,100] μK）：{"✅ 通過" if ok2 else "🔴 失敗"}')
if not ok2:
    dump(1)

# ── 觀測側：WMAP vs SMICA
MW = maxes(mW)
say('')
say('觀測側最大值（|b| ≥ 25°）：')
say('    尺度       SMICA(μK)    WMAP(μK)    WMAP/SMICA      WMAP 極大位置(l,b)         SMICA 極大位置')
ipw, latw = hp.pix2ang(NSIDE, np.arange(12 * NSIDE * NSIDE), lonlat=True)
for s in SCALES:
    sig = SIG[s]
    smS = np.asarray(hp.remove_dipole(hp.smoothing(mS, sigma=sig)), dtype=np.float64)
    smW = np.asarray(hp.remove_dipole(hp.smoothing(mW, sigma=sig)), dtype=np.float64)
    iS = int(np.argmax(np.where(MK, smS, -1e9)))
    iW = int(np.argmax(np.where(MK, smW, -1e9)))
    say(f'   {s:>4.1f}°   {MS[s]:9.2f}  {MW[s]:9.2f}   {MW[s]/MS[s]:8.4f}    '
        f'({ipw[iW]:7.2f},{latw[iW]:6.2f})   ({ipw[iS]:7.2f},{latw[iS]:6.2f})')

smS3 = np.asarray(hp.remove_dipole(hp.smoothing(mS, sigma=SIG[3.0])), dtype=np.float64)
smW3 = np.asarray(hp.remove_dipole(hp.smoothing(mW, sigma=SIG[3.0])), dtype=np.float64)
r3 = float(np.corrcoef(smS3[MK], smW3[MK])[0, 1])
iS3 = int(np.argmax(np.where(MK, smS3, -1e9)))
iW3 = int(np.argmax(np.where(MK, smW3, -1e9)))
sep = float(np.degrees(np.arccos(np.clip(
    np.sin(np.radians(latw[iS3])) * np.sin(np.radians(latw[iW3])) +
    np.cos(np.radians(latw[iS3])) * np.cos(np.radians(latw[iW3])) *
    np.cos(np.radians(ipw[iS3] - ipw[iW3])), -1, 1))))
say('')
say(f'r(SMICA, WMAP) @3.0°（|b|≥25°）= {r3:.5f}｜3.0° 極大點角距 = {sep:.3f}°')

D_S = dmin(MS, F5S)
D_W = dmin(MW, F5S)
bS = min(SCALES, key=lambda s: abs(MS[s] - F5S) / F5S)
bW = min(SCALES, key=lambda s: abs(MW[s] - F5S) / F5S)
say('')
say(f'd₅^min（SMICA，對照）= {D_S*100:.4f}%（最佳尺度 {bS:.1f}°）')
say(f'd₅^min（WMAP，本支 PRIMARY）= {D_W*100:.4f}%（最佳尺度 {bW:.1f}°）')
say(f'⟹ WMAP / SMICA 之 d₅ 比 = {D_W/D_S:.1f}×')

# ── Null（GRF，並行；每個 realization 自身種子）
CL_G = hp.anafast(mS, lmax=LMAX)
say('')
say(f'Null（GRF，cl = SMICA anafast lmax {LMAX}，nside {NSIDE}，N = {N}，seed 基底 {SEED} + i）：')
nproc = max(1, min(6, (os.cpu_count() or 2) - 2))
say(f'   並行 worker = {nproc}（每個 realization 自身種子 ⟹ 次序無關）')
with mp.Pool(nproc) as pool:
    Dg = np.array(pool.map(_one, range(N), chunksize=4), dtype=float)
say(f'   d₅^GRF：mean {Dg.mean()*100:.3f}%｜SD {Dg.std(ddof=1)*100:.3f}%｜min {Dg.min()*100:.3f}%'
    f'｜分位 1/5/50% = {np.percentile(Dg,1)*100:.3f}/{np.percentile(Dg,5)*100:.3f}/{np.percentile(Dg,50)*100:.3f}%')
kW = int((Dg <= D_W).sum())
kS = int((Dg <= D_S).sum())
say('')
say(f'**p₅^WMAP = {kW}/{N} = {kW/N:.4f}**（d₅ = {D_W*100:.4f}%）')
say(f'（交叉核）p₅^SMICA（同 ensemble）= {kS}/{N} = {kS/N:.4f}（docs/25 為 1/300 = 0.0033）')
say('')
say('── 判定（本支非預註冊，屬 A2-08 殘留之外部儀器重測；只報 p，不合成 σ）')
if kW / N >= 0.05:
    say(f'  🔴 p₅^WMAP = {kW/N:.4f} ≥ 0.05 ⟹ 單尺度巧合 **不重現於獨立儀器**（WMAP d₅ = {D_W*100:.2f}%）⟹ '
        'docs/25 之 🟢 只可視為 Planck 儀器／樣本特定，不可作為候選訊號。')
elif kW / N >= 0.01:
    say(f'  🟡 0.01 ≤ p₅^WMAP = {kW/N:.4f} < 0.05 ⟹ 弱相容。')
else:
    say(f'  🟢 p₅^WMAP = {kW/N:.4f} < 0.01 ⟹ 獨立儀器亦見吻合。')
say('')
say('── 明示限制')
say('  1. WMAP 與 Planck 同一天空 ⟹ 對宇宙方差仍不獨立（r 值見上）；只對儀器噪音／波束獨立。')
say('  2. WMAP ILC v5 之有效波束／ℓ 上限較低（0.5° 尺度被抑制）；本支最佳尺度為 3.0°，影響小。')
say('  3. d₅^min 已含 5 尺度 look-elsewhere；p 解析度 = 1/N = ' + f'{1.0/N:.4f}')
say('  4. 目標值 F₅^struct 零 CMB 輸入（同 docs/22 §七）。')
dump(0)
