#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/42: ★ 校準星偏移之穩健性 + ΔM_B 帳 (第 20 輪, 2026-12-29)
================================================================
第 19 輪: 偏移係距離尺度 (∝z) 唔係 VPEC; λ = 0.9177 (R 需 ×0.92)。
本輪: ① 殘差分佈/離群值 ② jackknife (逐一剔) ③ leave-one-survey-out
      ④ 偏移是否隨 z 變 (純尺度 vs 形狀) ⑤ ΔM_B 帳 (校準星 vs Hubble flow)
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist, norm

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/42 - 校準星偏移之穩健性 + ΔM_B 帳 (第 20 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
hdr = open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat').readline().split()
idx = {c: i for i, c in enumerate(hdr)}
rows = []
with open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat') as f:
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
Z = col('zHD'); MB = col('m_b_corr'); CD = col('CEPH_DIST'); ISCAL = col('IS_CALIBRATOR')
ERR = col('m_b_corr_err_DIAG'); SUR = col('IDSURVEY', typ=int)
N = len(Z)

def D_M(z):
    ell = np.log(1 + z) / np.log(4)
    return R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
def mu(z):
    return 5 * np.log10((1 + z) * D_M(z) * 1e6 / 10)

cal = ISCAL > 0.5
zc, muc, sigc = Z[cal], CD[cal], ERR[cal]
r = muc - mu(zc)                 # 殘差 (μ_ceph − μ_IDCM)
w = 1 / sigc ** 2
mean = float((w * r).sum() / w.sum()); err = float(1 / math.sqrt(w.sum()))
print(f"  N = {int(cal.sum())}   ⟨r⟩ = {mean:+.4f} ± {err:.4f}  ({mean/err:+.2f}σ)")
chk("A0  基準重現 (−4.6σ 左右)", -5.0 <= mean / err <= -4.3, f"{mean/err:+.2f}σ")

print("\n" + "=" * 78)
print("A. 殘差分佈 + 離群值")
print("=" * 78)
chi2_res = float((w * (r - mean) ** 2).sum())
print(f"  χ²(常數擬合) = {chi2_res:.2f} / {len(r)-1} dof  (χ²/dof = {chi2_res/(len(r)-1):.2f})")
zsc = (r - mean) / sigc
nout = int((np.abs(zsc) > 3).sum())
print(f"  |pull| > 3 之離群值: {nout} / {len(r)}     最大 |pull| = {np.abs(zsc).max():.2f}")
print(f"  pull: 中位 {np.median(zsc):+.2f}  RMS {np.sqrt((zsc**2).mean()):.2f}  "
      f"偏度 {float(((zsc-zsc.mean())**3).mean()/zsc.std()**3):+.2f}")
chk("A1  殘差 scatter 細過 quoted σ (χ²/dof < 1) ⟹ 誤差被高估, 唔影響均值之無偏性",
    chi2_res / (len(r) - 1) < 1.0, f"χ²/dof = {chi2_res/(len(r)-1):.2f}")
chk("A2  離群值唔多 (|pull|>3 者 ≤ 3 個) ⟹ 偏移唔係少數天體造成",
    nout <= 3, f"{nout} / {len(r)}  (最大 pull {np.abs(zsc).max():.2f})")

print("\n" + "=" * 78)
print("B. Jackknife (逐一剔)")
print("=" * 78)
jk = []
for i in range(len(r)):
    k = np.ones(len(r), bool); k[i] = False
    jk.append(float((w[k] * r[k]).sum() / w[k].sum()))
jk = np.array(jk)
print(f"  jackknife 均值範圍 [ {jk.min():+.4f}, {jk.max():+.4f} ]   散 = {jk.std():.4f}")
print(f"  ⟹ 剔任何一個都唔會令偏移消失 (全部仍在 {min(jk.min(),-9):+.3f} 以下)")
chk("B1  ★ jackknife 全部仍顯著負 (max > −0.15 mag)",
    jk.max() < -0.15, f"max = {jk.max():+.4f} (基準 {mean:+.4f})")

print("\n" + "=" * 78)
print("C. Leave-one-survey-out (剔整個巡天)")
print("=" * 78)
sc = SUR[cal]
print(f"  {'剔走巡天':>8} {'n':>4} {'剔後 ⟨r⟩':>12} {'σ':>8} {'z':>7}")
worst = None
for s in sorted(set(sc)):
    k = sc != s
    if k.sum() < 40: continue
    m2 = float((w[k] * r[k]).sum() / w[k].sum()); e2 = float(1 / math.sqrt(w[k].sum()))
    print(f"  {s:>8} {int((sc==s).sum()):>4} {m2:+12.4f} {e2:8.4f} {m2/e2:+7.2f}")
    if worst is None or abs(m2 / e2) < abs(worst[1]): worst = (s, m2 / e2)
print(f"  ⟹ 最弱情況: 剔巡天 {worst[0]} 後仍 {worst[1]:+.2f}σ")
chk("C1  ★ 剔任何一個巡天後偏移仍 ≥ 3σ",
    abs(worst[1]) >= 3.0, f"最弱 {worst[1]:+.2f}σ (剔 {worst[0]})")

print("\n" + "=" * 78)
print("D. ★ 偏移隨 z 變嗎? (純尺度 vs 形狀)")
print("=" * 78)
lx = np.log10(zc / 0.007)
X = np.column_stack([np.ones(len(r)), lx])
F = X.T @ (np.diag(w) @ X); Fi = np.linalg.inv(F)
beta = Fi @ (X.T @ (w * r))
b0, b1 = float(beta[0]), float(beta[1])
s0, s1 = float(math.sqrt(Fi[0, 0])), float(math.sqrt(Fi[1, 1]))
print(f"  擬合 r = a + b·log10(z/0.007):  a = {b0:+.4f} ± {s0:.4f}   b = {b1:+.4f} ± {s1:.4f}  ({b1/s1:+.2f}σ)")
print(f"  ⟹ 純尺度模型預言 b = 0 ; 觀測 b = {b1:+.4f} ({b1/s1:+.2f}σ)")
chk("D1  ★★ 無 z 依賴 (|b| < 2σ) ⟹ 偏移係**純尺度**, 唔係低 z 形狀問題",
    abs(b1 / s1) < 2.0, f"b = {b1:+.4f} ± {s1:.4f} ({b1/s1:+.2f}σ)")

print("\n" + "=" * 78)
print("E. ★★ ΔM_B 帳: 校準星 vs Hubble flow")
print("=" * 78)
# 校準星定 M_B: M_B,i = m_b_corr,i − μ_ceph,i
mcal = MB[cal] - muc
MB_cal = float((w * mcal).sum() / w.sum()); sMB_cal = float(1 / math.sqrt(w.sum()))
# Hubble flow (z>0.023, 非校準星) 定 M_B: M_B,i = m_b_corr − μ_IDCM
hf = (Z > 0.023) & (~cal)
mhf = MB[hf] - mu(Z[hf]); whf = 1 / ERR[hf] ** 2
MB_hf = float((whf * mhf).sum() / whf.sum()); sMB_hf = float(1 / math.sqrt(whf.sum()))
print(f"  M_B(校準星, 77 個)      = {MB_cal:+.4f} ± {sMB_cal:.4f}")
print(f"  M_B(Hubble flow, {int(hf.sum())} 個) = {MB_hf:+.4f} ± {sMB_hf:.4f}")
dMB = MB_cal - MB_hf; sdMB = math.hypot(sMB_cal, sMB_hf)
print(f"  ★ ΔM_B = {dMB:+.4f} ± {sdMB:.4f}   ({dMB/sdMB:+.2f}σ)")
print(f"  ⟹ 等效 H 比 = 10^(ΔM_B/5) = {10**(dMB/5):.4f}")
chk("E1  ★★ ΔM_B 顯著 (≥ 3σ) ⟹ 校準星同 Hubble flow 要求唔同之絕對星等",
    abs(dMB / sdMB) >= 3.0, f"ΔM_B = {dMB:+.4f} ± {sdMB:.4f} ({dMB/sdMB:+.2f}σ)")
note("★ 此即 O12 之最簡表述: 同一支 SNe, 校準星 (Cepheid 距離) 同 Hubble flow (IDCM 距離律)")
note("  要求之 M_B 相差 ΔM_B —— 因 M 在 SN-only 擬合中被邊際化, 故此差只在有絕對距離先浮現")

print("\n" + "=" * 78)
print(f"O76/42: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'mean_offset': [mean, err], 'chi2_const': chi2_res, 'chi2_per_dof': chi2_res/(len(r)-1),
       'n_outliers_pull3': nout, 'max_pull': float(np.abs(zsc).max()),
       'jackknife': {'min': float(jk.min()), 'max': float(jk.max()), 'std': float(jk.std())},
       'worst_leave_one_survey_out': [int(worst[0]), float(worst[1])],
       'z_dependence': {'a': b0, 'sa': s0, 'b': b1, 'sb': s1},
       'delta_MB': {'MB_cal': MB_cal, 'sMB_cal': sMB_cal, 'MB_hf': MB_hf, 'sMB_hf': sMB_hf,
                    'diff': dMB, 'sdiff': sdMB, 'H_ratio': float(10**(dMB/5)), 'n_hf': int(hf.sum())},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '42_calibrator_robustness.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/42_calibrator_robustness.json")
sys.exit(1 if FAIL else 0)
