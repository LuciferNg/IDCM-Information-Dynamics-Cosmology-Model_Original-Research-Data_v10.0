#!/usr/bin/env python3
"""
11_cross_o42_desmear_reconciliation.py — O8 殘留 R4 真正內容 + 跨 O 對帳
=========================================================================
兩個獨立去卷積估計 (同一 SMICA 圖、同一冷斑) 給出唔同本徵尺寸:

  O8  (scripts/05): HWHM² vs σ_smooth² 多尺度外推 → HWHM_int = 4.1477°  (σ_int = 3.522°)
  O42 (docs/04)   : 4.17° 單尺度 Gaussian fit (A 固定 134.2) → σ_fit = 4.08°
                    → σ_int = √(4.08² − 1.771²) = 3.676° → FWHM 8.66° (HWHM 4.328°)
  差: HWHM 4.328 vs 4.1477 = +4.34%

本腳本在同一管線 (同中心/同 bin/同 map) 同時跑兩個估計器, 逐項隔離差異來源:
  E1 O8 原法: HWHM² = HWHM_int² + 2ln2·σ_s²  (尺度 ≤3°/≤7° 兩種擬合窗)
  E2 O42 原法: 固定 A=134.2, 只 fit σ, 無背景 ⟹ σ_int = √(σ_fit² − σ_kernel²)
  E3 O42 變體: 自由 A + 自由 C(背景)
  E4 E2/E3 逐尺度 (0.5–10°) → 檢查單尺度估計嘅穩定性

判據 (先寫死): 若 E2 在 s=4.17 復現 σ_fit≈4.08° ⟹ 差異源自方法而非數據;
              若 E3 (自由背景) 收斂到 E1 嘅 σ_int ⟹ 4.3% 差 = 固定 A/無背景 造成嘅偏差。
"""
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
BASE = _IDCM_REPO + "/open_problems_fresh/o8_scale_radius"
import json, math
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy import stats

A_EDGE, R_PRED = 26.091346, 26.091346/(2*np.pi)
SCALES = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 4.17, 5.0, 7.0, 10.0]
SIG2FWHM = 2*math.sqrt(2*math.log(2))       # 2.3548
A_O42 = 134.2                                # O42 固定幅度 (μK)

nodes = np.loadtxt(_IDCM_REPO + "/main_problems/p4_cmb_cold_spot/data/a5_nodes.txt")
sc = SkyCoord(ra=nodes[:, 0]*u.deg, dec=nodes[:, 1]*u.deg, frame='icrs')
l0, b0 = sc.galactic.l.deg[0], sc.galactic.b.deg[0]
cache = _IDCM_REPO + "/open_problems_fresh/o5_catalog_compare/data/smooth_cache"

bins = np.linspace(0, 15, 150)              # 0.1° bins (同 scripts/05)
rc = 0.5*(bins[1:]+bins[:-1])

def profile(fn):
    m = hp.remove_dipole(hp.read_map(fn, field=0))*1e6      # μK
    nside = hp.get_nside(m)
    vec = hp.ang2vec(l0, b0, lonlat=True)
    pix = hp.query_disc(nside, vec, np.radians(15))
    pv = np.array(hp.pix2vec(nside, pix)).T
    ang = np.degrees(np.arccos(np.clip(pv @ vec, -1, 1)))
    val = m[pix]
    idx = np.digitize(ang, bins[1:-1])
    prof, cnt = np.zeros(149), np.zeros(149)
    np.add.at(prof, idx, val); np.add.at(cnt, idx, 1)
    return rc, prof/np.maximum(cnt, 1)

def hwhm_of(r, v):
    T0 = v[0]; target = T0/2
    for j in range(1, len(v)):
        if (v[j]-target)*(v[j-1]-target) <= 0:
            t = (target-v[j-1])/(v[j]-v[j-1])
            return r[j-1] + t*(r[j]-r[j-1])
    return np.nan

def fit_gauss(r, y, free_amp=True, free_bg=False, rmax=15.0):
    """y = A·exp(−r²/2σ²) + C ; 回傳 A, σ, C, chi2"""
    m = r <= rmax
    x, yy = r[m], y[m]
    best = None
    for sg in np.arange(0.3, 12.0, 0.01):
        g = np.exp(-x**2/(2*sg**2))
        cols = [g] if free_amp else [g]
        if free_bg:
            M = np.column_stack(cols + [np.ones_like(x)])
        else:
            M = np.column_stack(cols)
        if not free_amp:
            # A 固定; 只 fit σ (必要時背景)
            A = -A_O42
            resid = yy - A*g - (0 if not free_bg else 0)
            if free_bg:
                C = float(np.mean(yy - A*g)); resid = yy - A*g - C
            else:
                C = 0.0
            chi2 = float(resid @ resid)
            cand = (A, float(sg), C, chi2)
        else:
            coef, *_ = np.linalg.lstsq(M, yy, rcond=None)
            res = yy - M @ coef
            chi2 = float(res @ res)
            cand = (float(coef[0]), float(sg), float(coef[1]) if free_bg else 0.0, chi2)
        if best is None or chi2 < best[3]:
            best = cand
    return best

print("="*76)
print(f"O8 ↔ O42 去卷積對帳    R_pred = a/2π = {R_PRED:.4f}°   中心 (l,b)=({l0:.2f},{b0:.2f})")
print("="*76)

P = {}
for s in SCALES:
    r, v = profile(f"{cache}/smica2_smooth{s}.fits")
    P[s] = (r, v)
    print(f"  {s:>5}°: T0={v[0]:+8.2f} μK  HWHM={hwhm_of(r, v):.4f}°")

# ---------- E1: O8 多尺度 σ² 外推 ----------
s_arr = np.array(SCALES)
sig_s = s_arr/SIG2FWHM
hw = np.array([hwhm_of(*P[s]) for s in SCALES])
E1 = {}
for lab, thr in [("≤3.0° (O8 原窗)", 3.0), ("≤7.0°", 7.0), ("全部", 10.0)]:
    m = s_arr <= thr
    sl, ic, rval, pval, serr = stats.linregress(sig_s[m]**2, hw[m]**2)
    h_int = math.sqrt(max(0.0, ic))
    # σ = HWHM/√(2ln2)  (HWHM = √(2ln2)·σ)   ★修正: 原本誤寫成 ×0.5
    E1[lab] = dict(slope=float(sl), intercept=float(ic), R2=float(rval**2),
                   hwhm_int=float(h_int), sigma_int=float(h_int/math.sqrt(2*math.log(2))),
                   dev_pred=float((h_int-R_PRED)/R_PRED*100))
    print(f"\n[E1 {lab}] HWHM²={ic:.4f}+{sl:.4f}σ²  R²={rval**2:.4f}  ⟹ HWHM_int={h_int:.4f}° (σ_int={E1[lab]['sigma_int']:.4f}°)  dev={E1[lab]['dev_pred']:+.3f}%")

# ---------- E2/E3: O42 單尺度 / 逐尺度 ----------
E2, E3 = {}, {}
for s in SCALES:
    r, v = P[s]
    sk = s/SIG2FWHM
    A2, sg2, C2, chi2 = fit_gauss(r, v, free_amp=False, free_bg=False)
    A3, sg3, C3, chi23 = fit_gauss(r, v, free_amp=True, free_bg=True)
    si2 = math.sqrt(max(0.0, sg2**2 - sk**2)); si3 = math.sqrt(max(0.0, sg3**2 - sk**2))
    E2[s] = dict(sigma_fit=float(sg2), sigma_kernel=float(sk), sigma_int=float(si2),
                 hwhm_int=float(si2*math.sqrt(2*math.log(2))))
    E3[s] = dict(A=float(A3), sigma_fit=float(sg3), C=float(C3), sigma_int=float(si3),
                 hwhm_int=float(si3*math.sqrt(2*math.log(2))))
    print(f"  [s={s:>5}°] E2 固定A: σ_fit={sg2:.4f} σ_int={si2:.4f} HWHM_int={E2[s]['hwhm_int']:.4f} | "
          f"E3 自由(A={A3:+.1f},C={C3:+.1f}): σ_fit={sg3:.4f} σ_int={si3:.4f} HWHM_int={E3[s]['hwhm_int']:.4f}")

print("\n" + "="*76)
print("判決")
print("="*76)
print(f"  O42 宣稱 σ_fit(4.17°)=4.08° → 本腳本復現: {E2[4.17]['sigma_fit']:.4f}° (固定A, 無背景)")
print(f"  O42 宣稱 σ_int=3.676° → 本腳本復現: {E2[4.17]['sigma_int']:.4f}°  (HWHM_int={E2[4.17]['hwhm_int']:.4f}°)")
print(f"  O8 E1 (≤3°窗) σ_int={E1['≤3.0° (O8 原窗)']['sigma_int']:.4f}° → HWHM_int={E1['≤3.0° (O8 原窗)']['hwhm_int']:.4f}°")
print(f"  E3 自由背景在 4.17°: σ_int={E3[4.17]['sigma_int']:.4f}° → HWHM_int={E3[4.17]['hwhm_int']:.4f}°, C={E3[4.17]['C']:+.1f} μK")
h_e1 = E1['≤3.0° (O8 原窗)']['hwhm_int']; h_e2 = E2[4.17]['hwhm_int']; h_e3 = E3[4.17]['hwhm_int']
print(f"\n  差額: E2−E1 = {(h_e2-h_e1)/h_e1*100:+.2f}% ;  E3−E1 = {(h_e3-h_e1)/h_e1*100:+.2f}%")
print(f"  對 R_pred={R_PRED:.4f}°: E1 dev {(h_e1-R_PRED)/R_PRED*100:+.3f}% ; E2 dev {(h_e2-R_PRED)/R_PRED*100:+.3f}% ; E3 dev {(h_e3-R_PRED)/R_PRED*100:+.3f}%")
concl = ("固定A/無背景 (E2) 造成偏差; 自由背景 (E3) 回到 E1 附近"
         if abs(h_e3-h_e1) < abs(h_e2-h_e1) else "E2/E3 同向偏離 E1 ⟹ 方法差異非來自背景設定")
print(f"\n  ⟹ {concl}")

with open(BASE + "/data/cross_o42_reconciliation.json", "w") as f:
    json.dump(dict(r_pred=float(R_PRED), center=[float(l0), float(b0)], scales=SCALES,
                   hwhm_measured={str(s): float(hw[i]) for i, s in enumerate(SCALES)},
                   E1=E1, E2={str(k): v for k, v in E2.items()}, E3={str(k): v for k, v in E3.items()},
                   conclusion=concl), f, indent=2, ensure_ascii=False)
with open(BASE + "/data/cross_o42_reconciliation.txt", "w") as f:
    f.write("# O8 <-> O42 desmear reconciliation\n")
    f.write(f"# R_pred={R_PRED:.6f}  center=({l0:.3f},{b0:.3f})\n")
    for s in SCALES:
        f.write(f"# HWHM({s})={hw[list(SCALES).index(s)]:.4f}\n")
    for lab, d in E1.items():
        f.write(f"# E1 {lab}: HWHM_int={d['hwhm_int']:.4f} sigma_int={d['sigma_int']:.4f} R2={d['R2']:.4f} dev={d['dev_pred']:+.3f}%\n")
    for s in SCALES:
        f.write(f"# E2 {s}: sigma_fit={E2[s]['sigma_fit']:.4f} sigma_int={E2[s]['sigma_int']:.4f} HWHM_int={E2[s]['hwhm_int']:.4f}\n")
        f.write(f"# E3 {s}: A={E3[s]['A']:.2f} C={E3[s]['C']:+.2f} sigma_fit={E3[s]['sigma_fit']:.4f} sigma_int={E3[s]['sigma_int']:.4f} HWHM_int={E3[s]['hwhm_int']:.4f}\n")
    f.write(f"# CONCLUSION: {concl}\n")
print("\n✅ 已存: data/cross_o42_reconciliation.json + .txt")