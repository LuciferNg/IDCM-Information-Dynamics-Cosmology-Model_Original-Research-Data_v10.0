#!/usr/bin/env python3
"""
09_nonplanck_verify.py — QA6：以非 Planck 數據（WMAP 9yr ILC）獨立驗證 node 9
==============================================================================
來源：O23 審計輪 XM3 項「H5（CMB 大尺度結構）未獨立驗證 ⟹ 需非 Planck 數據」
      明列「屬 O19／O21 域」⟹ 本記錄承接為 QA6。

問題：node 9 = −106.99 μK（Planck SMICA 4.17°）能否被**獨立儀器**（WMAP 衛星，
      K–W 波段 ILC，有效 1° 分辨率）重現？Planck 三圖（SMICA/NILC/Commander）全屬
      同一數據源 ⟹ 共同系統誤差不可排除（見 06_cross_map_verify.md §附註）。

數據：WMAP 9yr ILC v5（LAMBDA DR5），24 MB，NSIDE 512 NESTED Galactic mK。
      官方 SHA-256 = 4501090f824f9140e916339f9e8e490333f6ffe4257a6ee6a02526c8640099a9
      （下載後已逐位核對通過）

平滑口徑（關鍵，避免雙重平滑）：
      Planck 4.17° cache  = 原始 ~5′ 圖 ⊗ Gaussian(4.17°)
      WMAP ILC 有效 beam  = 1.0°  ⟹ 額外平滑核 fwhm_extra = √(4.17² − 1.0²) = 4.0484°
      ⟹ 兩者最終有效分辨率相同，可直接比較。

判據（★事前寫死，禁事後改；寫死理由見各條 C# 註）：
  C1  rank(node9 | 60 節點) ≤ 5          Planck=3；WMAP 1° 分辨率+噪音容許 ±2
  C2  |z_WMAP − z_Planck| < 0.5          z 相對 60 節點分佈，測「相對位置」一致性
  C3  r(60 節點 WMAP×Planck) > 0.70      低 ℓ CMB 兩儀器應高度相關；4.17° 平滑後
                                        分辨率差可忽略 ⟹ 門檻 0.70 為寬鬆下限
  C4  sign(T9 − T0) 相同                 Planck: −107 > −134 ⟹ 正；結構性符號測試
  C5  |T9_WMAP − T9_Planck| / σ60 < 1.0  絕對定標差以 60 節點 σ 歸一化

任一 FAIL ⟹ H3 之「Planck 共同系統誤差未排除」升級為 🔴 實質矛盾，須重估判詞。
全 PASS ⟹ H3 收窄為「跨儀器一致」，QA6 可收 🟢。

輸出：data/nonplanck_verify.json
"""
import os, json, hashlib
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

O21 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(O21)
SMOOTH_CACHE = os.path.join(BASE, "o5_catalog_compare/data/smooth_cache")
WMAP_FITS = os.path.join(O21, "data/maps/wmap_ilc_9yr_v5.fits")
PLANCK_417 = os.path.join(SMOOTH_CACHE, "smica2_smooth4.17.fits")

EXPECT_SHA256 = "4501090f824f9140e916339f9e8e490333f6ffe4257a6ee6a02526c8640099a9"
FWHM_TARGET_DEG = 4.17
WMAP_BEAM_DEG = 1.0
FWHM_EXTRA_DEG = (FWHM_TARGET_DEG ** 2 - WMAP_BEAM_DEG ** 2) ** 0.5

print("=" * 74)
print("QA6 — 非 Planck 獨立驗證（WMAP 9yr ILC vs Planck SMICA）")
print("=" * 74)

# ── 0. 完整性 ───────────────────────────────────────────────────────
h = hashlib.sha256()
with open(WMAP_FITS, "rb") as fh:
    for chunk in iter(lambda: fh.read(1 << 20), b""):
        h.update(chunk)
got_sha = h.hexdigest()
sha_ok = (got_sha == EXPECT_SHA256)
print(f"[0] WMAP ILC SHA-256: {got_sha[:16]}…  {'✅ 官方一致' if sha_ok else '❌ 不一致'}")

# ── 1. 讀圖 + NESTED→RING ────────────────────────────────────────────
m_wmap = hp.read_map(WMAP_FITS, field=0, nest=True)   # mK, NESTED
nside_w = hp.get_nside(m_wmap)
m_wmap = hp.reorder(m_wmap, n2r=True)
print(f"[1] WMAP: nside={nside_w}, npix={m_wmap.size}, NESTED→RING 完成, "
      f"raw std={m_wmap.std()*1000:.1f} μK")

# 額外平滑（避免雙重平滑：1° 已含 ⟹ 只補 4.0484°）
m_wmap = hp.smoothing(m_wmap, fwhm=np.radians(FWHM_EXTRA_DEG))
m_wmap = m_wmap * 1000.0                              # mK → μK
print(f"[2] 額外平滑 fwhm={FWHM_EXTRA_DEG:.4f}° （√({FWHM_TARGET_DEG}²−{WMAP_BEAM_DEG}²)）"
      f" ⟹ 有效 {FWHM_TARGET_DEG}°")

# ── 2. 節點位置（Galactic）───────────────────────────────────────────
nodes = np.loadtxt(os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt"))
sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame="icrs")
gal = sc.galactic
l_deg, b_deg = np.array(gal.l.deg), np.array(gal.b.deg)


def extract(m_map, l, b):
    m = hp.remove_dipole(m_map)
    pix = hp.ang2pix(hp.get_nside(m), l, b, lonlat=True)
    return m[pix]


T_w = extract(m_wmap, l_deg, b_deg)
T_p = extract(hp.read_map(PLANCK_417, field=0), l_deg, b_deg) * 1e6

print(f"[3] WMAP 60 節點: mean={T_w.mean():.2f} std={T_w.std():.2f} μK")
print(f"    Planck 60 節點: mean={T_p.mean():.2f} std={T_p.std():.2f} μK")
print(f"    node9: WMAP={T_w[9]:.3f}  Planck={T_p[9]:.3f} μK")
print(f"    node0: WMAP={T_w[0]:.3f}  Planck={T_p[0]:.3f} μK")

# ── 3. 判據 ─────────────────────────────────────────────────────────
checks = []


def rank_of(arr, i):
    return int(np.sum(arr < arr[i]) + 1)


def z_of(arr, i):
    return float((arr[i] - arr.mean()) / arr.std())


r_w, r_p = rank_of(T_w, 9), rank_of(T_p, 9)
z_w, z_p = z_of(T_w, 9), z_of(T_p, 9)
c1 = r_w <= 5
checks.append(("C1", "rank(node9) ≤ 5/60", c1, f"WMAP={r_w}, Planck={r_p}"))
c2 = abs(z_w - z_p) < 0.5
checks.append(("C2", "|z_WMAP − z_Planck| < 0.5", c2,
               f"z_WMAP={z_w:+.4f}, z_Planck={z_p:+.4f}, |Δ|={abs(z_w-z_p):.4f}"))

r_pearson = float(np.corrcoef(T_w, T_p)[0, 1])
c3 = r_pearson > 0.70
checks.append(("C3", "r(60 節點 WMAP×Planck) > 0.70", c3, f"r={r_pearson:.4f}"))

s_w = float(np.sign(T_w[9] - T_w[0]))
s_p = float(np.sign(T_p[9] - T_p[0]))
c4 = (s_w == s_p)
checks.append(("C4", "sign(T9−T0) 相同", c4,
               f"WMAP: {T_w[9]-T_w[0]:+.3f} (sign {s_w:+.0f}), "
               f"Planck: {T_p[9]-T_p[0]:+.3f} (sign {s_p:+.0f})"))

diff_norm = abs(T_w[9] - T_p[9]) / T_p.std()
c5 = diff_norm < 1.0
checks.append(("C5", "|T9_WMAP−T9_Planck|/σ60 < 1.0", c5,
               f"|ΔT9|={abs(T_w[9]-T_p[9]):.3f} μK, σ60={T_p.std():.2f} ⟹ {diff_norm:.4f}"))

print("\n" + "=" * 74)
print("判據（事前寫死）")
print("=" * 74)
for cid, name, ok, detail in checks:
    print(f"  {'✅' if ok else '❌'} [{cid}] {name}")
    print(f"      → {detail}")

n_pass = sum(1 for c in checks if c[2])
verdict = "🟢 跨儀器一致" if n_pass == len(checks) else (
    "🟡 部分一致" if n_pass >= 3 else "🔴 不一致（Planck 系統誤差嫌疑）")
print("\n" + "=" * 74)
print(f"QA6 RESULT: {n_pass}/{len(checks)} PASS ⟹ {verdict}")
print("=" * 74)

# ── 輸出 ────────────────────────────────────────────────────────────
out = {
    "task": "QA6 — non-Planck independent verification of node 9 (WMAP 9yr ILC)",
    "source": "WMAP 9yr ILC v5 (LAMBDA DR5), NSIDE 512 NESTED Galactic, mK→μK",
    "wmap_sha256": got_sha,
    "wmap_sha256_official_match": sha_ok,
    "smoothing": {
        "target_fwhm_deg": FWHM_TARGET_DEG,
        "wmap_intrinsic_beam_deg": WMAP_BEAM_DEG,
        "extra_fwhm_deg": FWHM_EXTRA_DEG,
        "note": "√(target²−intrinsic²) 避免雙重平滑",
    },
    "node9": {"WMAP_uK": float(T_w[9]), "Planck_uK": float(T_p[9])},
    "node0": {"WMAP_uK": float(T_w[0]), "Planck_uK": float(T_p[0])},
    "stats": {
        "WMAP_60node_mean": float(T_w.mean()), "WMAP_60node_std": float(T_w.std()),
        "Planck_60node_mean": float(T_p.mean()), "Planck_60node_std": float(T_p.std()),
        "pearson_r": r_pearson,
        "rank_node9_WMAP": r_w, "rank_node9_Planck": r_p,
        "z_node9_WMAP": z_w, "z_node9_Planck": z_p,
    },
    "T60_WMAP_uK": T_w.tolist(),
    "T60_Planck_uK": T_p.tolist(),
    "checks": [{"id": c[0], "name": c[1], "pass": bool(c[2]), "detail": c[3]} for c in checks],
    "n_pass": n_pass,
    "n_total": len(checks),
    "verdict": verdict,
}
p_out = os.path.join(O21, "data", "nonplanck_verify.json")
with open(p_out, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print(f"\n輸出: data/nonplanck_verify.json")