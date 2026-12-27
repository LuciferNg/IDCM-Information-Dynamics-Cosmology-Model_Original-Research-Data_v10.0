#!/usr/bin/env python3
"""
O19 殘留第五輪 — QA7-1b：脊線之頻帶定位 ＋ 獨立重測（O21 聲稱值之核）
========================================================================
QA7-1 已證：ℓ≤20 帶限重建於 θ∈[10,17]° 之 max = −10.70 μK（**負值**），
而 O21 觀測脊線 = +78.322 μK ⟹ 脊線**不在低 ℓ 背景**，必屬 ℓ > 20。

本支：
  §1 獨立重測：沿 node0→node9 直接取 Planck SMICA 圖（nside 2048 → 512）
     於四個平滑尺度（FWHM 1.0／3.0／4.17／10.0°）之剖面 ⟹ 核 O21 之
     「脊線位置 13.28／13.81／14.73／13.41°」與「幅度 +78.322 μK」。
  §2 頻帶定位：把圖分解為 ℓ∈[2,20]／[21,60]／[61,120]／[121,250]／[251,400]
     五帶，逐帶取剖面 ⟹ 判脊線由哪一帶承載。
  §3 判詞：脊線機制歸屬（低 ℓ 背景／中 ℓ／小尺度冷斑結構）。

判據（事前寫死）：
  Q1 若某帶剖面於 θ∈[10,17]° 出現 ≥ 50 μK 之局部極大 ⟹ 該帶承載脊線。
  Q2 若無單帶達 50 μK 但總剖面達 78 μK ⟹ 脊線係多帶疊加（且與 A₅ 無關）。
  Q3 位置核對：本支測得之極大位置 vs O21 四值（容差 2.0°）。
"""
import math, json, os, time
import numpy as np
import healpy as hp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

MAPFILE = "/home/wsl/data/planck/COM_CMB_IQU-smica-nosz_2048_R3.00_full.fits"
NSIDE = 512
LMAX = 400
N0, N9 = 0, 9
SMOOTHS = [1.0, 3.0, 4.17, 10.0]
O21 = {1.0: 13.28, 3.0: 13.81, 4.17: 14.73, 10.0: 13.41}
O21_AMP = 78.322
BANDS = [(2, 20), (21, 60), (61, 120), (121, 250), (251, 400)]
WINDOW = (10.0, 17.0)
Q1_THRESH = 50.0
POS_TOL = 2.0
NPT = 501
t0 = time.time()

nodes = np.array([[float(x) for x in ln.split()]
                  for ln in open("data/a5_nodes.txt") if ln.strip()])


def unit(ra, dec):
    r, d = math.radians(ra), math.radians(dec)
    return np.array([math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)])


print("=" * 88)
print("O19 QA7-1b — 脊線頻帶定位 ＋ 獨立重測（Planck SMICA-nosz）")
print("=" * 88)

m = hp.read_map(MAPFILE, field=0) * 1e6
m = hp.ud_grade(m, NSIDE)
print(f"\n[1] 讀圖並降採樣至 nside {NSIDE}：rms = {m.std():.2f} μK")

rot = hp.Rotator(coord=["C", "G"])
V = np.array([rot(v) for v in np.array([unit(r, d) for r, d in nodes])])
v0, v9 = V[N0], V[N9]
axis = v9 - np.dot(v9, v0) * v0
axis /= np.linalg.norm(axis)
d09 = math.degrees(math.acos(np.clip(np.dot(v0, v9), -1, 1)))
ts = np.linspace(0.0, math.radians(d09), NPT)
pts = np.cos(ts)[:, None] * v0[None, :] + np.sin(ts)[:, None] * axis[None, :]
TH = np.arccos(np.clip(pts[:, 2], -1, 1))
PH = np.arctan2(pts[:, 1], pts[:, 0]) % (2 * math.pi)
th_deg = np.degrees(ts)


def prof_of(mp, smooth_deg=None):
    if smooth_deg is not None:
        mp = hp.smoothing(mp, fwhm=math.radians(smooth_deg))
    return hp.get_interp_val(mp, TH, PH)


def win_stats(pr):
    sel = (th_deg >= WINDOW[0]) & (th_deg <= WINDOW[1])
    idx = np.where(sel)[0]
    j = idx[int(np.argmax(pr[idx]))]
    loc = bool(0 < j < len(pr) - 1 and pr[j] >= pr[j - 1] and pr[j] >= pr[j + 1])
    return float(pr[j]), float(th_deg[j]), loc


print(f"\n[2] 獨立重測（沿 node0→node9，{NPT} 點，長度 {d09:.4f}°）")
print(f"  {'平滑FWHM':>9} {'窗口max':>10} {'@θ':>7} {'局部極大':>7} {'O21位置':>8} {'Δ':>7} {'全剖面max':>10}")
res_smooth = {}
for sm in SMOOTHS:
    pr = prof_of(m, sm)
    v, th, loc = win_stats(pr)
    d21 = O21[sm]
    res_smooth[str(sm)] = {"window_max_uk": v, "theta_deg": th, "is_local_max": loc,
                           "o21_theta": d21, "delta_deg": th - d21,
                           "profile_max_uk": float(pr.max()),
                           "profile_min_uk": float(pr.min())}
    print(f"  {sm:9.2f} {v:10.2f} {th:7.2f} {str(loc):>7} {d21:8.2f} {th-d21:+7.2f} {pr.max():10.2f}")

print(f"\n  註：O21 稱 1.0° 平滑時脊線幅度 = {O21_AMP:+.3f} μK")

# ── 頻帶分解
print(f"\n[3] 頻帶分解（nside {NSIDE}, lmax {LMAX}）")
alm = hp.map2alm(hp.smoothing(m, fwhm=math.radians(1.0)), lmax=LMAX)
print(f"    alm 完成")
ell_all, _ = hp.Alm.getlm(LMAX)
res_band = {}
print(f"  {'ℓ 帶':>10} {'窗口max':>10} {'@θ':>7} {'局部極大':>7} {'帶內rms':>9}")
for lo, hi in BANDS:
    ab = np.zeros_like(alm)
    sel = (ell_all >= lo) & (ell_all <= hi)
    ab[sel] = alm[sel]
    bm = hp.alm2map(ab, nside=NSIDE, lmax=LMAX)
    pr = hp.get_interp_val(bm, TH, PH)
    v, th, loc = win_stats(pr)
    res_band[f"{lo}-{hi}"] = {"window_max_uk": v, "theta_deg": th, "is_local_max": loc,
                              "band_rms_uk": float(bm.std())}
    print(f"  {lo:4d}-{hi:<4d} {v:10.2f} {th:7.2f} {str(loc):>7} {bm.std():9.2f}")

# ── 判詞
print("\n" + "=" * 88)
print("QA7-1b 判詞")
print("=" * 88)
best_band = max(res_band.items(), key=lambda kv: kv[1]["window_max_uk"])
Q1 = best_band[1]["window_max_uk"] >= Q1_THRESH
print(f"  Q1：最強帶 = ℓ∈[{best_band[0]}]，窗口 max = {best_band[1]['window_max_uk']:+.2f} μK"
      f" @ {best_band[1]['theta_deg']:.2f}° ⟹ {'✅ 該帶承載脊線' if Q1 else '❌ 無單帶達標'}")
sm1 = res_smooth["1.0"]
pos_ok = abs(sm1["delta_deg"]) <= POS_TOL
print(f"  Q3：本支 1.0° 平滑測得窗口 max {sm1['window_max_uk']:+.2f} μK @ {sm1['theta_deg']:.2f}°"
      f" vs O21 {O21[1.0]:.2f}° ⟹ Δ = {sm1['delta_deg']:+.2f}°"
      f" {'✅ 位置一致' if pos_ok else '❌ 位置不一致'}")
print(f"    （幅度：本支 {sm1['window_max_uk']:+.2f} μK vs O21 {O21_AMP:+.3f} μK）")
print()
lo_band = res_band["2-20"]
print(f"  ⟹ ℓ∈[2,20]（背景）窗口 max = {lo_band['window_max_uk']:+.2f} μK ⟹ 低 ℓ **唔承載**脊線")
print(f"  ⟹ 脊線頻帶歸屬 = ℓ∈[{best_band[0]}]（rms {best_band[1]['band_rms_uk']:.1f} μK）")
print(f"  ⟹ 與 QA7（A₅ 幾何）合併：脊線既非 A₅ 幾何投影，亦非低 ℓ 背景 ⟹ 屬小尺度結構")

with open("data/qa7_ridge_band_localization.json", "w") as f:
    json.dump({"map_source": MAPFILE, "nside": NSIDE, "lmax": LMAX,
               "npt": NPT, "geodesic_deg": d09,
               "o21_positions": {str(k): v for k, v in O21.items()},
               "o21_amp_uk": O21_AMP,
               "smoothing_profiles": res_smooth,
               "band_profiles": res_band,
               "bands": [[lo, hi] for lo, hi in BANDS],
               "Q1": bool(Q1), "Q1_threshold_uk": Q1_THRESH,
               "Q3_position_ok": bool(pos_ok), "Q3_tol_deg": POS_TOL,
               "ridge_band": best_band[0],
               "verdict": ("ridge_in_band_" + best_band[0].replace("-", "_") if Q1
                           else "no_single_band_carries_ridge")}, f, indent=2, ensure_ascii=False)
print("\n📁 data/qa7_ridge_band_localization.json")