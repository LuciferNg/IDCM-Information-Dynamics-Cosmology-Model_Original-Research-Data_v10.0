#!/usr/bin/env python3
"""
13_node53_p2_candidate.py — O8 殘留 R1 (P2) 候選節點分析
=========================================================
scripts/12 匹配孔徑 (σ_t=3.53°) 結果: 除冷斑外, **節點 53** 在 0.5/1.0/2.0/4.17° 四尺度
皆 |z|≈3.9-4.0σ (幅度 ≈112 μK, 與冷斑同量級) ⟹ P2 首個候選。

本腳本回答 P2 嘅真問題:
  1. 節點 53 是否 **單極凹陷** (profile 回落至 ~0) — 節點 47 之前係「單調上升唔返零」= 大尺度結構, 唔算
  2. 其半峰半徑 HWHM 係幾多? 是否 = a/2π = 4.1526°?
  3. 去平滑 → 本徵半徑 (σ² 外推)
  4. **三圖交叉**: SMICA / NILC / Commander (皆 4.17° 平滑) 是否同一結構 (排除 ILC 殘留)

判據 (先寫死):
  P2-PASS ⟺ (a) profile 喺 ≤8° 內回落至 |T| < 30% 峰值  (c) 三圖一致 (同號 + 幅度差 <25%)
             (b) 本徵 HWHM ∈ 4.1526° ± 20% = [3.32, 4.98]°
  否則 = 候選被否 (大尺度結構 / ILC 殘留 / 尺寸不符)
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

R_PRED = 26.091346/(2*np.pi)
IDX = 53
SCALES = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 4.17, 5.0, 7.0, 10.0]
SIG2FWHM = 2*math.sqrt(2*math.log(2))
cache = _IDCM_REPO + "/open_problems_fresh/o5_catalog_compare/data/smooth_cache"

nodes = np.loadtxt(_IDCM_REPO + "/main_problems/p4_cmb_cold_spot/data/a5_nodes.txt")
sc = SkyCoord(ra=nodes[:, 0]*u.deg, dec=nodes[:, 1]*u.deg, frame='icrs')
l0, b0 = sc.galactic.l.deg[IDX], sc.galactic.b.deg[IDX]
print("="*76)
print(f"節點 {IDX}: ICRS ({nodes[IDX][0]:.3f}, {nodes[IDX][1]:.3f})  galactic ({l0:.2f}, {b0:.2f})")
print(f"預測影響半徑 R = a/2π = {R_PRED:.4f}°")
print("="*76)

bins = np.linspace(0, 15, 150); rc = 0.5*(bins[1:]+bins[:-1])

def prof_from_map(m):
    nside = hp.get_nside(m)
    vec = hp.ang2vec(l0, b0, lonlat=True)
    pix = hp.query_disc(nside, vec, np.radians(15))
    pv = np.array(hp.pix2vec(nside, pix)).T
    ang = np.degrees(np.arccos(np.clip(pv @ vec, -1, 1)))
    val = m[pix]*1e6
    idx = np.digitize(ang, bins[1:-1])
    s = np.zeros(149); c = np.zeros(149)
    np.add.at(s, idx, val); np.add.at(c, idx, 1)
    return rc, s/np.maximum(c, 1)

def hwhm_of(r, v):
    T0 = v[0]; tgt = T0/2
    for j in range(1, len(v)):
        if (v[j]-tgt)*(v[j-1]-tgt) <= 0:
            f = (tgt-v[j-1])/(v[j]-v[j-1])
            return r[j-1] + f*(r[j]-r[j-1])
    return np.nan

# ---- 1. 多尺度 profile (SMICA) ----
P, H = {}, {}
for s in SCALES:
    m = hp.remove_dipole(hp.read_map(f"{cache}/smica2_smooth{s}.fits", field=0))
    r, v = prof_from_map(m)
    P[s] = v; H[s] = hwhm_of(r, v)
    print(f"  {s:>5}°: T0={v[0]:+8.2f} μK  HWHM={H[s]:.4f}°  T(5°)={v[50]:+7.2f}  T(10°)={v[100]:+7.2f}  T(15°)={v[149-1]:+7.2f}")

# ---- 2. 是否單極凹陷 (回落) ----
v05 = P[0.5]; peak = abs(v05[0])
below = np.where(np.abs(v05) < 0.30*peak)[0]
r_return = rc[below[0]] if len(below) else np.nan
print(f"\n  [判 (a)] 峰值 {peak:.1f} μK; |T| 首次跌至 <30% 峰值 嘅半徑 = {r_return:.2f}°")
print(f"           T(15°) = {v05[-1]:+.1f} μK = {v05[-1]/peak*100:+.1f}% 峰值")

# ---- 3. 去平滑 σ² 外推 ----
s_arr = np.array(SCALES); hw = np.array([H[s] for s in SCALES])
sig_s = s_arr/SIG2FWHM
E1 = {}
for lab, thr in [("≤3.0°", 3.0), ("≤7.0°", 7.0), ("全部", 10.0)]:
    mk = s_arr <= thr
    sl, ic, rval, pval, serr = stats.linregress(sig_s[mk]**2, hw[mk]**2)
    hi = math.sqrt(max(0.0, ic))
    E1[lab] = dict(hwhm_int=float(hi), R2=float(rval**2),
                   dev=float((hi-R_PRED)/R_PRED*100), serr=float(serr))
    print(f"  [判 (b)] {lab} 窗: HWHM_int = {hi:.4f}°  (R²={rval**2:.3f}, dev vs 預測 {E1[lab]['dev']:+.2f}%)")

# ---- 4. 三圖交叉 (4.17° 平滑) ----
maps17 = {"SMICA": f"{cache}/smica2_smooth4.17.fits",
          "NILC": f"{cache}/nilc2_smooth4.17.fits",
          "Commander": f"{cache}/commander_smooth4.17.fits"}
X = {}
for nm, fn in maps17.items():
    if not _os.path.exists(fn):
        print(f"  ⚠️ 缺 {nm}"); continue
    m = hp.remove_dipole(hp.read_map(fn, field=0))
    r, v = prof_from_map(m)
    X[nm] = dict(T0=float(v[0]), hwhm=float(hwhm_of(r, v)))
    print(f"  [判 (c)] {nm:<10}: T0={v[0]:+8.2f} μK  HWHM={X[nm]['hwhm']:.3f}°")

if len(X) >= 2:
    vals = [d["T0"] for d in X.values()]
    spread = (max(vals)-min(vals))/abs(np.mean(vals))*100
    same_sign = all(np.sign(x) == np.sign(vals[0]) for x in vals)
    print(f"           幅度 {np.mean(vals):+.1f} ± spread {spread:.1f}% ; 同號={same_sign}")

# ---- 判決 ----
ok_a = np.isfinite(r_return) and r_return <= 8.0
ok_b = any(3.32 <= d["hwhm_int"] <= 4.98 for d in E1.values())
ok_c = (len(X) >= 2 and all(np.sign(d["T0"]) == np.sign(X[list(X)[0]]["T0"]) for d in X.values())
        and (max(d["T0"] for d in X.values())-min(d["T0"] for d in X.values()))/abs(np.mean([d["T0"] for d in X.values()]))*100 < 25)
print("\n" + "="*76)
print(f"  判 (a) 單極凹陷 (≤8° 回落): {'PASS' if ok_a else 'FAIL'} (r_return={r_return:.2f}°)")
print(f"  判 (b) 本徵 HWHM 落 [3.32,4.98]: {'PASS' if ok_b else 'FAIL'} (" +
      ", ".join(f"{k}:{d['hwhm_int']:.2f}°" for k, d in E1.items()) + ")")
print(f"  判 (c) 三圖一致: {'PASS' if ok_c else 'FAIL'}")
verdict = "P2-PASS (節點 53 係合格單極凹陷, 半徑合預測)" if (ok_a and ok_b and ok_c) else "P2-候選被否"
print(f"  ⟹ {verdict}")
print("="*76)

with open(BASE + "/data/node53_p2_candidate.json", "w") as f:
    json.dump(dict(node_index=IDX, icrs=[float(nodes[IDX][0]), float(nodes[IDX][1])],
                   gal=[float(l0), float(b0)], r_pred=float(R_PRED), scales=SCALES,
                   T0={str(k): float(P[k][0]) for k in SCALES},
                   hwhm={str(k): float(H[k]) for k in SCALES},
                   r_return=float(r_return) if np.isfinite(r_return) else None,
                   E1={k: v for k, v in E1.items()}, cross_maps=X,
                   checks=dict(a=bool(ok_a), b=bool(ok_b), c=bool(ok_c)), verdict=verdict),
              f, indent=2, ensure_ascii=False)
with open(BASE + "/data/node53_p2_candidate.txt", "w") as f:
    f.write(f"# node {IDX} P2 candidate; gal=({l0:.2f},{b0:.2f}); R_pred={R_PRED:.4f}\n")
    for s in SCALES:
        f.write(f"# {s}deg T0={P[s][0]:+.2f} HWHM={H[s]:.4f}\n")
    f.write(f"# r_return={r_return:.2f}\n")
    for k, d in E1.items():
        f.write(f"# E1 {k}: HWHM_int={d['hwhm_int']:.4f} R2={d['R2']:.4f} dev={d['dev']:+.2f}%\n")
    for k, d in X.items():
        f.write(f"# map {k}: T0={d['T0']:+.2f} HWHM={d['hwhm']:.4f}\n")
    f.write(f"# checks a={ok_a} b={ok_b} c={ok_c}\n# VERDICT: {verdict}\n")
print("\n✅ 已存: data/node53_p2_candidate.json + .txt")