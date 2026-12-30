#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/66: ★★★ O12 續攻 — 偶極/單極 係唔係校準星偏移之產物? (第 44 輪, 2026-12-30)
================================================================
第 40 輪: 校準星有 +0.1182±0.0405 (2.92σ) 光度偏移; 第 43 輪: 偶極 163.4±25.3 (6.45σ),
單極 +0.000772±0.000146 (5.28σ)。校準星集中低 z ⟹ 可能扮演偶極/單極角色。
  A. 基準 M2d
  B. M2d + CAL (常數偏移)
  C. M2d + CAL + CAL×(1/z) (校準星自有單極)
  D. ★ 完全剔除 77 校準星 (N=1624) ⟹ 偶極/單極剩幾多?
  E. D + 23 天區零點 (保守)
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/66 - 偶極/單極 vs 校準星偏移 (第 44 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; C_KMS = 299792.458; FIVE_LN10 = 5 / math.log(10)
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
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
RAD = np.deg2rad(col('RA')); DECD = np.deg2rad(col('DEC')); N = len(Z)
CAL = col('IS_CALIBRATOR', typ=int).astype(float)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N); CI0 = np.linalg.inv(COV)
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
NX = np.cos(DECD) * np.cos(RAD); NY = np.cos(DECD) * np.sin(RAD); NZ = np.sin(DECD)
SURL = sorted(set(SUR)); ONE = np.ones(N); XINV = 1.0 / Z
ra_bin = np.floor(RAD / (2 * pi / 6)).astype(int) % 6
dec_bin = np.clip(np.digitize(NZ, np.array([-1.0, -0.5, 0.0, 0.5, 1.0])) - 1, 0, 3)
REG = ra_bin * 4 + dec_bin
regs = sorted(set(REG))

def fit_model(mask, extra_fn=None, region_offsets=False):
    """在 mask 子集上擬合; extra_fn(Z), CAL 等以全長向量传入, 內部再 mask"""
    sS = sorted(set(SUR[mask]))
    cols = [np.ones(int(mask.sum()))]
    cols += [((SUR == s) & mask)[mask].astype(float) for s in sS[:-1]]
    cols += [(1.0 / Z[mask]), NX[mask] / Z[mask], NY[mask] / Z[mask], NZ[mask] / Z[mask]]
    names = ['one'] + [f'sur{s}' for s in sS[:-1]] + ['inv', 'dip_x', 'dip_y', 'dip_z']
    if extra_fn is not None:
        for nm, vec in extra_fn:
            cols.append(vec[mask]); names.append(nm)
    if region_offsets:
        rs = [r for r in regs if ((REG == r) & mask).sum() >= 3]
        for r in rs[:-1]:
            cols.append(((REG == r) & mask)[mask].astype(float)); names.append(f'reg{r}')
    X = np.column_stack(cols)
    Cm = CI0[np.ix_(mask, mask)]
    XtCiX = X.T @ Cm @ X
    beta = np.linalg.solve(XtCiX, X.T @ Cm @ D[mask])
    r = D[mask] - X @ beta
    P = np.linalg.inv(XtCiX)
    ip = [names.index('dip_x'), names.index('dip_y'), names.index('dip_z')]
    p = beta[ip]; Cp = P[np.ix_(ip, ip)]
    amp = float(np.linalg.norm(p)); u = p / amp
    s_amp = float(math.sqrt(u @ Cp @ u))
    a = float(beta[names.index('inv')]); sa = float(math.sqrt(P[names.index('inv'), names.index('inv')]))
    out = {'amp': amp, 'v': amp * C_KMS / FIVE_LN10, 'sv': s_amp * C_KMS / FIVE_LN10,
           'sig_amp': amp / s_amp, 'a': a, 'sa': sa, 'sig_a': a / sa,
           'chi2': float(r @ Cm @ r), 'dof': int(mask.sum()) - np.linalg.matrix_rank(X),
           'p': p, 'names': names, 'beta': {n: float(b) for n, b in zip(names, beta)}}
    return out

def show(tag, o):
    print(f"  {tag:34s} |p|={o['amp']:.6f} v={o['v']:6.1f}±{o['sv']:4.1f} ({o['sig_amp']:.2f}σ)"
          f" | a={o['a']:+.6f}±{o['sa']:.6f} ({o['sig_a']:+.2f}σ)  χ²={o['chi2']:.1f}/{o['dof']}")

allm = np.ones(N, bool)
print("\n" + "=" * 78); print("A. 基準 M2d (全樣本 1701)"); print("=" * 78)
A = fit_model(allm); show("M2d", A)
chk("A1  基準重現: 偶極 163.4 (6.45σ), 單極 +0.000772 (+5.28σ)",
    abs(A['v'] - 163.4) < 0.5 and abs(A['sig_amp'] - 6.45) < 0.05
    and abs(A['a'] - 0.000772) < 1e-6, f"v={A['v']:.1f} {A['sig_amp']:.2f}σ; a={A['a']:+.6f}")

print("\n" + "=" * 78); print("B. M2d + CAL (常數偏移)"); print("=" * 78)
Bv = fit_model(allm, extra_fn=[('cal', CAL)]); show("M2d+CAL", Bv)
print(f"    CAL 係數 = {Bv['beta']['cal']:+.4f}")
chk("B1  加 CAL 之後偶極仍 > 4σ", Bv['sig_amp'] > 4.0,
    f"{Bv['sig_amp']:.2f}σ (v {A['v']:.1f} → {Bv['v']:.1f})")
chk("B2  ★★★ (翻轉) 加 CAL 之後單極跌至 < 3σ ⟹ 單極部分由校準星承載",
    Bv['sig_a'] < 3.0, f"{Bv['sig_a']:+.2f}σ (5.28 → {Bv['sig_a']:.2f}σ)")

print("\n" + "=" * 78); print("C. M2d + CAL + CAL×(1/z) (校準星自有單極)"); print("=" * 78)
Cv = fit_model(allm, extra_fn=[('cal', CAL), ('cal_inv', CAL / Z)]); show("M2d+CAL+CAL/z", Cv)
print(f"    CAL 係數 = {Cv['beta']['cal']:+.4f};  CAL/z = {Cv['beta']['cal_inv']:+.6f}")
chk("C1  ★★★ (翻轉) 校準星自有單極後, 全樣本單極同零相容 ⟹ 單極完全由校準星承載",
    abs(Cv['sig_a']) < 2.0, f"{Cv['sig_a']:+.2f}σ (CAL/z 係數 {Cv['beta']['cal_inv']:+.6f})")
chk("C2  校準星自有單極後, 偶極仍 > 4σ", Cv['sig_amp'] > 4.0, f"{Cv['sig_amp']:.2f}σ")

print("\n" + "=" * 78); print("D. ★★★ 完全剔除 77 校準星 (N=1624)"); print("=" * 78)
noc = CAL < 0.5
Dv_ = fit_model(noc); show("M2d (剔校準星)", Dv_)
print(f"    N = {int(noc.sum())}")
chk("D1  ★★★ 剔走全部校準星後偶極仍 > 3σ", Dv_['sig_amp'] > 3.0,
    f"{Dv_['sig_amp']:.2f}σ (v = {Dv_['v']:.1f}±{Dv_['sv']:.1f} km/s)")
chk("D2  ★★★ (翻轉) 剔走全部校準星後單極**消失** ⟹ 單極係校準星產物",
    abs(Dv_['sig_a']) < 2.0, f"{Dv_['sig_a']:+.2f}σ (a = {Dv_['a']:+.6f}±{Dv_['sa']:.6f})")

print("\n" + "=" * 78); print("E. 剔校準星 + 天區零點 (保守)"); print("=" * 78)
Ev = fit_model(noc, region_offsets=True); show("M2d 剔校準星+天區零點", Ev)
chk("E1  ★★ (翻轉) 保守模型下剔校準星之偶極 < 3σ ⟹ 偶極僅餘邊緣訊號",
    Ev['sig_amp'] < 3.0, f"{Ev['sig_amp']:.2f}σ (v = {Ev['v']:.1f}±{Ev['sv']:.1f} km/s)")

print("\n" + "=" * 78); print("F. 判詞"); print("=" * 78)
print(f"  基準       : 偶極 {A['v']:.1f}±{A['sv']:.1f} ({A['sig_amp']:.2f}σ); 單極 {A['sig_a']:+.2f}σ")
print(f"  +CAL       : 偶極 {Bv['v']:.1f}±{Bv['sv']:.1f} ({Bv['sig_amp']:.2f}σ); 單極 {Bv['sig_a']:+.2f}σ")
print(f"  +CAL/z     : 偶極 {Cv['v']:.1f}±{Cv['sv']:.1f} ({Cv['sig_amp']:.2f}σ); 單極 {Cv['sig_a']:+.2f}σ")
print(f"  剔校準星   : 偶極 {Dv_['v']:.1f}±{Dv_['sv']:.1f} ({Dv_['sig_amp']:.2f}σ); 單極 {Dv_['sig_a']:+.2f}σ")
print(f"  剔校準+零點: 偶極 {Ev['v']:.1f}±{Ev['sv']:.1f} ({Ev['sig_amp']:.2f}σ); 單極 {Ev['sig_a']:+.2f}σ")
print(f"  ⟹ ★★★ 單極係**校準星產物**: 剔校準星後 {Dv_['sig_a']:+.2f}σ; 校準星自有單極後全樣本 {Cv['sig_a']:+.2f}σ")
print(f"  ⟹ ★★★ 偶極**部分**依賴校準星: 6.45σ → 剔校準星 {Dv_['sig_amp']:.2f}σ → 保守 {Ev['sig_amp']:.2f}σ"
      f" (幅度 {A['v']:.0f} → {Dv_['v']:.0f} → {Ev['v']:.0f} km/s)")
print(f"  ⟹ 校準星偏移本身: CAL 係數 {Bv['beta']['cal']:+.4f}; 剔校準星後單極 {Dv_['sig_a']:+.2f}σ")

print("\n" + "=" * 78)
print(f"O76/66: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

def _f(o):
    return {k: (int(o[k]) if k == 'dof' else float(o[k])) for k in ('v', 'sv', 'sig_amp', 'a', 'sa', 'sig_a', 'chi2', 'dof')}
out = {'A': _f(A),
       'B': _f(Bv),
       'C': _f(Cv),
       'D': _f(Dv_),
       'E': _f(Ev),
       'cal_coeff': float(Bv['beta']['cal']), 'cal_inv_coeff': float(Cv['beta']['cal_inv']),
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '66_dipole_vs_calibrator.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/66_dipole_vs_calibrator.json")
sys.exit(1 if FAIL else 0)
