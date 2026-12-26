#!/usr/bin/env python3
"""
O19 殘留攻堅 — CL1 + CL4（零參數譜 vs ℓ₀ 擬合）
================================================
CL1: ℓ₀=4 係掃描擬合值（理論 180/(πδ)=13.80）。本支檢：若**取消 ℓ-窗**
     （羽化 tanh 場自身已帶諧波衰減），譜形係咩？χ²_σ 幾多？
CL4: A₅ ±1 場之奇 ℓ 幅度比 Planck 小 1–2 個數量級。本支做三件事：
     (a) 無窗譜之逐 ℓ Δ/σ（Planck 宇宙方差誤差棒加權）
     (b) ℓ₀ 細掃描 0.25..44（步 0.25）：χ²_σ 與 even/odd 之同步關係
         ⟹ 判「有冇任何 ℓ₀ 同時滿足形態與幅度」
     (c) 對比度族 T=tanh(c·Δ/2δ), c∈{0.25,0.5,1,2,4}（c=1 為 canon）
         ⟹ 判「壓制強度是否由連續自由參數控制」

判據（全部用 Planck σ 加權，單一幅度由 ℓ=2 定標 ⟹ 零自由參數）:
    pred_ℓ = (C₂^Planck / C₂^template) · C_ℓ^template
    χ²_σ  = Σ_{ℓ=3..10} (pred_ℓ − C_ℓ^Planck)² / σ_ℓ²
"""
import math, json, os
from collections import deque
import numpy as np
import healpy as hp
from scipy.spatial import cKDTree

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

a = 26.0913
delta = a / (2 * math.pi)                      # 4.1526° 零參數
ND = 44
LMAX = 88                                       # 足夠解析 tanh 邊緣
NSIDE = 256

# Planck 2018 低 ℓ（Commander）μK² + 宇宙方差主導誤差
PL = {2: 168, 3: 605, 4: 1026, 5: 840, 6: 1010, 7: 880, 8: 950, 9: 860, 10: 900}
SG = {2: 212, 3: 176, 4: 175, 5: 157, 6: 150, 7: 140, 8: 130, 9: 120, 10: 110}

# ─── 載入節點 + 圖 + 著色（與 canon 同口徑）
nodes = []
with open("data/a5_nodes.txt") as f:
    for line in f:
        line = line.strip()
        if line:
            ra, dec = map(float, line.split())
            nodes.append((ra, dec))
n = len(nodes)
vecs = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
                  math.cos(math.radians(d)) * math.sin(math.radians(r)),
                  math.sin(math.radians(d))] for r, d in nodes])


def ang(v1, v2):
    return math.degrees(math.acos(np.clip(np.dot(v1, v2), -1, 1)))


dists = np.sort([ang(vecs[i], vecs[j]) for i in range(n) for j in range(i + 1, n)])
threshold = (dists[119] + dists[120]) / 2
adj = {i: set() for i in range(n)}
for i in range(n):
    for j in range(i + 1, n):
        if ang(vecs[i], vecs[j]) < threshold:
            adj[i].add(j)
            adj[j].add(i)
color = {0: 1}
q = deque([0])
while q:
    u = q.popleft()
    for v in adj[u]:
        if v not in color:
            color[v] = 1 - color[u]
            q.append(v)
temps = np.array([1 if color[i] == 1 else -1 for i in range(n)])
cold_tree = cKDTree(vecs[temps == 1])
hot_tree = cKDTree(vecs[temps == -1])

# ─── 像素網格 + 有號測地距離（一次算，重複用）
npix = hp.nside2npix(NSIDE)
th, ph = hp.pix2ang(NSIDE, np.arange(npix))
pix = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)]).T
cd, _ = cold_tree.query(pix)
hd, _ = hot_tree.query(pix)
d_signed_rad = np.radians(np.degrees(cd) - np.degrees(hd))   # 有號（弧度）


def field(c=1.0):
    """T = tanh(c·Δ/2δ)"""
    return np.tanh(c * d_signed_rad / (2 * math.radians(delta)))


def alm_of(m):
    return hp.map2alm(m, lmax=LMAX)


def cl_from_alm(alm):
    return hp.anafast(hp.alm2map(alm, nside=NSIDE, lmax=LMAX), lmax=LMAX)


def stats(cl):
    """單一幅度由 ℓ=2 定標（零自由參數）；回 (χ²_σ/dof, even/odd, C₂/C₃, per-ℓ Δ/σ)"""
    scale = PL[2] / cl[2]
    pred = {l: scale * cl[l] for l in range(2, 11)}
    per = {l: (pred[l] - PL[l]) / SG[l] for l in range(2, 11)}
    chi = sum(per[l] ** 2 for l in range(3, 11)) / 8          # ℓ=2 已用於定標 ⟹ 8 dof
    ev = sum(cl[l] for l in range(2, 11, 2))
    od = sum(cl[l] for l in range(3, 11, 2))
    return chi, ev / od, cl[2] / cl[3], per, pred


print("=" * 74)
print("O19 殘留攻堅 — CL1（ℓ₀ 是否必須）+ CL4（奇 ℓ 幅度）")
print("=" * 74)
print(f"  δ = a/2π = {delta:.6f}°   ℓ(δ) = {180/delta:.4f}   nside={NSIDE} lmax={LMAX}")

# Planck 自身之 even/odd（ℓ=2..10 同口徑）
pl_ev = sum(PL[l] for l in range(2, 11, 2))
pl_od = sum(PL[l] for l in range(3, 11, 2))
print(f"  Planck even/odd = {pl_ev}/{pl_od} = {pl_ev/pl_od:.4f}")

# ══════════════════════════════════════════════════════════
# 1. 零參數譜：無 ℓ-窗
# ══════════════════════════════════════════════════════════
print("\n" + "─" * 74)
print("1. 零參數譜（無 ℓ-窗；羽化場自身帶衰減）")
print("─" * 74)
alm_raw = alm_of(field(1.0))
cl_raw = cl_from_alm(alm_raw)
# 直接由 alm 計 C_ℓ（窗可解析套用；與 anafast 路由一致核，避免 176 次 map 往返）
cl_direct = hp.alm2cl(alm_raw)
chi_raw, eo_raw, c2c3_raw, per_raw, pred_raw = stats(cl_raw)
chi_d, eo_d, c2c3_d, _, _ = stats(cl_direct)
print(f"  路由一致核: anafast χ²_σ={chi_raw:.4f} even/odd={eo_raw:.4f} "
      f"｜ alm2cl χ²_σ={chi_d:.4f} even/odd={eo_d:.4f}"
      f"（差 {abs(chi_raw-chi_d):.2e}）")

print(f"  χ²_σ/dof = {chi_raw:.3f}   even/odd = {eo_raw:.3f}   C₂/C₃ = {c2c3_raw:.4f}")
print(f"\n  {'ℓ':>3} {'A₅(μK²)':>11} {'Planck':>9} {'σ':>6} {'Δ/σ':>8}")
print("  " + "─" * 44)
for l in range(2, 11):
    print(f"  {l:3d} {pred_raw[l]:11.2f} {PL[l]:9.0f} {SG[l]:6.0f} {per_raw[l]:8.2f}")
# nside 收斂核（同口徑 128 vs 256）
for ns in (128,):
    npix2 = hp.nside2npix(ns)
    th2, ph2 = hp.pix2ang(ns, np.arange(npix2))
    pix2 = np.array([np.sin(th2) * np.cos(ph2), np.sin(th2) * np.sin(ph2), np.cos(th2)]).T
    cd2, _ = cold_tree.query(pix2)
    hd2, _ = hot_tree.query(pix2)
    d2 = np.radians(np.degrees(cd2) - np.degrees(hd2))
    m2 = np.tanh(d2 / (2 * math.radians(delta)))
    a2 = hp.map2alm(m2, lmax=LMAX)
    cl2 = hp.anafast(hp.alm2map(a2, nside=ns, lmax=LMAX), lmax=LMAX)
    chi2, eo2, _, _, _ = stats(cl2)
    print(f"\n  nside 收斂核: nside=128 → χ²_σ/dof={chi2:.4f}, even/odd={eo2:.4f}"
          f"  (nside=256: {chi_raw:.4f}, {eo_raw:.4f})")

# ══════════════════════════════════════════════════════════
# 2. ℓ₀ 細掃描（步 0.25）
# ══════════════════════════════════════════════════════════
print("\n" + "─" * 74)
print("2. ℓ₀ 細掃描（步 0.25, 0.25..44）— χ²_σ 與 even/odd 同步")
print("─" * 74)
ell, _ = hp.Alm.getlm(LMAX)
ell_l = np.arange(LMAX + 1, dtype=float)      # 逐 ℓ（非逐 alm 元素）
rows = []
for l0 in [0.25 * k for k in range(1, 177)]:
    w = np.exp(-ell_l * (ell_l + 1) / (2 * l0 ** 2))
    cl = cl_direct * w ** 2                     # 解析窗（精確；等價 anafast 路由）
    chi, eo, c2c3, per, pred = stats(cl)
    rows.append((l0, chi, eo, c2c3, cl[44] / cl[2]))

best = min(rows, key=lambda r: r[1])
print(f"  χ²_σ 最小: ℓ₀ = {best[0]:.2f} → χ²_σ/dof = {best[1]:.3f}, even/odd = {best[2]:.2f}")
print(f"  Planck even/odd 目標 = {pl_ev/pl_od:.3f}")
# 找 even/odd 最接近 Planck 者
eob = min(rows, key=lambda r: abs(r[2] - pl_ev / pl_od))
print(f"  even/odd 最接近: ℓ₀ = {eob[0]:.2f} → even/odd = {eob[2]:.3f}, χ²_σ/dof = {eob[1]:.3f}")

print(f"\n  {'ℓ₀':>6} {'χ²_σ/dof':>10} {'even/odd':>9} {'C₂/C₃':>8} {'C₄₄/C₂':>12}")
print("  " + "─" * 50)
for l0 in (0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 13.75, 20.0, 30.0, 44.0):
    r = next(x for x in rows if abs(x[0] - l0) < 1e-9)
    print(f"  {r[0]:6.2f} {r[1]:10.3f} {r[2]:9.3f} {r[3]:8.3f} {r[4]:12.3e}")

# 同步判準：是否存在 ℓ₀ 同時 χ²_σ<2 且 |even/odd − 1.22| < 10%？
target_eo = pl_ev / pl_od
joint = [r for r in rows if r[1] < 2.0 and abs(r[2] - target_eo) / target_eo < 0.10]
print(f"\n  同步窗（χ²_σ<2 且 |even/odd−{target_eo:.3f}|<10%）命中: {len(joint)} / {len(rows)} 個 ℓ₀")
print(f"  ⟹ {'存在' if joint else '不存在'}任何 ℓ₀ 同時滿足形態與幅度")
# 反過來：χ²_σ<2 之 ℓ₀ 範圍，及該範圍 even/odd 範圍
ok = [r for r in rows if r[1] < 2.0]
if ok:
    print(f"  χ²_σ<2 之 ℓ₀ ∈ [{min(r[0] for r in ok):.2f}, {max(r[0] for r in ok):.2f}]"
          f"，其 even/odd ∈ [{min(r[2] for r in ok):.2f}, {max(r[2] for r in ok):.2f}]"
          f"（Planck {target_eo:.2f}）")

# ══════════════════════════════════════════════════════════
# 3. 對比度族（無窗）
# ══════════════════════════════════════════════════════════
print("\n" + "─" * 74)
print("3. 對比度族 T = tanh(c·Δ/2δ)（無 ℓ-窗；c=1 為 canon）")
print("─" * 74)
print(f"  {'c':>6} {'χ²_σ/dof':>10} {'even/odd':>9} {'C₂/C₃':>8}")
print("  " + "─" * 40)
cf_rows = []
for c in (0.1, 0.25, 0.5, 1.0, 2.0, 4.0):
    cl = cl_from_alm(alm_of(field(c)))
    chi, eo, c2c3, per, pred = stats(cl)
    cf_rows.append((c, chi, eo, c2c3))
    print(f"  {c:6.2f} {chi:10.3f} {eo:9.3f} {c2c3:8.3f}")
zf = [r for r in cf_rows if r[1] < 2.0 and abs(r[2] - target_eo) / target_eo < 0.10]
print(f"\n  同步窗命中: {len(zf)} / {len(cf_rows)}")
print("  ⟹ 壓制強度係對比度 c 之連續函數；c 唔由 A₅ 群結構固定（±1 只係 c=1 之一點）")

# ══════════════════════════════════════════════════════════
# 5. 峰值機制（±1 棋盤基頻 = 180/a）
# ══════════════════════════════════════════════════════════
print("\n" + "─" * 74)
print("5. 峰值機制：±1 反號尺度 vs 球諧峰位")
print("─" * 74)
l_peak = int(np.argmax(cl_direct[2:45])) + 2
l_a = 180.0 / a
print(f"  反號特徵尺度 a = {a:.4f}° ⟹ ℓ_a = 180/a = {l_a:.3f}")
print(f"  實測 raw C_ℓ 峰位 ℓ_peak = {l_peak}（C_ℓ/C₂ = {cl_direct[l_peak]/cl_direct[2]:.1f}×）")
print(f"  前 6 大 ℓ：", end="")
top = sorted(range(2, 45), key=lambda l: -cl_direct[l])[:6]
print(", ".join(f"ℓ{l}({cl_direct[l]/cl_direct[2]:.1f}×)" for l in top))
print(f"  奇/偶峰位：odd_max=ℓ{max(range(3,45,2), key=lambda l: cl_direct[l])}"
      f"  even_max=ℓ{max(range(2,45,2), key=lambda l: cl_direct[l])}")
print(f"  ⟹ ±1 棋盤之基頻 ≈ ℓ_a={l_a:.2f}；Planck 低 ℓ 譜係平台形（r₂…r₁₀ = "
      + ", ".join(f"{PL[l]/PL[2]:.2f}" for l in range(2, 11)) + "）")
print(f"     Planck 於 ℓ={l_peak} 無對應峰（r_{l_peak} = {PL.get(l_peak, float('nan'))/PL[2]:.2f}），"
      f"A₅ 預測 {cl_direct[l_peak]/cl_direct[2]:.1f}× ⟹ 可證偽預言未被觀測")

# ══════════════════════════════════════════════════════════
# 4. 判詞（機讀）
# ══════════════════════════════════════════════════════════
print("\n" + "=" * 74)
print("4. 判詞")
print("=" * 74)
max_odd_gap = max(abs(per_raw[l]) for l in (3, 5, 7, 9))
print(f"  CL4-(a) 無窗譜 odd ℓ 最大偏離 = {max_odd_gap:.2f}σ")
print(f"           odd ℓ A₅/Planck = " +
      ", ".join(f"ℓ{l}:{pred_raw[l]/PL[l]*100:.1f}%" for l in (3, 5, 7, 9)))
print(f"  CL1    ℓ₀ 細掃描：χ²_σ 最小 ℓ₀={best[0]:.2f}（理論 13.80，偏 {abs(best[0]-13.80)/13.80*100:.0f}%）")
print(f"  CL1/4  同步窗（χ²_σ<2 ∧ even/odd±10%）: ℓ₀ 掃描 {len(joint)}/{len(rows)}、對比度 {len(zf)}/{len(cf_rows)}")
verdict = "🔴 無任何零參數配置同時滿足形態與幅度" if (not joint and not zf) else "🟡 存在部分同步窗，需進一步核"
print(f"  ⟹ {verdict}")

out = {
    "delta_deg": delta, "nside": NSIDE, "lmax": LMAX,
    "planck_even_odd": pl_ev / pl_od,
    "zero_param_no_window": {
        "chi2_sigma_dof": chi_raw, "even_odd": eo_raw, "c2c3": c2c3_raw,
        "pred_uk2": {str(l): pred_raw[l] for l in range(2, 11)},
        "delta_sigma": {str(l): per_raw[l] for l in range(2, 11)},
    },
    "l0_scan": {"n_grid": len(rows), "step": 0.25,
                "best_chi2": {"l0": best[0], "chi2": best[1], "even_odd": best[2]},
                "best_even_odd": {"l0": eob[0], "even_odd": eob[2], "chi2": eob[1]},
                "chi2_lt2_l0_range": [min(r[0] for r in ok), max(r[0] for r in ok)] if ok else None,
                "joint_window_hits": len(joint)},
    "contrast_family": [{"c": r[0], "chi2": r[1], "even_odd": r[2], "c2c3": r[3]} for r in cf_rows],
    "verdict": verdict,
}
with open("data/cl_zeroparam_residual.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("\n📁 data/cl_zeroparam_residual.json")