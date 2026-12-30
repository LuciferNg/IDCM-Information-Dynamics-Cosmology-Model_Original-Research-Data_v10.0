#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/65: ★★★ O12 續攻 — jackknife 降級之反查 (第 43 輪, 2026-12-30)
================================================================
第 42 輪: 24 天區 jackknife ⟹ 偶極 6.45σ → 2.60σ (誤差比 2.48)。但 jackknife 假設天區互相獨立,
相關數據下可能**過度膨脹**誤差。本輪三路反查:
  A. Monte-Carlo 零假設 (完整 COV 抽取) ⟹ σ_MC vs 形式 σ vs jackknife σ
  B. 天區層殘差散佈 (24 天區 χ²)
  C. ★ 加 23 個天區零點 ⟹ Δχ²(天區零點) 抑或純 noise? 偶極仲剩幾多?
判準: 若 (C) Δχ²(23 天區零點) ≫ 23 ⟹ 真有未建模之天區零點 ⟹ jackknife 有理;
      若 ≈ 23 (符合 noise) ⟹ jackknife 過度膨脹 ⟹ 形式 σ 可信。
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
print("O76/65 - jackknife 降級之反查 (第 43 輪)")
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
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N); CI = np.linalg.inv(COV)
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

BASE_COLS = [('one', ONE)] + [(f'sur{s}', (SUR == s).astype(float)) for s in SURL[:-1]] + \
            [('inv', XINV), ('dip_x', NX * XINV), ('dip_y', NY * XINV), ('dip_z', NZ * XINV)]

def build(extra=()):
    named = list(BASE_COLS) + list(extra)
    names = [n for n, _ in named]
    X = np.column_stack([c for _, c in named])
    return X, names

def fit(X, names, Dv):
    XtCiX = X.T @ CI @ X
    beta = np.linalg.solve(XtCiX, X.T @ CI @ Dv)
    r = Dv - X @ beta
    P = np.linalg.inv(XtCiX)
    return beta, P, float(r @ CI @ r)

X0, names0 = build()
b0, P0, chi0 = fit(X0, names0, D)
ipl = [names0.index('dip_x'), names0.index('dip_y'), names0.index('dip_z')]
p0 = b0[ipl]; Cform = P0[np.ix_(ipl, ipl)]
u0 = p0 / np.linalg.norm(p0)
s_form = float(math.sqrt(u0 @ Cform @ u0)); amp0 = float(np.linalg.norm(p0))
s_form_a = float(math.sqrt(P0[names0.index('inv'), names0.index('inv')]))
print(f"  基準 M2d: χ² = {chi0:.2f} / dof {N-len(names0)} = {chi0/(N-len(names0)):.4f}")
print(f"  偶極 |p| = {amp0:.6f} (v = {amp0*C_KMS/FIVE_LN10:.1f} km/s), 形式 σ = "
      f"{s_form*C_KMS/FIVE_LN10:.1f} km/s ⟹ {amp0/s_form:.2f}σ")
print(f"  單極 a = {b0[names0.index('inv')]:+.6f}, 形式 σ = {s_form_a:.6f} "
      f"⟹ {b0[names0.index('inv')]/s_form_a:+.2f}σ")
JK = {'amp_form_kms': 25.3, 'amp_jk_kms': 62.8, 'ratio': 2.48}

print("\n" + "=" * 78); print("A. ★★★ Monte-Carlo 零假設 (完整 COV 抽取, 300 次)"); print("=" * 78)
Lc = np.linalg.cholesky(COV)
Amat = np.linalg.solve(X0.T @ CI @ X0, X0.T @ CI)     # beta = Amat @ D
NSIM = 300
amps = np.empty(NSIM); monos = np.empty(NSIM); projs = np.empty(NSIM)
for k in range(NSIM):
    d = Lc @ np.random.default_rng(1000 + k).standard_normal(N)
    bk = Amat @ d
    pk = bk[ipl]
    amps[k] = np.linalg.norm(pk); monos[k] = bk[names0.index('inv')]
    projs[k] = float(u0 @ pk)          # ★ 投影分量 (與形式 σ 同一定義)
s_mc = float(amps.std(ddof=1)); s_mc_a = float(monos.std(ddof=1))
s_mc_p = float(projs.std(ddof=1))
print(f"  MC 投影分量 u0·p 散佈 σ = {s_mc_p:.6f} ⟹ **{s_mc_p*C_KMS/FIVE_LN10:.1f} km/s**"
      f"   (形式 σ_|p| = {s_form*C_KMS/FIVE_LN10:.1f})")
print(f"  MC |p| (norm) 散佈 σ = {s_mc:.6f} ⟹ {s_mc*C_KMS/FIVE_LN10:.1f} km/s"
      f"   (3D 高斯 norm/投影 比 = {s_mc/s_mc_p:.3f}; 理論 1/√3 極限 ≈ 0.67)")
print(f"  MC a   散佈 σ = {s_mc_a:.6f}   (形式 {s_form_a:.6f})")
print(f"  比例: MC(投影)/形式 = {s_mc_p/s_form:.3f} ； MC(投影)/jackknife = {s_mc_p/(JK['amp_jk_kms']*FIVE_LN10/C_KMS):.3f}")
chk("A1  ★★★ MC 投影分量 σ ≈ 形式 σ (比 0.8–1.25) ⟹ 形式誤差傳播本身正確",
    0.8 <= s_mc_p / s_form <= 1.25, f"MC(投影)/形式 = {s_mc_p/s_form:.3f}")
chk("A1b ★★ MC a σ ≈ 形式 σ (比 0.8–1.25)",
    0.8 <= s_mc_a / s_form_a <= 1.25, f"MC/形式 = {s_mc_a/s_form_a:.3f}")
chk("A2  ★★★ MC(投影) σ ≪ jackknife σ (比 < 0.65) ⟹ jackknife 對相關數據**過度膨脹**",
    s_mc_p / (JK['amp_jk_kms'] * FIVE_LN10 / C_KMS) < 0.65,
    f"MC(投影)/jackknife = {s_mc_p/(JK['amp_jk_kms']*FIVE_LN10/C_KMS):.3f}")

print("\n" + "=" * 78); print("B. 天區層殘差散佈"); print("=" * 78)
r0 = D - X0 @ b0
sd_diag = np.sqrt(np.diag(COV))
reg_mean = []; reg_sig = []
for r in regs:
    mk = REG == r
    w = 1 / sd_diag[mk] ** 2
    m_ = float((w * r0[mk]).sum() / w.sum())
    s_ = float(1 / math.sqrt(w.sum()))
    reg_mean.append(m_); reg_sig.append(s_)
    print(f"    r{r:2d}: N={int(mk.sum()):3d}  加權平均殘差 {m_:+.4f} ± {s_:.4f}  ({m_/s_:+.2f}σ)")
reg_mean = np.array(reg_mean); reg_sig = np.array(reg_sig)
chi_reg = float(((reg_mean / reg_sig) ** 2).sum())
print(f"\n  24 天區平均殘差 χ² = {chi_reg:.1f} / {len(regs)}  (每區忽略相關性之上界估計)")
chk("B1  ★★ 天區平均殘差散佈 ≈ 期望 (χ²/23 < 2) ⟹ 冇明顯天區零點",
    chi_reg / (len(regs) - 1) < 2.0,
    f"χ²/(n−1) = {chi_reg/(len(regs)-1):.2f}")

print("\n" + "=" * 78); print("C. ★★★ 加 23 個天區零點 (決定性)"); print("=" * 78)
extra = [(f'reg{r}', (REG == r).astype(float)) for r in regs[:-1]]
X1, names1 = build(extra)
b1, P1, chi1 = fit(X1, names1, D)
dchi_reg = chi0 - chi1
dof_reg = len(extra)
print(f"  M2d+23天區零點: χ² = {chi1:.2f};  Δχ²(天區零點) = **{dchi_reg:.2f}**/{dof_reg}")
print(f"  p = {chi2dist.sf(dchi_reg, dof_reg):.3e}")
ip1 = [names1.index('dip_x'), names1.index('dip_y'), names1.index('dip_z')]
p1 = b1[ip1]; C1 = P1[np.ix_(ip1, ip1)]
amp1 = float(np.linalg.norm(p1)); u1 = p1 / amp1
s1 = float(math.sqrt(u1 @ C1 @ u1))
a1 = b1[names1.index('inv')]; s1a = float(math.sqrt(P1[names1.index('inv'), names1.index('inv')]))
print(f"  偶極 (含天區零點): |p| = {amp1:.6f} ⟹ v = {amp1*C_KMS/FIVE_LN10:.1f} km/s "
      f"± {s1*C_KMS/FIVE_LN10:.1f} ⟹ **{amp1/s1:.2f}σ**")
print(f"  單極 (含天區零點): a = {a1:+.6f} ± {s1a:.6f} ⟹ **{a1/s1a:+.2f}σ**")
chk("C1  ★★★ Δχ²(23 天區零點) 唔大 (χ²/23 < 2) ⟹ 冇未建模天區零點",
    dchi_reg / dof_reg < 2.0, f"χ²/23 = {dchi_reg/dof_reg:.2f} (p = {chi2dist.sf(dchi_reg,dof_reg):.2e})")
chk("C2  ★★★ 含天區零點後偶極仍 > 3σ ⟹ 偶極唔係天區零點 artifact",
    amp1 / s1 > 3.0, f"{amp1/s1:.2f}σ (v = {amp1*C_KMS/FIVE_LN10:.1f} km/s)")

print("\n" + "=" * 78); print("C3. ★★ 剔走最具影響力天區 r15 之後 (高槓桿檢查)"); print("=" * 78)
mk = REG != 15
Xr = X0[mk]; Cm = CI[np.ix_(mk, mk)]
XtCiX = Xr.T @ Cm @ Xr
br = np.linalg.solve(XtCiX, Xr.T @ Cm @ D[mk])
Pr = np.linalg.inv(XtCiX)
ipr = [names0.index('dip_x'), names0.index('dip_y'), names0.index('dip_z')]
pr_ = br[ipr]; ampr = float(np.linalg.norm(pr_)); ur = pr_ / ampr
sr = float(math.sqrt(ur @ Pr[np.ix_(ipr, ipr)] @ ur))
ar = br[names0.index('inv')]; sar = float(math.sqrt(Pr[names0.index('inv'), names0.index('inv')]))
print(f"  剔 r15 (N={int(mk.sum())}): 偶極 |p| = {ampr:.6f} ⟹ v = {ampr*C_KMS/FIVE_LN10:.1f} km/s"
      f" ± {sr*C_KMS/FIVE_LN10:.1f} ⟹ **{ampr/sr:.2f}σ**;  單極 a = {ar:+.6f} ± {sar:.6f} ⟹ {ar/sar:+.2f}σ")
chk("C3  ★★ 剔 r15 之後偶極仍 > 3σ ⟹ 高槓桿但唔係唯一支撐",
    ampr / sr > 3.0, f"{ampr/sr:.2f}σ (|p| 升 {100*(ampr/amp0-1):.0f}%)")

print("\n" + "=" * 78); print("D. 判詞"); print("=" * 78)
print(f"  A: MC σ = {s_mc*C_KMS/FIVE_LN10:.1f} km/s vs 形式 {s_form*C_KMS/FIVE_LN10:.1f} vs jackknife 62.8")
print(f"  B: 天區平均殘差 χ²/(n−1) = {chi_reg/(len(regs)-1):.2f}")
print(f"  C: Δχ²(23 天區零點) = {dchi_reg:.2f}/23 (χ²/23 = {dchi_reg/dof_reg:.2f}); "
      f"含零點後偶極 {amp1/s1:.2f}σ, 單極 {a1/s1a:+.2f}σ")
verdict = ('MC 支持形式 σ; 天區零點 Δχ² 唔大; 含零點後偶極仍顯著 ⟹ **jackknife 過度膨脹, 第 42 輪降級過重**'
           if (0.8 <= s_mc_p / s_form <= 1.25 and dchi_reg / dof_reg < 2.0 and amp1 / s1 > 3.0)
           else '混合結果 —— 見下列各項')
print(f"  ⟹ {verdict}")

print("\n" + "=" * 78)
print(f"O76/65: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'chi0': chi0, 's_mc_kms': s_mc * C_KMS / FIVE_LN10, 's_form_kms': s_form * C_KMS / FIVE_LN10,
       's_mc_proj_kms': s_mc_p * C_KMS / FIVE_LN10,
       'norm_over_proj': s_mc / s_mc_p, 'mc_over_form': s_mc_p / s_form,
       'dipole_no_r15': [ampr, sr, ampr / sr], 'mc_over_jk': s_mc / (JK['amp_jk_kms'] * FIVE_LN10 / C_KMS),
       's_mc_mono': s_mc_a, 'chi_region': chi_reg,
       'dchi_region_offsets': dchi_reg, 'dof_region': dof_reg,
       'p_region': float(chi2dist.sf(dchi_reg, dof_reg)),
       'dipole_with_region_offsets': [amp1, amp1 * C_KMS / FIVE_LN10, s1 * C_KMS / FIVE_LN10, amp1 / s1],
       'mono_with_region_offsets': [a1, s1a, a1 / s1a],
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '65_jackknife_validation.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/65_jackknife_validation.json")
sys.exit(1 if FAIL else 0)
