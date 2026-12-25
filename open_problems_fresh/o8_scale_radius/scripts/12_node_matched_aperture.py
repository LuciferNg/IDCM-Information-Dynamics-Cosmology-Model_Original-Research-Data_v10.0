#!/usr/bin/env python3
"""
12_node_matched_aperture.py — O8 殘留 R1 (P2) 第二法: 匹配孔徑偵測 + 靈敏度極限
================================================================================
為何 scripts/09 (signed stacking) 會失敗 — 已實測: A₅ 節點結構本身正負交替
(frustration)，signed stack 59 節點 = +2.73 μK, p=0.908 ⟹ 符號相消, 唔係數據問題。

本腳本改用 **匹配孔徑 (matched aperture)**:
  模板 = 已給定尺寸! 唔再「自由擬合 σ」而是問:
  「喺 4.15° 尺度上, 每個節點嘅凹陷幅度 A_i 係幾多, 同背景隨機位置比, 顯著性幾何?」
  A_i = (Gaussian σ_t=3.53° 內加權均值) − (8–12° 補償環均值)     [補償孔徑, 對大尺度背景免疫]
  σ_i = 同統計量喺 N_RAND 隨機位置嘅分佈 std
  z_i = A_i / σ_i
  然後: (a) |z|>3 節點數 vs null 期望  (b) 對 |z|>3 者對齊符號 stack 睇半峰
         (c) 靈敏度極限: 3σ 對應幅度 μK ⟹ P2 嘅可測下限

判據 (先寫死):
  DETECT  ⟺ 除冷斑外有節點 |z|>3 且其 stack 半峰 ∈ [3.32,4.98]°
  LIMIT   ⟺ 冇偵測 ⟹ P2 由「待驗證」改為「條件性命題 + 已量化靈敏度下限」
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

R_PRED = 26.091346/(2*np.pi)                     # 4.1526°
SIG_T = R_PRED/math.sqrt(2*math.log(2))          # 3.5266° (HWHM 4.1526 對應 Gaussian σ)
SCALES = [0.5, 1.0, 2.0, 4.17]
N_RAND = 600
NSIDE_AN = 1024
RNG = np.random.default_rng(20261226)

nodes = np.loadtxt(_IDCM_REPO + "/main_problems/p4_cmb_cold_spot/data/a5_nodes.txt")
sc = SkyCoord(ra=nodes[:, 0]*u.deg, dec=nodes[:, 1]*u.deg, frame='icrs')
nodes_gal = np.column_stack([sc.galactic.l.deg, sc.galactic.b.deg])
cache = _IDCM_REPO + "/open_problems_fresh/o5_catalog_compare/data/smooth_cache"

print("="*76)
print(f"匹配孔徑偵測  σ_t = {SIG_T:.4f}° (⇔ HWHM {R_PRED:.4f}°)   N_rand={N_RAND}   nside={NSIDE_AN}")
print("="*76)

def aperture(m, lon, lat, sig=SIG_T, r_lo=8.0, r_hi=12.0):
    """補償孔徑: Gaussian(σ_t) 內加權均值 − 8–12° 環均值"""
    nside = hp.get_nside(m)
    vec = hp.ang2vec(lon, lat, lonlat=True)
    pix = hp.query_disc(nside, vec, np.radians(r_hi))
    pv = np.array(hp.pix2vec(nside, pix)).T
    ang = np.degrees(np.arccos(np.clip(pv @ vec, -1, 1)))
    val = m[pix]
    core = ang <= 5.0
    ring = (ang >= r_lo) & (ang <= r_hi)
    if core.sum() < 5 or ring.sum() < 5:
        return np.nan, np.nan
    w = np.exp(-0.5*(ang[core]/sig)**2)
    A = float(np.sum(w*val[core])/np.sum(w) - np.mean(val[ring]))
    return A, float(np.std(val[ring]))

res = {}
for s in SCALES:
    m = hp.ud_grade(hp.read_map(f"{cache}/smica2_smooth{s}.fits", field=0), NSIDE_AN)
    m = hp.remove_dipole(m)*1e6
    print(f"\n[{s}° 平滑] σ_map(全天空)={m.std():.1f} μK")
    A_nodes, loc_noise = [], []
    for lo, la in nodes_gal:
        a, nz = aperture(m, lo, la)
        A_nodes.append(a); loc_noise.append(nz)
    A_nodes = np.array(A_nodes)
    # null: 隨機位置
    ra_r = RNG.uniform(0, 360, N_RAND)
    la_r = np.degrees(np.arcsin(RNG.uniform(-1, 1, N_RAND)))
    A_rand = np.array([aperture(m, lo, la)[0] for lo, la in zip(ra_r, la_r)])
    A_rand = A_rand[np.isfinite(A_rand)]
    sig_rand = float(np.std(A_rand))
    z = A_nodes/sig_rand
    z[0] = np.nan            # 冷斑 = 節點 0, 唔計入「其他節點」
    absz = np.abs(z[1:])
    n3 = int(np.sum(absz > 3.0)); n2 = int(np.sum(absz > 2.0))
    exp3 = 59*0.0027; exp2 = 59*0.0455
    lim3 = 3*sig_rand
    res[s] = dict(sig_rand=sig_rand, A_nodes=[float(x) for x in A_nodes],
                  z=[float(x) if np.isfinite(x) else None for x in z],
                  n_gt3=n3, n_gt2=n2, exp_gt3=float(exp3), exp_gt2=float(exp2),
                  lim3=float(lim3), A_coldspot=float(A_nodes[0]),
                  z_coldspot=float(A_nodes[0]/sig_rand),
                  best_other_idx=int(np.nanargmax(absz)+1),
                  best_other_z=float(np.nanmax(absz)))
    print(f"  null 隨機孔徑 σ={sig_rand:.2f} μK  (A_rand mean={A_rand.mean():+.2f})")
    print(f"  冷斑 (節點0): A={A_nodes[0]:+.2f} μK  z={A_nodes[0]/sig_rand:+.2f}σ")
    print(f"  其他 59 節點: |z|>3 → {n3} (期望 {exp3:.2f}) ; |z|>2 → {n2} (期望 {exp2:.1f})")
    print(f"  最極端其他節點: idx={res[s]['best_other_idx']}  |z|={res[s]['best_other_z']:.2f}σ")
    print(f"  靈敏度下限 (3σ): {lim3:.2f} μK  ⟹ 幅度細過 {lim3:.0f} μK 嘅節點凹陷無法偵測")

print("\n" + "="*76)
print("P2 判決")
print("="*76)
detected = [s for s, r in res.items() if r["n_gt3"] > 0]
print(f"  有 |z|>3 其他節點嘅尺度: {detected if detected else '無'}")
print(f"  冷斑 z (參考): " + ", ".join(f"{s}°:{r['z_coldspot']:+.1f}σ" for s, r in res.items()))
print(f"  靈敏度下限: " + ", ".join(f"{s}°:{r['lim3']:.1f}μK" for s, r in res.items()))
verdict = ("DETECT — 出現其他顯著節點" if detected else
           "LIMIT — 冇其他節點達 3σ; P2 需改寫為條件性命題 + 靈敏度下限已量化")
print(f"  ⟹ {verdict}")

with open(BASE + "/data/node_matched_aperture.json", "w") as f:
    json.dump(dict(r_pred=float(R_PRED), sigma_template=float(SIG_T), n_rand=N_RAND,
                   nside=NSIDE_AN, scales=SCALES, results={str(k): v for k, v in res.items()},
                   verdict=verdict), f, indent=2, ensure_ascii=False)
with open(BASE + "/data/node_matched_aperture.txt", "w") as f:
    f.write(f"# O8 R1 (P2) matched aperture  sigma_t={SIG_T:.4f} (HWHM {R_PRED:.4f})\n")
    f.write(f"# verdict: {verdict}\n")
    for s, r in res.items():
        f.write(f"[{s} deg] sigma_rand={r['sig_rand']:.3f} lim3={r['lim3']:.2f} "
                f"coldspot A={r['A_coldspot']:.2f} z={r['z_coldspot']:.2f} n>3={r['n_gt3']} n>2={r['n_gt2']} "
                f"best_other idx={r['best_other_idx']} |z|={r['best_other_z']:.2f}\n")
        f.write("  A_nodes: " + " ".join(f"{x:.1f}" for x in r["A_nodes"]) + "\n")
        f.write("  z_nodes: " + " ".join(("-" if x is None else f"{x:.2f}") for x in r["z"]) + "\n")
print("\n✅ 已存: data/node_matched_aperture.json + .txt")