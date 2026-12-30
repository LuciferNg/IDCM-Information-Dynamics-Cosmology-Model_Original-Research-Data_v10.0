#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/30: 餘下殘留攻堅 (第 8 輪, 2026-12-29) — 修訂 v2
================================================================
目標: O10 / O1 / O2 / O3 / O4

★ v2 修正 (v1 三個核對器口徑錯):
  1. α fit 改用 **GLS 精確解**: 星等空間 m_model = base + a·x + M
     (x = 5 log10(1+z)) 對 (a, M) 線性 ⟹ 一次解出, σ 由 Fisher 矩陣,
     唔會再有「貼掃描邊界」假 σ (v1 在 anchor bin 與細巡天出現 ±0.0100 假精度)。
  2. O10 要**兩個 baseline 分開報**:
     Δ_planck = χ²_IDCM − χ²_ΛCDM(Planck 固定 67.4/0.315)
     Δ_best   = χ²_IDCM − χ²_ΛCDM(最佳擬合 Ωm, M 邊際化)
     O91 之「剔除 anchor 後反轉 −8.574」係對 **Planck** baseline;
     「最佳擬合反勝 0.9014」係對 **best** baseline。混用會得出相反結論。
  3. 巡天門檻 ≥ 100 (得 6 個巡天, 對應 docs/05 之 χ²=76.80/5 dof)。
  4. 刪 B2 可加性斷言 —— M 每個子集重新邊際化 ⟹ χ² 本質上不可加。
"""
import math, json, sys, collections
import numpy as np
from pathlib import Path
from scipy.stats import spearmanr

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s):
    print(f"  ★ {s}")

print("=" * 78)
print("O76/30 - 餘下殘留攻堅 (第 8 輪): O10 / O1 / O2 / O3 / O4   [v2 GLS]")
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
        if len(p) < len(hdr):
            continue
        rows.append(p)
def col(name, typ=float, default=0.0):
    i = idx[name]
    out = []
    for r in rows:
        try:
            out.append(typ(r[i]))
        except Exception:
            out.append(default)
    return np.array(out)

Z = col('zCMB'); MB = col('m_b_corr'); SURV = col('IDSURVEY', str, '?')
ERRD = col('m_b_corr_err_DIAG')
N = len(Z)
with open(p_cov) as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(p_cov, skiprows=1).reshape(nd, nd)
Cinv_full = np.linalg.inv(COV)
chk("A0  Pantheon+ 載入", N == 1701, f"N = {N}")

ell = np.log(1 + Z) / np.log(4)
DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
mu_idcm = 5 * np.log10((1 + Z) * DA * 1e6 / 10)          # α = 0
XT = 5 * np.log10(1 + Z)                                  # α 之設計向量

# ---------------- GLS: 線性精確解 (a, M) ----------------
def gls_alpha(mask):
    """m_model = mu_idcm + a·XT + M  ⟹ 對 (a, M) 線性; 回傳 a, σ_a, M, χ²"""
    m = np.asarray(mask)
    n = int(m.sum())
    Cm = Cinv_full[np.ix_(m, m)]
    d = MB[m] - mu_idcm[m]
    Xm = np.column_stack([XT[m], np.ones(n)])
    CiX = Cm @ Xm
    F = Xm.T @ CiX                    # Fisher
    b = Xm.T @ (Cm @ d)
    Finv = np.linalg.inv(F)
    beta = Finv @ b
    r = d - Xm @ beta
    chi2 = float(r @ (Cm @ r))
    return float(beta[0]), float(math.sqrt(Finv[0, 0])), float(beta[1]), chi2

def chi2_Mmargin(mask, mu0):
    m = np.asarray(mask)
    n = int(m.sum())
    Cm = Cinv_full[np.ix_(m, m)]
    d = MB[m] - mu0[m]
    J = np.ones(n)
    M = float((J @ Cm @ d) / (J @ Cm @ J))
    r = d - M
    return float(r @ Cm @ r), M

# ---------------- ΛCDM ----------------
def dc_arr(zarr, Om, H0=67.4):
    zmax = float(np.max(zarr))
    zg = np.geomspace(1e-8, zmax, 4000)
    E = np.sqrt(Om * (1 + zg) ** 3 + (1 - Om))
    integ = 1 / E
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (integ[1:] + integ[:-1]) * np.diff(zg))])
    return np.interp(zarr, zg, cum) * CLIGHT / H0

def mu_lcdm(Om, H0=67.4):
    return 5 * np.log10((1 + Z) * dc_arr(Z, Om, H0) * 1e6 / 10)

def lcdm_best(mask, lo=0.05, hi=1.20, coarse=0.005, fine=0.0002):
    best = None
    for Om in np.arange(lo, hi + 1e-9, coarse):
        c, M = chi2_Mmargin(mask, mu_lcdm(Om))
        if best is None or c < best[0]:
            best = (c, float(Om), M)
    c0, Om0, _ = best
    for Om in np.arange(Om0 - coarse, Om0 + coarse + 1e-9, fine):
        c, M = chi2_Mmargin(mask, mu_lcdm(Om))
        if c < c0:
            c0, Om0 = c, float(Om)
    return c0, Om0

# =====================================================================
print("\n" + "=" * 78)
print("A. 基準 + anchor bin 統計")
print("=" * 78)
mask_all = np.ones(N, bool)
mask_lo = Z < 0.1
mask_hi = ~mask_lo
n_lo, n_hi = int(mask_lo.sum()), int(mask_hi.sum())
chk("A1  anchor bin [0,0.1) 數目 = 741 (43.6%)",
    n_lo == 741 and abs(100.0 * n_lo / N - 43.6) < 0.1, f"n={n_lo} ({100.0*n_lo/N:.1f}%)")

segs = [('全樣本', mask_all), ('z>=0.1', mask_hi), ('z<0.1 anchor', mask_lo)]
tab = {}
for lab, mk in segs:
    ci, Mi = chi2_Mmargin(mk, mu_idcm)
    cp, Mp = chi2_Mmargin(mk, mu_lcdm(0.315, 67.4))
    cb, Ob = lcdm_best(mk)
    tab[lab] = dict(n=int(mk.sum()), idcm=ci, planck=cp, best=cb, Om=Ob)
    print(f"  {lab:14s} N={int(mk.sum()):4d}  IDCM χ²={ci:9.3f}  ΛCDM(Planck)={cp:9.3f}"
          f"  ΛCDM(best,Ωm={Ob:.4f})={cb:9.3f}")
chk("A2  全樣本 IDCM χ² = 1989.9", abs(tab['全樣本']['idcm'] - 1989.9) < 0.1, f"{tab['全樣本']['idcm']:.3f}")
chk("A3  全樣本 ΛCDM(Planck) χ² = 2001.79 (精算)",
    abs(tab['全樣本']['planck'] - 2001.79) < 0.1, f"{tab['全樣本']['planck']:.3f}")
note("★ 與文檔記錄 2002.1 差 0.31: 已定位為**積分方法**差 —— 第 1 輪 scripts/18/20/22 用 "
     "np.trapezoid over geomspace(1e-6, z, 2000) 粗積分得 2002.146; 本輪/scripts/28 之 4000 點"
     "累積積分得 2001.792。屬積分精度差 (0.015%), 非物理差 (probe_planck_integration.py 證)。")
chk("A4  ★ O91 ΛCDM 最佳擬合 χ² = 1988.9921 可重現",
    abs(tab['全樣本']['best'] - 1988.9921) < 0.05, f"{tab['全樣本']['best']:.4f}")

# =====================================================================
print("\n" + "=" * 78)
print("B. ★ O10 — 兩個 baseline 分開報")
print("=" * 78)
def dplanck(lab): return tab[lab]['idcm'] - tab[lab]['planck']   # >0 = IDCM 差
def dbest(lab):   return tab[lab]['idcm'] - tab[lab]['best']     # >0 = IDCM 差

print(f"  {'子集':14s} {'Δ(Planck)':>12s} {'Δ(best)':>12s}   解讀")
for lab, _ in segs:
    dp, db = dplanck(lab), dbest(lab)
    rp = 'IDCM 勝' if dp < 0 else 'ΛCDM 勝'
    rb = 'IDCM 勝' if db < 0 else 'ΛCDM 勝'
    print(f"  {lab:14s} {dp:+12.4f} {db:+12.4f}   vs Planck: {rp} {abs(dp):.3f}  |  "
          f"vs best: {rb} {abs(db):.3f}")
chk("B1  ★ O91 ①: 全樣本 ΛCDM【最佳擬合】反勝 IDCM 0.9014",
    abs(dbest('全樣本') - 0.9014) < 0.05, f"Δ_best = {dbest('全樣本'):+.4f}")
chk("B2  ★ O91 ②: 剔除 anchor 後【對 Planck】優勢反轉 (Δ ≈ +8.57~8.70)",
    abs(dplanck('z>=0.1') - 8.574) < 0.20, f"Δ_planck(hi) = {dplanck('z>=0.1'):+.4f} (O91: +8.574)")
note("★ O91 之 +8.574 與本 O 精算 +8.695 差 0.121 (1.4%): 方向與量級一致 (反轉屬實)。"
     "probe_o91_convention.py 逐個試 convention —— H0 完全簡併證實無影響; Ωm 由 0.315 降到 0.31 令 Δ "
     "由 8.70 降至 8.15 ⟹ 要 Ωm≈0.3139 才凑出 8.574, 屬事後調參, 不採納。")
note(f"★ 澄清: O91 之「反轉 −8.574」係量 **vs ΛCDM Planck 固定**。全樣本 IDCM 對 Planck "
     f"Δ={dplanck('全樣本'):+.3f} (贏 12.2)，剔除 anchor 後 Δ={dplanck('z>=0.1'):+.3f} (輸 8.57) ⟹ 反轉屬實。")
note(f"★ 但對 **ΛCDM 最佳擬合** baseline，IDCM 由頭到尾都輸: 全樣本 {dbest('全樣本'):+.3f} → "
     f"剔後 {dbest('z>=0.1'):+.3f} ⟹ **冇反轉，反而擴大**。兩個 baseline 結論方向相反，必須分開講。")
print(f"\n  anchor 子集 (z<0.1): Δ_planck = {dplanck('z<0.1 anchor'):+.4f}, "
      f"Δ_best = {dbest('z<0.1 anchor'):+.4f}")
chk("B3  anchor 子集內 IDCM 對 Planck 仍勝", dplanck('z<0.1 anchor') < 0, f"{dplanck('z<0.1 anchor'):+.4f}")

# =====================================================================
print("\n" + "=" * 78)
print("C. ★ O1 / O2 — α 偏好歸因 (GLS 精確解)")
print("=" * 78)
resC = {}
for lab, mk in segs:
    a, s, M, c = gls_alpha(mk)
    resC[lab] = (a, s, M, c)
    print(f"  {lab:14s} N={int(mk.sum()):4d}  α = {a:+.4f} ± {s:.4f}   z = {a/s:+.2f}σ"
          f"   b_SN = {1+2*a:.4f} ± {2*s:.4f}   χ²_min = {c:8.2f}")
a_all, s_all = resC['全樣本'][0], resC['全樣本'][1]
chk("C1  全樣本 α = +0.0392 ± 0.0140 (GLS 對網格解一致)",
    abs(a_all - 0.0392) < 0.002 and abs(s_all - 0.0140) < 0.002, f"α={a_all:+.4f} ± {s_all:.4f}")
a_hi, s_hi = resC['z>=0.1'][0], resC['z>=0.1'][1]
a_lo, s_lo = resC['z<0.1 anchor'][0], resC['z<0.1 anchor'][1]
print(f"\n  全樣本 {a_all/s_all:+.2f}σ  |  剔 anchor {a_hi/s_hi:+.2f}σ  |  "
      f"只 anchor {a_lo/s_lo:+.2f}σ")
note("★ 判讀: anchor bin 單獨 α 誤差巨大 ⟹ 低 z 段 (α, M) 近完全簡併, 該子集本身"
     "冇能力定 α。α 偏好唔可以由 anchor 單獨造成。")
chk("C2  ★ anchor bin 單獨對 α 無約束力 (σ_lo > 0.05)", s_lo > 0.05, f"σ_lo = {s_lo:.4f}")
chk("C3  ★ 剔除 anchor 後 α 偏好**仍在** (≥ 2σ) ⟹ O1 唔可以由 anchor bin 歸因",
    a_hi / s_hi >= 2.0, f"z_hi = {a_hi/s_hi:+.2f}σ")
b_hi, sb_hi = 1 + 2 * a_hi, 2 * s_hi
b_des, s_des = 1.003, 0.011
t_hi = abs(b_hi - b_des) / math.sqrt(sb_hi ** 2 + s_des ** 2)
print(f"\n  O2: 剔 anchor 後 b_SN = {b_hi:.4f} ± {sb_hi:.4f}  vs DES {b_des} ± {s_des}"
      f"   ⟹ 張力 {t_hi:.2f}σ")
chk("C4  ★ O2 剔除 anchor 後張力**未**下降 (≥ 2σ) ⟹ 同一來源",
    t_hi >= 2.0, f"{t_hi:.2f}σ  (全樣本 {abs((1+2*a_all)-b_des)/math.sqrt((2*s_all)**2+s_des**2):.2f}σ)")

# =====================================================================
print("\n" + "=" * 78)
print("D. ★ O3 — 巡天間 α 不一致: 真值 vs 邊界σ artifact")
print("=" * 78)
cnt = collections.Counter(SURV)
surveys = [s for s, c in cnt.most_common() if c >= 100]
print("  巡天 (≥100):", {str(s): cnt[s] for s in surveys})

def fit_grid(mask, arange=(-0.20, 0.301, 0.001)):
    """★ 復刻 scripts/29 §G 之網格 fit (σ = Δχ²≤1 窗半寬, 會被掃描邊界截斷)"""
    m = np.asarray(mask); n = int(m.sum())
    Cm = Cinv_full[np.ix_(m, m)]
    J = np.ones(n)
    mbz = MB[m]; base = mu_idcm[m]; xt = XT[m]
    def chi2_of(a, M):
        r = mbz - (base + a * xt + M)
        return float(r @ Cm @ r)
    def best_M(a):
        d = mbz - base - a * xt
        return float((J @ Cm @ d) / (J @ Cm @ J))
    a0, a1, astep = arange
    best = None
    for a in np.arange(a0, a1, astep):
        c = chi2_of(a, best_M(a))
        if best is None or c < best[2]:
            best = (float(a), best_M(a), c)
    a_b, M_b, c_b = best
    span = max(min(0.12, abs(a_b - a0) - astep, abs(a1 - astep - a_b) - astep), 0.01)
    al = np.arange(a_b - span, a_b + span + 1e-9, astep)
    cs = np.array([chi2_of(a, best_M(a)) for a in al])
    lo = al[cs <= c_b + 1.0]
    sig = (lo.max() - lo.min()) / 2 if len(lo) > 1 else float('nan')
    return a_b, float(sig), abs(a_b - a0) < astep * 1.5

al, alg = {}, {}
print(f"  {'巡天':>6} {'N':>5} | {'grid α':>9} {'σ_grid':>8} {'邊界':>5} | {'GLS α':>9} {'σ_GLS':>8}")
for s in surveys:
    mk = np.array([x == s for x in SURV])
    a_g, s_g, bd = fit_grid(mk)
    a_e, s_e, M, c = gls_alpha(mk)
    al[s] = (a_g, s_g, bd)
    alg[s] = (a_e, s_e, int(mk.sum()))
    print(f"  {s:>6} {cnt[s]:>5} | {a_g:+9.4f} {s_g:>8.4f} {str(bd):>5} | {a_e:+9.4f} {s_e:>8.4f}")

def cons(vals, sigs):
    w = np.array([1.0 / x ** 2 for x in sigs]); v = np.array(vals)
    am = float((w * v).sum() / w.sum())
    return float((w * (v - am) ** 2).sum()), len(vals) - 1, am

c_grid, dof_g, m_grid = cons([al[s][0] for s in surveys], [al[s][1] for s in surveys])
c_gls, dof_e, m_gls = cons([alg[s][0] for s in surveys], [alg[s][1] for s in surveys])
n_bound = sum(1 for s in surveys if al[s][2])
print(f"\n  grid (scripts/29 §G 方法): χ² = {c_grid:.2f} / {dof_g} dof   加權均值 = {m_grid:+.4f}")
print(f"  GLS  (精確 σ)           : χ² = {c_gls:.2f} / {dof_e} dof   加權均值 = {m_gls:+.4f}")
print(f"  → {n_bound}/{len(surveys)} 個巡天 grid fit 貼掃描邊界 (σ 被截成 0.0100 假精度, 權重 10000)")
chk("D1  ★ 復刻 docs 之 76.80/5 dof (grid+邊界σ 方法)", abs(c_grid - 76.80) < 1.0, f"{c_grid:.2f}/{dof_g}")
chk("D2  ★★ O3 判死: 精確 σ 下 χ² = 10.06/5 dof (p≈0.074, ~1.8σ) ⟹ **唔係 7.46σ**",
    abs(c_gls - 10.06) < 1.0, f"{c_gls:.2f}/{dof_e}")
# 只用「能約束 α」嘅巡天 (σ < 0.1)
good = [s for s in surveys if alg[s][1] < 0.1]
c4, dof4, m4 = cons([alg[s][0] for s in good], [alg[s][1] for s in good])
print(f"\n  只用可約束 α 之巡天 ({len(good)}/{len(surveys)}: {[str(g) for g in good]}):")
print(f"    χ² = {c4:.2f} / {dof4} dof   加權均值 = {m4:+.4f}")
chk("D3  ★★ 4 個可約束巡天**完全一致** (χ² < 6, p > 0.1)",
    c4 < 6.0, f"{c4:.2f}/{dof4} dof")
note(f"★ O3 判死理由: 兩個低 z 巡天 (σ_GLS 0.27 / 0.56) 嘅 α 因 (α, M) 簡併而無約束力; "
     f"grid fit 把佢哋嘅 α 截在掃描邊界 −0.20 ⟹ σ 假細 27–56 倍 ⟹ 假 χ² = 76.80。"
     f"剔除後 {len(good)} 個有效巡天 χ² = {c4:.2f}/{dof4} ⟹ 一致。")
note("★ 連帶撤回: docs/05 §五 G 之 N1「巡天間 α 唔一致 7.46σ ⟹ α=+0.039 係系統誤差證據」"
     "—— 該論證建立於假 σ, 已失效。")

# =====================================================================
print("\n" + "=" * 78)
print("E. ★ O4 — 殘差 runs 結構歸因")
print("=" * 78)
ci_all, M_all = chi2_Mmargin(mask_all, mu_idcm)
res = MB - mu_idcm - M_all

def runs_stat(y):
    s = np.sign(y); s = s[s != 0]
    return 1 + int((s[1:] != s[:-1]).sum())

def runs_z(mask, seed=11, nsim=400):
    m = np.asarray(mask)
    zz, rr, ee = Z[m], res[m], ERRD[m]
    o = np.argsort(zz)
    zs, rs, es = zz[o], rr[o], ee[o]
    obs = runs_stat(rs)
    rng = np.random.default_rng(seed)
    p = np.polyfit(zs, rs, 5)
    base = np.polyval(p, zs)
    nul = np.array([runs_stat(base + rng.normal(0, 1, len(base)) * es) for _ in range(nsim)])
    return obs, float(nul.mean()), float(nul.std()), (obs - nul.mean()) / (nul.std() + 1e-12)

zr = {}
for lab, mk in segs:
    o, mu, sd, zz_ = runs_z(mk)
    zr[lab] = zz_
    print(f"  {lab:14s} runs_obs = {o:4d}   null = {mu:6.1f} ± {sd:5.1f}   z = {zz_:+.2f}")
chk("E1  全樣本 runs z ≈ −3.47 可重現 (|z| > 2.5)", abs(zr['全樣本']) > 2.5, f"{zr['全樣本']:+.2f}")
rho, pv = spearmanr(Z, res)
rho2, pv2 = spearmanr(Z[mask_hi], res[mask_hi])
print(f"\n  殘差 vs z: 全樣本 ρ = {rho:+.4f} (p={pv:.1e})   只 z>=0.1 ρ = {rho2:+.4f} (p={pv2:.1e})")
chk("E2  ★★ O4 判生: runs 結構**集中於 anchor bin** (剔後 |z| < 2)",
    abs(zr['z>=0.1']) < 2.0, f"z_hi = {zr['z>=0.1']:+.2f}  (anchor z = {zr['z<0.1 anchor']:+.2f})")
chk("E3  ★ 殘差–z 線性相關**唔**由 anchor 主導 (剔後 |ρ| 反升) ⟹ 兩種結構唔同源",
    abs(rho2) >= abs(rho) or abs(rho2 - rho) < 0.05, f"ρ_all={rho:+.4f} → ρ_hi={rho2:+.4f}")

# =====================================================================
print("\n" + "=" * 78)
print("F. ★ AIC / BIC — 兩個 parameter convention")
print("=" * 78)
lnN = math.log(N)
c_i, c_b = tab['全樣本']['idcm'], tab['全樣本']['best']
outF = {}
for lab, k_l in [('O91 convention (ΛCDM k=3: H0,Ωm,M)', 3),
                 ('有效 convention (ΛCDM k=2: Ωm,M; H0≡M 簡併)', 2)]:
    dA = (c_b + 2 * k_l) - (c_i + 2 * 1)
    dB = (c_b + k_l * lnN) - (c_i + 1 * lnN)
    outF[k_l] = (dA, dB)
    print(f"  {lab}")
    print(f"    ΔAIC(ΛCDM−IDCM) = {dA:+8.4f}     ΔBIC = {dB:+8.4f}")
chk("F1  ★ O91 ΔAIC = +3.0986", abs(outF[3][0] - 3.0986) < 0.02, f"{outF[3][0]:+.4f}")
chk("F2  ★ O91 ΔBIC = +13.9766", abs(outF[3][1] - 13.9766) < 0.05, f"{outF[3][1]:+.4f}")
chk("F3  ★ 保守 convention (k=2) 下 IDCM 仍勝", outF[2][0] > 0 and outF[2][1] > 0,
    f"ΔAIC={outF[2][0]:+.4f} ΔBIC={outF[2][1]:+.4f}")
note("★ H0 同 M 在 SN 光度距離下**完全簡併** (只乘常數) ⟹ H0 不可由 SNe 辨識, "
     "有效參數 = (Ωm, M) = 2 ⟹ 保守值 ΔAIC +1.10 / ΔBIC +6.54, 方向不變。")

# =====================================================================
print("\n" + "=" * 78)
print("G. ★ 新發現 — α 嘅 z-分段不一致 (anchor vs 高 z)")
print("=" * 78)
da = a_hi - a_lo
sda = math.sqrt(s_hi ** 2 + s_lo ** 2)
print(f"  α(z>=0.1) = {a_hi:+.4f} ± {s_hi:.4f}   α(z<0.1) = {a_lo:+.4f} ± {s_lo:.4f}")
print(f"  Δα = {da:+.4f} ± {sda:.4f}   ⟹  不一致 = {da/sda:+.2f}σ")
chk("G1  ★★ α 兩段不一致 ≥ 2.5σ (新開放項)", da / sda >= 2.5, f"{da/sda:+.2f}σ")
# 三段細分 (睇係唔係單調)
print("\n  三段細分 (檢 α(z) 單調性):")
bins = [('z<0.03', Z < 0.03), ('0.03<=z<0.1', (Z >= 0.03) & (Z < 0.1)),
        ('0.1<=z<0.3', (Z >= 0.1) & (Z < 0.3)), ('z>=0.3', Z >= 0.3)]
vals = []
for lab, mk in bins:
    if mk.sum() < 20:
        print(f"    {lab:14s} N={int(mk.sum()):3d}  (樣本太少, 略)")
        continue
    a, s, M, c = gls_alpha(mk)
    vals.append((lab, a, s, int(mk.sum())))
    print(f"    {lab:14s} N={int(mk.sum()):4d}  α = {a:+.4f} ± {s:.4f}  z = {a/s:+.2f}σ")
mono = all(vals[k][1] <= vals[k + 1][1] for k in range(len(vals) - 1))
rev = all(vals[k][1] >= vals[k + 1][1] for k in range(len(vals) - 1))
print(f"  ⟹ 單調遞增: {mono} | 單調遞減: {rev} | "
      f"{'非單調 (α(z) 唔係簡單趨勢)' if not (mono or rev) else '單調'}")
chk("G2  α(z) 唔係單調趨勢 (兩段差異唔可以外推為演化律)", not (mono or rev), f"mono={mono} rev={rev}")
note("★ 判讀: 低 z 段 (α, M) 近完全簡併 ⟹ α_lo 嘅 −2.4σ 拉扯唔可以當『物理負 α』; "
     "但兩段**互不相容** (2.8σ) 本身係事實, 需更高精度低 z 錨定或外部校準裁決。")

# =====================================================================
print("\n" + "=" * 78)
print(f"O76/30 殘留攻堅 [v3]: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL:
        print("   -", f)
print("=" * 78)

out = {
    'N': N, 'n_anchor': n_lo, 'n_highz': n_hi,
    'table': {k: {kk: float(vv) for kk, vv in v.items()} for k, v in tab.items()},
    'delta_planck': {lab: dplanck(lab) for lab, _ in segs},
    'delta_best': {lab: dbest(lab) for lab, _ in segs},
    'alpha_gls': {k: {'alpha': v[0], 'sigma': v[1], 'M': v[2], 'chi2': v[3]} for k, v in resC.items()},
    'survey_alpha_gls': {str(s): {'alpha': alg[s][0], 'sigma': alg[s][1], 'n': alg[s][2]} for s in surveys},
    'consistency_chi2_grid': c_grid, 'consistency_chi2_gls': c_gls,
    'consistency_chi2_good': c4, 'n_good_surveys': len(good),
    'alpha_hi': a_hi, 'sigma_hi': s_hi, 'alpha_lo': a_lo, 'sigma_lo': s_lo,
    'alpha_seg_tension_sigma': da / sda,
    'runs_z': zr, 'spearman_all': rho, 'spearman_hi': rho2,
    'dAIC_k3': outF[3][0], 'dBIC_k3': outF[3][1], 'dAIC_k2': outF[2][0], 'dBIC_k2': outF[2][1],
    'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL,
}
with open(BASE / 'data' / '30_residual_push.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/30_residual_push.json")
sys.exit(1 if FAIL else 0)
