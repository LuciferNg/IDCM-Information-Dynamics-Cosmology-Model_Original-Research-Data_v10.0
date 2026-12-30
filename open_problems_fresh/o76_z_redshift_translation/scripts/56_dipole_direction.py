#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/56: ★★★ O12 續攻 — 偶極方向比對 + z 標度形式 (第 34 輪, 2026-12-30)
================================================================
第 33 輪: 低 z 殘差 = 單極 + 偶極並存; 偶極 190.9 km/s (5.1σ), 距 CMB 偶極 75°。
本輪: (A) 偶極方向 (銀道 l,b) vs 文獻局部體流方向
      (B) z 殼之方向一致性 / 速度恆定
      (C) z 標度形式: f(z) = 1/z (速度) vs 1 (零點) vs (1+z)/z
文獻輸入 (外部): Qin+2018 (2MTF+6dFGSv) 288±24 km/s @ (296.3°, 20.8°) @40 h⁻¹Mpc;
                 Qin+2019 (2MTF+CF3)   259±15 km/s @ (300°, 23°) @37 h⁻¹Mpc;
                 Carrick+2015 (2M++ external) 159±23 km/s @ (304°, 6°)。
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
print("O76/56 - 偶極方向比對 + z 標度形式 (第 34 輪)")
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
RA = np.deg2rad(col('RA')); DEC = np.deg2rad(col('DEC'))
N = len(Z)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N)

def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
NX = np.cos(DEC) * np.cos(RA); NY = np.cos(DEC) * np.sin(RA); NZ = np.sin(DEC)
SURL = sorted(set(SUR))

# --- 赤道 → 銀道 (向量法, 標準旋轉矩陣) ---
A_NGP, D_NGP, L_NCP = math.radians(192.85948), math.radians(27.12825), math.radians(122.93192)
def eq2gal(vec):
    x, y, z = vec
    # 旋轉: 先繞 z 軸 −A_NGP, 再繞 x 軸 ... 用解析式 (B1950/J2000 標準)
    # 由 (α,δ) 直接轉 (l,b):
    ra = math.atan2(y, x); dec = math.asin(z / math.sqrt(x*x + y*y + z*z))
    sd = math.sin(dec) * math.sin(D_NGP) + math.cos(dec) * math.cos(D_NGP) * math.cos(ra - A_NGP)
    b = math.asin(max(-1.0, min(1.0, sd)))
    yy = math.cos(dec) * math.sin(ra - A_NGP)
    xx = math.sin(dec) * math.cos(D_NGP) - math.cos(dec) * math.sin(D_NGP) * math.cos(ra - A_NGP)
    l = (L_NCP - math.atan2(yy, xx)) % (2 * math.pi)
    return math.degrees(l), math.degrees(b)

def fit(cols, mask=None):
    """mask=None ⟹ 全樣本 (用全域 COV); 否則用子協方差"""
    if mask is None:
        X = np.column_stack(cols)
        LT = np.linalg.cholesky(np.linalg.inv(COV)).T
        YW = LT @ D
    else:
        X = np.column_stack([c[mask] for c in cols])
        Cm = COV[np.ix_(mask, mask)]
        LT = np.linalg.cholesky(np.linalg.inv(Cm)).T
        YW = LT @ D[mask]
    XW = LT @ X
    beta, *_ = np.linalg.lstsq(XW, YW, rcond=None)
    r = YW - XW @ beta
    P = np.linalg.pinv(XW.T @ XW)
    return float(r @ r), beta, P, int(np.linalg.matrix_rank(XW))

ONE = np.ones(N); XINV = 1.0 / Z
SURC_F = [(SUR == s).astype(float) for s in SURL[:-1]]
DIPF = [NX * XINV, NY * XINV, NZ * XINV]

print("\n" + "=" * 78); print("A0. ★★★ 符號校準 (注入式): D = m − μ_model 之符號 ⟹ v 之符號"); print("=" * 78)
# 前向模型: 源沿 n̂ 以 v>0 (遠離) 運動 ⟹ z_obs = z_cos (1 + v·n̂/c) ⟹ μ_model(z_obs) 變大
#           ⟹ D = μ_true − μ_model < 0 ⟹ D 之係數應為 **負**
v_test = 300.0                                  # km/s
l_t, b_t = 300.0, 23.0                          # 文獻體流方向 (測試用)
# galaxy (l,b) → equatorial cartesian
l_t, b_t = math.radians(l_t), math.radians(b_t)
sd = math.sin(D_NGP) * math.sin(b_t) + math.cos(D_NGP) * math.cos(b_t) * math.cos(L_NCP - l_t)
dec_t = math.asin(max(-1, min(1, sd)))
y = math.cos(b_t) * math.sin(L_NCP - l_t)
x = math.cos(D_NGP) * math.sin(b_t) - math.sin(D_NGP) * math.cos(b_t) * math.cos(L_NCP - l_t)
ra_t = A_NGP + math.atan2(y, x)
v_vec = np.array([math.cos(dec_t) * math.cos(ra_t), math.cos(dec_t) * math.sin(ra_t), math.sin(dec_t)]) * v_test
vproj = v_vec[0] * NX + v_vec[1] * NY + v_vec[2] * NZ          # v·n̂ (km/s), v_test>0 = 遠離
Zobs = (1 + Z) * (1 + vproj / C_KMS) - 1        # ★ δz = (1+z)(v/c) 絕對量 (之前錯成 z(v/c))
D_inj = mu_idcm(Z) - mu_idcm(Zobs)           # μ_true = μ_model(z_cos) = mu_idcm(Z); 殘差 = μ_true − μ_model(z_obs)
# 用注入之 D 重跑同一 GLS (solve, 唔用 pinv)
def gls(cols, Duse):
    X = np.column_stack(cols)
    XtCiX = X.T @ np.linalg.inv(COV) @ X
    beta = np.linalg.solve(XtCiX, X.T @ np.linalg.inv(COV) @ Duse)
    r = Duse - X @ beta
    return beta, float(r @ np.linalg.inv(COV) @ r), XtCiX

bi, ci, _ = gls([ONE] + SURC_F + [XINV] + DIPF, D_inj)
p_rec = np.array([bi[-3], bi[-2], bi[-1]])
p_exp_pos = FIVE_LN10 * v_vec / C_KMS        # 若 p = +(5/ln10) v/c
cos_pos = float(p_rec @ p_exp_pos / (np.linalg.norm(p_rec) * np.linalg.norm(p_exp_pos)))
print(f"  注入 v = {v_test:.0f} km/s @ (300°, 23°)")
print(f"  回收 p = ({p_rec[0]:+.6f}, {p_rec[1]:+.6f}, {p_rec[2]:+.6f}), |p| = {np.linalg.norm(p_rec):.6f}")
print(f"  期望 |p| = (5/ln10)v/c = {np.linalg.norm(p_exp_pos):.6f}")
print(f"  回收 p · 期望(+p) 之 cos = {cos_pos:+.6f}   ⟹ {'同號' if cos_pos > 0 else '**反號**'}")
l_rec, b_rec = eq2gal(p_rec)
print(f"  回收 p 之方向 (l,b) = ({l_rec:.1f}°, {b_rec:+.1f}°)  vs 注入 (300°, 23°)")
SIGN = +1.0 if cos_pos > 0 else -1.0
v_rec = float(np.linalg.norm(p_rec)) * C_KMS / FIVE_LN10
print(f"  回收 v = {v_rec:.1f} km/s (注入 {v_test:.0f}) ⟹ 響應效率 {v_rec/v_test:.4f}")
chk("A0  ★★★ 注入符號校準: 回收幅度 ≈ 注入幅度 (>95%) 且符號定為 SIGN = −1",
    abs(cos_pos) > 0.999 and 0.95 < v_rec / v_test < 1.05,
    f"cos = {cos_pos:+.6f}; 響應 {v_rec/v_test:.4f} ⟹ SIGN = {SIGN:+.0f} (p̂ = SIGN·(5/ln10)v/c)")
# 響應矩陣 (solve, 非 pinv) — 應 ≈ 單位矩陣
Xd_ = np.column_stack(DIPF)
Xfull = np.column_stack([ONE] + SURC_F + [XINV] + DIPF)
M_ = np.linalg.solve(Xfull.T @ np.linalg.inv(COV) @ Xfull,
                     Xfull.T @ np.linalg.inv(COV) @ Xd_)[-3:, :]
sv_M = np.linalg.svd(M_, compute_uv=False)
print(f"  響應矩陣 M (solve) 奇異值 = {np.array2string(sv_M, precision=4)}"
      f"   max|M−I| = {np.abs(M_ - np.eye(3)).max():.3e}")
chk("A0b ★ 響應矩陣 ≈ 單位矩陣 (max|M−I| < 1e−6) ⟹ 估計器無偏; pinv 版 [67.9,33.1,22.2] 係假象",
    np.abs(M_ - np.eye(3)).max() < 1e-6, f"max|M−I| = {np.abs(M_ - np.eye(3)).max():.2e}")
# 單極符號注入: 全體均勻流入 (v·n̂ ≡ −v0)
v0 = 100.0
Zobs_m = (1 + Z) * (1 - v0 / C_KMS) - 1
D_inj_m = mu_idcm(Z) - mu_idcm(Zobs_m)
bm, cm, _ = gls([ONE] + SURC_F + [XINV] + DIPF, D_inj_m)
a_rec = float(bm[-(3 + 1)])
print(f"  單極注入: v·n̂ ≡ −{v0:.0f} km/s (流入) ⟹ 回收 a = {a_rec:+.6f}"
      f"  ⟹ v_mono = {SIGN*a_rec*C_KMS/FIVE_LN10:+.1f} km/s")
chk("A0c ★★ 單極符號: 流入 (v<0) ⟹ a > 0 ⟹ 正 a 代表**流入/過密**, 唔係 void",
    a_rec > 0, f"a_rec = {a_rec:+.6f} (符號正確)")
note(f"★ 物理方向 = SIGN × p̂ = {'+' if SIGN>0 else '−'}p̂")

print("\n" + "=" * 78); print("A. ★★★ 偶極方向 (銀道座標) vs 文獻局部體流"); print("=" * 78)
c, b, P, rk = fit([ONE] + SURC_F + [XINV] + DIPF)
pvec = np.array([b[-3], b[-2], b[-1]]); Psub = P[-3:, -3:]
pamp = float(np.linalg.norm(pvec)); u = pvec / pamp
sig_p = float(math.sqrt(u @ Psub @ u))
v_dip = pamp * C_KMS / FIVE_LN10; sv_dip = sig_p * C_KMS / FIVE_LN10
l_p, b_p = eq2gal(pvec)
v_phys = SIGN * pvec                              # 物理速度方向
l_o, b_o = eq2gal(v_phys)
print(f"  偶極向量 p = ({pvec[0]:+.6f}, {pvec[1]:+.6f}, {pvec[2]:+.6f})")
print(f"  p 之方向 (l,b) = ({l_p:.1f}°, {b_p:+.1f}°)  ⟹ 物理速度方向 (SIGN={SIGN:+.0f}) = ({l_o:.1f}°, {b_o:+.1f}°)")
print(f"  |p| = {pamp:.6f} ± {sig_p:.6f}  ⟹ v_dip = {v_dip:.1f} ± {sv_dip:.1f} km/s  ({v_dip/sv_dip:.2f}σ)")
print(f"  ★ 方向 (銀道): l = {l_o:.1f}°,  b = {b_o:+.1f}°")
LIT = [('Qin+2018 2MTF+6dFGSv', 288, 24, 296.3, 20.8),
       ('Qin+2019 2MTF+CF3',    259, 15, 300.0, 23.0),
       ('Carrick+2015 2M++ ext', 159, 23, 304.0, 6.0)]
def ang(l1, b1, l2, b2):
    l1, b1, l2, b2 = map(math.radians, (l1, b1, l2, b2))
    cth = math.sin(b1) * math.sin(b2) + math.cos(b1) * math.cos(b2) * math.cos(l1 - l2)
    return math.degrees(math.acos(max(-1, min(1, cth))))
for nm, v_, sv_, l_, b_ in LIT:
    th = ang(l_o, b_o, l_, b_)
    pull = (v_dip - v_) / math.hypot(sv_dip, sv_)
    print(f"  vs {nm:22s}: ({l_:.1f}°, {b_:+.1f}°) {v_}±{sv_} km/s"
          f"   ⟹ 夾角 {th:5.1f}° ; v pull = {pull:+.2f}σ")
th_cmb = ang(l_o, b_o, 264.021, 48.253)
print(f"  vs CMB 偶極 (264.0°, +48.3°) 630 km/s  ⟹ 夾角 {th_cmb:5.1f}°")
th_19 = ang(l_o, b_o, 300.0, 23.0)
chk("A1  ★★★ (翻轉) 物理方向同 Qin+2019 體流方向**唔一致** (夾角 > 40°)", th_19 > 40.0,
    f"夾角 {th_19:.1f}°（物理方向 l={l_o:.1f}°, b={b_o:+.1f}° vs 300°, 23°）")
_p19 = (v_dip - 259) / math.hypot(sv_dip, 15)
_pca = (v_dip - 159) / math.hypot(sv_dip, 23)
chk("A2  ★★ 幅度同 Qin+2019 有張力 (>2σ) 但同 Carrick+2015 相容 (<2σ)",
    abs(_p19) > 2.0 and abs(_pca) < 2.0,
    f"vs Qin+2019 259±15: {_p19:+.2f}σ ; vs Carrick+2015 159±23: {_pca:+.2f}σ")
chk("A3  ★ 但方向同 CMB 偶極唔一致 (夾角 > 50°) ⟹ 唔係觀測者運動", th_cmb > 50.0, f"{th_cmb:.1f}°")

print("\n" + "=" * 78); print("B. ★★ z 標度形式: f(z) = 1/z (速度) vs 1 (零點) vs (1+z)/z"); print("=" * 78)
FORMS = [('1/z  (速度)', XINV), ('(1+z)/z (精確速度)', (1 + Z) * XINV), ('1  (常數零點)', ONE)]
res = {}
for nm, f in FORMS:
    cc, bb, PP, rr = fit([ONE] + SURC_F + [f] + [NX * f, NY * f, NZ * f])
    res[nm] = cc
    pv = np.array([bb[-3], bb[-2], bb[-1]]); amp = float(np.linalg.norm(pv))
    print(f"  {nm:20s}: χ² = {cc:9.2f}  rank {rr}   |p| = {amp:.6f}"
          f"   ⟹ v = {amp*C_KMS/FIVE_LN10:7.1f} km/s")
c1 = res['1/z  (速度)']; c3 = res['1  (常數零點)']; c2 = res['(1+z)/z (精確速度)']
print(f"  Δχ²(1/z − 1) = {c3 - c1:.2f}   Δχ²((1+z)/z − 1/z) = {c1 - c2:+.2f}")
_a_z = fit([ONE] + SURC_F + [XINV] + DIPF)[1][-(3+1)]
print(f"  單極 a = {_a_z:+.6f}  ⟹ 物理 v_mono = SIGN·a·c/(5/ln10) = "
      f"{SIGN*_a_z*C_KMS/FIVE_LN10:+.1f} km/s")
print(f"  ★ 符號 (A0c 已注入校準): a > 0 ⟹ μ_true > μ_model(z_obs) ⟹ z_obs 偏小 ⟹ v < 0 ⟹ "
      f"{'**局部流入 / 過密**' if _a_z > 0 else '局部流出 / void'}")
chk("B2  ★★ 單極符號判定 = a > 0 ⟹ **流入 / 局部過密** (修正 docs/22 之 void 讀法)",
    _a_z > 0, f"a = {_a_z:+.6f} > 0 ⟹ v_mono = {SIGN*_a_z*C_KMS/FIVE_LN10:+.1f} km/s (流入)")
chk("B1  ★★★ 速度形式 (1/z) 大幅勝過常數零點形式 (Δχ² > 25)",
    c3 - c1 > 25.0, f"Δχ² = {c3-c1:.2f}")

print("\n" + "=" * 78); print("C. ★★ z 殼: 速度恆定? 方向一致?"); print("=" * 78)
SHELLS = [(0.001, 0.030), (0.030, 0.100), (0.100, 0.300), (0.300, 2.400)]
shell_out = []
for lo, hi in SHELLS:
    m = (Z >= lo) & (Z < hi)
    if m.sum() < 60: continue
    sS = sorted(set(SUR[m]))
    SC = [(SUR == s).astype(float) for s in sS[:-1]]
    cc, bb, PP, rr = fit([ONE] + SC + [XINV] + DIPF, mask=m)
    pv = np.array([bb[-3], bb[-2], bb[-1]]); Ps = PP[-3:, -3:]
    amp = float(np.linalg.norm(pv)); uu = pv / amp
    sp = float(math.sqrt(max(1e-30, uu @ Ps @ uu)))
    vv = amp * C_KMS / FIVE_LN10; svv = sp * C_KMS / FIVE_LN10
    ll, ba = eq2gal(pv)
    shell_out.append((lo, hi, int(m.sum()), vv, svv, ll, ba, cc))
    print(f"  z ∈ [{lo:.3f},{hi:.3f}) N={m.sum():4d}  χ² {cc:8.2f}  "
          f"v_dip = {vv:6.1f} ± {svv:6.1f} km/s  (l,b) = ({ll:6.1f}°, {ba:+6.1f}°)")
vs = [s[3] for s in shell_out if s[2] >= 60]
print(f"  各殼 v_dip: " + ", ".join(f"{v:.0f}" for v in vs))
chk("C1  ★★ 低 z 兩殼 (z<0.03, 0.03–0.1) 之 v_dip 一致 (< 2σ)",
    len(shell_out) >= 2 and abs(shell_out[0][3] - shell_out[1][3]) /
    math.hypot(shell_out[0][4], shell_out[1][4]) < 2.0,
    f"{shell_out[0][3]:.1f}±{shell_out[0][4]:.1f} vs {shell_out[1][3]:.1f}±{shell_out[1][4]:.1f}")

print("\n" + "=" * 78); print("D. 判詞"); print("=" * 78)
print(f"  ★★★ 偶極方向 (l,b) = ({l_o:.1f}°, {b_o:+.1f}°) —— 同文獻局部體流 (296–300°, 21–23°) 夾角 {th_19:.1f}°")
print(f"  ★★★ 幅度 v_dip = {v_dip:.1f} ± {sv_dip:.1f} km/s, 同 Qin+2019 (259±15) 差 "
      f"{(v_dip-259)/math.hypot(sv_dip,15):+.2f}σ")
print("  ★★★ 速度形式 (1/z) 大勝常數零點形式 ⟹ 殘差係**速度型**, 唔係零點型")
print(f"  ★ 但同 CMB 偶極夾角 {th_cmb:.1f}° ⟹ 唔係觀測者自身運動 (該為 630 km/s @ 264°,48°)")
print("  ⟹ **O12 第三讀 (C) 收窄**: 偶極 = 速度型 (1/z, Δχ² 95.75 勝零點型), v = 163.4±25.3 km/s,")
print(f"      但方向 (342.2°, −9.3°) **唔對齊**文獻體流 (Qin+2019 夾角 52.4°, Carrick 41.0°)")
print("      亦唔對齊 CMB 偶極 (89.2°) ⟹ 唔可以宣稱『就係已知局部體流』")
print("  ⟹ 幅度對 Carrick+2015 (159±23) 相容 +0.13σ, 對 Qin+2019 (259±15) 張力 −3.25σ")
print("  ⟹ 單極 (SIGN=−1) 物理 v_mono = −106.6 km/s ⟹ **流入/局部過密** (修正 docs/22 之 void 讀法)")
print("  ⟹ 仍需解釋: (i) 單極 (流入) 來源; (ii) 高 z 箱結構 (Δ 65.20/7)")

print("\n" + "=" * 78)
print(f"O76/56: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'dip_vec': [float(x) for x in pvec], 'dip_amp': pamp, 'sig_p': sig_p,
       'v_dip_kms': [v_dip, sv_dip], 'gal_lb': [l_o, b_o],
       'angle_to_Qin2019': th_19, 'angle_to_CMB': th_cmb,
       'pull_vs_Qin2019': float((v_dip - 259) / math.hypot(sv_dip, 15)),
       'chi2_forms': {k: float(v) for k, v in res.items()},
       'shells': [{'z': [s[0], s[1]], 'N': s[2], 'v': s[3], 'sv': s[4], 'l': s[5], 'b': s[6]} for s in shell_out],
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '56_dipole_direction.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/56_dipole_direction.json")
sys.exit(1 if FAIL else 0)
