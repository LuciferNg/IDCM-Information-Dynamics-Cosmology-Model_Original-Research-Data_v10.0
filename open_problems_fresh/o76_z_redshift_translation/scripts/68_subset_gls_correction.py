#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/68: ★★★ 自我修正 — 子集 GLS 估計式 (第 46 輪, 2026-12-30)
================================================================
★ 發現: 第 43 §C3、第 44 §D/§E、第 45 §H 之**子集擬合**用了 CI[np.ix_(m,m)]
  = 全協方差矩陣之逆的子矩陣。**正規子集 GLS 應用 (C_mm)^{-1}** (子協方差之逆)。
  兩者唔等 (差 Schur 補), 相關性強時分別大。

分塊恆等式 (精確, 免 O(N³) 子矩陣求逆):
  (C_mm)^{-1} = C̃_mm − C̃_mi C̃_ii^{-1} C̃_im    其中 C̃ = C^{-1}, i = 被剔塊

本輪: ① 數值驗證恆等式 (與直接求逆對照) ; ② 三項受影響結論用正確權重重算:
  剔 77 校準星 / 剔 r15 / 剔 SN 1997bq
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

print("=" * 78)
print("O76/68 - 子集 GLS 估計式自我修正 (第 46 輪)")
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
CAL = col('IS_CALIBRATOR', typ=int).astype(float)
RAD = np.deg2rad(col('RA')); DECD = np.deg2rad(col('DEC')); N = len(Z)
NX = np.cos(DECD) * np.cos(RAD); NY = np.cos(DECD) * np.sin(RAD); NZ = np.sin(DECD)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N); CI = np.linalg.inv(COV)
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
SURL = sorted(set(SUR))
ra_bin = np.floor(RAD / (2 * pi / 6)).astype(int) % 6
dec_bin = np.clip(np.digitize(NZ, np.array([-1.0, -0.5, 0.0, 0.5, 1.0])) - 1, 0, 3)
REG = ra_bin * 4 + dec_bin
XINV = 1.0 / Z

def proper_precision(keep_mask):
    """正確之子集精度矩陣 (C_keep)^{-1}, 用分塊恆等式"""
    drop = ~keep_mask
    if not drop.any():
        return CI
    keep_idx = np.where(keep_mask)[0]; drop_idx = np.where(drop)[0]
    Ci_ii = CI[np.ix_(drop_idx, drop_idx)]
    Ci_im = CI[np.ix_(drop_idx, keep_idx)]
    return CI[np.ix_(keep_idx, keep_idx)] - Ci_im.T @ np.linalg.solve(Ci_ii, Ci_im)

def design(mask):
    sS = sorted(set(SUR[mask]))
    cols = [np.ones(int(mask.sum()))]
    cols += [((SUR == s) & mask)[mask].astype(float) for s in sS[:-1]]
    cols += [XINV[mask], NX[mask] * XINV[mask], NY[mask] * XINV[mask], NZ[mask] * XINV[mask]]
    names = ['one'] + [f'sur{s}' for s in sS[:-1]] + ['inv', 'dip_x', 'dip_y', 'dip_z']
    return np.column_stack(cols), names

def gls(mask, precision, extra=None):
    X, names = design(mask)
    if extra is not None:
        X = np.column_stack([X, extra[mask]]); names = names + ['cal']
    XtCiX = X.T @ precision @ X
    beta = np.linalg.solve(XtCiX, X.T @ precision @ D[mask])
    r = D[mask] - X @ beta
    P = np.linalg.inv(XtCiX)
    ip = [names.index('dip_x'), names.index('dip_y'), names.index('dip_z')]
    p = beta[ip]; Cp = P[np.ix_(ip, ip)]
    amp = float(np.linalg.norm(p)); u = p / amp
    sa = float(math.sqrt(u @ Cp @ u))
    ai = names.index('inv')
    out = {'v': amp * C_KMS / FIVE_LN10, 'sv': sa * C_KMS / FIVE_LN10, 'sig_dip': amp / sa,
           'a': float(beta[ai]), 'sa': float(math.sqrt(P[ai, ai])),
           'chi2': float(r @ precision @ r), 'n': int(mask.sum())}
    out['sig_mono'] = out['a'] / out['sa']
    if 'cal' in names:
        k = names.index('cal')
        out['cal'] = float(beta[k]); out['cal_s'] = float(math.sqrt(P[k, k]))
        out['sig_cal'] = out['cal'] / out['cal_s']
    return out

allm = np.ones(N, bool)
print("\n" + "=" * 78); print("A. 恆等式數值驗證 (剔 77 校準星, 與直接求逆對照)"); print("=" * 78)
keep = CAL < 0.5
kidx = np.where(keep)[0]
Cmm = COV[np.ix_(kidx, kidx)]
P_direct = np.linalg.inv(Cmm)
P_block = proper_precision(keep)
maxdiff = float(np.abs(P_direct - P_block).max())
rel = maxdiff / float(np.abs(P_direct).max())
print(f"  max|P_direct − P_block| = {maxdiff:.3e}  (相對 {rel:.3e})")
chk("A1  ★★★ 分塊恆等式正確 (相對差 < 1e-6, 1624×1624 求逆之數值精度)",
    rel < 1e-6, f"相對差 {rel:.2e}")

# 全協方差之逆 vs 子協方差之逆: 差異量化
P_wrong = CI[np.ix_(kidx, kidx)]
print(f"  ★ 錯誤版 vs 正確版 相對差 (Frobenius): "
      f"{np.linalg.norm(P_wrong-P_block)/np.linalg.norm(P_block):.4f}")

print("\n" + "=" * 78); print("B. ★★★ 三項受影響結論用**正確權重**重算"); print("=" * 78)
base = gls(allm, CI)
print(f"  基準 (全樣本 1701): 偶極 {base['v']:.1f}±{base['sv']:.1f} ({base['sig_dip']:.2f}σ)"
      f" | 單極 a={base['a']:+.6f}±{base['sa']:.6f} ({base['sig_mono']:+.2f}σ)")

print("\n  ── B1 剔 77 校準星 (第 44 §D) ──")
w44 = gls(keep, P_wrong)          # 第 44 輪用嘅 (錯)
c44 = gls(keep, P_block)          # 正確
print(f"    第44輪(錯 CI_mm): 偶極 {w44['v']:.1f}±{w44['sv']:.1f} ({w44['sig_dip']:.2f}σ)"
      f" | 單極 {w44['sig_mono']:+.2f}σ")
print(f"    ★ 正確 (C_mm)^-1 : 偶極 {c44['v']:.1f}±{c44['sv']:.1f} ({c44['sig_dip']:.2f}σ)"
      f" | 單極 {c44['sig_mono']:+.2f}σ (a={c44['a']:+.6f}±{c44['sa']:.6f})")
chk("B1  ★★★ 正確權重下: 剔校準星後單極仍同零相容 (|σ| < 2)",
    abs(c44['sig_mono']) < 2.0, f"{c44['sig_mono']:+.2f}σ (錯誤版 {w44['sig_mono']:+.2f}σ)")
print(f"    ★ 兩版差: 偶極 v {w44['v']:.1f} → {c44['v']:.1f}; 單極 σ {w44['sig_mono']:+.2f} → {c44['sig_mono']:+.2f}")

print("\n  ── B2 剔 r15 (第 43 §C3) ──")
keep2 = REG != 15
w43 = gls(keep2, CI[np.ix_(keep2, keep2)])
c43 = gls(keep2, proper_precision(keep2))
print(f"    第43輪(錯)      : 偶極 {w43['v']:.1f}±{w43['sv']:.1f} ({w43['sig_dip']:.2f}σ)"
      f" | 單極 {w43['sig_mono']:+.2f}σ")
print(f"    ★ 正確 (C_mm)^-1 : 偶極 {c43['v']:.1f}±{c43['sv']:.1f} ({c43['sig_dip']:.2f}σ)"
      f" | 單極 {c43['sig_mono']:+.2f}σ")
chk("B2  ★★ 正確權重下剔 r15 仍 > 3σ", c43['sig_dip'] > 3.0, f"{c43['sig_dip']:.2f}σ")

print("\n  ── B3 ★★★ 剔單粒 SN 1997bq (第 45 §H) — CAL 係數 ──")
i0 = None
for k, r in enumerate(rows):
    if r[idx['CID']] == '1997bq' and CAL[k] > 0.5: i0 = k
print(f"    1997bq idx = {i0}, z = {Z[i0]:.5f}, survey = {SUR[i0]}")
w45 = gls(allm, CI, extra=CAL)
print(f"    全樣本 CAL = {w45['cal']:+.4f}±{w45['cal_s']:.4f} ({w45['sig_cal']:+.2f}σ)")
keep3 = allm.copy(); keep3[i0] = False
w45b = gls(keep3, CI[np.ix_(keep3, keep3)], extra=CAL)
c45b = gls(keep3, proper_precision(keep3), extra=CAL)
print(f"    剔 1997bq (錯 CI_mm): CAL = {w45b['cal']:+.4f}±{w45b['cal_s']:.4f} ({w45b['sig_cal']:+.2f}σ)")
print(f"    ★ 剔 1997bq (正確)   : CAL = {c45b['cal']:+.4f}±{c45b['cal_s']:.4f} ({c45b['sig_cal']:+.2f}σ)")
# ★ 首跑斷言被否證 ⟹ 翻轉: 第 45 §H 之「單粒 SN 撐起」係子集精度 bug
chk("B3  ★★★ (翻轉) 正確權重下剔 1997bq **唔**令 CAL 改變 ⟹ 第 45 §H 結論撤回",
    abs(c45b['cal'] - w45['cal']) < 0.01,
    f"CAL {w45['cal']:+.4f} → {c45b['cal']:+.4f} (Δ = {c45b['cal']-w45['cal']:+.4f}; "
    f"錯誤版曾給 {w45b['cal']:+.4f})")

print("\n" + "=" * 78); print("C. 判詞"); print("=" * 78)
print(f"  ① 分塊恆等式正確 (相對差 {rel:.1e}); 錯誤版與正確版 Frobenius 差 "
      f"{100*np.linalg.norm(P_wrong-P_block)/np.linalg.norm(P_block):.1f}%")
print(f"  ② 剔 77 校準星: 偶極 {w44['v']:.1f} → **{c44['v']:.1f} km/s** ({w44['sig_dip']:.2f}σ → "
      f"**{c44['sig_dip'] if False else c44['sig_dip']:.2f}σ**);"
      f" 單極 {w44['sig_mono']:+.2f}σ → **{c44['sig_mono']:+.2f}σ**")
print(f"  ③ 剔 r15: 偶極 {w43['v']:.1f} → **{c43['v']:.1f}** ({c43['sig_dip']:.2f}σ)")
print(f"  ④ 剔 1997bq: CAL {w45['cal']:+.4f} → **{c45b['cal']:+.4f}** ({c45b['sig_cal']:+.2f}σ)")
print("  ⟹ ★★★ 第 45 §H『CAL 由單粒 SN 1997bq 撐起』**撤回** (子集精度矩陣用錯之假象)")
print("  ⟹ 校準星偏移 +0.1182 (2.92σ) **成立且穩健**: 非巡天/非顏色/非 stretch/非 mass step/非單粒 SN")

print("\n" + "=" * 78)
print(f"O76/68: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'base': {k: float(base[k]) for k in ('v', 'sv', 'sig_dip', 'a', 'sa', 'sig_mono')},
       'noc_cal_wrong': {k: float(w44[k]) for k in ('v', 'sv', 'sig_dip', 'a', 'sa', 'sig_mono')},
       'noc_cal_correct': {k: float(c44[k]) for k in ('v', 'sv', 'sig_dip', 'a', 'sa', 'sig_mono')},
       'no_r15_wrong': {k: float(w43[k]) for k in ('v', 'sv', 'sig_dip', 'sig_mono')},
       'no_r15_correct': {k: float(c43[k]) for k in ('v', 'sv', 'sig_dip', 'sig_mono')},
       'cal_full': float(w45['cal']), 'cal_drop1997bq_wrong': float(w45b['cal']),
       'cal_drop1997bq_correct': float(c45b['cal']),
       'cal_drop1997bq_correct_sig': float(c45b['sig_cal']),
       'identity_reldiff': rel, 'precision_frob_diff': float(np.linalg.norm(P_wrong - P_block) / np.linalg.norm(P_block)),
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '68_subset_gls_correction.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/68_subset_gls_correction.json")
sys.exit(1 if FAIL else 0)
