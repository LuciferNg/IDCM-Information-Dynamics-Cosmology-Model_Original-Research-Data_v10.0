#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/86: ★★★ O8 外部數據攻堅 — CSP DR3 低 z SN Ia 之 NIR vs 光學殘差 (第 65 輪, 2026-12-31)
================================================================
O8 (原判詞): 「NIR 子集檢驗 (Pantheon+ 冇 NIR 波段標記) ⟹ RAISIN / CSP NIR 樣本 (需外部)」
本輪: 下載 CSP DR3 (Krisciunas+2017, AJ 154, 211; VizieR J/AJ/154/211):
  data/external/csp_catalog.tsv   (SN, z, T(Bmax), Tpeak, Nopt, NIR)
  data/external/csp_optphot.tsv   (SN, JD, B, V, g, r, i ± err) — 光學時序
  data/external/csp_irphot.tsv    (SN, JD, Y, J, H ± err) — NIR 時序
★ 峰值取法: 時序中 |MJD − Tpeak| ≤ 12 日、err < 0.25 之最亮點 (MJD = JD − 2400000.5; 首跑因 JD/MJD
  混用取不到任何峰值)。
測試: 同一批 SN, 同一條本 O 距離律 ⟹ 光學 B vs NIR J/H 殘差。
  NIR 消光係數 ≈ 光學之 1/10 ⟹ 若殘差係塵埃型, 應只在光學出現; 並直接檢 residual vs 顏色 (B−J)。
"""
import math, json, sys
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

R = 4129.94; pi = math.pi
def sec_bar(K):
    K = int(round(K)); return sum(1.0 / math.cos(pi * n / 88) for n in range(1, K + 1)) / K
def K_of(z): return 7 * (3 + z / 17)
def mu_model(z, m=6):
    ell = np.log1p(z) / math.log(4.0)
    sb = np.array([sec_bar(K_of(zi)) for zi in np.atleast_1d(z)])
    E = 1 + ell + (sb - 1) * (1 - 4.0 ** (-m * ell))
    D = R * (1 - 4.0 ** (-ell)) * E
    return 5 * np.log10((1 + z) * D * 1e6 / 10)

def read_table(path):
    lines = path.read_text().splitlines()
    ih = next(i for i, ln in enumerate(lines) if ln and not ln.startswith('#') and '\t' in ln)
    hdr = [h.strip() for h in lines[ih].split('\t')]
    rows = []
    for ln in lines[ih + 3:]:
        f = [x.strip() for x in ln.split('\t')]
        if len(f) < len(hdr) or not f[0]: continue
        rows.append(f)
    return hdr, rows

def num(s):
    s = s.strip()
    if s in ('', '---'): return None
    try: return float(s)
    except ValueError: return None

print("=" * 78)
print("O76/86 - O8: CSP DR3 NIR vs 光學殘差 (第 65 輪)")
print("=" * 78)

hdr_c, rows_c = read_table(BASE / 'data' / 'external' / 'csp_catalog.tsv')
hp = {h: i for i, h in enumerate(hdr_c)}
cat = {}
for f in rows_c:
    z = num(f[hp['z']])
    if z is None: continue
    cat[f[hp['SN']]] = {'z': z, 'Tpeak': num(f[hp['Tpeak']]) if 'Tpeak' in hp else None,
                        'TBmax': num(f[hp['T(Bmax)']]) if 'T(Bmax)' in hp else None,
                        'NIR': num(f[hp['NIR']]) if 'NIR' in hp else None,
                        'Nopt': num(f[hp['Nopt']]) if 'Nopt' in hp else None,
                        'dm15': (num(f[hp['Dm15(B)']]) if 'Dm15(B)' in hp else
                                 (num(f[hp['Dm15(tem)1']]) if 'Dm15(tem)1' in hp else None))}
print(f"  catalog: N = {len(cat)} SN; z {min(v['z'] for v in cat.values()):.4f}–"
      f"{max(v['z'] for v in cat.values()):.4f}")
chk("A1  catalog 解析 (N > 100, 全低 z)", len(cat) > 100 and max(v['z'] for v in cat.values()) < 0.2,
    f"N={len(cat)}")

def series(path, bands):
    hdr, rows = read_table(path)
    hx = {h: i for i, h in enumerate(hdr)}
    out = {}
    for f in rows:
        sn = f[hx['SN']]
        if sn not in cat: continue
        jd = num(f[hx['JD']])
        if jd is None: continue
        rec = {'MJD': jd - 2400000.5}
        for b in bands:
            # ★ 二跑 0 峰值之因: 欄名係 Bmag/e_Bmag (帶 mag 後綴), 用 'B' 查唔到 ⟹ 全部 None
            cm, ce = b + 'mag', 'e_' + b + 'mag'
            rec[b] = num(f[hx[cm]]) if cm in hx else None
            rec['e' + b] = num(f[hx[ce]]) if ce in hx else None
        out.setdefault(sn, []).append(rec)
    return out

opt = series(BASE / 'data' / 'external' / 'csp_optphot.tsv', ['B', 'V', 'g', 'r', 'i'])
nir = series(BASE / 'data' / 'external' / 'csp_irphot.tsv', ['Y', 'J', 'H'])
print(f"  OptPhot: {sum(len(v) for v in opt.values())} 點 / {len(opt)} SN ；"
      f"IRPhot: {sum(len(v) for v in nir.values())} 點 / {len(nir)} SN")

def peaks(data, bands, win=12.0, emax=0.25):
    res = {}
    for sn, obs in data.items():
        tp = cat[sn]['Tpeak'] or cat[sn]['TBmax']
        if tp is None: continue
        cand = [o for o in obs if abs(o['MJD'] - tp) <= win]
        rec = {}
        for b in bands:
            pts = [(o[b], o['e' + b]) for o in cand
                   if o[b] is not None and (o['e' + b] is None or o['e' + b] < emax)]
            if pts: rec[b] = min(pts, key=lambda x: x[0])
        if rec: res[sn] = rec
    return res
pkB = peaks(opt, ['B', 'V'])
pkN = peaks(nir, ['Y', 'J', 'H'])
nB = sum(1 for v in pkB.values() if 'B' in v)
print(f"  峰值取得 (|MJD−Tpeak| ≤ 12 日, err<0.25): 光學 B {nB} SN ；"
      f"NIR Y {sum(1 for v in pkN.values() if 'Y' in v)}, "
      f"J {sum(1 for v in pkN.values() if 'J' in v)}, "
      f"H {sum(1 for v in pkN.values() if 'H' in v)} SN")
chk("B1  ★ B 與 J 峰值各 ≥ 25 SN", nB >= 25 and sum(1 for v in pkN.values() if 'J' in v) >= 25,
    f"N(B)={nB}, N(J)={sum(1 for v in pkN.values() if 'J' in v)}")

def robust(x):
    x = np.asarray(x, float)
    med = np.median(x); mad = np.median(np.abs(x - med))
    return float(med), float(1.4826 * mad), float(np.std(x))

print("\n" + "=" * 78); print("C. ★★ 殘差散度: 光學 V/B vs NIR Y/J/H"); print("=" * 78)
rows = []
for sn in sorted(set(list(pkB) + list(pkN))):
    z = cat[sn]['z']; mu = float(mu_model(np.array([z]))[0])
    d = {'SN': sn, 'z': z, 'mu': mu, 'dm15': cat[sn].get('dm15')}
    for b in ('B', 'V'):
        if sn in pkB and b in pkB[sn]: d[b] = pkB[sn][b][0]
    for b in ('Y', 'J', 'H'):
        if sn in pkN and b in pkN[sn]: d[b] = pkN[sn][b][0]
    rows.append(d)
stat = {}
for b in ('V', 'B', 'Y', 'J', 'H'):
    v = [r[b] - r['mu'] for r in rows if b in r]
    if len(v) < 8: continue
    med, mad, sd = robust(v); stat[b] = (len(v), med, mad, sd)
    print(f"  {b}: N = {len(v):3d}; 殘差中位 {med:+.4f}; σ_rob = {mad:.4f}; std {sd:.4f}")
for b in ('V', 'B', 'Y', 'J', 'H'):
    chk(f"C-{b} 樣本量 (N ≥ 15)", stat.get(b, (0,))[0] >= 15, f"N={stat.get(b,(0,))[0]}")

print("\n" + "=" * 78); print("D. ★★★ 同批 SN: 光學 vs NIR (塵埃判別)"); print("=" * 78)
pairs = [(a, b) for a in ('V', 'B') for b in ('J', 'Y', 'H')]
best = None
for a, b in pairs:
    both = [r for r in rows if a in r and b in r]
    if len(both) < 20: continue
    dA = np.array([r[a] - r['mu'] for r in both]); dB2 = np.array([r[b] - r['mu'] for r in both])
    mA, sA, _ = robust(dA); mB2, sB2, _ = robust(dB2)
    col = np.array([r[a] - r[b] for r in both])
    def spear(x, y):
        return float(np.corrcoef(np.argsort(np.argsort(x)), np.argsort(np.argsort(y)))[0, 1])
    rhoA = spear(col, dA); rhoB2 = spear(col, dB2)
    zb = np.median([r['z'] for r in both])
    loA = np.median(dA[[r['z'] <= zb for r in both]]); hiA = np.median(dA[[r['z'] > zb for r in both]])
    loB = np.median(dB2[[r['z'] <= zb for r in both]]); hiB = np.median(dB2[[r['z'] > zb for r in both]])
    print(f"  {a} vs {b}: N = {len(both)}; σ_rob {a} {sA:.4f} / {b} {sB2:.4f} (比 {sA/sB2:.2f})")
    print(f"      顏色 ({a}−{b}) 相關: rho_{a} = {rhoA:+.3f}, rho_{b} = {rhoB2:+.3f}")
    print(f"      z ≤ {zb:.4f} vs > 之殘差差: {a} {loA-hiA:+.4f} / {b} {loB-hiB:+.4f} mag")
    if best is None or len(both) > best[0]: best = (len(both), a, b, sA, sB2, rhoA, rhoB2, loA - hiA, loB - hiB)
if best:
    N0, a, b, sA, sB2, rhoA, rhoB2, dloA, dloB = best
    print(f"\n  ★ 主對照 = {a} vs {b} (N={N0})")
    chk(f"D1  ★★ NIR ({b}) 散度 < 光學 ({a})", sB2 < sA, f"σ {sB2:.4f} < {sA:.4f} (比 {sA/sB2:.2f})")
    chk(f"D2  ★ 光學與 NIR 之 z 形狀同號", np.sign(dloA) == np.sign(dloB),
        f"{a} {dloA:+.4f} vs {b} {dloB:+.4f}")
    chk(f"D3  ★★ 顏色相關只現於光學 (|rho_{a}| > |rho_{b}|)", abs(rhoA) > abs(rhoB2),
        f"|{rhoA:+.3f}| vs |{rhoB2:+.3f}|")

print("\n" + "=" * 78); print("F. ★★★ Δm15(B) 標準化後 (Phillips 關係) 再測"); print("=" * 78)
def standardize(band, x_ref=1.1):
    m = [r for r in rows if band in r and r.get('dm15') is not None]
    if len(m) < 20: return None
    y = np.array([r[band] - r['mu'] for r in m])
    x = np.array([r['dm15'] - x_ref for r in m])
    zz = np.array([r['z'] for r in m])
    col = np.array([(r[band] - r.get('Y', r.get('J', r[band]))) for r in m])
    A = np.column_stack([np.ones(len(x)), x])
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ beta                      # 標準化後殘差
    med, mad, sd = robust(res - np.median(res))
    def spear(u, v):
        return float(np.corrcoef(np.argsort(np.argsort(u)), np.argsort(np.argsort(v)))[0, 1])
    zb = np.median(zz)
    dlo = np.median((res - np.median(res))[zz <= zb]) - np.median((res - np.median(res))[zz > zb])
    return {'n': len(m), 'slope': float(beta[1]), 'sigma_raw': robust(y)[1], 'sigma_std': mad,
            'rho_colour': spear(np.array([r[band] - r['mu'] for r in m]) , col), 'zshape': float(dlo)}
std = {}
for band in ('V', 'B', 'Y', 'J', 'H'):
    o = standardize(band)
    if o is None: continue
    std[band] = o
    print(f"  {band}: N={o['n']:3d}; Δm15 斜率 {o['slope']:+.3f} mag/mag; "
          f"σ_rob {o['sigma_raw']:.4f} → 標準化後 **{o['sigma_std']:.4f}**; z 形狀 {o['zshape']:+.4f}")
if 'Y' in std and 'V' in std:
    chk("F1  ★★ 標準化後 NIR (Y) 散度仍 < 光學 (V)",
        std['Y']['sigma_std'] < std['V']['sigma_std'],
        f"{std['Y']['sigma_std']:.4f} < {std['V']['sigma_std']:.4f} "
        f"(比 {std['V']['sigma_std']/std['Y']['sigma_std']:.2f})")
    chk("F2  ★ 標準化後兩帶皆有 z 形狀 (同號)", np.sign(std['Y']['zshape']) == np.sign(std['V']['zshape']),
        f"V {std['V']['zshape']:+.4f} / Y {std['Y']['zshape']:+.4f}")

print("\n" + "=" * 78); print("E. 判詞"); print("=" * 78)
for b in ('V', 'B', 'Y', 'J', 'H'):
    if b in stat:
        n, med, mad, sd = stat[b]
        print(f"  殘差 {b}: N={n:3d}, 中位 {med:+.4f}, σ_rob {mad:.4f}")
if best:
    print(f"  ★ 主對照 {best[1]} vs {best[2]} (N={best[0]}): σ 比 {best[3]/best[4]:.2f}; "
          f"顏色相關 {best[5]:+.3f} vs {best[6]:+.3f}; z 形狀 {best[7]:+.4f} vs {best[8]:+.4f}")
print(f"  ⟹ O8 判詞見 docs/55")

print("\n" + "=" * 78)
print(f"O76/86: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'csp_n': len(cat), 'nir_peak_n': {'B': nB, 'Y': sum(1 for v in pkN.values() if 'Y' in v),
                                         'J': sum(1 for v in pkN.values() if 'J' in v),
                                         'H': sum(1 for v in pkN.values() if 'H' in v)},
       'resid_stats': {b: list(stat[b]) for b in stat},
       'main_pair': ({'a': best[1], 'b': best[2], 'n': best[0], 'sigma_a': best[3], 'sigma_b': best[4],
                      'rho_colour_a': best[5], 'rho_colour_b': best[6],
                      'zshape_a': best[7], 'zshape_b': best[8]} if best else None),
       'standardized': std,
       'sha256': {'catalog': '8551deba2b7361d13e6629694b60916bbdc110a036394a19b82e1dd20f9a6143',
                  'irphot': '1be1799daacc5c916648711b7d8428bd96c5eac2836726f40163a2fd1aa131b7',
                  'optphot': 'c06953e7062d27c4105e44e4f73a27282560917efe7cd20558874d45d170bd07'},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '86_o8_csp_nir.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print("-> data/86_o8_csp_nir.json")
sys.exit(1 if FAIL else 0)
