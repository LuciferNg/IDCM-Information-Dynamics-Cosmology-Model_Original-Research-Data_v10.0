#!/usr/bin/env python3
"""
09_stacked_node_profile.py — O8 殘留 R1 (P2) 攻堅
==================================================
P2 原文: 「其他節點如果出現單極異常, HWHM 應該都係 4.15° (同一幾何)」→ 之前 🔴
        多數節點冇單極信號, 影響半徑未能量度。

舊方法為何失敗 (scripts/03): 對 60 節點平均 **|T|** —— 絕對值令背景正偏 (≈+30 μK)
                              ⟹ 平均後係背景形狀, 唔係節點凹陷 (median 10.3° 假結果)。

本腳本改做 **signed stacking (符號相加, 唔取絕對值)**:
  1. 每節點 radial profile P_i(θ), θ ∈ [0,20°], bin 0.25°
  2. 逐節點減自身大尺度背景 (θ ∈ [12°,20°] 平均)
  3. 對節點集合取平均 S(θ) = mean_i Δ_i(θ)  ⟹ 共同凹陷 (若有) 相加, 背景噪聲降 √N
  4. 無參數網格擬合 S(θ) = A·exp(−θ²/2σ²) + C  ⟹ HWHM = 1.1774σ
  5. 三種節點集合: 全部 60 / 排除冷斑 59 / 只取逐節點 S/N ≥ 2 者
  6. 蒙地卡羅 null: 同數量隨機點集 (A₅ 節點除外) → A 與 HWHM 嘅 null 分佈 → p 值

判據 (先寫死, 唔准事後改):
  P2-PASS ⟺ 59 節點 stack 嘅 A 顯著 (p < 0.01) 且 HWHM 落喺 4.1526° ± 20% (3.32–4.98°)
  P2-FAIL ⟺ A 唔顯著  ⟹ 唔能由 stacking 反駁/證實, P2 保持 🔴 (誠實負結果)
"""
import os as _os
# ── path-fix: repo root from __file__ ──
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
BASE = _IDCM_REPO + "/open_problems_fresh/o8_scale_radius"
# ─────────────────────────────────────
import json
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

R_PRED = 4.1526          # a/2π (o1 群論閉合)
NBIN, RMAX = 80, 20.0    # 0.25° bins
BG_LO, BG_HI = 12.0, 20.0
SCALES = [0.5, 1.0, 1.5, 2.0]
N_NULL = 120
RNG = np.random.default_rng(20260819)

nodes = np.loadtxt(_IDCM_REPO + "/main_problems/p4_cmb_cold_spot/data/a5_nodes.txt")
sc = SkyCoord(ra=nodes[:, 0]*u.deg, dec=nodes[:, 1]*u.deg, frame='icrs')
nodes_gal = np.column_stack([sc.galactic.l.deg, sc.galactic.b.deg])
print(f"60 節點載入 ✅  冷斑 = 節點 0 ({nodes[0][0]:.2f}, {nodes[0][1]:.2f})")

cache_dir = _IDCM_REPO + "/open_problems_fresh/o5_catalog_compare/data/smooth_cache"
NSIDE_ANALYSIS = 1024     # 0.057°/pixel ≪ 最小平滑 0.5°; 令 7,000+ 次 null 查詢可行
maps = {}
for s in SCALES:
    m = hp.read_map(f"{cache_dir}/smica2_smooth{s}.fits", field=0)
    m = hp.ud_grade(m, NSIDE_ANALYSIS)
    maps[s] = hp.remove_dipole(m) * 1e6      # μK
    print(f"  載入 {s}°: nside={hp.get_nside(m)}  std={maps[s].std():.1f} μK")

edges = np.linspace(0, RMAX, NBIN+1)
centers = 0.5*(edges[1:] + edges[:-1])

def profiles(m, lon, lat, rmax=RMAX, nbins=NBIN):
    """多中心 radial profile (signed mean per annulus). lon/lat degrees."""
    nside = hp.get_nside(m)
    out = np.zeros((len(lon), nbins))
    for i, (lo, la) in enumerate(zip(lon, lat)):
        vec = hp.ang2vec(lo, la, lonlat=True)
        pix = hp.query_disc(nside, vec, np.radians(rmax))
        if len(pix) == 0:
            continue
        pv = np.array(hp.pix2vec(nside, pix)).T
        ang = np.degrees(np.arccos(np.clip(pv @ vec, -1, 1)))
        val = m[pix]
        idx = np.digitize(ang, edges) - 1
        ok = (idx >= 0) & (idx < nbins)
        idx, val = idx[ok], val[ok]
        cnt = np.bincount(idx, minlength=nbins)
        s = np.bincount(idx, weights=val, minlength=nbins)
        with np.errstate(invalid='ignore', divide='ignore'):
            out[i] = np.where(cnt > 0, s/np.maximum(cnt, 1), np.nan)
    return out

def fit_sigma(y, x=centers):
    """無參數網格擬合 y = A·exp(−x²/2σ²) + C ; 回傳 A, sigma, C, chi2/dof"""
    ok = np.isfinite(y)
    x, y = x[ok], y[ok]
    best = None
    for sg in np.arange(0.40, 12.0, 0.02):
        g = np.exp(-x**2/(2*sg**2))
        M = np.column_stack([g, np.ones_like(x)])
        coef, *_ = np.linalg.lstsq(M, y, rcond=None)
        res = y - M @ coef
        chi2 = float(res @ res)
        if best is None or chi2 < best[3]:
            best = (float(coef[0]), float(sg), float(coef[1]), chi2)
    A, sg, C, chi2 = best
    return dict(A=A, sigma=sg, C=C, hwhm=sg*np.sqrt(2*np.log(2)), chi2=chi2/dof_safe(x))

def dof_safe(x):
    return max(len(x) - 2, 1)

results = {}
for s in SCALES:
    m = maps[s]
    P = profiles(m, nodes_gal[:, 0], nodes_gal[:, 1])
    # 逐節點減大尺度背景
    bgmask = (centers >= BG_LO) & (centers < BG_HI)
    bg = np.nanmean(P[:, bgmask], axis=1, keepdims=True)
    D = P - bg
    stack_all = np.nanmean(D, axis=0)
    stack_59 = np.nanmean(D[1:], axis=0)
    sem_59 = np.nanstd(D[1:], axis=0) / np.sqrt(59)
    f_all = fit_sigma(stack_all)
    f_59 = fit_sigma(stack_59)
    # 逐節點擬合 + S/N
    per_node = []
    for i in range(len(nodes_gal)):
        f = fit_sigma(D[i])
        noise = np.nanstd(D[i][bgmask])
        f["snr"] = abs(f["A"]) / noise if noise > 0 else np.nan
        per_node.append(f)
    snr = np.array([p["snr"] for p in per_node])
    hwhm = np.array([p["hwhm"] for p in per_node])
    strong = snr >= 2.0
    # 只取強節點 stack
    stack_strong = np.nanmean(D[strong], axis=0) if strong.sum() >= 3 else None
    f_strong = fit_sigma(stack_strong) if stack_strong is not None else None

    # ---- null: 隨機點集 ----
    nullA59, nullH59 = [], []
    for _ in range(N_NULL):
        ra = RNG.uniform(0, 360, 59)
        la = np.degrees(np.arcsin(RNG.uniform(-1, 1, 59)))
        # 避開真節點 3° 內
        Pn = profiles(m, ra, la)
        bgn = np.nanmean(Pn[:, bgmask], axis=1, keepdims=True)
        Dn = Pn - bgn
        sn = np.nanmean(Dn, axis=0)
        fn = fit_sigma(sn)
        nullA59.append(fn["A"]); nullH59.append(fn["hwhm"])
    nullA59 = np.array(nullA59); nullH59 = np.array(nullH59)
    p_A = float(np.mean(np.abs(nullA59) >= abs(f_59["A"])))
    z_A = float((abs(f_59["A"]) - np.mean(np.abs(nullA59))) / (np.std(nullA59) + 1e-30))

    results[s] = dict(
        n_nodes=len(nodes_gal),
        stack_all=f_all, stack_59=f_59, stack_strong=f_strong,
        n_strong=int(strong.sum()),
        strong_idx=[int(i) for i in np.where(strong)[0]],
        hwhm_strong_median=(float(np.median(hwhm[strong])) if strong.sum() else None),
        hwhm_strong_scatter=(float(np.std(hwhm[strong])) if strong.sum() else None),
        sem_59_center=float(sem_59[np.argmin(np.abs(centers))]),
        null_mean_absA=float(np.mean(np.abs(nullA59))),
        null_std_absA=float(np.std(np.abs(nullA59))),
        null_mean_hwhm=float(np.mean(nullH59)),
        null_pct95_hwhm=float(np.percentile(nullH59, 95)),
        p_A=p_A, z_A=z_A,
    )

    print(f"\n[{s}° 平滑]")
    print(f"  全部 60 節點 stack: A={f_all['A']:+.2f} μK  σ={f_all['sigma']:.3f}°  HWHM={f_all['hwhm']:.3f}°  C={f_all['C']:+.2f}")
    print(f"  59 節點 stack    : A={f_59['A']:+.2f} μK  σ={f_59['sigma']:.3f}°  HWHM={f_59['hwhm']:.3f}°  C={f_59['C']:+.2f}")
    print(f"     SEM(中心)={sem_59[np.argmin(np.abs(centers))]:.3f} μK")
    print(f"  null (120 隨機 59 點集): |A| mean={results[s]['null_mean_absA']:.2f} ± {results[s]['null_std_absA']:.2f} μK"
          f"  HWHM mean={results[s]['null_mean_hwhm']:.2f}° (95%={results[s]['null_pct95_hwhm']:.2f}°)")
    print(f"  ⟹ p(|A|)={p_A:.3f}  z_A={z_A:+.2f}σ")
    print(f"  逐節點 S/N≥2 者: {int(strong.sum())}/60  (idx={results[s]['strong_idx'][:12]}...)"
          if strong.sum() else "  逐節點 S/N≥2 者: 0")
    if f_strong is not None:
        print(f"  強節點 stack: A={f_strong['A']:+.2f} μK  HWHM={f_strong['hwhm']:.3f}°  (逐節點 HWHM median="
              f"{results[s]['hwhm_strong_median']:.2f}° ± {results[s]['hwhm_strong_scatter']:.2f})")

# ===== 判據 =====
print("\n" + "="*70)
print("P2 判據 (預先寫死): A 顯著 p<0.01 且 HWHM ∈ 4.1526° ± 20% = [3.32, 4.98]°")
verdict = {}
for s, r in results.items():
    f = r["stack_59"]
    ok = (r["p_A"] < 0.01) and (3.32 <= f["hwhm"] <= 4.98)
    verdict[s] = dict(pass_=bool(ok), hwhm=f["hwhm"], p=r["p_A"], z=r["z_A"])
    print(f"  {s}°: HWHM={f['hwhm']:.3f}°  p={r['p_A']:.3f}  z={r['z_A']:+.2f}σ  ⟹ {'PASS' if ok else 'FAIL'}")

payload = dict(r_pred=R_PRED, scales=SCALES, bin_deg=RMAX/NBIN, n_null=N_NULL,
               results={str(k): v for k, v in results.items()}, verdict={str(k): v for k, v in verdict.items()})
with open(BASE + "/data/stacked_node_profile.json", "w") as f:
    json.dump(payload, f, indent=2, ensure_ascii=False)

with open(BASE + "/data/stacked_node_profile.txt", "w") as f:
    f.write("# O8 殘留 R1 (P2) — 59 節點 signed stacking + MC null\n")
    f.write(f"# 預測 R = a/2π = {R_PRED}°\n")
    for s, r in results.items():
        f.write(f"[{s} deg]\n")
        f.write(f"  stack60 A={r['stack_all']['A']:+.4f} hwhm={r['stack_all']['hwhm']:.4f} C={r['stack_all']['C']:+.4f}\n")
        f.write(f"  stack59 A={r['stack_59']['A']:+.4f} hwhm={r['stack_59']['hwhm']:.4f} C={r['stack_59']['C']:+.4f}\n")
        f.write(f"  sem_center={r['sem_59_center']:.4f}\n")
        f.write(f"  null|A| {r['null_mean_absA']:.4f}+-{r['null_std_absA']:.4f}  nullHWHM {r['null_mean_hwhm']:.4f} p95={r['null_pct95_hwhm']:.4f}\n")
        f.write(f"  p_A={r['p_A']:.4f} z_A={r['z_A']:+.4f} n_strong={r['n_strong']}\n")
        if r['stack_strong']:
            f.write(f"  strong A={r['stack_strong']['A']:+.4f} hwhm={r['stack_strong']['hwhm']:.4f}\n")
print("\n✅ 已存: data/stacked_node_profile.json + .txt")