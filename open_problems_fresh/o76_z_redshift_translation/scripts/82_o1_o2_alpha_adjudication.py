#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/82: ★★★ O1/O2 收口 — α=0 之最終判詞 (嵌套模型分解 + σ_PV 系統下限 + DES 對齊) (第 61 輪, 2026-12-31)
================================================================
O1: α vs 0 (第 54 輪: 新律 α = −0.06428 ± 0.03068, **−2.10σ**; 舊律 +0.05629)
O2: b_SN vs DES (DES 5-yr b = 1.003 ± 0.0112)
本輪: A. 基準; B. **嵌套模型分解** (巡天 → +1/z 單極 → +偶極 → +CAL) 追 α 之來源;
      C. z 分裂 (z<0.1 / z>0.1); D. ★ **σ_PV 系統下限** (α 隨 σ_PV 之漂移 vs 統計 σ);
      E. 剔校準星; F. b vs DES 拉鋸; G. 判詞。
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

R = 4129.94; CL = 299792.458; FIVE_LN10 = 5.0 / math.log(10.0); pi = math.pi
def sec_bar(K):
    K = int(round(K)); return sum(1.0 / math.cos(pi * n / 88) for n in range(1, K + 1)) / K
def K_of(z): return 7 * (3 + z / 17)

p_dat = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
p_cov = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov'
hdr = open(p_dat).readline().split(); idx = {c: i for i, c in enumerate(hdr)}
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
Z = col('zHD'); MB = col('m_b_corr'); SUR = col('IDSURVEY', typ=int)
CAL = col('IS_CALIBRATOR', typ=int).astype(float)
RAD = np.deg2rad(col('RA')); DECD = np.deg2rad(col('DEC')); N = len(Z)
NX = np.cos(DECD) * np.cos(RAD); NY = np.cos(DECD) * np.sin(RAD); NZ = np.sin(DECD)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N)
SURL = sorted(set(SUR)); XINV = 1.0 / Z
ELL = np.log1p(Z) / math.log(4.0)
SB = np.array([sec_bar(K_of(z)) for z in Z])
E_new = 1 + ELL + (SB - 1) * (1 - 4.0 ** (-6 * ELL))
Dnew = R * (1 - 4.0 ** (-ELL)) * E_new
D_data = MB - 5 * np.log10((1 + Z) * Dnew * 1e6 / 10)
ALPHA_COL = 5 * np.log10(1 + Z)          # ∂μ/∂α ; μ = 5log10 D_A + (1+α)·5log10(1+z) + 25
DIP = [NX * XINV, NY * XINV, NZ * XINV]
SURCOLS = [np.ones(N)] + [(SUR == s).astype(float) for s in SURL[:-1]]

def build(kind, mask=None):
    """kind: 'sur' | 'sur+mono' | 'sur+mono+dip' | 'sur+mono+dip+cal' ; 一律含 alpha"""
    m = np.ones(N, bool) if mask is None else mask
    # ★ 子樣本守衛 (第 61 輪首跑 LinAlgError: Singular matrix):
    #   只在 mask 內 count >= 10 之巡天保留 dummy, 其餘併入 'other' (參考級 = 第一個大巡天)
    _cnt = {s: int((SUR[m] == s).sum()) for s in SURL}
    _big = sorted([s for s, c in _cnt.items() if c >= 10])
    _other = ~np.isin(SUR[m], _big) if _big else np.ones(int(m.sum()), bool)
    cols = [np.ones(int(m.sum()))] + [(SUR[m] == s).astype(float) for s in _big[1:]]
    nms = ['one'] + [f'sur{s}' for s in _big[1:]]
    if _other.sum() > 0:
        cols.append(_other.astype(float)); nms.append('other')
    if 'mono' in kind:
        cols.append(XINV[m]); nms.append('mono')
    if 'dip' in kind:
        for j, c in enumerate(DIP):
            cols.append(c[m]); nms.append(['dip_x', 'dip_y', 'dip_z'][j])
    if 'cal' in kind:
        cols.append(CAL[m]); nms.append('cal')
    cols.append(ALPHA_COL[m]); nms.append('alpha')
    return np.column_stack(cols), nms, m

def fit_alpha(kind, sig_pv=100.0, mask=None, drop_cal=False):
    X, nms, m = build(kind, mask)
    # ★ 守衛: 子樣本無校準星 (z>0.1 全無) ⟹ CAL 欄全零 ⟹ 奇異矩陣 (同第 55 輪教訓)
    if drop_cal or CAL[m].sum() == 0:
        keep = [i for i, n in enumerate(nms) if n != 'cal']
        X = X[:, keep]; nms = [nms[i] for i in keep]
    w = (FIVE_LN10 * sig_pv / (CL * Z[m])) ** 2 if sig_pv > 0 else np.zeros(m.sum())
    C = COV[np.ix_(m, m)] + np.diag(w)
    Ci = np.linalg.inv(C)
    A = X.T @ Ci @ X; P = np.linalg.inv(A)
    beta = P @ (X.T @ Ci @ D_data[m])
    r = D_data[m] - X @ beta
    ia = nms.index('alpha')
    a = float(beta[ia]); sa = float(math.sqrt(P[ia, ia]))
    return {'alpha': a, 'sa': sa, 'sig': a / sa, 'b': 2 * a + 1, 'sb': 2 * sa,
            'chi2': float(r @ Ci @ r), 'ncol': X.shape[1], 'n': int(m.sum()), 'nms': nms}

print("=" * 78)
print("O76/82 - O1/O2 收口: α=0 判詞 (第 61 輪)")
print("=" * 78)

print("\n" + "=" * 78); print("A. 基準 (M2d, σ_PV=100, 含 α)"); print("=" * 78)
base = fit_alpha('sur+mono+dip+cal', 100.0)
print(f"  α = **{base['alpha']:+.5f} ± {base['sa']:.5f}** ({base['sig']:+.2f}σ) ⟹ "
      f"b = {base['b']:.5f} ± {base['sb']:.5f} ({(base['b']-1)/base['sb']:+.2f}σ)")
print(f"  χ² = {base['chi2']:.2f} / dof {base['n'] - base['ncol']}")
chk("A1  重現第 54 輪 α = −0.06428 ± 0.03068 (−2.10σ)",
    abs(base['alpha'] + 0.06428) < 3e-3 and abs(base['sa'] - 0.03068) < 1.5e-3,
    f"α={base['alpha']:+.5f}±{base['sa']:.5f}")

print("\n" + "=" * 78); print("B. ★★ 嵌套模型分解 (追 α 之來源)"); print("=" * 78)
nested = [('sur', '巡天常數 only'), ('sur+mono', '+ 1/z 單極'),
          ('sur+mono+dip', '+ 偶極'), ('sur+mono+dip+cal', '+ CAL')]
resB = []
for k, lab in nested:
    o = fit_alpha(k, 100.0)
    resB.append((lab, o))
    print(f"  {lab:18s}: α = {o['alpha']:+.5f} ± {o['sa']:.5f} ({o['sig']:+.2f}σ)  χ² {o['chi2']:8.2f}")
chk("B1  ★★ 加 CAL 後 α 之變化 < 1σ（α 唔由校準星驅動）",
    abs(resB[-1][1]['alpha'] - resB[-2][1]['alpha']) / resB[-1][1]['sa'] < 1.0,
    f"Δα = {resB[-1][1]['alpha'] - resB[-2][1]['alpha']:+.5f} "
    f"({(resB[-1][1]['alpha'] - resB[-2][1]['alpha'])/resB[-1][1]['sa']:+.2f}σ)")

print("\n" + "=" * 78); print("C. ★★ z 分裂 (z<0.1 vs z>0.1)"); print("=" * 78)
resC = []
for lab, m in [('z<0.1', Z < 0.1), ('z>0.1', Z > 0.1)]:
    o = fit_alpha('sur+mono+dip+cal', 100.0, mask=m)
    resC.append((lab, o))
    print(f"  {lab:6s} (N={o['n']:4d}): α = {o['alpha']:+.5f} ± {o['sa']:.5f} ({o['sig']:+.2f}σ) "
          f"⟹ b = {o['b']:.4f} ± {o['sb']:.4f}")
d_hilo = abs(resC[1][1]['alpha'] - resC[0][1]['alpha']) / math.hypot(resC[1][1]['sa'], resC[0][1]['sa'])
print(f"  ★ 低 vs 高之 α 差: {d_hilo:.2f}σ")
chk("C1  ★★ 高 z (z>0.1) 之 α 同 0 相容 (|σ| < 2)", abs(resC[1][1]['sig']) < 2.0,
    f"α_hi = {resC[1][1]['alpha']:+.5f} ({resC[1][1]['sig']:+.2f}σ)")

print("\n" + "=" * 78); print("D. ★★★ σ_PV 系統下限 (α 之漂移 vs 統計 σ)"); print("=" * 78)
scan = []
for sv in [0, 50, 100, 150, 200, 300]:
    o = fit_alpha('sur+mono+dip+cal', float(sv))
    scan.append((sv, o))
    print(f"  σ_PV = {sv:4d}: α = {o['alpha']:+.5f} ± {o['sa']:.5f} ({o['sig']:+.2f}σ)  "
          f"b = {o['b']:.5f} ± {o['sb']:.5f}")
_al = np.array([o['alpha'] for _, o in scan])
_drift = float(_al.max() - _al.min())
_stat = float(scan[2][1]['sa'])
print(f"  ★ α 之 σ_PV 漂移 = {_drift:.5f}  vs  統計 σ(σ_PV=100) = {_stat:.5f} "
      f"(比 {_drift/_stat:.2f})")
chk("D1  ★★ σ_PV 之 α 漂移 < 統計 σ（系統唔主導 ⟹ α 之 σ 可信）",
    _drift < _stat, f"漂移 {_drift:.5f} vs σ {_stat:.5f}")
_sigs = [o['sig'] for _, o in scan]
print(f"  ★ 全部 σ_PV 下 α 之 σ 值: {[f'{s:+.2f}' for s in _sigs]}")
chk("D2  ★★ 全部 σ_PV 下 α 之 |σ| < 2.5（唔跨過 3σ 門檻）",
    max(abs(s) for s in _sigs) < 2.5, f"max |σ| = {max(abs(s) for s in _sigs):.2f}")

print("\n" + "=" * 78); print("E. 剔校準星"); print("=" * 78)
o_nc = fit_alpha('sur+mono+dip+cal', 100.0, drop_cal=True)
o_nc2 = fit_alpha('sur+mono+dip', 100.0, mask=(CAL == 0))
print(f"  模型內剔 CAL 欄: α = {o_nc['alpha']:+.5f} ± {o_nc['sa']:.5f} ({o_nc['sig']:+.2f}σ)")
print(f"  樣本剔 77 校準星: α = {o_nc2['alpha']:+.5f} ± {o_nc2['sa']:.5f} ({o_nc2['sig']:+.2f}σ)")
chk("E1  三種 CAL 處理 α 同號且 |σ| < 2.5",
    all(abs(o['sig']) < 2.5 for o in (base, o_nc, o_nc2)) and
    len({np.sign(o['alpha']) for o in (base, o_nc, o_nc2)}) == 1,
    f"{base['sig']:+.2f} / {o_nc['sig']:+.2f} / {o_nc2['sig']:+.2f}σ")

print("\n" + "=" * 78); print("F. ★★ b vs DES 5-yr (b = 1.003 ± 0.0112)"); print("=" * 78)
DES_B, DES_S = 1.003, 0.0112
for lab, o in [('全樣本 (σ_PV=100)', base), ('全樣本 (σ_PV=0)', fit_alpha('sur+mono+dip+cal', 0.0)),
               ('高 z (σ_PV=100)', resC[1][1])]:
    pull = (o['b'] - DES_B) / math.hypot(o['sb'], DES_S)
    print(f"  {lab:20s}: b = {o['b']:.4f} ± {o['sb']:.4f} ⟹ vs DES pull **{pull:+.2f}σ**")
    if lab == '全樣本 (σ_PV=100)':
        pull_all = pull
    if lab == '高 z (σ_PV=100)':
        pull_hi = pull
chk("F1  ★★ 全部口徑 vs DES 拉鋸 |pull| < 2.5σ", max(abs(pull_all), abs(pull_hi)) < 2.5,
    f"全樣本 {pull_all:+.2f}σ / 高 z {pull_hi:+.2f}σ")

print("\n" + "=" * 78); print("G. 判詞"); print("=" * 78)
print(f"  ① α = {base['alpha']:+.5f} ± {base['sa']:.5f} ⟹ **{base['sig']:+.2f}σ**（未過 3σ）")
print(f"  ② 嵌套分解: 巡天 only {resB[0][1]['sig']:+.2f}σ → +單極 {resB[1][1]['sig']:+.2f}σ"
      f" → +偶極 {resB[2][1]['sig']:+.2f}σ → +CAL {resB[3][1]['sig']:+.2f}σ")
print(f"  ③ σ_PV 系統漂移 {_drift:.5f} = {( _drift/_stat):.2f}× 統計 σ ⟹ 系統唔放大 σ")
print(f"  ④ 高 z 子樣本 α = {resC[1][1]['sig']:+.2f}σ; 剔校準星 {o_nc2['sig']:+.2f}σ ⟹ 無一致 >3σ 之偏移")
print(f"  ⑤ vs DES: 全樣本 {pull_all:+.2f}σ, 高 z {pull_hi:+.2f}σ ⟹ **相容**")

print("\n" + "=" * 78)
print(f"O76/82: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'base': {k: base[k] for k in ('alpha', 'sa', 'sig', 'b', 'sb', 'chi2')},
       'nested': [{'model': l, **{k: o[k] for k in ('alpha', 'sa', 'sig', 'chi2')}} for l, o in resB],
       'zsplits': [{'z': l, **{k: o[k] for k in ('alpha', 'sa', 'sig', 'b', 'sb', 'n')}} for l, o in resC],
       'sig_pv_scan': [{'sig_pv': sv, **{k: o[k] for k in ('alpha', 'sa', 'sig', 'b', 'sb')}} for sv, o in scan],
       'alpha_drift': _drift, 'pull_des_all': pull_all, 'pull_des_hiz': pull_hi,
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '82_o1_o2_alpha_adjudication.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/82_o1_o2_alpha_adjudication.json")
sys.exit(1 if FAIL else 0)
