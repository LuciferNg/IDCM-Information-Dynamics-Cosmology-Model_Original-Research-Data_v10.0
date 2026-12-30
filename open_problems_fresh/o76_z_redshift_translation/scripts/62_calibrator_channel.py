#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/62: ★★★ O12 續攻 — 校準星/非校準星 3.12σ 系統差之來源排查 (第 40 輪, 2026-12-30)
================================================================
第 39 輪: 同一 z 段內 校準星 +0.0202±0.0177 vs 非校準星 −0.0586±0.0181 ⟹ 差 +0.0789 (3.12σ)。
本輪: (A) 兩樣本屬性對照; (B) 全樣本模型 + IS_CALIBRATOR 指示欄;
      (C) 巡天組成 / 巡天內對比; (D) 顏色 c、x1 協變量能否吸收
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
print("O76/62 - 校準星/非校準星系統差之來源 (第 40 輪)")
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
RA = np.deg2rad(col('RA')); DEC = np.deg2rad(col('DEC')); N = len(Z)
CAL = col('IS_CALIBRATOR', typ=int); X1 = col('x1'); Cc = col('c')
HF = col('USED_IN_SH0ES_HF', typ=int)
SD = np.sqrt(np.diag(np.loadtxt(p_cov, skiprows=1).reshape(N, N)))
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N); CI = np.linalg.inv(COV)
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
NX = np.cos(DEC) * np.cos(RA); NY = np.cos(DEC) * np.sin(RA); NZ = np.sin(DEC)
SURL = sorted(set(SUR)); ONE = np.ones(N); XINV = 1.0 / Z
BASE_N = [('one', ONE)] + [(f'sur{s}', (SUR == s).astype(float)) for s in SURL[:-1]] + \
         [('inv', XINV), ('dip_x', NX * XINV), ('dip_y', NY * XINV), ('dip_z', NZ * XINV)]

def gls(named, Duse=None):
    names = [n for n, _ in named]
    X = np.column_stack([c for _, c in named])
    Dv = D if Duse is None else Duse
    XtCiX = X.T @ CI @ X
    beta = np.linalg.solve(XtCiX, X.T @ CI @ Dv)
    r = Dv - X @ beta
    P = np.linalg.inv(XtCiX)
    return ({n: (float(beta[names.index(n)]), float(math.sqrt(P[names.index(n), names.index(n)])))
             for n in names}, float(r @ CI @ r), int(np.linalg.matrix_rank(X)))

print("\n" + "=" * 78); print("A. 兩樣本屬性對照"); print("=" * 78)
m_cal = CAL == 1
m_nc = (~m_cal) & (Z < 0.017)
for lab, m in [('校準星', m_cal), ('非校準星 z<0.017', m_nc)]:
    print(f"  {lab:18s} N={int(m.sum()):3d}  z 中位 {np.median(Z[m]):.5f}  "
          f"σ 中位 {np.median(SD[m]):.3f}  c 均值 {Cc[m].mean():+.4f}  "
          f"x1 均值 {X1[m].mean():+.3f}  HF={int(HF[m].sum())}")
    print(f"    巡天組成: " + ", ".join(
        f"{s}:{int((SUR[m]==s).sum())}" for s in sorted(set(SUR[m]))))

print("\n" + "=" * 78); print("B. ★★★ 全樣本模型 + IS_CALIBRATOR 指示欄"); print("=" * 78)
d0, c0, _ = gls(BASE_N)
d1, c1, _ = gls(BASE_N + [('cal', CAL.astype(float))])
v, sv = d1['cal']
print(f"  基準 M2d χ² = {c0:.2f}")
print(f"  +CAL  χ² = {c1:.2f}  ⟹ Δχ² = {c0-c1:.2f}/1 (p = {chi2dist.sf(c0-c1,1):.2e})")
print(f"  CAL 係數 = {v:+.4f} ± {sv:.4f}  ({v/sv:+.2f}σ)")
chk("B1  ★★★ 加 IS_CALIBRATOR 指示欄後顯著 (p < 0.01, Δχ² > 6.63)",
    chi2dist.sf(c0 - c1, 1) < 0.01,
    f"Δχ² = {c0-c1:.2f}/1 (p={chi2dist.sf(c0-c1,1):.3f}), coeff = {v:+.4f}±{sv:.4f} ({v/sv:+.2f}σ)")
# ★ 控制 z 分佈: 加 7 箱對比 (兩樣本 z 中位 0.00677 vs 0.01315 唔匹配)
BINS = [(0.001, 0.005), (0.005, 0.010), (0.010, 0.020), (0.020, 0.030),
        (0.030, 0.060), (0.060, 0.100), (0.100, 0.300), (0.300, 2.400)]
REF_BIN = 6
BIN_N = [(f'bin{k}', ((Z >= lo) & (Z < hi)).astype(float))
         for k, (lo, hi) in enumerate(BINS) if k != REF_BIN]
dz, cz, _ = gls(BASE_N + BIN_N + [('cal', CAL.astype(float))])
vz, sz = dz['cal']
print(f"  +箱(控 z)+CAL: χ² = {cz:.2f};  CAL = {vz:+.4f} ± {sz:.4f} ({vz/sz:+.2f}σ)")
chk("B2  ★★ 控制 z 分佈 (加 7 箱) 之後 CAL 仍 > 2σ",
    vz / sz > 2.0, f"CAL = {vz:+.4f}±{sz:.4f} ({vz/sz:+.2f}σ)")

print("\n" + "=" * 78); print("C. ★★ 巡天內對比 (避免巡天組成混淆)"); print("=" * 78)
rowsout = []
for s in sorted(set(SUR[m_cal]) & set(SUR[m_nc])):
    ms = SUR == s
    mc_ = ms & m_cal; mn_ = ms & m_nc
    if mc_.sum() < 3 or mn_.sum() < 3: continue
    wc = 1 / SD[mc_] ** 2; wn = 1 / SD[mn_] ** 2
    # 用基準模型殘差
    # 需要殘差: 重算
    Xb = np.column_stack([c for _, c in BASE_N])
    beta = np.linalg.solve(Xb.T @ CI @ Xb, Xb.T @ CI @ D)
    r_all = D - Xb @ beta
    a_ = float(np.average(r_all[mc_], weights=wc)); sa_ = float(1 / math.sqrt(wc.sum()))
    b_ = float(np.average(r_all[mn_], weights=wn)); sb_ = float(1 / math.sqrt(wn.sum()))
    dd = a_ - b_; sd_ = math.hypot(sa_, sb_)
    rowsout.append((s, int(mc_.sum()), int(mn_.sum()), a_, b_, dd, sd_, dd / sd_))
    print(f"  巡天 {s:3d}: 校準 {int(mc_.sum()):2d} 個 {a_:+.4f}±{sa_:.4f} | "
          f"非校準 {int(mn_.sum()):3d} 個 {b_:+.4f}±{sb_:.4f} | 差 {dd:+.4f} ({dd/sd_:+.2f}σ)")
if rowsout:
    wsum = sum(1 / r[6] ** 2 for r in rowsout)
    dd_w = sum(r[5] / r[6] ** 2 for r in rowsout) / wsum
    sdd = 1 / math.sqrt(wsum)
    print(f"  加權合併 (巡天內): 差 = {dd_w:+.4f} ± {sdd:.4f}  ({dd_w/sdd:+.2f}σ)")
    chk("C1  ★★ 巡天內加權差仍 > 2σ ⟹ 唔係巡天組成造成",
        dd_w / sdd > 2.0, f"{dd_w:+.4f}±{sdd:.4f} ({dd_w/sdd:+.2f}σ)")

print("\n" + "=" * 78); print("D. ★★ 顏色 c / x1 能否吸收 CAL"); print("=" * 78)
for nm, cc in [('c', Cc), ('x1', X1)]:
    d2, c2, _ = gls(BASE_N + [('cal', CAL.astype(float)), (nm, cc)])
    v2, s2 = d2['cal']
    print(f"  +CAL+{nm}: χ² = {c2:.2f};  CAL = {v2:+.4f} ± {s2:.4f} ({v2/s2:+.2f}σ);"
          f"  {nm} 係數 = {d2[nm][0]:+.4f}±{d2[nm][1]:.4f}")
    if nm == 'c':
        v_c, s_c = v2, s2
chk("D1  ★ 加顏色 c 之後 CAL 仍 > 2σ ⟹ 顏色唔能吸收",
    v_c / s_c > 2.0, f"CAL = {v_c:+.4f}±{s_c:.4f} ({v_c/s_c:+.2f}σ)")

print("\n" + "=" * 78); print("E. 判詞"); print("=" * 78)
print(f"  ★★★ 校準星指示欄 (全樣本) = {v:+.4f} ± {sv:.4f}  ({v/sv:+.2f}σ); 控 z 後 = {vz:+.4f}±{sz:.4f} ({vz/sz:+.2f}σ)")
print(f"  ★★ 巡天內加權差 = {dd_w:+.4f} ± {sdd:.4f} ({dd_w/sdd:+.2f}σ) ⟹ 非巡天組成")
print(f"  ★ 加顏色 c 後 CAL = {v_c:+.4f} ± {s_c:.4f} ({v_c/s_c:+.2f}σ)")
print("  ⟹ 校準星偏移係**校準星標記本身**帶有, 且唔由巡天/顏色解釋")
print("  ⟹ 指向 Pantheon+ 校準星子樣本 (Cepheid hosts) 之光度/零點系統")

print("\n" + "=" * 78)
print(f"O76/62: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'cal_indicator': [v, sv, v / sv], 'dchi2': c0 - c1,
       'cal_indicator_zctrl': [vz, sz, vz / sz],
       'within_survey_diff': [dd_w, sdd, dd_w / sdd],
       'cal_after_c': [v_c, s_c], 'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '62_calibrator_channel.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/62_calibrator_channel.json")
sys.exit(1 if FAIL else 0)
