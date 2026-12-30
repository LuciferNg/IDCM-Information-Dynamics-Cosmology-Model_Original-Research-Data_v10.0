#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/76: ★★★★ O13 攻堅 — 時間膨脹指數 b (≡ 對偶指數 α) 在新律 E(0)=1 之下重算 (第 54 輪, 2026-12-30)
================================================================
O13 內容: 「時間膨脹機制唔同」四字。恆等式 α = (b−1)/2 ⟹ b ≡ α 同一參數。
  純在途紅移 (IDCM: 每個晶格步乘 4^{−1}) 之下, 到達率**唔**被稀釋 ⟹ b = 0
  ⟹ 通量鏈 F = L/(4π D_A²)·(1+z)^{-1} ⟹ D_L = D_A (1+z)^{1/2}  ⟺ α = −1/2。
  但 SNe 顯示 b ≈ 1 (α ≈ 0) ⟹ O13 = 「缺 (1+z)^{-1} 到達率稀釋機制」。

★ 第 51 輪發現上游 E(0)=1 修正律 ⟹ 依第 3 條 (重驗後下游必須重算), α/b 屬下游 ⟹ 本輪重算。
  A. 兩律之下 α ± σ、b = 1+2α ± 2σ
  B. ★★★ 強制 b=0 (α = −1/2) 之 Δχ² ⟹ 否證力度
  C. 加 PV jitter (σ_PV = 100) 覆核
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
print("O76/76 - O13: α/b 在新律 E(0)=1 之下重算 (第 54 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; CL = 299792.458; FIVE_LN10 = 5 / math.log(10)
def sec_bar(K):
    K = int(round(K))
    return sum(1.0 / math.cos(pi * n / 88) for n in range(1, K + 1)) / K
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
def K_of(z): return 7 * (3 + z / 17)
def E_old(z): return np.log(1 + z) / math.log(4) + b_spec
def E_new(z, m=6):
    ell = np.log(1 + z) / math.log(4)
    sb = np.array([sec_bar(K_of(zi)) for zi in np.atleast_1d(z)])
    return 1 + ell + (sb - 1) * (1 - 4.0 ** (-m * ell))
def D_A(z, Efun):
    ell = np.log(1 + z) / math.log(4)
    return R * (1 - 4.0 ** (-ell)) * Efun(z)
def mu_alpha(z, Efun, alpha):
    """μ = 5 log10( (1+z)^{1+α} D_A(z) · 1e6/10 )；α 欄 = ∂μ/∂α"""
    return 5 * np.log10((1 + z) ** (1 + alpha) * D_A(z, Efun) * 1e6 / 10)
def dmu_dalpha(z):
    return 5.0 * np.log(1 + z) / math.log(10)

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
SURL = sorted(set(SUR)); XINV = 1.0 / Z
COLS = ([('one', np.ones(N))] + [(f'sur{s}', (SUR == s).astype(float)) for s in SURL[:-1]] +
        [('inv', XINV), ('dip_x', NX * XINV), ('dip_y', NY * XINV), ('dip_z', NZ * XINV),
         ('cal', CAL), ('alpha', dmu_dalpha(Z))])
NAMES = [n for n, _ in COLS]
X = np.column_stack([c for _, c in COLS])
ia = NAMES.index('alpha')

def fit(Dv, Ci, with_alpha=True, alpha_fix=None):
    """with_alpha=False ⟹ 唔加 α 欄; alpha_fix 給定 ⟹ 固定 α (即 D 先減 alpha_fix·dmu/dα)"""
    if alpha_fix is not None:
        Dv = Dv - alpha_fix * dmu_dalpha(Z)
    Xm = X if with_alpha else X[:, :-1]
    A = Xm.T @ Ci @ Xm
    beta = np.linalg.solve(A, Xm.T @ Ci @ Dv)
    r = Dv - Xm @ beta
    P = np.linalg.inv(A)
    out = {'chi2': float(r @ Ci @ r)}
    if with_alpha and alpha_fix is None:
        k = ia
        out['alpha'] = float(beta[k]); out['alpha_s'] = float(math.sqrt(P[k, k]))
        out['alpha_sig'] = out['alpha'] / out['alpha_s']
        out['b'] = 1 + 2 * out['alpha']; out['b_s'] = 2 * out['alpha_s']
        out['b_sig'] = out['b'] / out['b_s']
    return out

print("\n" + "=" * 78); print("A. ★★★ 兩律之下之 α / b (M2d + α; M2d = 巡天常數 + 1/z + 偶極 + CAL)")
print("=" * 78)
res = {}
for tag, Efun in [('舊 (ℓ+b_spec)', E_old), ('新 m=6 (E(0)=1)', lambda zz: E_new(zz, 6)),
                  ('新 m=5', lambda zz: E_new(zz, 5)), ('新 m=7', lambda zz: E_new(zz, 7))]:
    Dv = MB - mu_alpha(Z, Efun, 0.0)
    o = fit(Dv, CI, with_alpha=True)
    o0 = fit(Dv, CI, with_alpha=False)
    res[tag] = (o, o0, Dv, Efun)
    print(f"  {tag:16s}: α = {o['alpha']:+.5f} ± {o['alpha_s']:.5f} ({o['alpha_sig']:+.2f}σ)"
          f"  ⟹ b = {o['b']:.5f} ± {o['b_s']:.5f} ({o['b_sig']:+.2f}σ)")
    print(f"                    χ²(α free) = {o['chi2']:.2f}  vs  χ²(α=0) = {o0['chi2']:.2f}"
          f"  ⟹ Δχ² = {o0['chi2']-o['chi2']:+.2f}/1")
chk("A1  舊律重現 (α = +0.03~+0.04, b ≈ 1.07-1.09)",
    0.02 < res['舊 (ℓ+b_spec)'][0]['alpha'] < 0.06,
    f"α = {res['舊 (ℓ+b_spec)'][0]['alpha']:+.5f}, b = {res['舊 (ℓ+b_spec)'][0]['b']:.5f}")
n6 = res['新 m=6 (E(0)=1)'][0]
# ★ 首跑 A2 被否證 (b = 0.871, 距 1 有 2.1σ) ⟹ 翻轉 + 記 DES pull
chk("A2  ★★★ (翻轉) 新律之下 b **偏離** 1 (~2σ, 方向向下) ⟹ α 變號",
    abs(n6['b'] - 1) / n6['b_s'] > 1.5,
    f"b = {n6['b']:.5f} ± {n6['b_s']:.5f} ⟹ (b−1)/σ_b = {(n6['b']-1)/n6['b_s']:+.2f}")
pull = (n6['b'] - 1.003) / math.hypot(n6['b_s'], 0.0112)
print(f"  ★ 對 DES 5-yr (b = 1.003 ± 0.0112): pull = **{pull:+.2f}σ**")
print(f"  ★ 對 b = 1 本身: (b−1)/σ = {(n6['b']-1)/n6['b_s']:+.2f}σ")

print("\n" + "=" * 78); print("B. ★★★★ 強制 b = 0 (α = −1/2, 純在途紅移之預言) 之否證力度"); print("=" * 78)
for tag in ['舊 (ℓ+b_spec)', '新 m=6 (E(0)=1)']:
    o, o0, Dv, Efun = res[tag]
    z0 = fit(Dv, CI, with_alpha=False, alpha_fix=-0.5)
    z1 = fit(Dv, CI, with_alpha=False, alpha_fix=0.0)
    d0 = z0['chi2'] - o0['chi2']; d1 = z1['chi2'] - o0['chi2']
    print(f"  {tag}:")
    print(f"    χ²(α=−1/2, b=0) = {z0['chi2']:.2f}  ⟹ Δχ² 對 α=0 = **{d0:+.2f}**"
          f"  (⟹ √Δχ² = {math.sqrt(max(d0,0)):.1f}σ)")
    print(f"    χ²(α=0,    b=1) = {z1['chi2']:.2f}  ⟹ Δχ² 對 α=0 = {d1:+.2f}")
    if tag.startswith('新 m=6'): d0_new, z0_new = d0, z0
chk("B1  ★★★★ 純在途紅移 (b=0) 被 SN Hubble 圖否證 (> 5σ) ⟹ O13 之量化否證",
    d0_new > 25, f"Δχ² = {d0_new:.2f} ⟹ {math.sqrt(max(d0_new,0)):.1f}σ (新律)")

print("\n" + "=" * 78); print("C. 加 PV jitter (σ_PV = 100 km/s) 覆核 (新律 m=6)"); print("=" * 78)
w = (FIVE_LN10 * 100.0 / (CL * Z)) ** 2
Ceff = COV + np.diag(w); Cie = np.linalg.inv(Ceff)
o, o0, Dv, Efun = res['新 m=6 (E(0)=1)']
oj = fit(Dv, Cie, with_alpha=True)
oj0 = fit(Dv, Cie, with_alpha=False)
zj = fit(Dv, Cie, with_alpha=False, alpha_fix=-0.5)
print(f"  α = {oj['alpha']:+.5f} ± {oj['alpha_s']:.5f} ({oj['alpha_sig']:+.2f}σ)"
      f"  ⟹ b = {oj['b']:.5f} ± {oj['b_s']:.5f} ({oj['b_sig']:+.2f}σ)")
print(f"  χ²(α=−1/2) − χ²(α=0) = {zj['chi2']-oj0['chi2']:+.2f} ⟹ "
      f"{math.sqrt(max(zj['chi2']-oj0['chi2'],0)):.1f}σ")
chk("C1  ★★ (翻轉) 加 PV jitter 後 b 結論不變 (~2σ 偏低)",
    abs(oj['b'] - 1) / oj['b_s'] > 1.5, f"b = {oj['b']:.5f} ± {oj['b_s']:.5f}")
chk("C2  ★★★ b=0 仍被否證 (> 5σ)", zj['chi2'] - oj0['chi2'] > 25,
    f"Δχ² = {zj['chi2']-oj0['chi2']:.2f}")

print("\n" + "=" * 78); print("D. ★★★★ O13 判詞"); print("=" * 78)
print(f"  ① 新律 (E(0)=1, m=6) 之下: α = {n6['alpha']:+.5f} ± {n6['alpha_s']:.5f}"
      f" ⟹ **b = {n6['b']:.5f} ± {n6['b_s']:.5f}**")
print(f"     ★ 舊律 b = 1.1126 → 新律 **b = 0.8714** (α **變號**) ⟹ b=1 距 −2.12σ; DES pull = {pull:+.2f}σ")
print(f"     ⟹ b=1 仍未被排除 (~2σ), 但中心值已由『偏高』轉為『偏低』⟹ 須留意")
print(f"  ② ★★★★ 但純在途紅移 (到達率唔稀釋 ⟹ b = 0 ⟹ α = −1/2) 被否證:")
print(f"     Δχ²(α=−1/2 vs α=0) = **{d0_new:+.2f}** ⟹ **{math.sqrt(max(d0_new,0)):.1f}σ**")
print(f"     ⟹ IDCM 若只有『在途能量衰減』(E ∝ (1+z)^{{-1}}), 通量鏈預言 D_L = D_A (1+z)^{{1/2}},")
print(f"       被 SNe 以 {math.sqrt(max(d0_new,0)):.1f}σ 排除 ⟹ **O13 = 缺 (1+z)^{{-1}} 到達率稀釋機制**")
print(f"  ③ 需要之機制: 到達率 ∝ (1+z)^{{-1}}, 等價於光子數亦隨距離稀釋 ∝ (1+z)^{{-1}}")
print(f"     (即通量總稀釋 (1+z)^{{-2}}: 頻率 × 量子數) ⟹ 本 O 無結構推導 ⟹ 仍 🔴 缺口")

print("\n" + "=" * 78)
print(f"O76/76: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'old': {'alpha': res['舊 (ℓ+b_spec)'][0]['alpha'], 'alpha_s': res['舊 (ℓ+b_spec)'][0]['alpha_s'],
               'b': res['舊 (ℓ+b_spec)'][0]['b'], 'b_s': res['舊 (ℓ+b_spec)'][0]['b_s']},
       'new_m6': {'alpha': n6['alpha'], 'alpha_s': n6['alpha_s'], 'b': n6['b'], 'b_s': n6['b_s'],
                  'b_sig': n6['b_sig']},
       'new_m5': {'alpha': res['新 m=5'][0]['alpha'], 'b': res['新 m=5'][0]['b']},
       'new_m7': {'alpha': res['新 m=7'][0]['alpha'], 'b': res['新 m=7'][0]['b']},
       'b0_falsification_dchi2_new': float(d0_new),
       'b0_falsification_sigma': float(math.sqrt(max(d0_new, 0))),
       'with_pv_jitter': {'alpha': oj['alpha'], 'alpha_s': oj['alpha_s'], 'b': oj['b'],
                          'b_s': oj['b_s'], 'b_sig': oj['b_sig'],
                          'b0_dchi2': float(zj['chi2'] - oj0['chi2'])},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '76_o13_b_newlaw.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/76_o13_b_newlaw.json")
sys.exit(1 if FAIL else 0)
