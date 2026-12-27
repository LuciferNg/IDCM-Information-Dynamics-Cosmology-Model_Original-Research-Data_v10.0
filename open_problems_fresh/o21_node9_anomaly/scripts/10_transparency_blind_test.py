#!/usr/bin/env python3
"""
10_transparency_blind_test.py — QA4：透明度框架之「樣本外盲測」（WMAP）
======================================================================
背景（誠實標記）：`07_transparency_framework.md` 之框架屬**後驗**建立 —— 先見 Planck
      4.17° 之 frust gap = 18.64 μK（p=0.0164），後建「32 條 frustration 邊 = 不透明、
      88 條 normal 邊 = 透明」框架。此屬「後驗容許」但**未經事前預註冊盲測**（QA4）。

本支設計（★唯一能真正閉合 QA4 之路）：用**完全未參與框架建立之數據**做前瞻檢驗。
      WMAP 9yr ILC 於 QA6 只用於測 node 9 之溫度，**從未計算過任何邊統計**
      ⟹ 對透明度框架而言，WMAP 是**真正的樣本外數據**。

★ 判據事前寫死（本 docstring 凍結，跑前已寫定，禁事後改）：
  B1  sign(gap_WMAP) = sign(gap_Planck) 且 gap_WMAP > 0
       — 框架核心預言：frustration 邊 |ΔT| 應低於 normal 邊
       — Planck 實測：frust 34.48 < normal 53.12 ⟹ gap = +18.64 μK
  B2  gap_WMAP > 10.0 μK
       — 量級門檻取 Planck 值之 54%（10/18.64）。理由：WMAP 有效 1° 較 Planck ~5′ 粗，
         |ΔT| 在小尺度被系統性壓低；若框架為真，10 μK 為寬鬆下限
  B3  permutation p_WMAP < 0.05
       — 同向單尾置換檢定（10,000 次），與 Planck p=0.0164 同方向顯著
  B4  邊層 |ΔT| 跨圖 Spearman ρ(Planck, WMAP) > 0.50
       — 若框架講「邊」有內在透明度差異，則**同一批邊**在兩台儀器上應有相關的 |ΔT| 排序
       — 門檻 0.50 為寬鬆下限（120 條邊，含噪音）

★ 若 B1–B4 全 PASS ⟹ QA4 由「後驗」升為「通過樣本外前瞻檢驗」🟢
★ 若任一 FAIL  ⟹ 框架降級為 Planck-only 現象，須在判詞明示

不做（誠實邊界）：本支**不**重做 Planck 側（已有 `04_transparency_verify.py` P2），
      只讀其結果作對照；WMAP 側為全新增。
輸出：data/transparency_blind_test.json
"""
import os, json
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import defaultdict
import math
from scipy.stats import spearmanr

O21 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(O21)
SMOOTH_CACHE = os.path.join(BASE, "o5_catalog_compare/data/smooth_cache")
WMAP_FITS = os.path.join(O21, "data/maps/wmap_ilc_9yr_v5.fits")
PLANCK_417 = os.path.join(SMOOTH_CACHE, "smica2_smooth4.17.fits")
FWHM_EXTRA = (4.17 ** 2 - 1.0 ** 2) ** 0.5

RNG = np.random.default_rng(20261227)   # 固定 seed，決定性
N_PERM = 10000

print("=" * 74)
print("QA4 — 透明度框架樣本外盲測（WMAP 9yr ILC，未參與框架建立）")
print("=" * 74)

# ── 1. 節點 + 圖 + 著色 ─────────────────────────────────────────────
nodes = np.loadtxt(os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt"))
sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame="icrs")
gal = sc.galactic
l_deg, b_deg = np.array(gal.l.deg), np.array(gal.b.deg)

vecs = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
                  math.cos(math.radians(d)) * math.sin(math.radians(r)),
                  math.sin(math.radians(d))] for r, d in nodes])
adj = defaultdict(set); edges = []
for i in range(60):
    for j in range(i + 1, 60):
        if math.degrees(math.acos(np.clip(np.dot(vecs[i], vecs[j]), -1, 1))) < 28.0:
            adj[i].add(j); adj[j].add(i); edges.append((i, j))

color = {}
with open(os.path.join(BASE, "cmb_cold_spot/data/anchored_coloring.txt")) as f:
    for line in f:
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        color[int(p[0])] = int(p[3])
color_arr = np.array([color[i] for i in range(60)])

frust_idx = [(i, j) for (i, j) in edges if color_arr[i] == color_arr[j]]
norm_idx = [(i, j) for (i, j) in edges if color_arr[i] != color_arr[j]]
print(f"[1] 邊: {len(edges)} = frust {len(frust_idx)} + normal {len(norm_idx)}")

# ── 2. 三張圖抽 60 節點 ─────────────────────────────────────────────
def extract_planck():
    m = hp.remove_dipole(hp.read_map(PLANCK_417, field=0))
    return m[hp.ang2pix(hp.get_nside(m), l_deg, b_deg, lonlat=True)] * 1e6


def extract_wmap():
    m = hp.read_map(WMAP_FITS, field=0, nest=True)
    m = hp.reorder(m, n2r=True)
    m = hp.smoothing(m, fwhm=np.radians(FWHM_EXTRA)) * 1000.0
    m = hp.remove_dipole(m)
    return m[hp.ang2pix(hp.get_nside(m), l_deg, b_deg, lonlat=True)]


T_p = extract_planck()
T_w = extract_wmap()
print(f"[2] Planck 4.17°: node9={T_p[9]:.3f}  std60={T_p.std():.3f} μK")
print(f"    WMAP   4.17°: node9={T_w[9]:.3f}  std60={T_w.std():.3f} μK")


def edge_absdT(T, idx):
    return np.array([abs(T[i] - T[j]) for (i, j) in idx])


f_p, n_p = edge_absdT(T_p, frust_idx), edge_absdT(T_p, norm_idx)
f_w, n_w = edge_absdT(T_w, frust_idx), edge_absdT(T_w, norm_idx)

gap_p = n_p.mean() - f_p.mean()
gap_w = n_w.mean() - f_w.mean()
print(f"[3] Planck: frust={f_p.mean():.3f}  normal={n_p.mean():.3f}  gap={gap_p:+.3f} μK")
print(f"    WMAP  : frust={f_w.mean():.3f}  normal={n_w.mean():.3f}  gap={gap_w:+.3f} μK")

# ── 3. 置換檢定（WMAP 側，10,000 次）────────────────────────────────
labs = np.array([0] * len(f_w) + [1] * len(n_w))
vals = np.concatenate([f_w, n_w])
cnt = 0
for _ in range(N_PERM):
    perm = RNG.permutation(labs)
    g = vals[perm == 1].mean() - vals[perm == 0].mean()
    if g >= gap_w:
        cnt += 1
p_perm_w = cnt / N_PERM
print(f"[4] WMAP 置換檢定（{N_PERM} 次，單尾）：p = {cnt}/{N_PERM} = {p_perm_w:.4f}")

# ── 4. 邊層跨圖 Spearman ────────────────────────────────────────────
all_edges = frust_idx + norm_idx
d_p = np.array([abs(T_p[i] - T_p[j]) for (i, j) in all_edges])
d_w = np.array([abs(T_w[i] - T_w[j]) for (i, j) in all_edges])
rho, rho_p = spearmanr(d_p, d_w)
print(f"[5] 邊層 |ΔT| Spearman ρ(Planck, WMAP) = {rho:.4f} (p={rho_p:.3g})")

# ── 5. 判據 ────────────────────────────────────────────────────────
checks = []
c1 = (np.sign(gap_w) == np.sign(gap_p)) and gap_w > 0
checks.append(("B1", "sign(gap_WMAP)=sign(gap_Planck) 且 gap_WMAP>0", c1,
               f"gap_W={gap_w:+.3f}, gap_P={gap_p:+.3f}"))
c2 = gap_w > 10.0
checks.append(("B2", "gap_WMAP > 10.0 μK（Planck 值之 54%）", c2, f"{gap_w:.3f} μK"))
c3 = p_perm_w < 0.05
checks.append(("B3", "permutation p_WMAP < 0.05", c3, f"p={p_perm_w:.4f}（Planck p=0.0164）"))
c4 = rho > 0.50
checks.append(("B4", "邊層 Spearman ρ(Planck,WMAP) > 0.50", c4, f"ρ={rho:.4f}"))

print("\n" + "=" * 74)
print("判據（事前寫死）")
print("=" * 74)
for cid, name, ok, detail in checks:
    print(f"  {'✅' if ok else '❌'} [{cid}] {name}")
    print(f"      → {detail}")

n_pass = sum(1 for c in checks if c[2])
if n_pass == len(checks):
    verdict = "🟢 通過樣本外前瞻檢驗（QA4 可收）"
elif n_pass >= 2:
    verdict = "🟡 部分支持（框架收窄）"
else:
    verdict = "🔴 樣本外不支持（須降級為 Planck-only）"
print("\n" + "=" * 74)
print(f"QA4 RESULT: {n_pass}/{len(checks)} PASS ⟹ {verdict}")
print("=" * 74)

out = {
    "task": "QA4 — transparency framework out-of-sample blind test (WMAP, never used for framework)",
    "note": "WMAP 於 QA6 只用於 node9 溫度，從未算邊統計 ⟹ 對框架而言為真樣本外",
    "seed": 20261227, "n_perm": N_PERM,
    "edges": {"total": len(edges), "frustration": len(frust_idx), "normal": len(norm_idx)},
    "planck": {"frust_mean": float(f_p.mean()), "normal_mean": float(n_p.mean()),
               "gap_uK": float(gap_p)},
    "wmap": {"frust_mean": float(f_w.mean()), "normal_mean": float(n_w.mean()),
             "gap_uK": float(gap_w), "perm_p": float(p_perm_w), "perm_count": int(cnt)},
    "cross_map_spearman": {"rho": float(rho), "p": float(rho_p)},
    "checks": [{"id": c[0], "name": c[1], "pass": bool(c[2]), "detail": c[3]} for c in checks],
    "n_pass": n_pass, "n_total": len(checks), "verdict": verdict,
}
with open(os.path.join(O21, "data", "transparency_blind_test.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("\n輸出: data/transparency_blind_test.json")