#!/usr/bin/env python3
"""
O19 殘留攻堅第三輪 — SO2（軸定義病態性）+ SO1-redo（良態軸之 canonical null）
================================================================================
SO2 溯源（本輪新查）：canon 軸 ICRS (332.2587°, 18.6784°) 來自
`scripts/01_a5_node_analysis.py` path3 之 I_w = Σ w_i v_i⊗v_i 之**最大特徵向量**
（w = ±1 著色；未作 trace 扣除）。因 Σw = 0 ⟹ tr(I_w) = 0 ⟹ 三特徵值總和為零，
其中兩者近簡併 ⟹ 最大特徵向量之方向條件數極大 ⟹ **軸病態（ill-conditioned）**。

本支做四件事：
  A. 復算 canon 軸 ＋ 印出特徵值譜與條件數（量化病態）。
  B. **擾動穩定性測試**：把節點座標擾動至輸入精度上限（±5e-5°，4 位小數之界），
     500 次獨立擾動，量 canon 軸之角散佈。若散佈 ≫ 3°（SO1 容差）⟹ 對齊 claim 失效。
  C. **良態 canonical 軸**：改用場自身之 ℓ=2 帶限圖最大功率方向（無權重選擇），
     同一擾動測試核其穩定性。
  D. **SO1-redo**：用 canonical 軸 vs Planck 四極軸 (l,b)=(240°,60°)：
     p = (1−cos α)/2（精確幾何機率），並用 10⁷ MC 核；另核模板自身 ℓ=2 與 ℓ=3 之
     內對齊（"axis of evil" 之結構版）。
"""
import math, json, os
from collections import deque
import numpy as np
import healpy as hp
from scipy.spatial import cKDTree
import mpmath as mp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
mp.mp.dps = 30

A_DEG = 26.0913
DELTA = A_DEG / (2 * math.pi)
LMAX = 44
NSIDE = 128
NPERT = 500
RNG = np.random.default_rng(20261226)

# ── 標準 J2000 ICRS → Galactic 旋轉矩陣（不用 astropy，避免依賴）
R_ICRS2GAL = np.array([
    [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
    [0.4941094278755837, -0.4448296299600112, 0.7469822444972180],
    [-0.8676661490190047, -0.1980763734312015, 0.4559837761750669]])


def radec_to_vec(ra, dec):
    r, d = math.radians(ra), math.radians(dec)
    return np.array([math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)])


def vec_to_radec(v):
    v = v / np.linalg.norm(v)
    return math.degrees(math.atan2(v[1], v[0])) % 360, math.degrees(math.asin(np.clip(v[2], -1, 1)))


def radec_to_gal(ra, dec):
    g = R_ICRS2GAL @ radec_to_vec(ra, dec)
    return math.degrees(math.atan2(g[1], g[0])) % 360, math.degrees(math.asin(np.clip(g[2], -1, 1)))


def gal_to_radec(l, b):
    g = np.array([math.cos(math.radians(b)) * math.cos(math.radians(l)),
                  math.cos(math.radians(b)) * math.sin(math.radians(l)),
                  math.sin(math.radians(b))])
    v = R_ICRS2GAL.T @ g
    return vec_to_radec(v)


nodes = []
with open("data/a5_nodes.txt") as f:
    for line in f:
        if line.strip():
            ra, dec = map(float, line.split())
            nodes.append((ra, dec))
nodes = np.array(nodes)
n = len(nodes)

print("=" * 78)
print("O19 SO2（軸病態性）＋ SO1-redo（良態 canonical 軸）")
print("=" * 78)


def build(coord):
    """由座標建圖＋BFS 著色，回 (vecs, signs)"""
    V = np.array([radec_to_vec(r, d) for r, d in coord])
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
        for v in adj[u]:
            if v not in color:
                color[v] = 1 - color[u]
                q.append(v)
    s = np.array([1.0 if color[i] == 1 else -1.0 for i in range(n)])
    return V, s


def canon_axis(V, s):
    """canon 定義：I_w = Σ w v⊗v 之最大特徵向量（path3 原式）"""
    Iw = np.zeros((3, 3))
    for i in range(n):
        Iw += s[i] * np.outer(V[i], V[i])
    ev, evec = np.linalg.eigh(Iw)
    ax = evec[:, np.argmax(ev)]
    if ax[np.argmax(np.abs(ax))] < 0:
        ax = -ax
    return ax, ev


def field_of(V, s):
    cold_tree = cKDTree(V[s > 0])
    hot_tree = cKDTree(V[s < 0])
    npix = hp.nside2npix(NSIDE)
    th, ph = hp.pix2ang(NSIDE, np.arange(npix))
    pix = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)]).T
    cd, _ = cold_tree.query(pix)
    hd, _ = hot_tree.query(pix)
    d = np.radians(np.degrees(cd) - np.degrees(hd))
    return np.tanh(d / (2 * math.radians(DELTA)))


def band_axis(alm_full, l_target):
    """良態 canonical 軸：ℓ=l_target 帶限圖之最大功率方向"""
    alm_b = np.zeros_like(alm_full)
    ell, _ = hp.Alm.getlm(LMAX)
    m = (ell == l_target)
    alm_b[m] = alm_full[m]
    mm = hp.alm2map(alm_b, nside=NSIDE, lmax=LMAX)
    i = int(np.argmax(mm))
    th, ph = hp.pix2ang(NSIDE, i)
    return np.array([np.sin(th) * math.cos(ph), np.sin(th) * math.sin(ph), np.cos(th)]), float(mm[i])


def axis_angle(a, b, oriented=False):
    """軸夾角；未定向軸（功率方向）取 min(d, 180−d)"""
    d = math.degrees(math.acos(np.clip(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)), -1, 1)))
    return d if oriented else min(d, 180.0 - d)


def zyz(v, w):
    """最小旋轉 (γ, α, β, θ)，向量化單點版"""
    v = v / np.linalg.norm(v)
    w = w / np.linalg.norm(w)
    k = np.cross(v, w)
    nk = np.linalg.norm(k)
    if nk < 1e-12:
        return 0.0, 0.0, 0.0, 0.0
    k = k / nk
    ct = float(np.clip(np.dot(v, w), -1, 1))
    st = nk
    cc = 1 - ct
    R02 = st * k[1] + cc * k[0] * k[2]
    R12 = -st * k[0] + cc * k[1] * k[2]
    R22 = ct + cc * k[2] * k[2]
    R21 = st * k[0] + cc * k[2] * k[1]
    R20 = -st * k[1] + cc * k[2] * k[0]
    beta = math.degrees(math.acos(np.clip(R22, -1, 1)))
    alpha = math.degrees(math.atan2(R12, R02)) % 360
    gamma = math.degrees(math.atan2(R21, -R20)) % 360
    return gamma, alpha, beta, math.degrees(math.acos(ct))


# ══ A. canon 軸 ＋ 病態量化
V0, s0 = build(nodes)
ax_c, ev = canon_axis(V0, s0)
ra_c, de_c = vec_to_radec(ax_c)
print("\n[A] canon 軸復算（I_w = Σ w v⊗v 之最大特徵向量）")
print(f"  特徵值（升序）: {np.array2string(ev, precision=8)}")
print(f"  λ_max − λ_mid = {ev[2]-ev[1]:.3e} ｜ λ_mid − λ_min = {ev[1]-ev[0]:.3e}")
print(f"  復算軸 ICRS = ({ra_c:.4f}°, {de_c:.4f}°)   canon 記錄 = (332.2587°, 18.6784°)")
cond = (ev[2] - ev[0]) / max(ev[2] - ev[1], 1e-300)
print(f"  ★ 特徵值譜條件數 (λ_max−λ_min)/(λ_max−λ_mid) = {cond:.3e}")
print(f"  ⟹ λ_max 與 λ_mid **近簡併**（差 {ev[2]-ev[1]:.1e}）⟹ 最大特徵向量之方向極度敏感（病態）")

# ══ B. 擾動穩定性測試（canon 軸）
print(f"\n[B] 擾動穩定性：±5e-5°（4 位小數之界）× {NPERT} 次")
angs = []
for _ in range(NPERT):
    pert = nodes + RNG.uniform(-5e-5, 5e-5, nodes.shape)
    Vp, sp = build(pert)
    axp, _ = canon_axis(Vp, sp)
    angs.append(math.degrees(math.acos(np.clip(np.dot(axp, ax_c), -1, 1))))
angs = np.array(angs)
print(f"  canon 軸角散佈: median={np.median(angs):.3f}°  p90={np.percentile(angs,90):.3f}°"
      f"  max={angs.max():.3f}°  mean={angs.mean():.3f}°")
print(f"  對照 SO1 容差 3°：{np.mean(angs > 3.0)*100:.1f}% 之擾動使軸移動超過 3°")
print(f"  ⟹ {'🔴 軸不可用（散佈 ≫ 容差）' if np.median(angs) > 1.0 else '🟢 軸夠穩定'}")

# ══ C. 良態 canonical 軸（ℓ=2 帶限圖最大功率方向）
print("\n[C] 良態 canonical 軸：ℓ=2 帶限圖之最大功率方向")
alm0 = hp.map2alm(field_of(V0, s0), lmax=LMAX)
ax2, pk2 = band_axis(alm0, 2)
ax3, pk3 = band_axis(alm0, 3)
ra2, de2 = vec_to_radec(ax2)
ra3, de3 = vec_to_radec(ax3)
print(f"  模板 ℓ=2 軸 ICRS = ({ra2:.3f}°, {de2:.3f}°)  Galactic = {tuple(round(x,3) for x in radec_to_gal(ra2,de2))}")
print(f"  模板 ℓ=3 軸 ICRS = ({ra3:.3f}°, {de3:.3f}°)  Galactic = {tuple(round(x,3) for x in radec_to_gal(ra3,de3))}")
ang23 = math.degrees(math.acos(np.clip(np.dot(ax2, ax3), -1, 1)))
print(f"  ★ 模板內部 ℓ=2 ↔ ℓ=3 夾角 = {ang23:.3f}°（Planck \"axis of evil\" 觀測值 ~<30°）")
angs2 = []
for _ in range(NPERT):
    pert = nodes + RNG.uniform(-5e-5, 5e-5, nodes.shape)
    Vp, sp = build(pert)
    a2p, _ = band_axis(hp.map2alm(field_of(Vp, sp), lmax=LMAX), 2)
    angs2.append(axis_angle(a2p, ax2, oriented=False))
angs2 = np.array(angs2)
print(f"  穩定性（未定向軸，min(d,180−d)）：median={np.median(angs2):.3f}°"
      f"  p90={np.percentile(angs2,90):.3f}°  max={angs2.max():.3f}°")

# ══ D. SO1-redo（canonical 軸 vs Planck 四極軸）
print("\n[D] SO1-redo：canonical ℓ=2 軸 vs Planck 四極軸 (l,b)=(240°,60°)")
pl_ra, pl_dec = gal_to_radec(240.0, 60.0)
pl_vec = radec_to_vec(pl_ra, pl_dec)
print(f"  Planck 四極軸 ICRS = ({pl_ra:.3f}°, {pl_dec:.3f}°)")
alpha_o = axis_angle(ax2, pl_vec, oriented=True)
alpha_u = axis_angle(ax2, pl_vec, oriented=False)
print(f"  定向夾角 = {alpha_o:.3f}°   未定向夾角（軸） = {alpha_u:.3f}°")
p_o = (1 - math.cos(math.radians(alpha_o))) / 2
p_u = 1 - math.cos(math.radians(alpha_u))
print(f"  p(定向) = (1−cos α)/2 = {p_o:.6e}　p(未定向軸) = 1−cos α = {p_u:.6e}")
s_u = float(mp.sqrt(2) * mp.erfinv(1 - 2 * mp.mpf(str(p_u))))
print(f"  未定向判據單邊顯著度 = {s_u:.2f}σ（負值＝比隨機更平常）")
# MC 核（未定向）
NS = 10_000_000
cnt = 0
thr = math.cos(math.radians(alpha_u))
for k in range(0, NS, 1_000_000):
    m = min(1_000_000, NS - k)
    z = 2 * RNG.random(m) - 1
    phh = RNG.random(m) * 2 * math.pi
    rr = np.sqrt(np.maximum(0.0, 1 - z ** 2))
    Wv = np.column_stack([rr * np.cos(phh), rr * np.sin(phh), z])
    cnt += int((np.abs(Wv @ (ax2 / np.linalg.norm(ax2))) > thr).sum())
p_mc = cnt / NS
print(f"  MC 核（{NS:,} 隨機軸，未定向）: {cnt}/{NS} ⟹ p_MC = {p_mc:.6e}（精確 {p_u:.6e}）")

# ══ E. canonical 軸下，SO(3) 歐拉角命題是否仍成立？
print("\n[E] canonical 軸下重算 SO(3) 歐拉角（檢命題是否依賴病態 canon 軸）")
g2, a2v, b2v, th2 = zyz(ax2, pl_vec)
print(f"  模板 ℓ=2 軸 → Planck 四極軸：γ={g2:.3f}° α={a2v:.3f}° β={b2v:.3f}° θ={th2:.3f}°")
in_win = max(abs(g2 - 144), abs(a2v - 108), abs(b2v - 120)) < 3.0
print(f"  對多面體角 (144°,108°,120°)±3° 之窗：{'✅ 入窗' if in_win else '❌ 不入窗'}"
      f"（偏差 {abs(g2-144):.2f}° / {abs(a2v-108):.2f}° / {abs(b2v-120):.2f}°）")
gc, ac, bc, thc = zyz(ax_c, pl_vec)
print(f"  對照 canon 病態軸：γ={gc:.3f}° α={ac:.3f}° β={bc:.3f}° θ={thc:.3f}°"
      f" ⟹ {'入窗' if max(abs(gc-144),abs(ac-108),abs(bc-120))<3.0 else '不入窗'}")
print(f"  ⟹ 命題{'**不**依賴 canon 軸' if in_win else '**依賴** canon 病態軸（換良態軸即失效）'}")

# ══ 判詞
print("\n" + "=" * 78)
print("判詞")
print("=" * 78)
print(f"  SO2 🔴 判死（canon 軸）: I_w 之 λ_max 與 λ_mid 差 {ev[2]-ev[1]:.1e}（條件數 {cond:.1e}）")
print(f"      ⟹ canon 軸 (332.2587°,18.6784°) 病態；輸入精度內擾動使其移動 median {np.median(angs):.2f}°"
      f"（{np.mean(angs>3.0)*100:.0f}% 超過 3° 容差）")
print(f"      ⟹ 以 canon 軸為據之 SO(3) 對齊命題**無結構內容**")
print(f"  SO2 良態替代: ℓ=2 帶限圖最大功率方向 —— 未定向擾動散佈 median {np.median(angs2):.3f}°"
      f"（{'良態 ✅' if np.median(angs2) < 0.5 else '仍不穩 🔴'}）")
print(f"  SO1-redo: 模板 ℓ=2 軸 vs Planck 四極軸 未定向 {alpha_u:.2f}°、p={p_u:.2e}（{s_u:.2f}σ）")
print(f"           模板內部 ℓ=2↔ℓ=3 = {ang23:.2f}°")
print(f"  【E】canonical 軸下歐拉角入窗？{'✅ 是' if in_win else '❌ 否'}"
      f" ⟹ SO(3) 對齊命題{'可保留' if in_win else '隨 canon 軸一併失效'}")

with open("data/axis_canonical_so2.json", "w") as f:
    json.dump({
        "canon_axis": {"icrs": [ra_c, de_c], "recorded": [332.25866363612914, 18.67836923566633],
                       "eigenvalues": [float(x) for x in ev],
                       "lambda_gap": float(ev[2] - ev[1]), "condition_number": float(cond)},
        "perturbation_test": {"amp_deg": 5e-5, "n": NPERT,
                              "median": float(np.median(angs)), "p90": float(np.percentile(angs, 90)),
                              "max": float(angs.max()), "frac_gt_3deg": float(np.mean(angs > 3.0))},
        "canonical_axis": {"l2_icrs": [ra2, de2], "l3_icrs": [ra3, de3],
                           "l2_galactic": list(radec_to_gal(ra2, de2)),
                           "l3_galactic": list(radec_to_gal(ra3, de3)),
                           "internal_2_3_angle_deg": ang23,
                           "perturb_median": float(np.median(angs2)),
                           "perturb_p90": float(np.percentile(angs2, 90))},
        "so1_redo": {"planck_quad_icrs": [pl_ra, pl_dec],
                     "angle_oriented_deg": alpha_o, "angle_unoriented_deg": alpha_u,
                     "p_oriented": p_o, "p_unoriented": p_u, "sigma_unoriented": s_u,
                     "p_mc_unoriented": p_mc, "mc_n": NS},
        "euler_with_canonical_axis": {"gamma": g2, "alpha": a2v, "beta": b2v, "theta": th2,
                                      "in_polyhedral_window": bool(in_win),
                                      "canon_broken_axis": {"gamma": gc, "alpha": ac, "beta": bc, "theta": thc}},
    }, f, indent=2, ensure_ascii=False)
print("📁 data/axis_canonical_so2.json")