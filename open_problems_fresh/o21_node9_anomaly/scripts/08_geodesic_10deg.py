#!/usr/bin/env python3
"""
08_geodesic_10deg.py — QA3：10.0° 尺度之 node0→node9 測地線剖面（補齊四尺度）
================================================================================
背景：05_geodesic_profile.md 只做 1.0° / 3.0° / 4.17° 三尺度；10.0° 缺（列為 QA3）。
      10.0° 為 bootstrap 第二尺度（04_bootstrap_10deg.md），補齊後可比較「脊線是否
      隨尺度單調消失」⟹ 判定 +75 μK 脊線係幾何波腹抑或平滑 artifact。

判據（事前寫死，禁事後改）：
  G1  四尺度脊線最大溫度位置 ℓ_peak 隨尺度單調變化（無跳變 > 5°）
  G2  10.0° 之 |T(node9) − T(node0)| 應 < 4.17° 之同量（平滑單調削弱對比）
  G3  10.0° 剖面對稱性：中點溫度 vs 兩端均值之偏差記錄（不解讀，只記錄）

輸出：data/geodesic_10.0deg.json
鎖定：純 SMICA（跨地圖已由 scripts/03 完成，此支不重做）
"""
import os, json, math
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

O21 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(O21)
REPO = os.path.dirname(BASE)
SMOOTH_CACHE = os.path.join(BASE, "o5_catalog_compare/data/smooth_cache")

N_SAMPLE = 200
SCALES = {"1.0": "smica2_smooth1.0.fits",
          "3.0": "smica2_smooth3.0.fits",
          "4.17": "smica2_smooth4.17.fits",
          "10.0": "smica2_smooth10.0.fits"}


def slerp_unit(v1, v2, t):
    """球面線性插值（單位向量）。t=0 → v1, t=1 → v2。"""
    dot = float(np.clip(np.dot(v1, v2), -1.0, 1.0))
    om = math.acos(dot)
    if om < 1e-12:
        return v1.copy()
    return (math.sin((1.0 - t) * om) * v1 + math.sin(t * om) * v2) / math.sin(om)


def icrs_vec(ra_deg, dec_deg):
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    return np.array([math.cos(dec) * math.cos(ra),
                     math.cos(dec) * math.sin(ra),
                     math.sin(dec)])


def vec_to_gal(vecs):
    """單位向量陣列（ICRS）→ Galactic (l, b) 度。"""
    vecs = np.atleast_2d(vecs)
    ra = np.degrees(np.arctan2(vecs[:, 1], vecs[:, 0])) % 360.0
    dec = np.degrees(np.arcsin(np.clip(vecs[:, 2], -1, 1)))
    sc = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame="icrs")
    g = sc.galactic
    return np.array(g.l.deg), np.array(g.b.deg)


# ── 節點座標 ────────────────────────────────────────────────────────
nodes = np.loadtxt(os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt"))
v0 = icrs_vec(nodes[0, 0], nodes[0, 1])   # Node 0（最冷）
v9 = icrs_vec(nodes[9, 0], nodes[9, 1])   # Node 9

omega_09 = math.degrees(math.acos(float(np.clip(np.dot(v0, v9), -1, 1))))
print("=" * 70)
print("QA3 — 10.0° 測地線剖面（node0 → node9）")
print("=" * 70)
print(f"node0 ↔ node9 角距 = {omega_09:.6f}°")

# ── SLERP 200 點 ────────────────────────────────────────────────────
ts = np.linspace(0.0, 1.0, N_SAMPLE)
vecs = np.array([slerp_unit(v0, v9, t) for t in ts])
gal_l, gal_b = vec_to_gal(vecs)
arc_deg = ts * omega_09

results = {}
for scale, fname in SCALES.items():
    path = os.path.join(SMOOTH_CACHE, fname)
    if not os.path.exists(path):
        print(f"  🔴 {scale}° cache 缺: {path}")
        continue
    m = hp.remove_dipole(hp.read_map(path, field=0))
    nside = hp.get_nside(m)
    pix = hp.ang2pix(nside, gal_l, gal_b, lonlat=True)
    T = m[pix] * 1e6  # μK

    T0, T9 = float(T[0]), float(T[-1])
    i_peak = int(np.argmax(T))
    # 對稱性：中點 vs 兩端均值
    mid_idx = N_SAMPLE // 2
    asym = float(T[mid_idx] - 0.5 * (T0 + T9))

    results[scale] = {
        "angular_distance_deg": arc_deg.tolist(),
        "T_uK": T.tolist(),
        "T_node0_uK": T0,
        "T_node9_uK": T9,
        "delta_node0_node9_uK": T0 - T9,
        "T_max_uK": float(T[i_peak]),
        "peak_arc_deg": float(arc_deg[i_peak]),
        "mid_minus_ends_uK": asym,
        "nside": int(nside),
    }
    print(f"  {scale:>5}°  T0={T0:9.3f}  T9={T9:9.3f}  Δ(T0−T9)={T0-T9:8.3f}  "
          f"T_max={T[i_peak]:8.3f} @ {arc_deg[i_peak]:5.2f}°  中點偏差={asym:+7.3f}")

# ── 判據 ────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("判據")
print("=" * 70)
checks = []

scales_done = [s for s in ["1.0", "3.0", "4.17", "10.0"] if s in results]
peaks = [(s, results[s]["peak_arc_deg"]) for s in scales_done]
d_peaks = [abs(peaks[i + 1][1] - peaks[i][1]) for i in range(len(peaks) - 1)]

# G1：脊線位置無跳變 > 5°
g1 = all(d <= 5.0 for d in d_peaks)
checks.append(("G1", "四尺度 ℓ_peak 無跳變 > 5°", g1,
               f"peaks={[(s, round(p,2)) for s,p in peaks]} 相鄰差={[round(d,2) for d in d_peaks]}"))

# G2：10.0° 之 |Δ| < 4.17° 之 |Δ|（平滑單調削弱）
if "10.0" in results and "4.17" in results:
    d10 = abs(results["10.0"]["delta_node0_node9_uK"])
    d417 = abs(results["4.17"]["delta_node0_node9_uK"])
    g2 = d10 < d417
    checks.append(("G2", "|Δ(T0−T9)| 於 10.0° < 於 4.17°（平滑單調削弱）", g2,
                   f"|Δ|10°={d10:.3f}  |Δ|4.17°={d417:.3f}  比={d10/d417:.4f}"))
else:
    checks.append(("G2", "|Δ| 單調性", False, "尺度缺失"))

# G3：中點偏差記錄（不解讀，只須有值）
if "10.0" in results:
    checks.append(("G3", "10.0° 中點偏差量已記錄（不解讀）", True,
                   f"mid−ends={results['10.0']['mid_minus_ends_uK']:+.3f} μK"))

n_pass = sum(1 for c in checks if c[2])
for cid, name, ok, detail in checks:
    print(f"  {'✅' if ok else '❌'} [{cid}] {name}")
    print(f"      → {detail}")

# ── 輸出 ────────────────────────────────────────────────────────────
out = {
    "task": "QA3 — 10.0° geodesic profile node0->node9",
    "angular_distance_node0_node9_deg": omega_09,
    "n_sample": N_SAMPLE,
    "map": "SMICA (Planck PR3, remove_dipole applied)",
    "scales": results,
    "checks": [{"id": c[0], "name": c[1], "pass": bool(c[2]), "detail": c[3]} for c in checks],
    "n_pass": n_pass,
    "n_total": len(checks),
}
p_out = os.path.join(O21, "data", "geodesic_10.0deg.json")
with open(p_out, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print(f"\n輸出: data/geodesic_10.0deg.json")

print("\n" + "=" * 70)
print(f"QA3 RESULT: {n_pass}/{len(checks)} PASS")
print("=" * 70)