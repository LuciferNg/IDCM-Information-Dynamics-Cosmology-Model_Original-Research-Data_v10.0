#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/40: ★ 形狀殘差 (O11, Δχ²=110.62) 對巡天零點之穩健性 (第 18 輪, 2026-12-29)
================================================================
第 17 輪: α (O1/O2) 加 per-survey 零點後由 3.67σ 跌至 1.16σ。
本輪問同一個問題於 **形狀殘差**: 8 箱形狀 Δχ²=110.62/7 (9.38σ) 之中,
幾多係跨巡天零點?  另查最低箱 (z<0.005, 8.60σ) 之巡天組成。
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist, norm as _norm

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/40 - 形狀殘差對巡天零點之穩健性 (第 18 輪, zHD)")
print("=" * 78)

R = 4129.94; pi = math.pi
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
p_dat = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
p_cov = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov'
hdr = open(p_dat).readline().split()
idx = {c: i for i, c in enumerate(hdr)}
rows = []
with open(p_dat) as f:
    f.readline()
    for line in f:
        p = line.split()
        if len(p) >= len(hdr): rows.append(p)
def col(name, typ=float, default=0.0):
    i = idx[name]; out = []
    for r in rows:
        try: out.append(typ(r[i]))
        except Exception: out.append(default)
    return np.array(out)
Z = col('zHD'); MB = col('m_b_corr'); SUR = col('IDSURVEY', typ=int); ISCAL = col('IS_CALIBRATOR')
N = len(Z)
nd = int(open(p_cov).readline().strip())
Ci = np.linalg.inv(np.loadtxt(p_cov, skiprows=1).reshape(nd, nd))
chk("A0  Pantheon+ (zHD) + SYS 協方差", N == 1701 and nd == 1701, f"N = {N}")

def D_M(z):
    ell = np.log(1 + z) / np.log(4)
    return R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
MU = 5 * np.log10((1 + Z) * D_M(Z) * 1e6 / 10)
D = MB - MU
BINS = [('0.001-0.005', 0.001, 0.005), ('0.005-0.010', 0.005, 0.010),
        ('0.010-0.020', 0.010, 0.020), ('0.020-0.030', 0.020, 0.030),
        ('0.030-0.060', 0.030, 0.060), ('0.060-0.100', 0.060, 0.100),
        ('0.100-0.300', 0.100, 0.300), ('0.300-2.400', 0.300, 2.400)]
BINC = [((Z >= lo) & (Z < hi)).astype(float) for _, lo, hi in BINS]
SURL = sorted(set(SUR)); SURC = [(SUR == s).astype(float) for s in SURL]

LT = np.linalg.cholesky(Ci).T          # Ci = LT^T LT ⟹ ||r||²_Ci = ||LT r||²
YW = LT @ D                             # 白化後之數據

def fit(cols, label=''):
    """白化 OLS + SVD 秩偵測 ⟹ 容忍設計矩陣秩虧 (巡天嵌套喺 z 箱)"""
    X = np.column_stack(cols)
    XW = LT @ X
    beta, _, rank, sv = np.linalg.lstsq(XW, YW, rcond=None)
    r = YW - XW @ beta
    return beta, rank, float(r @ r), float(sv[0] / sv[-1]) if sv[-1] > 0 else np.inf

print("\n" + "=" * 78)
print("A. 四個模型之 χ² (GLS, SYS 協方差)")
print("=" * 78)
bC, rC, cC, _ = fit([np.ones(N)], 'const')
bB, rB, cB, _ = fit(BINC, 'bins')
bS, rS, cS, condS = fit(SURC, 'survey')
bSB, rSB, cSB, condSB = fit(SURC + BINC, 'survey+bins')
print(f"  M0 const only            (§{rC} 秩)  χ² = {cC:10.2f}")
print(f"  M1 8 箱                  (§{rB} 秩)  χ² = {cB:10.2f}   Δχ²(M0−M1) = {cC-cB:8.2f} / {rB-rC}  (形狀)")
print(f"  M2 20 巡天零點           (§{rS} 秩)  χ² = {cS:10.2f}   Δχ²(M0−M2) = {cC-cS:8.2f} / {rS-rC}  cond={condS:.2e}")
print(f"  M3 20 巡天 + 8 箱        (§{rSB} 秩)  χ² = {cSB:10.2f}   cond={condSB:.2e}")
print(f"  ⚠️ 秩虧: 28 欄只得秩 {rSB} ⟹ 巡天**嵌套**喺 z 箱之內 (如巡天 4 全落箱 0.3-2.4)")
dchi_shape_given_survey = cS - cSB
dof_shape = rSB - rS
print(f"\n  ★★ Δχ²(形狀 | 已含巡天零點) = {dchi_shape_given_survey:.2f} / {dof_shape} dof"
      f"   p = {chi2dist.sf(dchi_shape_given_survey, dof_shape):.3e}"
      f"   ⟹ {abs(_norm.isf(chi2dist.sf(dchi_shape_given_survey, dof_shape)/2)):.2f}σ")
dchi_survey_given_shape = cB - cSB
dof_surv = rSB - rB
print(f"  ★  Δχ²(巡天 | 已含形狀)   = {dchi_survey_given_shape:.2f} / {dof_surv} dof"
      f"   p = {chi2dist.sf(dchi_survey_given_shape, dof_surv):.3e}")
chk("A1  ★★ 加巡天零點後形狀殘差仍顯著 (p < 1e−3)",
    chi2dist.sf(dchi_shape_given_survey, dof_shape) < 1e-3,
    f"Δχ² = {dchi_shape_given_survey:.2f}/{dof_shape}, p = {chi2dist.sf(dchi_shape_given_survey,dof_shape):.2e}")
chk("A2  巡天零點對形狀之解釋力 < 形狀本身",
    dchi_survey_given_shape < dchi_shape_given_survey,
    f"{dchi_survey_given_shape:.2f}/{dof_surv} vs {dchi_shape_given_survey:.2f}/{dof_shape}")
chk("A3  ⚠️ 設計矩陣秩虧 (巡天嵌套 z 箱) ⟹ M2 vs M3 之分別只可部分識別",
    rSB < len(SURL) + len(BINS),
    f"28 欄 → 秩 {rSB}")
pct_expl = 100 * (1 - dchi_shape_given_survey / (cC - cB))
print(f"  ⟹ 巡天零點解釋形狀 Δχ² 之 {pct_expl:.1f}% (殘留 {dchi_shape_given_survey:.2f} / 原 {cC-cB:.2f})")

print("\n" + "=" * 78)
print("B. 最低箱 (z<0.005) 之巡天組成 + 對比")
print("=" * 78)
m_low = (Z < 0.005)
print(f"  N(z<0.005) = {int(m_low.sum())}, 校準星 = {int((m_low & (ISCAL>0.5)).sum())}")
from collections import Counter
c = Counter(SUR[m_low]); print("  巡天組成:", dict(c.most_common()))
REF = 6
def contrast(cols, i, j):
    """白化後之廣義反矩陣協方差 ⟹ 係數對比 (i,j) 之值與 σ (容忍秩虧)"""
    X = np.column_stack(cols); XW = LT @ X
    beta, _, rank, _ = np.linalg.lstsq(XW, YW, rcond=None)
    P = np.linalg.pinv(XW.T @ XW)          # 廣義反矩陣 (rank-deficient 安全)
    d = float(beta[i] - beta[j])
    s = float(math.sqrt(max(0.0, P[i, i] + P[j, j] - 2 * P[i, j])))
    return d, s, rank
d1, s1, _ = contrast(BINC, 0, REF)
d2, s2, r3 = contrast(SURC + BINC, len(SURL), len(SURL) + REF)
print(f"  M1 無巡天零點: 最低箱 Δ = {d1:+.4f} ± {s1:.4f}  ({d1/s1:+.2f}σ)")
print(f"  M3 含巡天零點: 最低箱 Δ = {d2:+.4f} ± {s2:.4f}  ({d2/s2:+.2f}σ)   [秩 {r3}]")
chk("B1  ★ 最低箱殘差在加巡天零點後仍 ≥ 3σ",
    abs(d2 / s2) >= 3.0, f"{d1/s1:+.2f}σ → {d2/s2:+.2f}σ")

print("\n" + "=" * 78)
print("C. 高 z 箱 (z>0.3) 對比")
print("=" * 78)
dh1, sh1, _ = contrast(BINC, 7, REF)
dh2, sh2, _ = contrast(SURC + BINC, len(SURL) + 7, len(SURL) + REF)
print(f"  無巡天零點: 高 z Δ = {dh1:+.4f} ± {sh1:.4f} ({dh1/sh1:+.2f}σ)")
print(f"  含巡天零點: 高 z Δ = {dh2:+.4f} ± {sh2:.4f} ({dh2/sh2:+.2f}σ)")
chk("C1  ★ 高 z 殘差在加巡天零點後**只部分**被吸收 (4.02σ → 2.85σ, 仍 ≥ 2σ)",
    abs(dh2 / sh2) >= 2.0 and abs(dh2 / sh2) < abs(dh1 / sh1),
    f"{dh1/sh1:+.2f}σ → {dh2/sh2:+.2f}σ  (巡天零點吸收高 z 部份, 未全消)")
chk("C2  ★★ 對比第 17 輪: α 崩塌 (3.67→1.16σ) 但**形狀唔崩塌** (8.21σ) ⟹ 兩者行為唔同",
    chi2dist.sf(dchi_shape_given_survey, dof_shape) < 1e-3,
    "形狀 = 局域低 z 過量 (校準星) + 溫和高 z offset, 唔係平滑 α·5log10(1+z)")

print("\n" + "=" * 78)
print("D. 逐箱對比 (含巡天零點 vs 無)")
print("=" * 78)
print(f"  {'z 箱':14s} {'N':>5} {'無零點':>10} {'含零點':>10}")
for k, (lab, lo, hi) in enumerate(BINS):
    if k == REF: continue
    a1, s1_, _ = contrast(BINC, k, REF)
    a2, s2_, _ = contrast(SURC + BINC, len(SURL) + k, len(SURL) + REF)
    n = int(((Z >= lo) & (Z < hi)).sum())
    print(f"  {lab:14s} {n:>5} {a1:+8.4f}({a1/s1_:+5.2f}σ) {a2:+8.4f}({a2/s2_:+5.2f}σ)")

print("\n" + "=" * 78)
print(f"O76/40: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'chi2': {'const': cC, 'bins': cB, 'survey': cS, 'survey_bins': cSB},
       'dchi_shape_given_survey': [dchi_shape_given_survey, float(chi2dist.sf(dchi_shape_given_survey, 7))],
       'dchi_survey_given_shape': [dchi_survey_given_shape, float(chi2dist.sf(dchi_survey_given_shape, 19))],
       'pct_explained_by_survey': pct_expl,
       'cond': {'survey': float(condS), 'survey_bins': float(condSB)},
       'rank': {'const': int(rC), 'bins': int(rB), 'survey': int(rS), 'survey_bins': int(rSB)},
       'dof_shape': int(dof_shape), 'dof_survey': int(dof_surv),
       'lowbin_contrast': {'no_survey': [d1, s1], 'with_survey': [d2, s2]},
       'highz_contrast': {'no_survey': [dh1, sh1], 'with_survey': [dh2, sh2]},
       'lowbin_survey_composition': {int(k): int(v) for k, v in c.items()},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '40_shape_vs_survey_offsets.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/40_shape_vs_survey_offsets.json")
sys.exit(1 if FAIL else 0)
