#!/usr/bin/env python3
"""
11_node0_lift_source.py — QA8：10° 下 node0 抬升 +65.4 μK 之來源分解
====================================================================
背景：`09_geodesic_10deg.md` 量到 node0 由 4.17° 之 −134.189 抬升至 10.0° 之 −68.833
      （+65.4 μK），而 node9 僅 −106.992 → −90.343（+16.6 μK）。此差 48.8 μK 為
      `04_bootstrap_10deg.md` 之 rank 逆襲（node9 成 1/60）之直接原因。
      QA8 問：此抬升係**純幾何平滑**抑或**脊線混入**？

★ 方法（可判死）：卷積半群律 —— 若 10° cache 圖等同「4.17° 圖 ⊗ Gaussian(√(10²−4.17²))」
  則抬升完全由幾何決定（無新物理）；若顯著偏離，則 cache 之平滑路徑含額外效應。

★ 判據事前寫死（本 docstring 凍結）：
  L1  |T_pred(node0) − T_cache10(node0)| < 1.0 μK
       — 4.17°→10° 卷積預測與 10° cache 一致 ⟹ 純平滑
       — 門檻 1.0 μK：10° 圖之節點間標準差 ~15 μK，1 μK ≈ 6.7%
  L2  |T_pred(node9) − T_cache10(node9)| < 1.0 μK            （同法對 node9）
  L3  node0 環狀剖面在 r ≈ 13.3°±2°（脊線距離）出現局部極大
       — 脊線混入之正向證據（剖面於該環帶高於相鄰環帶）
  L4  node0 之 10° 局部梯度 |∇T| > node9 之 |∇T|
       — 若 node0 周圍結構更陡，平滑混入更多

輸出：data/node0_lift_source.json
"""
import os, json, math
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

O21 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(O21)
SC = os.path.join(BASE, "o5_catalog_compare/data/smooth_cache")
M417 = os.path.join(SC, "smica2_smooth4.17.fits")
M100 = os.path.join(SC, "smica2_smooth10.0.fits")

print("=" * 76)
print("QA8 — 10° node0 抬升 +65.4 μK 之來源分解")
print("=" * 76)

nodes = np.loadtxt(os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt"))
sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame="icrs")
gal = sc.galactic
l_deg, b_deg = np.array(gal.l.deg), np.array(gal.b.deg)


def load(p):
    return hp.remove_dipole(hp.read_map(p, field=0))


m417 = load(M417)
m10 = load(M100)
nside = hp.get_nside(m417)
print(f"[0] nside={nside}")

# ── 卷積半群檢驗：4.17° → 10° ───────────────────────────────────────
fwhm_extra = (10.0 ** 2 - 4.17 ** 2) ** 0.5
m_pred = hp.smoothing(m417, fwhm=np.radians(fwhm_extra))
print(f"[1] 4.17°→10° 額外核 fwhm = √(10²−4.17²) = {fwhm_extra:.4f}°")

T417 = m417[hp.ang2pix(nside, l_deg, b_deg, lonlat=True)] * 1e6
T_pred = m_pred[hp.ang2pix(nside, l_deg, b_deg, lonlat=True)] * 1e6
T10 = m10[hp.ang2pix(nside, l_deg, b_deg, lonlat=True)] * 1e6

d0 = T_pred[0] - T10[0]
d9 = T_pred[9] - T10[9]
print(f"[2] node0: 4.17°={T417[0]:.3f}  pred10°={T_pred[0]:.3f}  cache10°={T10[0]:.3f}"
      f"  |Δ|={abs(d0):.4f} μK")
print(f"    node9: 4.17°={T417[9]:.3f}  pred10°={T_pred[9]:.3f}  cache10°={T10[9]:.3f}"
      f"  |Δ|={abs(d9):.4f} μK")
print(f"    抬升: node0 {T10[0]-T417[0]:+.3f} μK  vs  node9 {T10[9]-T417[9]:+.3f} μK"
      f"  （差 {(T10[0]-T417[0])-(T10[9]-T417[9]):+.3f}）")

# 全 60 節點檢驗（不只兩點）
d_all = np.abs(T_pred - T10)
print(f"[3] 全 60 節點 |pred−cache| : mean={d_all.mean():.4f}  max={d_all.max():.4f} μK")

# ── 環狀剖面（node0 / node9，10° 圖）────────────────────────────────
def ring_profile(vec_i, radii, T, l_arr, b_arr):
    """以 node_i 為中心之環狀平均（用全圖 HEALPix 取樣）"""
    out = []
    # 用節點 i 之 ICRS 向量
    ra, dec = math.radians(nodes[vec_i, 0]), math.radians(nodes[vec_i, 1])
    v0 = np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])
    for r in radii:
        n_s = 720
        phis = np.linspace(0, 2 * np.pi, n_s, endpoint=False)
        a = np.array([0.0, 0.0, 1.0])
        if abs(np.dot(v0, a)) > 0.99:
            a = np.array([1.0, 0.0, 0.0])
        e1 = np.cross(v0, a); e1 /= np.linalg.norm(e1)
        e2 = np.cross(v0, e1)
        rr = math.radians(r)
        pts = (math.cos(rr) * v0)[None, :] + math.sin(rr) * (
            np.cos(phis)[:, None] * e1[None, :] + np.sin(phis)[:, None] * e2[None, :])
        ra_s = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360
        dec_s = np.degrees(np.arcsin(np.clip(pts[:, 2], -1, 1)))
        g = SkyCoord(ra=ra_s * u.deg, dec=dec_s * u.deg, frame="icrs").galactic
        pix = hp.ang2pix(hp.get_nside(T), g.l.deg, g.b.deg, lonlat=True)
        vals = T[pix]
        out.append(float(vals.mean()))
    return out


radii = [1.0, 3.0, 5.0, 7.0, 10.0, 13.3, 16.0, 20.0]
prof0 = ring_profile(0, radii, m10 * 1e6, l_deg, b_deg)
prof9 = ring_profile(9, radii, m10 * 1e6, l_deg, b_deg)
print("\n[4] 10° 環狀平均剖面（μK）")
print("    r(°)  " + "  ".join(f"{r:6.1f}" for r in radii))
print("    node0 " + "  ".join(f"{v:6.1f}" for v in prof0))
print("    node9 " + "  ".join(f"{v:6.1f}" for v in prof9))

# L3：r≈13.3° 局部極大
i133 = radii.index(13.3)
l3 = prof0[i133] > prof0[i133 - 1] and prof0[i133] > prof0[i133 + 1]
print(f"    L3 檢：prof0[13.3]={prof0[i133]:.1f} vs 鄰帶 "
      f"{prof0[i133-1]:.1f}/{prof0[i133+1]:.1f} ⟹ {'局部極大' if l3 else '非局部極大'}")

# ── 局部梯度 ────────────────────────────────────────────────────────
def local_grad(center_vec, T, rad=6.0, n_s=360):
    a = np.array([0.0, 0.0, 1.0])
    if abs(np.dot(center_vec, a)) > 0.99:
        a = np.array([1.0, 0.0, 0.0])
    e1 = np.cross(center_vec, a); e1 /= np.linalg.norm(e1)
    e2 = np.cross(center_vec, e1)
    phis = np.linspace(0, 2 * np.pi, n_s, endpoint=False)
    rr = math.radians(rad)
    pts = (math.cos(rr) * center_vec)[None, :] + math.sin(rr) * (
        np.cos(phis)[:, None] * e1[None, :] + np.sin(phis)[:, None] * e2[None, :])
    ra_s = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360
    dec_s = np.degrees(np.arcsin(np.clip(pts[:, 2], -1, 1)))
    g = SkyCoord(ra=ra_s * u.deg, dec=dec_s * u.deg, frame="icrs").galactic
    pix = hp.ang2pix(hp.get_nside(T), g.l.deg, g.b.deg, lonlat=True)
    return float(T[pix].std())


def node_vec(i):
    ra, dec = math.radians(nodes[i, 0]), math.radians(nodes[i, 1])
    return np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])


g0 = local_grad(node_vec(0), m10 * 1e6)
g9 = local_grad(node_vec(9), m10 * 1e6)
print(f"\n[5] 10° 局部梯度（r=6° 環 std）: node0={g0:.3f}  node9={g9:.3f} μK")

# ── 判據 ────────────────────────────────────────────────────────────
checks = []
checks.append(("L1", "|pred(node0)−cache10(node0)| < 1.0 μK", abs(d0) < 1.0, f"{abs(d0):.4f} μK"))
checks.append(("L2", "|pred(node9)−cache10(node9)| < 1.0 μK", abs(d9) < 1.0, f"{abs(d9):.4f} μK"))
checks.append(("L3", "node0 環狀剖面 r≈13.3° 局部極大", bool(l3),
               f"prof={prof0[i133-1]:.1f}/{prof0[i133]:.1f}/{prof0[i133+1]:.1f}"))
checks.append(("L4", "node0 10° 局部梯度 > node9", g0 > g9, f"{g0:.3f} vs {g9:.3f} μK"))

print("\n" + "=" * 76)
print("判據（事前寫死）")
print("=" * 76)
for cid, name, ok, detail in checks:
    print(f"  {'✅' if ok else '❌'} [{cid}] {name}")
    print(f"      → {detail}")

n_pass = sum(1 for c in checks if c[2])
verdict = ("🟢 抬升 = 純幾何平滑（卷積半群律成立）" if checks[0][2] and checks[1][2]
           else "🟡 平滑路徑有額外效應（須查 cache 生成）")
print("\n" + "=" * 76)
print(f"QA8 RESULT: {n_pass}/{len(checks)} PASS ⟹ {verdict}")
print("=" * 76)

out = {
    "task": "QA8 — source decomposition of node0 lift +65.4 uK at 10 deg",
    "fwhm_extra_deg": fwhm_extra,
    "node0": {"T_4.17_uK": float(T417[0]), "T_pred10_uK": float(T_pred[0]),
              "T_cache10_uK": float(T10[0]), "abs_diff_uK": float(abs(d0)),
              "lift_uK": float(T10[0] - T417[0]), "grad10_uK": g0},
    "node9": {"T_4.17_uK": float(T417[9]), "T_pred10_uK": float(T_pred[9]),
              "T_cache10_uK": float(T10[9]), "abs_diff_uK": float(abs(d9)),
              "lift_uK": float(T10[9] - T417[9]), "grad10_uK": g9},
    "all60_abs_diff": {"mean": float(d_all.mean()), "max": float(d_all.max())},
    "ring_profile": {"radii_deg": radii, "node0_uK": prof0, "node9_uK": prof9},
    "checks": [{"id": c[0], "name": c[1], "pass": bool(c[2]), "detail": c[3]} for c in checks],
    "n_pass": n_pass, "n_total": len(checks), "verdict": verdict,
}
with open(os.path.join(O21, "data", "node0_lift_source.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("\n輸出: data/node0_lift_source.json")