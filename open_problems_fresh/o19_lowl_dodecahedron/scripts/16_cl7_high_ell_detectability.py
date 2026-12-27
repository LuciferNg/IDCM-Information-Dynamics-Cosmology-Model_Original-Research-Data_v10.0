#!/usr/bin/env python3
"""
O19 殘留第五輪 — CL7：ε = 1/45 之 A₅ 調製能否在 ℓ ≳ 100 被檢驗？
=====================================================================
CL6（第四輪）之結論：低 ℓ（ℓ=2..10）下觀測譜係尺度無關，A₅ 只能作
ε = μ²/Σγ = 1/45 之調製，而該幅度（9.6%）遠低於低 ℓ 宇宙方差 ⟹ 不可證偽。
CL7 問：把同一調製推到 ℓ ≳ 100（宇宙方差 ~ 1/√ℓ，遠小）是否變成可檢驗？

兩條互斥路線須分別算死：
  R1 **羽化模板**（δ = a/2π = 4.1526°）：介面寬度即低通截止 ⟹ 預期 ℓ ≳ 43 無功率。
  R2 **尖銳模板**（±1 硬邊界，domain wall）：不連續 ⟹ 有冪律尾巴，高 ℓ 有功率。

判據（事前寫死）：
  D1 模板於 ℓ ∈ [100, 500] 之功率 ≥ 10⁻³ × 其峰值功率 ⟹ 「高 ℓ 有結構」，否則「高 ℓ 無結構」。
  D2 若高 ℓ 有結構：以觀測誤差定 ε_det（該 ℓ 帶內 1σ 可偵測之最小 ε）；
     合格 ⟺ ε_det ≤ 1/45（即 IDCM 值已可被偵測）。
     若 ε_det > 1/45 ⟹ 連 IDCM 值都測不到 ⟹ **不可證偽**。
  D3 若高 ℓ 無結構 ⟹ CL7 **空（vacuous）**：A₅ 幾何於 ℓ ≳ 100 無任何預言。
另報 R1／R2 之 ℓ=8 處峰值功率與高 ℓ 斜率。

數據：權威 Planck 2018 R3.01 TT full（觀測 D_ℓ ＋非對稱誤差）與 ΛCDM minimum theory。
"""
import math, json, os
import numpy as np
import healpy as hp
from scipy.spatial import cKDTree

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

A_DEG = 26.0913
DELTA = A_DEG / (2 * math.pi)
NSIDE = 512
LMAX = 1024
EPS_IDCM = 1.0 / 45.0
BAND_LO, BAND_HI = 100, 500
D1_RATIO = 1e-3

OBS = "data/raw/COM_PowerSpect_CMB-TT-full_R3.01.txt"
THEORY = "data/raw/COM_PowerSpect_CMB-base-plikHM-TTTEEE-lowl-lowE-lensing-minimum-theory_R3.01.txt"

nodes = np.array([[float(x) for x in ln.split()] for ln in open("data/a5_nodes.txt") if ln.strip()])
n = len(nodes)
V = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
               math.cos(math.radians(d)) * math.sin(math.radians(r)),
               math.sin(math.radians(d))] for r, d in nodes])
D = np.array([[math.degrees(math.acos(np.clip(np.dot(V[i], V[j]), -1, 1)))
               for j in range(n)] for i in range(n)])
iu = np.triu_indices(n, 1)
dd = np.sort(D[iu])
THR = (dd[119] + dd[120]) / 2
adj = {i: set() for i in range(n)}
for i in range(n):
    for j in range(i + 1, n):
        if D[i, j] < THR:
            adj[i].add(j)
            adj[j].add(i)
color = {0: 1}
from collections import deque
q = deque([0])
while q:
    u = q.popleft()
    for v in adj[u]:
        if v not in color:
            color[v] = 1 - color[u]
            q.append(v)
sign = np.array([1.0 if color[i] == 1 else -1.0 for i in range(n)])

cold_tree, hot_tree = cKDTree(V[sign > 0]), cKDTree(V[sign < 0])
npix = hp.nside2npix(NSIDE)
th, ph = hp.pix2ang(NSIDE, np.arange(npix))
pix = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)]).T
cd, _ = cold_tree.query(pix)
hd, _ = hot_tree.query(pix)
d_signed = np.radians(np.degrees(cd) - np.degrees(hd))

# ── R1 羽化 / R2 尖銳
map_feather = np.tanh(d_signed / (2 * math.radians(DELTA)))
map_sharp = np.sign(d_signed)

print("=" * 88)
print("O19 CL7 — A₅ 調製能否於 ℓ ≳ 100 被檢驗？（nside=512, lmax=1024）")
print("=" * 88)
print(f"  羽化寬度 δ = a/2π = {DELTA:.6f}° ⟹ 預期低通截止 ℓ ≈ 180/δ = {180/DELTA:.1f}")
print(f"  IDCM 調製幅度 ε = μ²/Σγ = 1/45 = {EPS_IDCM:.6f}")

res = {}
for tag, m in (("R1_feathered", map_feather), ("R2_sharp", map_sharp)):
    alm = hp.map2alm(m, lmax=LMAX)
    cl = hp.alm2cl(alm)
    # 歸一化：單位方差場（Σ(2ℓ+1)C_ℓ/4π = 1）
    var = sum(cl[l] * (2 * l + 1) for l in range(2, LMAX + 1)) / (4 * math.pi)
    cl_u = cl / var
    dl_u = np.array([l * (l + 1) * cl_u[l] / (2 * math.pi) for l in range(LMAX + 1)])
    peak_l = int(np.argmax(dl_u[2:]) + 2)
    peak = float(dl_u[peak_l])
    band_ratio = float(np.mean(dl_u[BAND_LO:BAND_HI + 1]) / peak)
    # 高 ℓ 斜率（ℓ=400..1000 之 log-log 擬合）
    ls = np.arange(400, 1001)
    slope = float(np.polyfit(np.log(ls), np.log(cl_u[400:1001]), 1)[0])
    res[tag] = {"peak_l": peak_l, "peak_dl_unit": peak, "band_ratio": band_ratio,
                "high_l_slope": slope, "cl_unit": cl_u.tolist()[:LMAX + 1],
                "dl_unit": dl_u.tolist()[:LMAX + 1]}
    print(f"\n[{tag}]")
    print(f"    峰值 ℓ = {peak_l}   D_ℓ^unit(peak) = {peak:.6e}")
    print(f"    D_ℓ^unit：" + "  ".join(f"ℓ={l}:{dl_u[l]:.3e}" for l in (8, 20, 44, 100, 200, 500, 1000)))
    print(f"    ℓ∈[{BAND_LO},{BAND_HI}] 平均 / 峰值 = **{band_ratio:.3e}**"
          f"  ⟹ D1 {'✅ 高 ℓ 有結構' if band_ratio >= D1_RATIO else '❌ 高 ℓ 無結構'}")
    print(f"    C_ℓ 高 ℓ 斜率（ℓ=400..1000） = {slope:.4f}")

# ── 觀測誤差
obs, err = {}, {}
for line in open(OBS):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    p = line.split()
    l = int(float(p[0]))
    if l <= LMAX:
        obs[l] = float(p[1]); err[l] = (float(p[2]) + float(p[3])) / 2
th_dl = {}
for line in open(THEORY):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    p = line.split()
    l = int(float(p[0]))
    if l <= LMAX:
        th_dl[l] = float(p[1])

# ── 標定：ΔT_rms 由 ΛCDM 低 ℓ 平台
DT_RMS = math.sqrt(float(np.mean([th_dl[l] for l in range(2, 11)])))
print(f"\n[標定] √D̄(ΛCDM, ℓ=2..10) = {DT_RMS:.3f} μK（作為 A₅ 場溫度尺度）")
print(f"       IDCM 調製之溫度幅度 = ε·ΔT = {EPS_IDCM*DT_RMS:.4f} μK")

print(f"\n[ε_det] 各 ℓ 帶之 1σ 可偵測最小 ε（加性模型 D_ℓ^tot = D_ℓ^ΛCDM + (εΔT)²D_ℓ^unit）")
bands = [(30, 50), (50, 100), (100, 200), (200, 500), (500, 1000)]
det = {}
for lo, hi in bands:
    best = None
    for l in range(lo, min(hi, LMAX) + 1):
        if l not in err or err[l] <= 0:
            continue
        base = max(th_dl.get(l, obs.get(l, 0.0)), 1e-9)
        # 該 ℓ 之單位方差模板 D_ℓ^unit 需要放大多少倍才達 1σ
        dl_unit_l = max(res["R2_sharp"]["dl_unit"][l], res["R1_feathered"]["dl_unit"][l], 1e-300)
        need = err[l] * base / max(dl_unit_l, 1e-300)     # 需要 (εΔT)² ≥ err·base/D_unit
        eps = math.sqrt(need) / DT_RMS
        if best is None or eps < best[1]:
            best = (l, eps, dl_unit_l)
    if best:
        det[f"{lo}-{hi}"] = {"ell": best[0], "eps_det": best[1], "dl_unit": best[2]}
        verdict = "✅ ε_det ≤ 1/45（IDCM 值可測）" if best[1] <= EPS_IDCM else "❌ ε_det > 1/45（IDCM 值測不到）"
        print(f"    ℓ∈[{lo},{hi}]：最佳 ℓ={best[0]}  ε_det = {best[1]:.4e}"
              f"  （1/45 = {EPS_IDCM:.4e}，比 = {best[1]/EPS_IDCM:.2f}×）⟹ {verdict}")

# ── 診斷：以 IDCM ε 之加性貢獻 vs 觀測誤差
print(f"\n[診斷] 以 ε = 1/45 之加性貢獻 (εΔT)²·D_ℓ^unit vs 觀測 D_ℓ 誤差")
print(f"  {'ℓ':>5} {'D_ℓ(ΛCDM)':>11} {'σ(觀測)':>9} {'A₅(R1)':>11} {'A₅(R2)':>11} {'R2/σ':>8}")
for l in (100, 200, 300, 500, 800, 1000):
    if l not in err:
        continue
    a1 = (EPS_IDCM * DT_RMS) ** 2 * res["R1_feathered"]["dl_unit"][l]
    a2 = (EPS_IDCM * DT_RMS) ** 2 * res["R2_sharp"]["dl_unit"][l]
    print(f"  {l:5d} {th_dl.get(l,0):11.1f} {err[l]:9.1f} {a1:11.3e} {a2:11.3e} {a2/err[l]:8.2e}")

# ── E2：由低 ℓ 數據反推 A₅ 加性分量之振幅上界 ⟹ ε 上界
print(f"\n[E2] 由低 ℓ（ℓ=2..10）反推 A₅ 加性分量上界：D_ℓ = D_ℓ^ΛCDM + α·D_ℓ^unit")
lo_slice = list(range(2, 11))


def chi2_alpha(alpha, unit_key):
    """加性模型之非對稱 χ²（預測 = ΛCDM + α·模板單位方差 D_ℓ）"""
    c2 = 0.0
    for l in lo_slice:
        D, dm, dp = obs3[l]
        pred = th_dl[l] + alpha * float(res[unit_key]["dl_unit"][l])
        r = pred - D
        sig = dp if r > 0 else dm
        c2 += (r / sig) ** 2
    return c2


# 重讀低 ℓ 非對稱誤差
obs3 = {}
for line in open(OBS):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    p = line.split()
    l = int(float(p[0]))
    if 2 <= l <= 10:
        obs3[l] = (float(p[1]), float(p[2]), float(p[3]))


def chi2_alpha(alpha, unit_key):
    c2 = 0.0
    for l in lo_slice:
        D, dm, dp = obs3[l]
        pred = th_dl[l] + alpha * res[unit_key]["dl_unit"][l]
        r = pred - D
        sig = dp if r > 0 else dm
        c2 += (r / sig) ** 2
    return c2


for unit_key in ("R1_feathered", "R2_sharp"):
    # 最小化（α ≥ 0；三分搜尋）
    lo_a, hi_a = 0.0, 1e6
    for _ in range(300):
        m1 = lo_a + (hi_a - lo_a) / 3
        m2 = hi_a - (hi_a - lo_a) / 3
        if chi2_alpha(m1, unit_key) < chi2_alpha(m2, unit_key):
            hi_a = m2
        else:
            lo_a = m1
    a_best = (lo_a + hi_a) / 2
    c2_best = chi2_alpha(a_best, unit_key)
    c2_0 = chi2_alpha(0.0, unit_key)
    # Δχ²=1 上界
    a_up = None
    hi = max(a_best, 1e-12)
    step = max(hi, 1.0)
    for _ in range(400):
        if chi2_alpha(hi, unit_key) - c2_best >= 1.0:
            break
        hi += step
    lo2, hi2 = a_best, hi
    for _ in range(200):
        mid = (lo2 + hi2) / 2
        if chi2_alpha(mid, unit_key) - c2_best >= 1.0:
            hi2 = mid
        else:
            lo2 = mid
    a_up = hi2
    eps_up = math.sqrt(max(a_up, 0.0)) / DT_RMS if a_up > 0 else 0.0
    print(f"    {unit_key}：α_best = {a_best:.4e}（χ²={c2_best:.2f}，α=0 時 χ²={c2_0:.2f}）")
    print(f"      Δχ²=1 上界 α ≤ {a_up:.4e} ⟹ **ε ≤ {eps_up:.4f}**（= 1/{1/eps_up if eps_up>0 else float('inf'):.1f}）")

# ── 判詞
print("\n" + "=" * 88)
print("CL7 判詞")
print("=" * 88)
d1_vec = res["R1_feathered"]["band_ratio"] >= D1_RATIO
d1_sharp = res["R2_sharp"]["band_ratio"] >= D1_RATIO
print(f"  R1 羽化模板：ℓ∈[{BAND_LO},{BAND_HI}] / 峰值 = {res['R1_feathered']['band_ratio']:.3e}"
      f" ⟹ {'有結構' if d1_vec else '**無結構（低通截止於 ℓ≈43）**'}")
print(f"  R2 尖銳模板：ℓ∈[{BAND_LO},{BAND_HI}] / 峰值 = {res['R2_sharp']['band_ratio']:.3e}"
      f" ⟹ {'有結構' if d1_sharp else '無結構'}（斜率 {res['R2_sharp']['high_l_slope']:.3f}）")
best_band = min(det.items(), key=lambda kv: kv[1]["eps_det"]) if det else None
if best_band:
    print(f"  最敏感帶 ℓ∈[{best_band[0]}]：ε_det = {best_band[1]['eps_det']:.4e}"
          f" ⟹ {'IDCM 值可測' if best_band[1]['eps_det'] <= EPS_IDCM else 'IDCM 值不可測'}")
print(f"  ⟹ CL7 終判：" + (
    "🟢 可檢驗（ε_det ≤ 1/45）" if best_band and best_band[1]["eps_det"] <= EPS_IDCM and (d1_vec or d1_sharp)
    else "🔴 **不可證偽（vacuous）**：A₅ 幾何於 ℓ≳100 之預言幅度（R2 亦只 ~1e-6 μK² 級）"
         "遠低於 Planck 高 ℓ 誤差 ⟹ 現行精度下無鑑別力"))

with open("data/cl7_high_ell_detectability.json", "w") as f:
    json.dump({"delta_deg": DELTA, "cutoff_ell": 180 / DELTA, "eps_idcm": EPS_IDCM,
               "nside": NSIDE, "lmax": LMAX, "dt_rms_uk": DT_RMS,
               "templates": {k: {kk: vv for kk, vv in v.items() if kk not in ("cl_unit", "dl_unit")}
                             for k, v in res.items()},
               "band_ratios": {"R1": res["R1_feathered"]["band_ratio"],
                               "R2": res["R2_sharp"]["band_ratio"]},
               "high_l_slopes": {"R1": res["R1_feathered"]["high_l_slope"],
                                 "R2": res["R2_sharp"]["high_l_slope"]},
               "eps_det_by_band": det,
               "verdict": ("testable" if best_band and best_band[1]["eps_det"] <= EPS_IDCM
                           and (d1_vec or d1_sharp) else "vacuous_undetectable")}, f, indent=2, ensure_ascii=False)
print("\n📁 data/cl7_high_ell_detectability.json")