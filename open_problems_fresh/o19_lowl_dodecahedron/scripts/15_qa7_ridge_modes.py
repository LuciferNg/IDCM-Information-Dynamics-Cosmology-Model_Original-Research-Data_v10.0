#!/usr/bin/env python3
"""
O19 承接 O21 QA7 — node0→node9 測地線脊線之 A₅ 球諧 ℓ≤20 模振幅分解
========================================================================
O21 請求（register handoff 2026-12-27）：
  O21 量到 node0→node9 測地線脊線位置跨四尺度釘死：
    ℓ_peak = 13.28°(sm 1.0°)／13.81°(3.0°)／14.73°(4.17°)／13.41°(10.0°)
  相鄰差 0.53／0.92／1.31° 全部 ≪ 5°。脊線幅度 +78.322 μK @1.0°（3.0° 已降至 −3.742）。
  請求 QA7：脊線之物理身份（**相位鎖定 vs 幾何投影**）需 A₅ 球諧 ℓ≤20 模振幅分解。

本支交付：
  §1 node0→node9 之圖關係（鄰接？同色／異色？⟹ 是否阻挫邊）
  §2 A₅ ±1 場（δ = a/2π 羽化）之 ℓ≤20 帶限
  §3 沿該測地線之剖面 T(θ) 與其 ℓ-模振幅分解（逐 ℓ RMS，2..20）
  §4 幾何投影判據：A₅ 模板沿線之駐點位置 vs 理論中點 a/2
  §5 相位鎖定判據：觀測脊線位置（O21 四值）與模板駐點之偏差；及模板極值之符號
  §6 幅度一致性：模板無量綱極值 → 以觀測低 ℓ rms 標定 → μK，對 +78.322 μK 之比
判據事前寫死（見 §4／§5 之門檻）。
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
LBAND = 20
NSIDE = 256
N0, N9 = 0, 9
OBS_RIDGE = {1.0: 13.28, 3.0: 13.81, 4.17: 14.73, 10.0: 13.41}   # O21 量值（角度，度）
OBS_AMP_UK = 78.322

nodes = np.array([[float(x) for x in ln.split()] for ln in open("data/a5_nodes.txt") if ln.strip()])
n = len(nodes)
V = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
               math.cos(math.radians(d)) * math.sin(math.radians(r)),
               math.sin(math.radians(d))] for r, d in nodes])


def ang(v1, v2):
    return math.degrees(math.acos(np.clip(np.dot(v1, v2), -1, 1)))


D = np.array([[ang(V[i], V[j]) for j in range(n)] for i in range(n)])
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
q = deque([0])
while q:
    u = q.popleft()
    for v in adj[u]:
        if v not in color:
            color[v] = 1 - color[u]
            q.append(v)
sign = np.array([1.0 if color[i] == 1 else -1.0 for i in range(n)])

print("=" * 84)
print("O19 承接 O21 QA7 — node0→node9 脊線之 A₅ 球諧 ℓ≤20 模分解")
print("=" * 84)

# ══ 1. 圖關係
d09 = ang(V[N0], V[N9])
print(f"\n[1] node0→node9 距離 = {d09:.4f}°（邊長 a = {A_DEG}°；中點 a/2 = {A_DEG/2:.4f}°）")
print(f"    鄰接？{N9 in adj[N0]}   node0 色 = {sign[N0]:+.0f}   node9 色 = {sign[N9]:+.0f}")
print(f"    ⟹ {'**阻挫邊**（同色）' if sign[N0] == sign[N9] else '非阻挫邊（異色）'}")
print(f"    node0 鄰居 = {sorted(adj[N0])}")

# ══ 2. A₅ ±1 場 ℓ≤20 帶限
cold_tree = cKDTree(V[sign > 0])
hot_tree = cKDTree(V[sign < 0])
npix = hp.nside2npix(NSIDE)
th, ph = hp.pix2ang(NSIDE, np.arange(npix))
pix = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)]).T
cd, _ = cold_tree.query(pix)
hd, _ = hot_tree.query(pix)
d_signed = np.radians(np.degrees(cd) - np.degrees(hd))
field = np.tanh(d_signed / (2 * math.radians(DELTA)))
alm = hp.map2alm(field, lmax=LMAX)
ell, _ = hp.Alm.getlm(LMAX)
alm_band = np.zeros_like(alm)
alm_band[ell <= LBAND] = alm[ell <= LBAND]
cl_full = hp.alm2cl(alm)
print(f"\n[2] 場統計（nside={NSIDE}，lmax={LMAX}）：rms = {np.std(field):.6f}")
print(f"    ℓ≤{LBAND} 帶限後之功率佔比 = "
      f"{sum(cl_full[l]*(2*l+1) for l in range(2, LBAND+1))/sum(cl_full[l]*(2*l+1) for l in range(2, LMAX+1)):.4f}")

# ══ 3. 沿測地線剖面
v0, v9 = V[N0], V[N9]
axis = v9 - np.dot(v9, v0) * v0
axis /= np.linalg.norm(axis)


def point_at(theta_deg, phi_deg=0.0):
    """大圓上 θ 處、方位 φ 之點"""
    t = math.radians(theta_deg)
    p = math.radians(phi_deg)
    return np.cos(t) * v0 + np.sin(t) * (np.cos(p) * axis + np.sin(p) * np.cross(v0, axis))


def sample(field_alm, thetas, phis=(0.0,)):
    m = hp.alm2map(field_alm, nside=NSIDE, lmax=LMAX)
    out = {}
    for p in phis:
        vals = []
        for t in thetas:
            pt = point_at(t, p)
            tt = math.acos(np.clip(pt[2], -1, 1))
            pp = math.atan2(pt[1], pt[0]) % (2 * math.pi)
            vals.append(float(m[hp.ang2pix(NSIDE, tt, pp)]))
        out[p] = np.array(vals)
    return out


thetas = np.linspace(0.0, d09, 261)
prof = sample(alm_band, thetas, phis=(0.0,))[0.0]
print(f"\n[3] 沿 node0→node9 之 ℓ≤{LBAND} 帶限剖面（方位 φ=0，261 點）")
print(f"    T(0)={prof[0]:+.4f}  T(a/2)={prof[len(thetas)//2]:+.4f}  T(end)={prof[-1]:+.4f}")
print(f"    剖面 rms = {prof.std():.4f}   極值 = [{prof.min():+.4f}, {prof.max():+.4f}]")

# 逐 ℓ 模振幅（沿線 RMS）
print(f"\n    逐 ℓ 模振幅（沿線 RMS，ℓ=2..{LBAND}）：")
amps = {}
for l in range(2, LBAND + 1):
    ab = np.zeros_like(alm)
    ab[ell == l] = alm[ell == l]
    pr = sample(ab, thetas)[0.0]
    amps[l] = float(pr.std())
    if amps[l] > 1e-4:
        print(f"      ℓ={l:2d}  RMS={amps[l]:.5f}   剖面值域 [{pr.min():+.4f}, {pr.max():+.4f}]")

# ══ 4. 幾何投影判據（駐點位置 vs 中點）
print(f"\n[4] 幾何投影判據：模板駐點位置 vs 理論中點 a/2 = {A_DEG/2:.4f}°")
mid = A_DEG / 2
grad = np.gradient(prof, thetas)
# 駐點（|dT/dθ| 局部極小且 sig 改變或近平）
stat = []
for i in range(2, len(thetas) - 2):
    if abs(grad[i]) < 0.35 * np.abs(grad).max() and \
            (grad[i - 1] * grad[i + 1] < 0 or abs(grad[i]) == np.abs(grad).min()):
        stat.append((float(thetas[i]), float(prof[i])))
    if len(stat) > 8:
        break
i_mid = int(np.argmin(np.abs(thetas - mid)))
print(f"    中點處樣本 θ={thetas[i_mid]:.3f}°  T={prof[i_mid]:+.4f}  dT/dθ={grad[i_mid]:+.5f}")
print(f"    剖面最接近中點之駐點：", end="")
cand = sorted(stat, key=lambda s: abs(s[0] - mid))[:3]
print(", ".join(f"θ={s[0]:.2f}°(T={s[1]:+.4f})" for s in cand) if cand else "（無）")
GEO_TOL = 2.0
geo_ok = bool(cand) and abs(cand[0][0] - mid) <= GEO_TOL
print(f"    判據（|駐點−中點| ≤ {GEO_TOL}°）：{'✅ 幾何投影成立' if geo_ok else '❌ 幾何投影不成立'}")

# ══ 5. 相位鎖定判據（觀測脊線位置 vs 模板駐點；及符號）
print(f"\n[5] 相位鎖定判據：O21 觀測脊線位置 vs 模板駐點")
print(f"    O21 四尺度脊線：{', '.join(f'{k}°→{v:.2f}°' for k, v in OBS_RIDGE.items())}")
print(f"    四值平均 = {np.mean(list(OBS_RIDGE.values())):.3f}°  σ(跨尺度) = {np.std(list(OBS_RIDGE.values()), ddof=1):.3f}°")
PHASE_TOL = 2.0
if cand:
    dp = abs(cand[0][0] - np.mean(list(OBS_RIDGE.values())))
    print(f"    最近模板駐點 θ={cand[0][0]:.2f}° vs 觀測均值 {np.mean(list(OBS_RIDGE.values())):.3f}°"
          f" ⟹ 差 {dp:.3f}°（判據 ≤{PHASE_TOL}°）{'✅' if dp <= PHASE_TOL else '❌'}")
    print(f"    模板該駐點之 T 符號 = {np.sign(cand[0][1]):+.0f}；觀測脊線幅度 = {OBS_AMP_UK:+.3f} μK")
    print(f"    ⟹ 符號一致？{'✅' if np.sign(cand[0][1]) > 0 else '❌（模板係谷、觀測係脊）'}")
else:
    print("    模板無駐點 ⟹ 相位鎖定不可判")

# ══ 6. 幅度一致性
print(f"\n[6] 幅度一致性（模板無量綱 → μK）")
# 以權威低 ℓ D_ℓ 之均方根溫度作標定尺度
D_MEAN = 779.87     # 第四輪 M0 擬合振幅（data/erratum_and_cl6.json）
rms_T = math.sqrt(D_MEAN)           # μK（ΔT rms 之近似，ℓ(ℓ+1)C_ℓ/2π 口徑）
print(f"    低 ℓ 標定：√D̄ = {rms_T:.2f} μK（D̄ = {D_MEAN} μK²，第四輪 M0 擬合）")
print(f"    模板沿線極值 max|T| = {np.abs(prof).max():.4f}（無量綱）")
print(f"    ⟹ 滿對比模板預測脊線幅度 ≈ {np.abs(prof).max()*rms_T:.1f} μK")
print(f"    觀測 = {OBS_AMP_UK:.1f} μK ⟹ 所需調製 ε = {OBS_AMP_UK/(np.abs(prof).max()*rms_T):.4f}")
print(f"    IDCM 零參數 ε = μ²/Σγ = 1/45 = {1/45:.5f} ⟹ 比 {OBS_AMP_UK/(np.abs(prof).max()*rms_T)/(1/45):.2f}×")

# ══ 判詞
print("\n" + "=" * 84)
print("QA7 判詞")
print("=" * 84)
print(f"  1. node0→node9 = {d09:.4f}°，"
      f"{'**阻挫邊**（同色）' if sign[N0] == sign[N9] else '非阻挫邊（異色）'}")
print(f"  2. 幾何投影：模板駐點最近中點者 θ={cand[0][0]:.2f}°（中點 {mid:.4f}°）⟹ "
      f"{'✅ 成立' if geo_ok else '❌ 不成立'}")
print(f"  3. 相位鎖定：模板駐點 vs O21 觀測均值 ⟹ 見 §5")
print(f"  4. 幅度：滿對比模板預測 {np.abs(prof).max()*rms_T:.0f} μK vs 觀測 {OBS_AMP_UK:.0f} μK"
      f" ⟹ 需 ε ≈ {OBS_AMP_UK/(np.abs(prof).max()*rms_T):.3f}")
print(f"     （O19 第四輪 CL6 已證 A₅ 須以 ε = 1/45 級調製入場）")

with open("data/qa7_ridge_modes.json", "w") as f:
    json.dump({
        "geodesic_deg": d09, "edge_midpoint_deg": mid,
        "is_frustration_edge": bool(sign[N0] == sign[N9]),
        "node0_neighbors": sorted(adj[N0]),
        "band_lmax": LBAND, "field_rms": float(np.std(field)),
        "profile": {"theta": thetas.tolist(), "T": prof.tolist()},
        "mode_rms": {str(l): amps[l] for l in amps},
        "stationary_points": [{"theta": s[0], "T": s[1]} for s in cand],
        "observed_ridge": {str(k): v for k, v in OBS_RIDGE.items()},
        "observed_mean_ridge": float(np.mean(list(OBS_RIDGE.values()))),
        "geometric_projection": {"verdict": bool(geo_ok), "tol_deg": GEO_TOL},
        "phase_lock": {"nearest_stationary": cand[0][0] if cand else None,
                       "obs_mean": float(np.mean(list(OBS_RIDGE.values()))),
                       "delta_deg": float(dp) if cand else None, "tol_deg": PHASE_TOL,
                       "sign_match": bool(cand and np.sign(cand[0][1]) > 0)},
        "amplitude": {"calib_rms_uk": rms_T, "template_max_abs": float(np.abs(prof).max()),
                      "predicted_uk": float(np.abs(prof).max() * rms_T),
                      "observed_uk": OBS_AMP_UK,
                      "required_eps": float(OBS_AMP_UK / (np.abs(prof).max() * rms_T)),
                      "idcm_eps": 1 / 45,
                      "ratio_to_idcm": float(OBS_AMP_UK / (np.abs(prof).max() * rms_T) / (1 / 45))},
    }, f, indent=2, ensure_ascii=False)
print("\n📁 data/qa7_ridge_modes.json")