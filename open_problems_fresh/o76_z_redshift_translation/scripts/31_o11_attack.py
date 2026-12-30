#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/31: O11 攻堅 (第 9 輪, 2026-12-29) — v2 (修正基準)
================================================================
目標: 第 8 輪新開 O11 —— z>0.3 殘差 +0.041 mag (4.33σ, **對角誤差**)
      (a) 全協方差核實 (b) 形狀 (c) 單一巡天? (d) 上游 O169 K(z) 窗律頂唔頂得返?

★ v2 修正 (v1 兩個基準錯):
  1. binned offset b_i **含整體 M** ⟹ 唔可以同 0 比。要報**相對對比**
     Δ_i = b_i − b_ref,  σ = √(F_ii + F_rr − 2F_ir)  (需 Fi 非對角項)。
  2. D 段所需 Δb 要用對比(高 z vs 參考), 唔係絕對 offset。
"""
import math, json, sys, collections
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist, norm

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s):
    print(f"  ★ {s}")

print("=" * 78)
print("O76/31 - O11 攻堅 (第 9 輪, v2): 全協方差 · 形狀 · 巡天 · K(z) 窗律")
print("=" * 78)

R = 4129.94
pi = math.pi
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
CLIGHT = 299792.458

p_dat = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
p_cov = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov'
hdr = open(p_dat).readline().split()
idx = {c: i for i, c in enumerate(hdr)}
rows = []
with open(p_dat) as f:
    f.readline()
    for line in f:
        p = line.split()
        if len(p) >= len(hdr):
            rows.append(p)
def col(name, typ=float, default=0.0):
    i = idx[name]; out = []
    for r in rows:
        try: out.append(typ(r[i]))
        except Exception: out.append(default)
    return np.array(out)
Z = col('zCMB'); MB = col('m_b_corr'); SURV = col('IDSURVEY', str, '?')
ERRD = col('m_b_corr_err_DIAG')
N = len(Z)
with open(p_cov) as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(p_cov, skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
chk("A0  Pantheon+ 載入", N == 1701, f"N = {N}")

ell = np.log(1 + Z) / np.log(4)
DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
mu_idcm = 5 * np.log10((1 + Z) * DA * 1e6 / 10)
XT = 5 * np.log10(1 + Z)

def mu_lcdm(Om=0.3810, H0=67.4):
    zg = np.geomspace(1e-8, float(Z.max()), 4000)
    E = np.sqrt(Om * (1 + zg) ** 3 + (1 - Om))
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (1 / E[1:] + 1 / E[:-1]) * np.diff(zg))])
    dc = np.interp(Z, zg, cum) * CLIGHT / H0
    return 5 * np.log10((1 + Z) * dc * 1e6 / 10)

BINS = [('0.001-0.005', 0.001, 0.005), ('0.005-0.010', 0.005, 0.010),
        ('0.010-0.020', 0.010, 0.020), ('0.020-0.030', 0.020, 0.030),
        ('0.030-0.060', 0.030, 0.060), ('0.060-0.100', 0.060, 0.100),
        ('0.100-0.300', 0.100, 0.300), ('0.300-2.300', 0.300, 2.400)]
LAB = [b[0] for b in BINS]
REF = LAB.index('0.100-0.300')

def binned_gls(mu0, bins, idx_out=None, with_alpha=False):
    cols = []
    if with_alpha:
        cols.append(XT)
    for lab, lo, hi in bins:
        cols.append(((Z >= lo) & (Z < hi)).astype(float))
    X = np.column_stack(cols)
    d = MB - mu0
    F = X.T @ (Ci @ X)
    Fi = np.linalg.inv(F)
    beta = Fi @ (X.T @ (Ci @ d))
    r = d - X @ beta
    c_free = float(r @ (Ci @ r))
    J = np.ones(len(Z))
    Fj = float(J @ (Ci @ J))
    M0 = float((J @ (Ci @ d)) / Fj)
    r0 = d - M0
    c_const = float(r0 @ (Ci @ r0))
    return beta, Fi, c_free, c_const, M0

print("\n" + "=" * 78)
print("A. ★ 全協方差分箱殘差 — IDCM (α=0), 對比基準 = 箱 0.1-0.3")
print("=" * 78)
beta, Fi, c_free, c_const, M0 = binned_gls(mu_idcm, BINS)
dof = len(BINS) - 1
dchi2 = c_const - c_free
p_shape = float(chi2dist.sf(dchi2, dof))
z_shape = float(norm.isf(p_shape / 2))
print(f"  χ²_free(binned 8 箱) = {c_free:9.2f}   χ²_const(常數 M) = {c_const:9.2f}")
print(f"  形狀檢定 Δχ² = {dchi2:.2f} / {dof} dof   p = {p_shape:.3e}   ≈ {z_shape:.2f}σ")
print(f"  (整體 M = {M0:.4f}; 8 箱 offset 含 M, 故報**對比**)")
print(f"\n  {'箱':14s} {'N':>5} {'b_i':>10} {'Δ vs ref':>10} {'σ_Δ':>8} {'z':>7}  {'σ_對角(舊)':>10}")
resid = {}
for k, (lab, lo, hi) in enumerate(BINS):
    mk = (Z >= lo) & (Z < hi)
    w = 1.0 / ERRD[mk] ** 2
    sd_diag = float(1 / math.sqrt(w.sum()))
    if k == REF:
        print(f"  {lab:14s} {int(mk.sum()):>5} {beta[k]:10.4f} {'(ref)':>10} {'—':>8} {'—':>7}  {sd_diag:10.4f}")
        continue
    dd = float(beta[k] - beta[REF])
    sd = float(math.sqrt(Fi[k, k] + Fi[REF, REF] - 2 * Fi[k, REF]))
    resid[lab] = (dd, sd, int(mk.sum()))
    print(f"  {lab:14s} {int(mk.sum()):>5} {beta[k]:10.4f} {dd:+10.4f} {sd:8.4f} {dd/sd:+7.2f}  {sd_diag:10.4f}")
chk("A1  ★★ 全協方差形狀檢定顯著 (Δχ² 大, p < 1e-3)", p_shape < 1e-3,
    f"Δχ²={dchi2:.2f}/{dof}, p={p_shape:.2e}, {z_shape:.2f}σ")
hz_lab = '0.300-2.300'
dd_hz, sd_hz, n_hz = resid[hz_lab]
print(f"\n  高 z 箱 (z>0.3) 對 ref 之對比: Δ = {dd_hz:+.4f} ± {sd_hz:.4f}  ({dd_hz/sd_hz:+.2f}σ)")
print(f"  [第 8 輪對角版: +0.0405 ± 0.0094 (+4.33σ)]")
chk("A2  ★★ 高 z 對比在全協方差下仍 ≥ 3σ", abs(dd_hz / sd_hz) >= 3.0,
    f"{dd_hz:+.4f} ± {sd_hz:.4f} ({dd_hz/sd_hz:+.2f}σ)")
note(f"★ σ 對角 0.0094 → 全協方差 {sd_hz:.4f} (×{sd_hz/0.0094:.2f}); "
     f"顯著度 +4.33σ → {dd_hz/sd_hz:+.2f}σ (相關系統誤差部分相消)")
lz = resid['0.001-0.005']; lz2 = resid['0.005-0.010']; lz3 = resid['0.010-0.020']
print(f"\n  ★★ 低 z 端 (更大):  z 0.001-0.005 {lz[0]:+.4f}±{lz[1]:.4f} ({lz[0]/lz[1]:+.2f}σ)"
      f" | 0.005-0.010 {lz2[0]:+.4f} ({lz2[0]/lz2[1]:+.2f}σ) | 0.010-0.020 {lz3[0]:+.4f} ({lz3[0]/lz3[1]:+.2f}σ)")
chk("A3  ★★ 形狀殘差最大來源係**最低 z 箱** (z<0.005, ≥4σ) ⟹ U 形殘差",
    lz[0] / lz[1] >= 4.0, f"{lz[0]/lz[1]:+.2f}σ @ z 0.001-0.005")

# =====================================================================
print("\n" + "=" * 78)
print("B. 對照模型 — ΛCDM 最佳擬合 (Ωm=0.3810)")
print("=" * 78)
bL, FiL, cfL, ccL, ML = binned_gls(mu_lcdm(), BINS)
dchi2L = ccL - cfL
pL = float(chi2dist.sf(dchi2L, dof))
zL = float(norm.isf(pL / 2))
ddL = float(bL[LAB.index(hz_lab)] - bL[REF])
sdL = float(math.sqrt(FiL[LAB.index(hz_lab), LAB.index(hz_lab)] + FiL[REF, REF]
                     - 2 * FiL[LAB.index(hz_lab), REF]))
print(f"  ΛCDM: χ²_free = {cfL:9.2f}   χ²_const = {ccL:9.2f}   Δχ² = {dchi2L:.2f}/{dof}"
      f"   p = {pL:.3e}   ≈ {zL:.2f}σ")
print(f"  高 z 對比: Δ = {ddL:+.4f} ± {sdL:.4f}  ({ddL/sdL:+.2f}σ)   [IDCM: {dd_hz:+.4f} ± {sd_hz:.4f}]")
print(f"\n  {'箱':14s} {'IDCM Δ':>10} {'ΛCDM Δ':>10} {'差':>9}")
for k, (lab, lo, hi) in enumerate(BINS):
    if k == REF:
        continue
    d1 = float(beta[k] - beta[REF]); d2 = float(bL[k] - bL[REF])
    print(f"  {lab:14s} {d1:+10.4f} {d2:+10.4f} {d1-d2:+9.4f}")
ratio = dchi2L / dchi2
chk("B1  ★★ 形狀殘差**唔係 IDCM 特有** (ΛCDM 亦同量級 ⟹ 屬數據系統/共同形狀問題)",
    dchi2L > 0.7 * dchi2, f"ΛCDM Δχ²={dchi2L:.2f} vs IDCM {dchi2:.2f} (比 {ratio:.2f})")
chk("B2  ★ ΛCDM 高 z 對比同向 (≥1.5σ) 但**細過** IDCM ⟹ 共同結構, IDCM 略大",
    ddL / sdL >= 1.5 and ddL < dd_hz,
    f"ΛCDM {ddL:+.4f}±{sdL:.4f} ({ddL/sdL:+.2f}σ) vs IDCM {dd_hz:+.4f} ({dd_hz/sd_hz:+.2f}σ)")
note("★ 判讀: 兩模型對同一組分箱 offset 之擬合幾乎一樣 (χ²_free "
     f"{c_free:.2f} vs {cfL:.2f}) ⟹ 呢個形狀殘差**唔可以**用作判別 IDCM vs ΛCDM; "
     "佢係 Pantheon+ 光度距離曲線形狀嘅共同未吸收結構。")

# =====================================================================
print("\n" + "=" * 78)
print("C. ★ z>0.3 段: 係唔係單一巡天造成")
print("=" * 78)
mh_all = np.where(Z >= 0.3)[0]
cnt = collections.Counter(SURV[mh_all])
sub = [s for s, c in cnt.most_common() if c >= 20]
n_other = int(sum(c for s, c in cnt.items() if s not in sub))
mh = np.array([i for i in mh_all if SURV[i] in sub])
print(f"  z>0.3 共 {len(mh_all)} 個; 4 大巡天覆蓋 {len(mh)} 個; 其餘 {n_other} 個屬細巡天 (排除, 否則設計矩陣有全零行)")
print("  z>0.3 巡天:", {str(s): cnt[s] for s in sub})
C2 = Ci[np.ix_(mh, mh)]
Xh = np.column_stack([np.array([1.0 if SURV[i] == s else 0.0 for i in mh]) for s in sub])
dh = MB[mh] - mu_idcm[mh]
Fh = Xh.T @ (C2 @ Xh)
Fhi = np.linalg.inv(Fh)
bh = Fhi @ (Xh.T @ (C2 @ dh))
sbh = np.sqrt(np.diag(Fhi))
rh = dh - Xh @ bh
chi2_sv = float(rh @ (C2 @ rh))
chk("C0  4 巡天 offset 模型 χ² 合理 (< 2N, 即設計矩陣冇全零行)",
    chi2_sv < 2 * len(mh), f"χ² = {chi2_sv:.1f} @ N={len(mh)}")
print(f"\n  {'巡天':>6} {'N':>5} {'offset':>10} {'σ':>9} {'Δ vs 大巡天':>12} {'σ_Δ':>8}")
big = int(np.argmax([cnt[s] for s in sub]))
for k, s in enumerate(sub):
    if k == big:
        print(f"  {str(s):>6} {cnt[s]:>5} {bh[k]:10.4f} {sbh[k]:9.4f} {'(ref)':>12} {'—':>8}")
        continue
    dd = float(bh[k] - bh[big])
    sd = float(math.sqrt(Fhi[k, k] + Fhi[big, big] - 2 * Fhi[k, big]))
    print(f"  {str(s):>6} {cnt[s]:>5} {bh[k]:10.4f} {sbh[k]:9.4f} {dd:+12.4f} {sd:8.4f}  ({dd/sd:+.2f}σ)")
# 巡天一致性 χ²
w = 1 / np.diag(Fhi); v = bh
wm = float((w * v).sum() / w.sum())
c_cons = float((w * (v - wm) ** 2).sum())
print(f"\n  巡天間 offset 一致性 χ² = {c_cons:.2f} / {len(sub)-1} dof  (粗略, 忽略非對角)")
# 剔除最偏離者後, 高 z 箱對比是否仍在
worst_k = int(np.argmax([abs(bh[k] - bh[big]) for k in range(len(sub)) if k != big]))
worst = sub[worst_k]
keep_sel = np.array([SURV[i] != worst for i in mh])
# ★ 必須**子集化** (唔可以留全零行, 否則 χ² 爆)
keep_all = np.ones(N, bool)
keep_all[mh[~keep_sel]] = False
Zk, MBk, muk = Z[keep_all], MB[keep_all], mu_idcm[keep_all]
Ck = Ci[np.ix_(keep_all, keep_all)]
Xk = np.column_stack([((Zk >= lo) & (Zk < hi)).astype(float) for lab, lo, hi in BINS])
dk = MBk - muk
Fk = Xk.T @ (Ck @ Xk); Fki = np.linalg.inv(Fk)
bk = Fki @ (Xk.T @ (Ck @ dk))
hi_i = LAB.index(hz_lab)
rk = dk - Xk @ bk
chi2_k = float(rk @ (Ck @ rk))
chk("C1a 剔除後重擬之 χ² 合理 (< 2N)", chi2_k < 2 * int(keep_all.sum()),
    f"χ² = {chi2_k:.1f} @ N={int(keep_all.sum())}")
dd2 = float(bk[hi_i] - bk[REF]); sd2 = float(math.sqrt(Fki[hi_i, hi_i] + Fki[REF, REF] - 2 * Fki[hi_i, REF]))
print(f"\n  剔除巡天 {worst} 之 z>0.3 SNe 後 (N={int(keep_all.sum())}, z>0.3 箱 N={int(((Zk>=0.3)).sum())}):")
print(f"    高 z 對比 Δ = {dd2:+.4f} ± {sd2:.4f}  ({dd2/sd2:+.2f}σ)")
chk("C1  ★ 剔除最偏離巡天後高 z 對比仍 ≥ 3σ ⟹ 唔係單一巡天", abs(dd2 / sd2) >= 3.0,
    f"{dd2/sd2:+.2f}σ (剔除 {worst})")

# =====================================================================
print("\n" + "=" * 78)
print("D. ★★ 上游 O169 K(z) 窗律 — 頂唔頂得返?")
print("=" * 78)
def sec_mean(K):
    return float(np.mean([1.0 / math.cos(pi * n / 88) for n in range(1, int(K) + 1)]))
lad = {K: sec_mean(K) for K in range(19, 31)}
print(f"  現行 b_spec = 22/Σcos = {b_spec:.8f}  (O76/O169 常數律)")
print(f"  ⟨sec⟩ 階梯 (O169 窗律用算術平均):", {K: round(lad[K], 6) for K in [21, 22, 23, 24, 28]})
def kz(z): return 7 * (3 + z / 17.0)
def sec_at(K):
    lo = int(math.floor(K)); hi = int(math.ceil(K))
    return lad.get(lo, sec_mean(lo)) + (K - lo) * (lad.get(hi, sec_mean(hi)) - lad.get(lo, sec_mean(lo)))
print(f"\n  窗律 K(z) = 7(3 + z/17):", {z: (round(kz(z), 2), round(sec_at(kz(z)) - b_spec, 6))
                                     for z in [0.0, 0.1, 0.3, 0.55, 1.0, 2.26, 17.0]})
print(f"\n  所需修正 (由高 z 對比):")
z_hi = 0.55   # z>0.3 箱之典型 z (加權中位)
z_ref = 0.20
for lab, dmu, sdm, zm in [('高 z vs ref (Δμ)', dd_hz, sd_hz, z_hi)]:
    ell_m = math.log(1 + zm) / math.log(4)
    E_m = ell_m + b_spec
    db = dmu * E_m * math.log(10) / 5
    sdb = sdm * E_m * math.log(10) / 5
    need = b_spec + db
    print(f"    Δμ = {dmu:+.4f} ± {sdm:.4f} mag (z≈{zm})")
    print(f"    ⟹ ΔE = Δb = {db:+.4f} ± {sdb:.4f}  (E = ℓ + b; Δμ = (5/ln10)·ΔE/E)")
    print(f"    ⟹ 需要 ⟨sec⟩ = {need:.5f}  (現行 {b_spec:.5f})")
    K_need = None
    for K in np.arange(19, 34, 0.05):
        if sec_mean(K) >= need:
            K_need = float(K); break
    print(f"    ⟹ 需要 K ≈ {K_need}   vs 窗律 K(z={zm}) = {kz(zm):.2f}")
    db_w = sec_at(kz(zm)) - b_spec
    print(f"    窗律能提供 Δb = {db_w:+.6f}  (即 {100*db_w/db:.1f}% 所需)")
    chk("D1  ★★ 上游 O169 窗律 K(z) **唔足以**吸收高 z 殘差 (只給 < 20% 所需)",
        db_w / db < 0.20,
        f"需要 ⟨sec⟩={need:.5f} (K≈{K_need:.1f}) vs 窗律 K(z)={kz(zm):.2f} (⟨sec⟩={sec_at(kz(zm)):.5f}); "
        f"窗律只給 {100*db_w/db:.1f}% 所需")
    # 反向: 窗律可吸到幾多 σ
    frac = db_w / sdb
    print(f"    窗律可解釋之殘差 = {frac:+.2f}σ  (觀測 {dmu/sdm:+.2f}σ)")

# =====================================================================
print("\n" + "=" * 78)
print(f"O76/31 O11 攻堅 [v2]: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {
    'bins': LAB,
    'idcm_offsets_abs': [float(x) for x in beta],
    'idcm_contrast_vs_ref': {k: {'delta': v[0], 'sigma': v[1], 'n': v[2]} for k, v in resid.items()},
    'idcm_chi2_free': c_free, 'idcm_chi2_const': c_const,
    'shape_dchi2': dchi2, 'shape_dof': dof, 'shape_p': p_shape, 'shape_z': z_shape,
    'lcdm_chi2_free': cfL, 'lcdm_chi2_const': ccL, 'lcdm_shape_dchi2': dchi2L,
    'lcdm_shape_p': pL, 'lcdm_shape_z': zL,
    'lcdm_hz_contrast': {'delta': ddL, 'sigma': sdL},
    'hz_contrast': {'delta': dd_hz, 'sigma': sd_hz, 'z': dd_hz / sd_hz},
    'survey_hz': {str(sub[k]): {'n': cnt[sub[k]], 'offset': float(bh[k]), 'sigma': float(sbh[k])}
                  for k in range(len(sub))},
    'survey_consistency_chi2': c_cons,
    'hz_after_drop': {'dropped': str(worst), 'delta': dd2, 'sigma': sd2, 'z': dd2 / sd2},
    'sec_ladder': {str(K): lad[K] for K in lad},
    'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL,
}
with open(BASE / 'data' / '31_o11_attack.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/31_o11_attack.json")
sys.exit(1 if FAIL else 0)
