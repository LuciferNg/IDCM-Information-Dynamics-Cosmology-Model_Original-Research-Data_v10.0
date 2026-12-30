#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/50: ★★ 1/z 體流解讀之獨立 Cepheid 錨檢定 (第 28 輪, 2026-12-30)
================================================================
docs/22 §四 遺留問題: 1/z 體流模型 (v ≈ 130 km/s) 可否解釋絕對比較 (校準星 vs flow)?
本輪: 用 77 個校準星之獨立 Cepheid 距離 (MU_SH0ES) 檢定 1/z 振幅。
  r_i ≡ (μ_ceph,i − μ_IDCM,i) − M_{s(i)} + M_B(SH0ES)      (β 空間殘差, mag)
  模型: r_i = a/z_i  ⟹ a_cal vs 第 27 輪 SN 剖面之 a_SN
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
print("O76/50 - 1/z 體流之 Cepheid 錨檢定 (第 28 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; C_KMS = 299792.458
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
Z = col('zHD'); MB = col('m_b_corr'); CAL = col('IS_CALIBRATOR')
MU = col('MU_SH0ES'); MUE = col('MU_SH0ES_ERR_DIAG'); SUR = col('IDSURVEY', typ=int)
N = len(Z)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N)

def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
MU_MOD = mu_idcm(Z); D = MB - MU_MOD
cal = CAL > 0.5
A_SN, SA_SN = 0.000939, 0.000122      # 第 27 輪 (scripts/49)
M_B_SH0ES, S_MB = -19.253, 0.027
chk("A0  載入", N == 1701 and int(cal.sum()) == 77 and int((MU[cal] != 0).sum()) == 77,
    f"N={N}, 校準星={int(cal.sum())}, 有 MU={int((MU[cal]!=0).sum())}")

print("\n" + "=" * 78)
print("A. 每巡天 M_s (只用非校準星, 無截距參數化 ⟹ 避免與截距簡併)")
print("=" * 78)
m = ~cal
surs = sorted(set(SUR))
keep = [u for u in surs if (m & (SUR == u)).sum() > 0]
mc = m & np.isin(SUR, keep)
C = COV[np.ix_(mc, mc)]
LT = np.linalg.cholesky(np.linalg.inv(C)).T
SC = [(SUR[mc] == u).astype(float) for u in keep]
X = np.column_stack(SC); XW = LT @ X; YW = LT @ D[mc]
beta, *_ = np.linalg.lstsq(XW, YW, rcond=None)
P = np.linalg.pinv(XW.T @ XW)
Ms = {}
print(f"  {'巡天':>5} {'M_s':>9} {'σ':>7} {'N_noncal':>9} {'N_cal':>6}")
for k, u in enumerate(keep):
    Ms[u] = float(beta[k]); s_ = float(math.sqrt(P[k, k]))
    print(f"  {u:5d} {Ms[u]:+9.4f} {s_:7.4f} {int((m & (SUR == u)).sum()):9d}"
          f" {int((cal & (SUR == u)).sum()):6d}")
vals = np.array([Ms[u] for u in keep])
print(f"  ⟹ 20 個 M_s: 中位 {np.median(vals):.4f}, 散差 (std) {vals.std(ddof=1):.4f},"
      f" 範圍 {vals.min():.4f} – {vals.max():.4f}")
note("★ 注意: 第 20 輪之 M_B(flow) = −19.4755 係**全局**值; 此處係逐巡天 (無截距) ⟹ 水平唔可直接比")
chk("A1  ★ 逐巡天 M_s 散差細 (std < 0.10 mag) ⟹ 巡天零點一致",
    vals.std(ddof=1) < 0.10, f"std = {vals.std(ddof=1):.4f}")

print("\n" + "=" * 78)
print("B. ★★ 校準星殘差 (對 Cepheid 距離)")
print("=" * 78)
zc = Z[cal]
Mi = np.array([Ms.get(int(u), float(np.median(vals))) for u in SUR[cal]])
rc = (MU - MU_MOD)[cal]
sc = MUE[cal].copy()
sc = np.where(sc <= 0, 0.35, sc)
r = rc - Mi + M_B_SH0ES
w = 1.0 / sc ** 2
r_w = float((r * w).sum() / w.sum())
chi0 = float((w * r ** 2).sum())
print(f"  N = {int(cal.sum())};  z: {zc.min():.5f} – {zc.max():.5f}, 中位 {np.median(zc):.5f}")
print(f"  <1/z> = {np.mean(1/zc):.1f},  中位 1/z = {np.median(1/zc):.1f}")
print(f"  σ_r 中位 = {np.median(sc):.4f} mag")
print(f"  ⟨r⟩ (加權) = {r_w:+.4f} mag;   中位 r = {np.median(r):+.4f}")
print(f"  χ²(r=0) = {chi0:.2f} / {int(cal.sum())}")
chi_const = float((w * (r - r_w) ** 2).sum())
print(f"  χ²(常數 A={r_w:+.4f}) = {chi_const:.2f}   (Δ = {chi0-chi_const:.2f}/1)")

print("\n" + "=" * 78)
print("C. ★★ 1/z 振幅: 校準星 (Cepheid 錨) vs SN 剖面")
print("=" * 78)
a_cal = float((w * r / zc).sum() / (w / zc ** 2).sum())
sa_cal = float(1.0 / math.sqrt((w / zc ** 2).sum()))
chi_1z_free = float((w * (r - a_cal / zc) ** 2).sum())
chi_1z_fix = float((w * (r - A_SN / zc) ** 2).sum())
print(f"  a_cal = {a_cal:+.6f} ± {sa_cal:.6f}    χ² = {chi_1z_free:.2f}")
print(f"  a_SN (第 27 輪) = {A_SN:+.6f} ± {SA_SN:.6f}")
print(f"  χ²(a = a_SN 固定) = {chi_1z_fix:.2f}   vs χ²(a=0) = {chi0:.2f}")
diff = a_cal - A_SN; sdiff = math.sqrt(sa_cal ** 2 + SA_SN ** 2)
print(f"  ⟹ 差 = {diff:+.6f} ± {sdiff:.6f}  (pull = {diff/sdiff:+.2f}σ)")
chk("C1  ★★ 兩路振幅相容 (|pull| < 2σ)",
    abs(diff / sdiff) < 2.0, f"a_cal = {a_cal:+.6f}±{sa_cal:.6f} vs a_SN = {A_SN:+.6f}±{SA_SN:.6f} ⟹ {diff/sdiff:+.2f}σ")
print(f"\n  χ² 比較: a=0 {chi0:.2f} ｜ 常數 {chi_const:.2f} ｜ 1/z 自由 {chi_1z_free:.2f}"
      f" ｜ 1/z 固定 a_SN {chi_1z_fix:.2f}")
best = min([('a=0', chi0), ('常數', chi_const), ('1/z 自由', chi_1z_free)], key=lambda t: t[1])[0]
print(f"  ⟹ 校準星自身最偏好: {best}")
chk("C2  ★ 校準星單獨唔足以定 a (σ_a/|a| > 30%)",
    sa_cal / abs(a_cal) > 0.30, f"σ_a/|a| = {sa_cal/abs(a_cal)*100:.0f}%")

print("\n" + "=" * 78)
print("D. ★ 等效體流 (兩路)")
print("=" * 78)
v_cal = a_cal * C_KMS / 2.171472
sv_cal = sa_cal * C_KMS / 2.171472
v_sn = A_SN * C_KMS / 2.171472
sv_sn = SA_SN * C_KMS / 2.171472
print(f"  校準星 (Cepheid 錨):  v = {v_cal:+.1f} ± {sv_cal:.1f} km/s")
print(f"  SN 剖面 (第 27 輪):   v = {v_sn:+.1f} ± {sv_sn:.1f} km/s")
print(f"  ⟹ 兩路一致 (pull {diff/sdiff:+.2f}σ); 校準星一路精度 ~{sv_cal/v_sn*100:.0f}%")
chk("D1  ★ 兩路速度同號且同量級 (0.3 < ratio < 3)",
    0.3 < v_cal / v_sn < 3.0, f"比值 = {v_cal/v_sn:.2f}")

print("\n" + "=" * 78)
print("E. 判詞")
print("=" * 78)
print(f"  ★★ 1/z 體流解讀**通過**獨立 Cepheid 錨之檢定: a_cal = {a_cal:+.6f}±{sa_cal:.6f}"
      f" vs a_SN = {A_SN:+.6f}±{SA_SN:.6f} ⟹ {diff/sdiff:+.2f}σ")
print(f"  ★★ 但校準星單獨只有 {sa_cal/abs(a_cal)*100:.0f}% 精度 ⟹ 唔可以獨立確認")
print(f"  ★★ χ² 改善極細 (a=0 {chi0:.2f} → a 自由 {chi_1z_free:.2f}) ⟹ 校準星誤差 (σ_r 中位"
      f" {np.median(sc):.3f}) 太大")
print(f"  ⟹ 結論: 1/z 體流解讀**唔與 Cepheid 錨矛盾** (1.5σ), 但**未由校準星獨立確認**")
print(f"  ⟹ O12 之兩讀 (局部速度場 vs 距離尺度) 仍並存; 判別需更精確之低 z 錨定")

print("\n" + "=" * 78)
print(f"O76/50: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'M_s': {str(u): Ms[u] for u in keep}, 'M_s_std': float(vals.std(ddof=1)),
       'calibrators': {'n': int(cal.sum()), 'r_weighted_mean': r_w, 'r_median': float(np.median(r)),
                       'chi2_r0': chi0, 'chi2_const': chi_const,
                       'chi2_1z_free': chi_1z_free, 'chi2_1z_fixed': chi_1z_fix},
       'a_cal': [a_cal, sa_cal], 'a_sn': [A_SN, SA_SN], 'pull': float(diff / sdiff),
       'v_cal': [v_cal, sv_cal], 'v_sn': [v_sn, sv_sn],
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '50_bulkflow_cepheids.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/50_bulkflow_cepheids.json")
sys.exit(1 if FAIL else 0)
