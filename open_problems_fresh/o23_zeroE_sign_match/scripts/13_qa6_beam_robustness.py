#!/usr/bin/env python3
"""
13_qa6_beam_robustness.py — 入站回執（O21 QA6 結案）之獨立復現 ＋ beam 魯棒性
==========================================================================
【唯讀】只讀 O21 之 data/maps/wmap_ilc_9yr_v5.fits 與 data/nonplanck_verify.json，
       本支不寫 O21 任何檔案（跨主題寫入一律經 problem_register）。
原標題：O23 → QA6 魯棒性檢 v2（唯讀）：先逐位復現 O21，再做 beam 敏感度
=================================================================
v1 差異已定位：O21 之 extract() 內含 hp.remove_dipole（腳本 L85），v1 漏咗
⟹ v1 得 T9=−108.738 vs O21 −114.011（差 5.27 μK）。
本支先以完全相同流程復現 O21 全部 5 數字，通過後才做 beam 敏感度。

凍結判據
--------
Q6-R0  復現：T9_WMAP=−114.011（±0.01）、rank=3、r(60)=0.9860（±1e−4）
Q6-R   beam_intrinsic ∈ [0.7,1.4]（8 值）：rank(node9) ≤ 5、|ΔT9|/σ60 < 1.0、
       r(60) > 0.70 全成立 ⟹ 結論與 beam 假設無關（ROBUST）
"""
import json
import numpy as np
import healpy as hp
import hashlib
from astropy.coordinates import SkyCoord
import astropy.units as u

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
WMAP = f'{BASE}/o21_node9_anomaly/data/maps/wmap_ilc_9yr_v5.fits'
PLANCK = f'{BASE}/o5_catalog_compare/data/smooth_cache/smica2_smooth4.17.fits'
NODES = f'{BASE}/cmb_cold_spot/data/a5_nodes.txt'
REF = f'{BASE}/o21_node9_anomaly/data/nonplanck_verify.json'

TARGET, BEAM0 = 4.17, 1.0
ref = json.load(open(REF))
P_ref = np.array(ref['T60_Planck_uK'])
SIG60 = P_ref.std()

nr = np.loadtxt(NODES)
gal = SkyCoord(ra=nr[:, 0] * u.deg, dec=nr[:, 1] * u.deg, frame='icrs').galactic
l_deg, b_deg = np.array(gal.l.deg), np.array(gal.b.deg)


def extract(m_map, l, b):                     # ← O21 L84-87 完全一致
    m = hp.remove_dipole(m_map)
    pix = hp.ang2pix(hp.get_nside(m), l, b, lonlat=True)
    return m[pix]


print('=' * 76)
print('O23 → QA6 魯棒性檢 v2（含 remove_dipole，與 O21 同流程）')
print('=' * 76)
sha = hashlib.sha256(open(WMAP, 'rb').read()).hexdigest()
print(f'  sha256 = {sha[:16]}…  {"✅ 同 O21 報值 4501090f…" if sha.startswith("4501090f") else "🔴"}')

m0 = hp.reorder(hp.read_map(WMAP, field=0, nest=True), n2r=True) * 1000.0
nside = hp.get_nside(m0)
print(f'  nside={nside}  npix={m0.size}  raw std={m0.std():.1f} μK')

# ---------- Q6-R0 復現 O21 ----------
print('\n' + '=' * 76)
print('Q6-R0 逐位復現 O21（beam=1.0°，extra=4.0483°）')
print('=' * 76)
extra0 = np.sqrt(TARGET ** 2 - BEAM0 ** 2)
ms = hp.smoothing(m0, fwhm=np.radians(extra0))
T = extract(ms, l_deg, b_deg)
Tp = extract(hp.read_map(PLANCK, field=0), l_deg, b_deg) * 1e6
rank = int(np.argsort(np.argsort(T))[9]) + 1
r60 = float(np.corrcoef(T, P_ref)[0, 1])
dT = abs(T[9] - P_ref[9]) / SIG60
zw, zp = (T[9] - T.mean()) / T.std(), (P_ref[9] - P_ref.mean()) / P_ref.std()

print(f'  {"量":<22} {"本支復現":>14} {"O21 報值":>14} {"一致":>6}')
for name, mine, theirs, tol in [
    ('T9_WMAP (μK)', T[9], ref['node9']['WMAP_uK'], 0.01),
    ('T9_Planck (μK)', Tp[9], ref['node9']['Planck_uK'], 0.01),
    ('T0_WMAP (μK)', T[0], ref['node0']['WMAP_uK'], 0.01),
    ('rank(node9)', rank, ref['stats']['rank_node9_WMAP'], 0),
    ('r(60 節點)', r60, ref['stats']['pearson_r'], 1e-4),
    ('z_WMAP', zw, ref['stats']['z_node9_WMAP'], 1e-3),
    ('|ΔT9|/σ60', dT, 0.1532, 1e-3),
]:
    ok = abs(mine - theirs) <= tol + 1e-12
    print(f'  {name:<22} {mine:>14.6f} {theirs:>14.6f} {"✅" if ok else "🔴":>6}')
print(f'  σ60 = {SIG60:.4f}（O21 報 {ref["stats"]["Planck_60node_std"]:.4f}）')

# ---------- Q6-R beam 敏感度 ----------
print('\n' + '=' * 76)
print('Q6-R beam_intrinsic 敏感度（8 值，0.7°–1.4°）')
print('=' * 76)
print(f'  {"beam_in":>8} {"extra":>8} {"T9":>10} {"rank":>6} {"|ΔT9|/σ60":>10} '
      f'{"r(60)":>9} {"z":>8}   ①②③')
rows, ok_all = [], True
for b0 in [0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.40]:
    ex = np.sqrt(TARGET ** 2 - b0 ** 2)
    m = hp.smoothing(m0, fwhm=np.radians(ex))
    Tx = extract(m, l_deg, b_deg)
    rk = int(np.argsort(np.argsort(Tx))[9]) + 1
    dd = abs(Tx[9] - P_ref[9]) / SIG60
    rr = float(np.corrcoef(Tx, P_ref)[0, 1])
    zz = (Tx[9] - Tx.mean()) / Tx.std()
    c1, c2, c3 = rk <= 5, dd < 1.0, rr > 0.70
    ok_all &= (c1 and c2 and c3)
    print(f'  {b0:8.2f} {ex:8.4f} {Tx[9]:10.3f} {rk:6d} {dd:10.4f} {rr:9.6f} {zz:8.4f}   '
          f'{"✅" if c1 else "🔴"}{"✅" if c2 else "🔴"}{"✅" if c3 else "🔴"}')
    rows.append(dict(beam_intrinsic_deg=b0, extra_fwhm_deg=float(ex), T9_uK=float(Tx[9]),
                     rank=rk, dT_over_sig60=float(dd), r60=rr, z=float(zz),
                     C1=bool(c1), C2=bool(c2), C3=bool(c3)))

# 對照：唔補償 beam
Traw = extract(m0, l_deg, b_deg)
rk0 = int(np.argsort(np.argsort(Traw))[9]) + 1
print(f'\n  [對照] 完全不補償 beam：T9={Traw[9]:.3f}  rank={rk0}  '
      f'|ΔT9|/σ60={abs(Traw[9]-P_ref[9])/SIG60:.4f}  r={np.corrcoef(Traw,P_ref)[0,1]:.6f}')

print('\n' + '=' * 76)
print(f'Q6-R 判：{"✅ ROBUST — 8 個 beam 假設下 ①②③ 全成立" if ok_all else "🔴 有假設翻轉"}')
print('=' * 76)
print(f'  T9 spread = {np.std([r["T9_uK"] for r in rows]):.4f} μK'
      f'（{min(r["T9_uK"] for r in rows):.3f} .. {max(r["T9_uK"] for r in rows):.3f}）')
print(f'  rank 集合 = {sorted({r["rank"] for r in rows})}')
print(f'  max |ΔT9|/σ60 = {max(r["dT_over_sig60"] for r in rows):.4f}')
print(f'  min r(60) = {min(r["r60"] for r in rows):.6f}')

out = dict(task='QA6 robustness v2', pipeline='smooth(extra) → remove_dipole → ang2pix',
           wmap_sha256_prefix=sha[:16], target_fwhm_deg=TARGET,
           reproduce=dict(T9_WMAP=float(T[9]), T9_Planck=float(Tp[9]), rank=rank,
                          r60=r60, z_WMAP=float(zw), dT_over_sig60=float(dT),
                          sig60=float(SIG60)),
           rows=rows, T9_spread_uK=float(np.std([r['T9_uK'] for r in rows])),
           rank_set=sorted({r['rank'] for r in rows}),
           max_dT_over_sig60=float(max(r['dT_over_sig60'] for r in rows)),
           min_r60=float(min(r['r60'] for r in rows)),
           no_compensation=dict(T9_uK=float(Traw[9]), rank=rk0,
                                dT_over_sig60=float(abs(Traw[9]-P_ref[9])/SIG60),
                                r60=float(np.corrcoef(Traw, P_ref)[0, 1])),
           verdict='ROBUST' if ok_all else 'FRAGILE')
with open(f'{BASE}/o23_zeroE_sign_match/data/13_qa6_beam_robustness.json', 'w') as f:
    json.dump(out, f, indent=2)
print('  → data/13_qa6_beam_robustness.json')
