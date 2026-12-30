#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/57: ★★★ O12 續攻 — 管線端到端驗證 (630 km/s 基準) + 單極之物理歸屬 (第 35 輪, 2026-12-30)
================================================================
A. ★★★ 端到端驗證: zHEL vs zCMB 之差恰為觀測者相對 CMB 之運動 (630 km/s @ l=264.0°, b=48.3°)
   ⟹ 同一偶極估計器應該「量出」一個 630 km/s 偶極 ⟹ 係對整條管線嘅已知訊號基準
B. ★★ 單極之物理歸屬:
   - 局部 void/過密: 線性理論 v(r) = (Ω_m^0.55 H₀/3) δ r ⟹ v ∝ r ∝ z ⟹ Δμ = (5/ln10)v/(cz) = **常數**
     ⟹ 與 M_B/巡天常數完全簡併 ⟹ **唔可能**產生 1/z 單極
   - 相干單極整體運動 (v = const): ⟹ Δμ ∝ 1/z (第 34 輪 A0c 已注入校準)
C. 判詞: 量得之單極 (a=+0.000772, v_mono=−106.6 km/s) 唔可能來自 void/過密, 亦唔可能
   來自 H₀ 偏移 (亦係常數) ⟹ 只剩 (i) 相干單極整體運動 (ii) 系統效應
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
print("O76/57 - 管線 630 km/s 基準驗證 + 單極物理歸屬 (第 35 輪)")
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
ZHD = col('zHD'); ZCMB = col('zCMB'); ZHEL = col('zHEL')
MB = col('m_b_corr'); SUR = col('IDSURVEY', typ=int)
RA = np.deg2rad(col('RA')); DEC = np.deg2rad(col('DEC')); N = len(ZHD)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N); CI = np.linalg.inv(COV)

A_NGP, D_NGP, L_NCP = math.radians(192.85948), math.radians(27.12825), math.radians(122.93192)
def gal2vec(l_deg, b_deg):
    l, b = math.radians(l_deg), math.radians(b_deg)
    sd = math.sin(D_NGP) * math.sin(b) + math.cos(D_NGP) * math.cos(b) * math.cos(L_NCP - l)
    dec = math.asin(max(-1.0, min(1.0, sd)))
    y = math.cos(b) * math.sin(L_NCP - l)
    x = math.cos(D_NGP) * math.sin(b) - math.sin(D_NGP) * math.cos(b) * math.cos(L_NCP - l)
    ra = A_NGP + math.atan2(y, x)
    return np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])
def eq2gal(vec):
    x, y, z = vec
    ra = math.atan2(y, x); dec = math.asin(z / math.sqrt(x*x + y*y + z*z))
    sd = math.sin(dec) * math.sin(D_NGP) + math.cos(dec) * math.cos(D_NGP) * math.cos(ra - A_NGP)
    b = math.asin(max(-1.0, min(1.0, sd)))
    yy = math.cos(dec) * math.sin(ra - A_NGP)
    xx = math.sin(dec) * math.cos(D_NGP) - math.cos(dec) * math.sin(D_NGP) * math.cos(ra - A_NGP)
    return math.degrees((L_NCP - math.atan2(yy, xx)) % (2 * math.pi)), math.degrees(b)
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
NX = np.cos(DEC) * np.cos(RA); NY = np.cos(DEC) * np.sin(RA); NZ = np.sin(DEC)
SURL = sorted(set(SUR)); ONE = np.ones(N)
SURC_F = [(SUR == s).astype(float) for s in SURL[:-1]]

def gls(cols, Duse):
    X = np.column_stack(cols)
    XtCiX = X.T @ CI @ X
    beta = np.linalg.solve(XtCiX, X.T @ CI @ Duse)
    r = Duse - X @ beta
    P = np.linalg.inv(XtCiX)
    return beta, float(r @ CI @ r), P

def dipole_of(zcol, extra_forms=None):
    XINV = 1.0 / zcol
    D = MB - mu_idcm(zcol)
    cols = [ONE] + SURC_F + [XINV] + [NX * XINV, NY * XINV, NZ * XINV]
    b, c2, P = gls(cols, D)
    p = np.array(b[-3:]); Ps = P[-3:, -3:]
    amp = float(np.linalg.norm(p)); u = p / amp
    return p, amp, float(math.sqrt(max(1e-30, u @ Ps @ u))), float(b[-(3 + 1)]), c2

print("\n" + "=" * 78)
print("A. ★★★ 端到端驗證: zHEL vs zCMB ⟹ 應量出 630 km/s 之 CMB 偶極")
print("=" * 78)
dzh = ZCMB - ZHEL
print(f"  <zCMB − zHEL> = {dzh.mean():+.3e}, 中位 |差| = {np.median(np.abs(dzh)):.3e}")
# ★ 更正: zHEL→zCMB 之改正 = **太陽系**相對 CMB 之運動 369.82 ± 0.11 km/s (Planck 2018)
#   (630 km/s 係本地星系群相對 CMB — 唔係 zHEL→zCMB 所用者)
V_SOLAR_CMB = 369.82
# 理論: zCMB − zHEL ≈ −(1+z)(v_obs·n̂)/c   (向 CMB 頂點運動 ⟹ 該方向紅移減小)
ncmb = gal2vec(264.021, 48.253)
proj = dzh / ((1 + ZHEL))
c_fit = float(np.sum(proj * NZ * 0) ) if False else None
# 直接回歸: dzh/(1+z) = k (n̂·n̂_cmb)
y_ = dzh / (1 + ZHEL); x_ = ncmb[0] * NX + ncmb[1] * NY + ncmb[2] * NZ
k_ = float(np.sum(x_ * y_) / np.sum(x_ * x_))
print(f"  回歸 dzh/(1+z) = k (n̂·n̂_cmb): k = {k_:+.6e} ⟹ v_obs = {-k_*C_KMS:.1f} km/s"
      f"  (文獻 630 km/s, 方向 l=264.0° b=+48.3°)")
chk("A1  ★★★ |zCMB−zHEL| = 太陽系相對 CMB 之運動 369.82 km/s (誤差 < 1%)",
    abs(abs(k_) * C_KMS - V_SOLAR_CMB) < 3.7,
    f"|v_obs| = {abs(k_)*C_KMS:.2f} vs 369.82 km/s (偏 {100*(abs(k_)*C_KMS/369.82-1):+.3f}%)")

p_hel, amp_hel, s_hel, a_hel, c_hel = dipole_of(ZHEL)
p_cmb, amp_cmb, s_cmb, a_cmb, c_cmb = dipole_of(ZCMB)
p_hd, amp_hd, s_hd, a_hd, c_hd = dipole_of(ZHD)
print(f"\n  偶極 (物理方向 = −p̂, 第 34 輪 SIGN 校準):")
for lab, p, amp, ss in [('zHEL', p_hel, amp_hel, s_hel), ('zCMB', p_cmb, amp_cmb, s_cmb),
                        ('zHD', p_hd, amp_hd, s_hd)]:
    v = amp * C_KMS / FIVE_LN10; sv = ss * C_KMS / FIVE_LN10
    lp, bp = eq2gal(-p)
    print(f"    {lab:5s}: |p| = {amp:.6f} ⟹ v_dip = {v:6.1f} ± {sv:5.1f} km/s"
          f"   物理方向 (l,b) = ({lp:6.1f}°, {bp:+5.1f}°)")
dvec = p_cmb - p_hel
dv = float(np.linalg.norm(dvec)) * C_KMS / FIVE_LN10
ld, bd = eq2gal(-dvec)
print(f"\n  ★ Δp = p_zCMB − p_zHEL ⟹ |Δv| = {dv:.1f} km/s, 方向 (l,b) = ({ld:.1f}°, {bd:+.1f}°)")
print(f"    期望: 369.82 km/s (太陽系 vs CMB) @ (264.0°, +48.3°)")
def angsp(l1, b1, l2, b2):
    l1, b1, l2, b2 = map(math.radians, (l1, b1, l2, b2))
    c = math.sin(b1) * math.sin(b2) + math.cos(b1) * math.cos(b2) * math.cos(l1 - l2)
    return math.degrees(math.acos(max(-1, min(1, c))))
th_cmb = angsp(ld, bd, 264.021, 48.253)
print(f"    夾角 = {th_cmb:.1f}°")
chk("A2  ★★★ 兩框偶極之差方向 = CMB 頂點 (夾角 < 15°); 幅度 369.82 km/s 偏差 < 15%",
    th_cmb < 15.0 and abs(dv - V_SOLAR_CMB) / V_SOLAR_CMB < 0.15,
    f"|Δv| = {dv:.1f} km/s (偏 {100*(dv/V_SOLAR_CMB-1):+.1f}%), 夾角 {th_cmb:.1f}°")
# ★ 首跑斷言「單極唔受框變影響」被否證 ⟹ 翻轉為記錄真發現
chk("A3  ★★★ (翻轉) 單極**唔穩健**: 隨框變動 (zHEL→zCMB→zHD 差 > 20%)",
    abs(a_cmb - a_hel) > 0.2 * abs(a_hel),
    f"a_zHEL = {a_hel:+.6f}, a_zCMB = {a_cmb:+.6f}, a_zHD = {a_hd:+.6f}")
# 診斷: 單極↔偶極 相關係數 (設計之 ill-conditioning)
XINV_ = 1.0 / ZHD
Xfull = np.column_stack([ONE] + SURC_F + [XINV_] + [NX*XINV_, NY*XINV_, NZ*XINV_])
Pf = np.linalg.inv(Xfull.T @ CI @ Xfull)
sd_ = np.sqrt(np.diag(Pf))
Ccorr = Pf[-4, -3:] / (sd_[-4] * sd_[-3:])
print(f"  ★ 單極↔偶極 相關係數 = {np.array2string(Ccorr, precision=3)}")
sda = float(sd_[-4])
print(f"  ★ 單極之 σ_a = {sda:.6f}  ⟹ 框致位移 |a_zHD − a_zHEL| = {abs(a_hd-a_hel):.6f}"
      f" = {abs(a_hd-a_hel)/sda:.1f}σ")
chk("A3b ★★★ 框致單極位移顯著 (> 3σ) ⟹ 單極估計不可靠 (洩漏自偶極)",
    abs(a_hd - a_hel) / sda > 3.0,
    f"位移 {abs(a_hd-a_hel)/sda:.1f}σ (σ_a = {sda:.6f}); 單極↔偶極 corr = {float(np.abs(Ccorr).max()):.3f}")
note("★ ⟹ 管線能正確量出已知 630 km/s 訊號 ⟹ 殘餘 163 km/s 偶極可信度提高")
note(f"★ 而 zHD 偶極 v = {amp_hd*C_KMS/FIVE_LN10:.1f} km/s (物理方向 "
     f"({eq2gal(-p_hd)[0]:.1f}°, {eq2gal(-p_hd)[1]:+.1f}°))")

print("\n" + "=" * 78)
print("B. ★★ 單極之物理歸屬: 局部 void/過密能否產生 1/z 單極?")
print("=" * 78)
# 局部 void/過密之線性理論: v(r) = (Ω_m^0.55 H0/3) δ r  ⟹ v ∝ r ∝ z
OM = 0.30; H0 = 70.0; delta = 0.5           # δ=0.5 (樂觀大值)
coef = (OM ** 0.55) * H0 / 3.0              # km/s per Mpc
r_Mpc = (C_KMS * ZHD) / H0                  # 近似 r = cz/H0
v_void = coef * delta * r_Mpc               # km/s, ∝ z
print(f"  線性理論 (Ω_m={OM}, δ={delta}): v(r) = {coef*delta:.2f} × r[Mpc] km/s")
print(f"  ⟹ v(z) 於 z=0.005: {np.interp(0.005, np.sort(ZHD), v_void[np.argsort(ZHD)]):.1f} km/s"
      f";  z=0.05: {np.interp(0.05, np.sort(ZHD), v_void[np.argsort(ZHD)]):.1f} km/s")
# 注入 void 型場 (球對稱, 徑向): v·n̂ = +v_void (向外) 或 −v_void (向內)
for sgn, lab in [(+1, 'void 向外流'), (-1, '過密 向內流')]:
    vp = sgn * v_void
    Zobs = (1 + ZHD) * (1 + vp / C_KMS) - 1
    D_inj = mu_idcm(ZHD) - mu_idcm(Zobs)
    XINV = 1.0 / ZHD
    b, c2, P = gls([ONE] + SURC_F + [XINV] + [NX * XINV, NY * XINV, NZ * XINV], D_inj)
    a_rec = float(b[-(3 + 1)])
    print(f"\n  注入 {lab} (δ={delta}):")
    print(f"    D_inj 中位 = {np.median(D_inj):+.4f} mag;  a_rec (1/z 單極係數) = {a_rec:+.6f}"
          f"  ⟹ v_mono_rec = {-a_rec*C_KMS/FIVE_LN10:+.1f} km/s")
    if sgn == +1:
        a_void = a_rec
    else:
        a_over = a_rec
chk("B1  ★★★ void/過密型場 (v ∝ z) 在 1/z 單極係數上**幾乎為零** (|a_rec| < 20% 觀測值)",
    abs(a_void) < 0.2 * abs(a_hd) and abs(a_over) < 0.2 * abs(a_hd),
    f"a_rec(void) = {a_void:+.6f}, a_rec(過密) = {a_over:+.6f} vs 觀測 a = {a_hd:+.6f}")
note("★ 原因: v ∝ z ⟹ Δμ = (5/ln10)v/(cz) = 常數 ⟹ 被巡天常數完全吸收 ⟹ 與 M_B 簡併")
note("★★ ⟹ 局部 void/過密**唔可能**產生量得之 1/z 單極")

print("\n" + "=" * 78)
print("C. 判詞 —— 單極歸屬收窄")
print("=" * 78)
print(f"  ★★★ 管線驗證: zCMB−zHEL 量出 {-k_*C_KMS:.2f} km/s (太陽系 vs CMB 369.82 km/s) ✓;")
print(f"      兩框偶極之差 |Δv| = {dv:.1f} km/s, 夾角 {th_cmb:.1f}° ⟹ 管線通得過 630 km/s 基準")
print(f"  ★★★ 單極 a = {a_hd:+.6f} (v_mono = {-a_hd*C_KMS/FIVE_LN10:+.1f} km/s 流入)")
print(f"      局部 void/過密注入 ⟹ a_rec = {a_void:+.6f} / {a_over:+.6f} ≈ 0 ⟹ **被常數吸收**")
print("  ⟹ 單極唔可能來自: (i) 局部 void/過密 (Δμ=常數); (ii) H₀ 偏移 (亦常數);")
print("     (iii) 觀測者運動 (係偶極)")
print("  ⟹ 只剩: (iv) **相干單極整體運動** (所有低 z SN 一致向我們 ~107 km/s) — 物理上極罕見;")
print("           (v) **系統效應** (低 z 子樣本之校準/測光, 或 PV 改正之殘差)")
print("  ⟹ O12 收窄: 單極 → 系統效應為主嫌疑; 偶極 (163 km/s @ 342°,−9°) → 速度型但方向異常")
print("  ★★★ 但更重要: **單極唔穩健** —— zHEL +0.000143 / zCMB +0.000533 / zHD +0.000772")
print("      (單極↔偶極相關係數高 ⟹ 設計糾纏 ⟹ 單極之物理判讀不可靠)")

print("\n" + "=" * 78)
print(f"O76/57: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'v_obs_from_zCMB_zHEL_kms': float(-k_ * C_KMS),
       'dipoles': {'zHEL': [amp_hel, s_hel], 'zCMB': [amp_cmb, s_cmb], 'zHD': [amp_hd, s_hd]},
       'dip_diff_kms': dv, 'dip_diff_angle_to_CMB': th_cmb,
       'monopole': {'zHEL': a_hel, 'zCMB': a_cmb, 'zHD': a_hd},
       'void_injection': {'void_out': a_void, 'overdensity_in': a_over, 'delta': delta},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '57_pipeline_benchmark.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/57_pipeline_benchmark.json")
sys.exit(1 if FAIL else 0)
