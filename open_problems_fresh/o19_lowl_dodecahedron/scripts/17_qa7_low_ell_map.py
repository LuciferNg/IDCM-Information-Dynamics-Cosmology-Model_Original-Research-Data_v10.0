#!/usr/bin/env python3
"""
O19 殘留第五輪 — QA7-1：node0→node9 脊線之真正機制
======================================================
QA7（第四輪）已答：A₅ ±1 幾何唔能解釋該脊線（位置 🟡 +0.76°／形狀 🔴／幅度 🔴 需 ε=2.43）。
QA7-1 問：脊線真正機制係咩？候選 = 低 ℓ 背景單結構。

本支用**權威 CMB 圖**（Planck 2018 SMICA-nosz，nside 2048）作 ℓ≤20 帶限重建，
再沿 node0→node9 測地線取剖面，判：
  H1 該脊線係 ℓ≤20 背景中一個普通峰（look-elsewhere 可解釋）
  H2 該脊線係 ℓ≤20 場之顯著異常（p < 0.01 ⟹ 需新物理）

**方法**（無降級替代）：
  M1 ud_grade 2048 → 64（ℓ≤20 之像素窗口 ≈ 1，無損）
  M2 遮罩 |b| > 20°（Galactic）
  M3 對未遮像素做 ℓ=2..20 **加權最小平方**球諧擬合 ⟹ 帶限重建（inpainting，非 pseudo-C_ℓ）
  M4 沿 node0→node9 取 261 點剖面（ICRS → Galactic；雙線性插值）
  M5 look-elsewhere：N=2000 條隨機測地線（同長度），統計 θ∈[10°,17°] 內 max 剖面值

基底：**healpy 自身**（alm2map 置單一 (ℓ,m) 係數），零 scipy 依賴
（scipy 1.18 已移除 sph_harm，故不用）。

判據（事前寫死）：
  P1 觀測窗口內 max ≥ 78.322 μK 且係局部極大 ⟹ 脊線在 ℓ≤20 場中存在
  P2 look-elsewhere p < 0.01 ⟹ H2（顯著異常）；否則 H1（普通背景峰）
"""
import math, json, os, time
import numpy as np
import healpy as hp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

MAPFILE = "/home/wsl/data/planck/COM_CMB_IQU-smica-nosz_2048_R3.00_full.fits"
MAPSHA = "8dca51299f2b0e53187810db6edead9c369757b519a66fe7c41288fa45b4cd98"
NSIDE_FIT = 64
LMIN, LMAX = 2, 20
BB_CUT = 20.0
N0, N9 = 0, 9
OBS_PEAK = 78.322
OBS_WINDOW = (10.0, 17.0)
NMC = 2000
RNG = np.random.default_rng(20261227)
t0 = time.time()

nodes_icrs = np.array([[float(x) for x in ln.split()]
                       for ln in open("data/a5_nodes.txt") if ln.strip()])


def unit_icrs(ra, dec):
    r, d = math.radians(ra), math.radians(dec)
    return np.array([math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)])


print("=" * 88)
print("O19 QA7-1 — node0→node9 脊線 vs ℓ≤20 帶限重建（Planck 2018 SMICA-nosz）")
print("=" * 88)

# ── 1. 讀圖 + 降採樣
print(f"\n[1] 讀圖 {MAPFILE}")
m2048 = hp.read_map(MAPFILE, field=0)
nside_raw = hp.npix2nside(len(m2048))
# ★ 單位：Planck 分量分離圖以 K_CMB 儲存 ⟹ 乘 1e6 轉 μK
K2UK = 1e6
rms_raw = float(m2048.std())
print(f"    原始單位檢查：rms = {rms_raw:.6e}（若 ~1e-4 則為 K_CMB ⟹ ×1e6 → μK）")
m2048 = m2048 * K2UK
print(f"    nside(原) = {nside_raw}  npix = {len(m2048)}  mean = {m2048.mean():.3f}  "
      f"rms = {m2048.std():.2f} μK")
m64 = hp.ud_grade(m2048, NSIDE_FIT)
del m2048
npix64 = hp.nside2npix(NSIDE_FIT)
th_p, ph_p = hp.pix2ang(NSIDE_FIT, np.arange(npix64))
b_deg = 90.0 - np.degrees(th_p)
mask = np.abs(b_deg) > BB_CUT
print(f"    ud_grade → nside {NSIDE_FIT}（npix {npix64}）；遮罩 |b|>{BB_CUT}°：保留 "
      f"{int(mask.sum())} pix（{100*mask.mean():.1f}%）")

# ── 2. healpy 基底（長度 2ℓ+1，ℓ=2..20 ⟹ 438）
alm_size = hp.Alm.getsize(LMAX)
basis_pairs = [(l, 0, "re") for l in range(LMIN, LMAX + 1)]
for l in range(LMIN, LMAX + 1):
    for m in range(1, l + 1):
        basis_pairs.append((l, m, "re"))
        basis_pairs.append((l, m, "im"))
ncol = len(basis_pairs)
print(f"\n[2] 基底：ℓ∈[{LMIN},{LMAX}] × healpy real/imag ⟹ {ncol} 個函數（alm_size={alm_size}）")
B = np.empty((ncol, npix64), dtype=np.float64)
for j, (l, m, kind) in enumerate(basis_pairs):
    a = np.zeros(alm_size, dtype=complex)
    a[hp.Alm.getidx(LMAX, l, m)] = 1.0 if kind == "re" else 1j
    B[j] = hp.alm2map(a, nside=NSIDE_FIT, lmax=LMAX)
print(f"    基底圖建成")

# ── 3. LSQ 擬合（未遮像素）
A = B[:, mask].T                       # (n_unmasked, ncol)
dvec = m64[mask]
U, sv, Vt = np.linalg.svd(A, full_matrices=False)
cond = float(sv[0] / sv[-1])
print(f"\n[3] LSQ：{A.shape[0]} 像素 × {ncol} 係數")
print(f"    奇異值譜：s_max = {sv[0]:.3e}  s_min = {sv[-1]:.3e}  條件數 = **{cond:.3e}**")
RCOND = 1e-6
coef, *_ = np.linalg.lstsq(A, dvec, rcond=RCOND)
print(f"    採用 rcond = {RCOND:g}（截斷 < {RCOND*sv[0]:.3e} 之奇異值）")
resid = dvec - A @ coef
print(f"    殘差 rms = {resid.std():.2f} μK（原 rms {dvec.std():.2f} μK）"
      f"  ⟹ 解釋功率比 = {1 - (resid.std()/dvec.std())**2:.4f}")
sky = coef @ B
print(f"    重建全天空 rms = {sky.std():.2f} μK  |  重建於未遮像素 rms = "
      f"{(coef @ B[:, mask]).std():.2f} μK")
print(f"    |coef| 最大 = {np.abs(coef).max():.3e}  ⟹ 場最大絕對貢獻 ≈ "
      f"{np.abs(coef).max()*0.9:.1f} μK（單模上界）")

# ── 4. 節點 Galactic
rot = hp.Rotator(coord=["C", "G"])
V_gal = np.array([rot(v) for v in np.array([unit_icrs(r, d) for r, d in nodes_icrs])])
v0, v9 = V_gal[N0], V_gal[N9]
axis = v9 - np.dot(v9, v0) * v0
axis /= np.linalg.norm(axis)
d09 = math.degrees(math.acos(np.clip(np.dot(v0, v9), -1, 1)))
b0 = 90.0 - math.degrees(math.acos(np.clip(v0[2], -1, 1)))
b9 = 90.0 - math.degrees(math.acos(np.clip(v9[2], -1, 1)))
print(f"\n[4] node0→node9（Galactic）：長度 {d09:.4f}°")
print(f"    node0 Galactic b = {b0:+.2f}°   node9 Galactic b = {b9:+.2f}°（遮罩界 ±{BB_CUT}°）")


def geodesic_points(c0, c_axis, span_deg, npt=261):
    ts = np.linspace(0.0, math.radians(span_deg), npt)
    pts = np.cos(ts)[:, None] * c0[None, :] + np.sin(ts)[:, None] * c_axis[None, :]
    th = np.arccos(np.clip(pts[:, 2], -1, 1))
    ph = np.arctan2(pts[:, 1], pts[:, 0]) % (2 * math.pi)
    b = 90.0 - np.degrees(th)
    return np.degrees(ts), th, ph, b


th_deg, th_g, ph_g, b_g = geodesic_points(v0, axis, d09)
print(f"    沿線 min|b| = {np.abs(b_g).min():.2f}° ⟹ "
      f"{'✅ 全程在遮罩外' if np.abs(b_g).min() > BB_CUT else '⚠ 部分入遮罩區（剖面該段不可靠）'}")
i_bad = np.abs(b_g) <= BB_CUT
if i_bad.any():
    print(f"    入遮罩之 θ 範圍：{th_deg[i_bad].min():.2f}–{th_deg[i_bad].max():.2f}°"
          f"（{int(i_bad.sum())}/{len(b_g)} 點）")
prof = hp.get_interp_val(sky, th_g, ph_g)
i_obs = np.where((th_deg >= OBS_WINDOW[0]) & (th_deg <= OBS_WINDOW[1]))[0]
imax = i_obs[int(np.argmax(prof[i_obs]))]
is_local_max = bool(imax > 0 and imax < len(prof) - 1
                    and prof[imax] >= prof[imax - 1] and prof[imax] >= prof[imax + 1])
print(f"\n[5] ℓ≤{LMAX} 帶限剖面（261 點）：T(0)={prof[0]:+.2f}  T(a/2)={prof[len(prof)//2]:+.2f}"
      f"  T(end)={prof[-1]:+.2f} μK")
print(f"    θ∈[{OBS_WINDOW[0]},{OBS_WINDOW[1]}]° 內 max = {prof[imax]:+.2f} μK @ {th_deg[imax]:.2f}°"
      f"（local_max={is_local_max}）")
print(f"    剖面值域 = [{prof.min():+.2f}, {prof.max():+.2f}] μK")
print(f"    O21 觀測脊線 = {OBS_PEAK:+.3f} μK @ 13.28–14.73°")
P1 = bool(prof[imax] >= OBS_PEAK and is_local_max)
print(f"    P1（窗口內 max ≥ {OBS_PEAK} 且局部極大）：{'✅' if P1 else '❌'}")

# ── 5. look-elsewhere（只接受全程在遮罩外之測地線 ⟹ 免受外推偽影污染）
print(f"\n[6] look-elsewhere：目標 {NMC} 條**全程在遮罩外**之隨機測地線（同長度 {d09:.2f}°）")
counts, vals = 0, []
tries, max_tries = 0, 200000
while len(vals) < NMC and tries < max_tries:
    tries += 1
    z = RNG.uniform(-1, 1)
    ph0 = RNG.uniform(0, 2 * np.pi)
    s = math.sqrt(max(0.0, 1 - z * z))
    c0 = np.array([s * math.cos(ph0), s * math.sin(ph0), z])
    rvec = RNG.normal(size=3)
    ca = rvec - np.dot(rvec, c0) * c0
    ca /= np.linalg.norm(ca)
    _, th2, ph2, b2 = geodesic_points(c0, ca, d09)
    if np.abs(b2).min() <= BB_CUT:          # 入遮罩 ⟹ 棄
        continue
    pr = hp.get_interp_val(sky, th2, ph2)
    mv = float(pr[i_obs].max())
    vals.append(mv)
    if mv >= OBS_PEAK:
        counts += 1
vals = np.array(vals)
p_look = counts / max(len(vals), 1)
print(f"    嘗試 {tries} 次 ⟹ 有效測地線 {len(vals)} 條（遮罩外）")
print(f"    該帶內 max 之分佈：median = {np.median(vals):.2f}  p95 = {np.percentile(vals,95):.2f}"
      f"  max = {np.max(vals):.2f} μK")
print(f"    ≥ {OBS_PEAK} μK 之次數 = {counts}/{len(vals)} ⟹ **p_look-elsewhere = {p_look:.4f}**")
P2 = bool(p_look < 0.01)
print(f"    P2（p < 0.01 ⟹ 顯著異常）：{'✅ H2' if P2 else '❌ H1（普通背景峰）'}")
# 對照：不設遮罩限制之版本（示範偽影污染）
allv = []
for _ in range(500):
    z = RNG.uniform(-1, 1)
    ph0 = RNG.uniform(0, 2 * np.pi)
    s = math.sqrt(max(0.0, 1 - z * z))
    c0 = np.array([s * math.cos(ph0), s * math.sin(ph0), z])
    rvec = RNG.normal(size=3)
    ca = rvec - np.dot(rvec, c0) * c0
    ca /= np.linalg.norm(ca)
    _, th2, ph2, _ = geodesic_points(c0, ca, d09)
    allv.append(float(hp.get_interp_val(sky, th2, ph2)[i_obs].max()))
print(f"    〔對照〕不設限制（500 條）：median = {np.median(allv):.1f}  max = {max(allv):.1f} μK"
      f" ⟹ 遮罩區外推偽影（全天空重建 rms {sky.std():.0f} μK）")

# ── 6. 與 A₅ 模板剖面相關
cc = None
try:
    tpl = json.load(open("data/qa7_ridge_modes.json"))
    tt = np.array(tpl["profile"]["theta"])
    tT = np.array(tpl["profile"]["T"])
    if len(tt) == len(th_deg):
        cc = float(np.corrcoef(tT, prof)[0, 1])
        print(f"\n[7] 與 A₅ ±1 模板剖面（ℓ≤20）之 Pearson 相關 = {cc:+.4f}")
except Exception as e:
    print(f"\n[7] 模板比對失敗：{e}")

# ── 判詞
print("\n" + "=" * 88)
print("QA7-1 判詞")
print("=" * 88)
print(f"  P1：ℓ≤{LMAX} 場於 θ∈[10,17]° 內 max = {prof[imax]:+.2f} μK @ {th_deg[imax]:.2f}°"
      f" ⟹ {'✅ 有' if P1 else '❌ 未達觀測幅度'}")
print(f"  P2：look-elsewhere p = {p_look:.4f} ⟹ "
      f"{'✅ H2 顯著異常' if P2 else '❌ H1 普通背景峰'}")
print(f"  終判：脊線主要機制 = {'ℓ≤20 背景普通漲落（H1）' if not P2 else '需新物理（H2）'}")
if cc is not None:
    print(f"  與 A₅ 幾何之關係：模板相關 {cc:+.3f}"
          f" ⟹ {'無關' if abs(cc) < 0.3 else '有相關，需另判'}")

with open("data/qa7_low_ell_map.json", "w") as f:
    json.dump({
        "map_source": MAPFILE, "map_sha256": MAPSHA, "nside_raw": nside_raw,
        "nside_fit": NSIDE_FIT, "lmin": LMIN, "lmax": LMAX, "basis_size": ncol,
        "n_pix_unmasked": int(mask.sum()), "bb_cut_deg": BB_CUT,
        "resid_rms_uk": float(resid.std()), "sky_rms_uk": float(sky.std()),
        "explained_power_ratio": float(1 - (resid.std() / dvec.std()) ** 2),
        "geodesic_deg": d09, "obs_peak_uk": OBS_PEAK,
        "node0_galactic_b": float(b0), "node9_galactic_b": float(b9),
        "geodesic_min_abs_b": float(np.abs(b_g).min()),
        "geodesic_in_mask_points": int(i_bad.sum()),
        "obs_window_deg": list(OBS_WINDOW),
        "profile": {"theta_deg": th_deg.tolist(), "T_uk": prof.tolist()},
        "window_max": {"T_uk": float(prof[imax]), "theta_deg": float(th_deg[imax]),
                       "is_local_max": is_local_max},
        "P1": P1,
        "look_elsewhere": {"n_mc": int(len(vals)), "tries": int(tries),
                           "mask_restricted": True,
                           "median_uk": float(np.median(vals)),
                           "p95_uk": float(np.percentile(vals, 95)),
                           "max_uk": float(np.max(vals)),
                           "count_ge_obs": int(counts), "p": float(p_look)},
        "P2": P2, "template_corr": cc,
        "verdict": "H1_background_fluctuation" if not P2 else "H2_significant_anomaly",
    }, f, indent=2, ensure_ascii=False)
print("\n📁 data/qa7_low_ell_map.json")