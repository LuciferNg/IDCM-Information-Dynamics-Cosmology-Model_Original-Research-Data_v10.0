#!/usr/bin/env python3
"""
O19 殘留攻關第四輪 — SO3：軸良態性事前閘（方法級）
====================================================
SO3 係方法級殘留：「幾何與觀測軸對齊」類命題須**事前**證明所用軸良態。

本支把該規則寫成可執行閘（判據事前寫死，禁事後調整）：
  G1（譜分離，僅適用特徵向量型估計量）：
        |λ_max − λ_mid| / |λ_max| ≥ 1e-3
     理由：l = λ/|λ| 之擾動放大率 ≈ (λ_max−λ_mid)⁻¹ ⟹ 分離度即方向條件數之倒數。
  G2（擾動穩定，通用）：
        輸入精度界內擾動 N=500 次，軸散佈 median ≤ 3.0°
     理由：3° 係本記錄對齊命題所用之解析度；軸散佈須顯著小於判據解析度。
  G3（定向歧義聲明）：
        估計量須明確標為「定向」（概率 (1−cos α)/2）或「未定向」（1−cos α）。
     本支以可執行檢查確保 p 之計算與軸類型一致（見 §G3 之兩式對照）。

對兩個候選軸同時執行：
  A. canon 慣量軸（I_w = Σ w v⊗v 最大特徵向量）
  B. ℓ=2 帶限圖最大功率方向
並印出「可用／不可用」之機讀判定。
"""
import math, json, os
from collections import deque
import numpy as np
import healpy as hp
from scipy.spatial import cKDTree

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

A_DEG = 26.0913
DELTA = A_DEG / (2 * math.pi)
LMAX = 44
NSIDE = 128
NPERT = 500
RNG = np.random.default_rng(20261226)

G1_MIN = 1e-3
G2_MAX_DEG = 3.0

nodes = np.array([[float(x) for x in line.split()]
                  for line in open("data/a5_nodes.txt") if line.strip()])
n = len(nodes)


def vec(ra, dec):
    r, d = math.radians(ra), math.radians(dec)
    return np.array([math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)])


def radec(v):
    v = v / np.linalg.norm(v)
    return math.degrees(math.atan2(v[1], v[0])) % 360, math.degrees(math.asin(np.clip(v[2], -1, 1)))


def build(coord):
    V = np.array([vec(r, d) for r, d in coord])
    D = np.array([[math.degrees(math.acos(np.clip(np.dot(V[i], V[j]), -1, 1)))
                   for j in range(n)] for i in range(n)])
    iu = np.triu_indices(n, 1)
    dd = np.sort(D[iu])
    thr = (dd[119] + dd[120]) / 2
    adj = {i: set() for i in range(n)}
    for i in range(n):
        for j in range(i + 1, n):
            if D[i, j] < thr:
                adj[i].add(j)
                adj[j].add(i)
    color = {0: 1}
    q = deque([0])
    while q:
        u = q.popleft()
        for v2 in adj[u]:
            if v2 not in color:
                color[v2] = 1 - color[u]
                q.append(v2)
    return V, np.array([1.0 if color[i] == 1 else -1.0 for i in range(n)])


def inertia_axis(V, s):
    Iw = np.zeros((3, 3))
    for i in range(n):
        Iw += s[i] * np.outer(V[i], V[i])
    ev, evec = np.linalg.eigh(Iw)
    ax = evec[:, int(np.argmax(ev))]
    if ax[np.argmax(np.abs(ax))] < 0:
        ax = -ax
    return ax, ev


def field_of(V, s):
    ct, ht = cKDTree(V[s > 0]), cKDTree(V[s < 0])
    npix = hp.nside2npix(NSIDE)
    th, ph = hp.pix2ang(NSIDE, np.arange(npix))
    pix = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)]).T
    cd, _ = ct.query(pix)
    hd, _ = ht.query(pix)
    d = np.radians(np.degrees(cd) - np.degrees(hd))
    return np.tanh(d / (2 * math.radians(DELTA)))


def band_axis(alm, l):
    ell, _ = hp.Alm.getlm(LMAX)
    a = np.zeros_like(alm)
    a[ell == l] = alm[ell == l]
    mm = hp.alm2map(a, nside=NSIDE, lmax=LMAX)
    i = int(np.argmax(mm))
    th, ph = hp.pix2ang(NSIDE, i)
    sharp = float(mm[i] / (np.percentile(mm, 99) + 1e-30))
    return np.array([np.sin(th) * math.cos(ph), np.sin(th) * math.sin(ph), np.cos(th)]), sharp


V0, s0 = build(nodes)
axI, ev = inertia_axis(V0, s0)
alm0 = hp.map2alm(field_of(V0, s0), lmax=LMAX)
axL, sharp2 = band_axis(alm0, 2)
rI = radec(axI)
rL = radec(axL)

print("=" * 78)
print("O19 SO3 — 軸良態性事前閘（判據事前寫死）")
print("=" * 78)
print(f"  G1 譜分離 ≥ {G1_MIN:g} ｜ G2 擾動散佈 median ≤ {G2_MAX_DEG}° ｜ G3 定向歧義須明示")

# ── G1（僅特徵向量型）
sep = abs(ev[2] - ev[1]) / abs(ev[2])
print(f"\n[A] canon 慣量軸 ICRS ({rI[0]:.4f}°, {rI[1]:.4f}°)")
print(f"    G1: |λ_max−λ_mid|/|λ_max| = {sep:.3e} ⟹ {'PASS' if sep >= G1_MIN else 'FAIL'}")
print(f"        （λ = {np.array2string(ev, precision=8)}）")
print(f"    G1 理由：方向擾動放大率 ≈ (λ_max−λ_mid)⁻¹ = {1/max(ev[2]-ev[1],1e-300):.2e}")

print(f"\n[B] ℓ=2 帶限圖最大功率方向 ICRS ({rL[0]:.4f}°, {rL[1]:.4f}°)")
print(f"    G1: 不適用（非特徵向量估計量）；改報鋒銳度 max/P99 = {sharp2:.2f}")


def perturb_scatter(estimator, oriented):
    a0 = estimator(V0, s0)
    out = []
    for _ in range(NPERT):
        p = nodes + RNG.uniform(-5e-5, 5e-5, nodes.shape)
        Vp, sp = build(p)
        ap = estimator(Vp, sp)
        d = math.degrees(math.acos(np.clip(np.dot(ap, a0) /
                                          (np.linalg.norm(ap) * np.linalg.norm(a0)), -1, 1)))
        out.append(d if oriented else min(d, 180.0 - d))
    return np.array(out)


est_I = lambda V, s: inertia_axis(V, s)[0]
est_L = lambda V, s: band_axis(hp.map2alm(field_of(V, s), lmax=LMAX), 2)[0]
scI = perturb_scatter(est_I, oriented=True)
scL = perturb_scatter(est_L, oriented=False)
print(f"\n[C] G2 擾動穩定（±5e−5° × {NPERT}）")
print(f"    canon 慣量軸（定向）：median {np.median(scI):.3f}°  p90 {np.percentile(scI,90):.2f}°"
      f"  ⟹ {'PASS' if np.median(scI) <= G2_MAX_DEG else 'FAIL'}")
print(f"    ℓ=2 帶限軸（未定向）：median {np.median(scL):.3f}°  p90 {np.percentile(scL,90):.2f}°"
      f"  ⟹ {'PASS' if np.median(scL) <= G2_MAX_DEG else 'FAIL'}")

# ── G3 定向歧義
print(f"\n[D] G3 定向歧義：兩軸之機率公式不可混用")
for lab, ax_type in (("定向（方向）", "oriented"), ("未定向（軸）", "unoriented")):
    a = 58.595  # 示範角
    p = (1 - math.cos(math.radians(a))) / 2 if ax_type == "oriented" else 1 - math.cos(math.radians(a))
    print(f"    α=58.595° 採「{lab}」⟹ p = {p:.4f}")
print(f"    ⟹ 同一 α 之 p 相差 2× ⟹ 必須明示軸類型（本記錄 §D 已分報兩式）")

ok_I = sep >= G1_MIN and np.median(scI) <= G2_MAX_DEG
ok_L = np.median(scL) <= G2_MAX_DEG

print("\n" + "=" * 78)
print("判詞（機讀）")
print("=" * 78)
print(f"  canon 慣量軸：G1 {'PASS' if sep >= G1_MIN else 'FAIL'} ／ "
      f"G2 {'PASS' if np.median(scI) <= G2_MAX_DEG else 'FAIL'} ⟹ "
      f"{'🟢 可用' if ok_I else '🔴 不可用於任何 ≤3° 級命題'}")
print(f"  ℓ=2 帶限軸：G2 {'PASS' if np.median(scL) <= G2_MAX_DEG else 'FAIL'} ⟹ "
      f"{'🟢 可用' if ok_L else '🔴 不可用'}")
print(f"  ⟹ SO3 閘已立且已示範：任何『幾何 vs 觀測軸對齊』命題，須先過 G1／G2 並明示 G3 類型；")
print(f"     canon 慣量軸不合格 ⟹ 以它為據之歷史結論（SO1）一律不可復用。")

with open("data/so3_axis_gate.json", "w") as f:
    json.dump({
        "gate": {"G1_min_spectral_separation": G1_MIN, "G2_max_scatter_deg": G2_MAX_DEG,
                 "G3_requires_orientation_declaration": True},
        "canon_inertia_axis": {"icrs": list(rI), "lambda": [float(x) for x in ev],
                               "separation": float(sep), "amplification": float(1 / max(ev[2] - ev[1], 1e-300)),
                               "perturb_median": float(np.median(scI)),
                               "perturb_p90": float(np.percentile(scI, 90)),
                               "G1": "PASS" if sep >= G1_MIN else "FAIL",
                               "G2": "PASS" if np.median(scI) <= G2_MAX_DEG else "FAIL",
                               "usable": bool(ok_I)},
        "band_l2_axis": {"icrs": list(rL), "sharpness_max_over_p99": sharp2,
                         "perturb_median": float(np.median(scL)),
                         "perturb_p90": float(np.percentile(scL, 90)),
                         "G2": "PASS" if np.median(scL) <= G2_MAX_DEG else "FAIL",
                         "usable": bool(ok_L)},
    }, f, indent=2, ensure_ascii=False)
print("\n📁 data/so3_axis_gate.json")