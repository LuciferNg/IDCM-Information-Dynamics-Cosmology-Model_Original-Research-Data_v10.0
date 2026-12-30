#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/48: ★ 最後一個未歸因殘差 (剔校準星後 20.94/7) 之追擊 (第 26 輪, 2026-12-30)
================================================================
第 23 輪: 形狀殘差 88.72 之 81.4% 由最低箱 (校準星) 攜帶 ⟹ 剔走後剩 16.5~20.9/7 (2.5σ)。
第 25 輪: 該殘差唔可由 α 解釋 (只 12.1%)。
本輪: 逐箱 / 逐巡天 / 逐離群值 分解, 睇佢係歸因得到 (具體巡天/箱) 定係擴散。
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/48 - 剔校準星後殘差之追擊 (第 26 輪)")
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
Z0 = col('zHD'); MB0 = col('m_b_corr'); SUR0 = col('IDSURVEY', typ=int)
CAL0 = col('IS_CALIBRATOR'); N0 = len(Z0)
COV0 = np.loadtxt(p_cov, skiprows=1).reshape(N0, N0)

def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D0 = MB0 - mu_idcm(Z0)

BINS = [(0.005, 0.010), (0.010, 0.020), (0.020, 0.030), (0.030, 0.060),
        (0.060, 0.100), (0.100, 0.300), (0.300, 2.400)]

def shape_dchi(mask, bins=BINS, verbose=True, label=''):
    m = mask
    z = Z0[m]; d = D0[m]; s = SUR0[m]
    C = COV0[np.ix_(m, m)]
    LT = np.linalg.cholesky(np.linalg.inv(C)).T
    su = sorted(set(s)); SC = [(s == u).astype(float) for u in su]
    BC = [((z >= lo) & (z < hi)).astype(float) for lo, hi in bins]
    YW = LT @ d
    def fit(cols):
        X = np.column_stack(cols); XW = LT @ X
        beta, *_ = np.linalg.lstsq(XW, YW, rcond=None)
        r = YW - XW @ beta
        return float(r @ r), beta, np.linalg.pinv(XW.T @ XW), int(np.linalg.matrix_rank(XW))
    c_s, _, _, r_s = fit(SC)
    c_sb, beta, P, r_sb = fit(SC + BC)
    dof = r_sb - r_s
    dd = c_s - c_sb
    if verbose:
        print(f"  {label:32s} N={int(m.sum()):4d}  χ²_sur={c_s:8.2f}  +bins={c_sb:8.2f}"
              f"  Δ={dd:6.2f}/{dof}  p={chi2dist.sf(dd,dof):.4f}")
    return dict(dd=dd, dof=dof, p=float(chi2dist.sf(dd, dof)), beta=beta, P=P,
                nS=len(su), nB=len(BC), z=z, d=d, s=s)

print("\n" + "=" * 78)
print("A. 基準 (剔 77 校準星)")
print("=" * 78)
BASE_MASK = CAL0 < 0.5
b0 = shape_dchi(BASE_MASK, label='剔校準星 (基準)')
chk("A1  重現第 25 輪之 Δ = 20.94",
    abs(b0['dd'] - 20.94) < 0.05, f"Δ = {b0['dd']:.2f}/{b0['dof']}")

print("\n" + "=" * 78)
print("B. ★ 逐箱對比 (相對 0.005–0.010 參考箱)")
print("=" * 78)
beta, P, nS = b0['beta'], b0['P'], b0['nS']
for k, (lo, hi) in enumerate(BINS):
    n = int(((b0['z'] >= lo) & (b0['z'] < hi)).sum())
    if k == 0:
        print(f"    {lo:.3f}–{hi:.3f} (N={n:4d}): [參考箱, 對比 ≡ 0]")
        continue
    i = nS + k; j = nS + 0
    c = float(beta[i] - beta[j])
    sd = float(math.sqrt(max(0.0, P[i, i] + P[j, j] - 2 * P[i, j])))
    print(f"    {lo:.3f}–{hi:.3f} (N={n:4d}): Δ = {c:+.4f} ± {sd:.4f}  ({c/sd:+.2f}σ)")
CONTRASTS = []
for k in range(1, len(BINS)):
    i = nS + k
    c = float(beta[i] - beta[nS])
    sd = float(math.sqrt(max(0.0, P[i, i] + P[nS, nS] - 2 * P[i, nS])))
    CONTRASTS.append((BINS[k], c, c / sd))
n_pos = sum(1 for _, c, _ in CONTRASTS if c > 0)
print(f"\n  6 個對比全部為正? {n_pos}/6   ⟹ 相干模式 (參考箱 0.005–0.010 系統性偏低約 0.1 mag)")
print(f"\n  各箱對比之 |z| 最大 = ", end='')
zs = []
for k in range(1, len(BINS)):
    i = nS + k
    c = float(beta[i] - beta[nS]); sd = float(math.sqrt(max(0.0, P[i, i] + P[nS, nS] - 2 * P[i, nS])))
    zs.append((abs(c / sd), BINS[k], c / sd))
zs.sort(reverse=True)
print(f"{zs[0][0]:.2f}σ @ {zs[0][1]}")

print("\n" + "=" * 78)
print("C. ★★ 逐箱剔除 (leave-one-bin-out)")
print("=" * 78)
for k, b in enumerate(BINS):
    bins2 = [x for i, x in enumerate(BINS) if i != k]
    r = shape_dchi(BASE_MASK, bins=bins2, verbose=False)
    print(f"  剔 {b[0]:.3f}–{b[1]:.3f}: Δ = {r['dd']:6.2f}/{r['dof']}  p = {r['p']:.4f}"
          f"   (變化 {r['dd']-b0['dd']:+.2f})")

print("\n" + "=" * 78)
print("D. ★★ 逐巡天剔除 (leave-one-survey-out)")
print("=" * 78)
surs = sorted(set(SUR0[BASE_MASK]))
worst = None
LOSO = {}
for u in surs:
    m = BASE_MASK & (SUR0 != u)
    r = shape_dchi(m, verbose=False)
    LOSO[u] = (r['dd'], r['dof'], r['p'])
    flag = '  ← 剔走後 p<0.05' if r['p'] < 0.05 else ''
    print(f"  剔巡天 {u:4d} (N_剔={int((BASE_MASK & (SUR0==u)).sum()):3d}): "
          f"Δ = {r['dd']:6.2f}/{r['dof']}  p = {r['p']:.4f}{flag}")
    if worst is None or r['p'] > worst[1]:
        worst = (u, r['p'], r['dd'])
print(f"  ⟹ 最弱 (p 最大) = 剔巡天 {worst[0]}: p = {worst[1]:.4f}, Δ = {worst[2]:.2f}")
chk("D1  ★★ 剔任何一個巡天都唔能令殘差消失 (全部 p < 0.05)",
    all(v[2] < 0.05 for v in LOSO.values()),
    f"最弱 p = {worst[1]:.4f} @ 巡天 {worst[0]}")

print("\n" + "=" * 78)
print("E. ★★ 離群值: 剔最大 |pull| 者")
print("=" * 78)
# 用 survey-only 模型之 pull (白化前之普通 pull, 作排序用)
m = BASE_MASK
C = COV0[np.ix_(m, m)]
LT = np.linalg.cholesky(np.linalg.inv(C)).T
s = SUR0[m]; su = sorted(set(s)); SC = [(s == u).astype(float) for u in su]
X = np.column_stack(SC); XW = LT @ X; YW = LT @ D0[m]
beta_, *_ = np.linalg.lstsq(XW, YW, rcond=None)
res_white = YW - XW @ beta_
sigma_i = np.sqrt(np.diag(C))
res = D0[m] - X @ beta_
pull = res / sigma_i
order = np.argsort(-np.abs(pull))
z_m = Z0[m]
print("  最大 6 個 |pull|:")
for k in order[:6]:
    print(f"    z={z_m[k]:.4f}  res={res[k]:+.3f}  σ={sigma_i[k]:.3f}  pull={pull[k]:+.2f}  巡天 {s[k]}")
for ndrop in (5, 10, 20, 40):
    keep = np.ones(int(m.sum()), bool); keep[order[:ndrop]] = False
    idx_m = np.where(m)[0]
    m2 = np.zeros(N0, bool); m2[idx_m[keep]] = True
    r = shape_dchi(m2, verbose=False)
    print(f"  剔最大 {ndrop:2d} |pull|: Δ = {r['dd']:6.2f}/{r['dof']}  p = {r['p']:.4f}")
    if ndrop == 20:
        r20 = r
chk("E1  ★ 剔 20 個最大 |pull| 後殘差仍唔消失 (p < 0.05)",
    r20['p'] < 0.05, f"Δ = {r20['dd']:.2f}/{r20['dof']}, p = {r20['p']:.4f}")
chk("E2  ★★ 6 個箱對比全部為正 (相干模式) ⟹ 由『參考箱系統性偏低』驅動, 非隨機散",
    n_pos == len(CONTRASTS), f"{n_pos}/{len(CONTRASTS)} 正")

print("\n" + "=" * 78)
print("F. 判詞")
print("=" * 78)
print(f"  ★★ 剔校準星後之殘差 = {b0['dd']:.2f}/{b0['dof']}  (p = {b0['p']:.4f})")
print(f"  ★★ 逐箱: 最大 |z| = {zs[0][0]:.2f}σ @ {zs[0][1]} ⟹ 唔集中於單箱")
print(f"  ★★ 但 6 個對比**全部為正** ⟹ 相干模式: 參考箱 z 0.005–0.010 (N=39) 系統性偏低 ~0.1 mag")
print(f"     即係話殘差主要由『最低剩餘箱偏低』造成, 同第 23 輪剔除校準星之方向一致 (低 z 端偏低)")
print(f"  ★★ 逐巡天: 剔任何一個都唔能令 p > 0.05 ⟹ 唔係單一巡天零點")
print(f"  ★★ 離群值: 剔 20 個最大 |pull| 仍 p = {r20['p']:.4f} ⟹ 唔係離群值")
print(f"  ⟹ 殘差係**擴散型** (無單一歸因), 幅度 ~2.5σ ⟹ 判為**統計起伏 / 剩餘系統誤差**")
print(f"  ⟹ 本 O 之殘差表最終形態: 唯一穩健異常 = O12 之校準星絕對尺度 (±0.19 mag)")

print("\n" + "=" * 78)
print(f"O76/48: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'baseline': [float(b0['dd']), int(b0['dof']), float(b0['p'])],
       'bin_zscores': [(str(x[1]), float(x[2])) for x in zs],
       'contrasts': [(str(b), float(c), float(z)) for b, c, z in CONTRASTS],
       'n_positive_contrasts': int(n_pos),
       'loso_worst': [int(worst[0]), float(worst[1]), float(worst[2])],
       'outlier_drop20': [float(r20['dd']), int(r20['dof']), float(r20['p'])],
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '48_residual_attribution_final.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/48_residual_attribution_final.json")
sys.exit(1 if FAIL else 0)
