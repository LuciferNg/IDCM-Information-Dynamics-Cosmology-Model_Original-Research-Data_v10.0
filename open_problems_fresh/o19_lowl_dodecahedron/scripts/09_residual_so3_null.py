#!/usr/bin/env python3
"""
O19 殘留攻堅 — SO1：SO(3) 對齊之 Monte-Carlo null test（10⁷）
================================================================
命題（06_derivation_so3_alignment.md）：把 A₅ 加權軸旋到 Planck 對齊軸之最小旋轉，
其 ZYZ 歐拉角 (γ,α,β) = (145.03°,106.84°,122.74°) 距多面體幾何角 (144°,108°,120°)
全部 <3° ⟹ 「結構性投影，非隨機」。

本支做嚴格 null test：A₅ 軸固定，Planck 軸取球面均勻隨機（10⁷ 個），
對每個算最小旋轉之 ZYZ 角，數落入三窗（各 ±3°）者之頻率。
⟹ 得出「隨機軸偶然入窗」之機率 p 與顯著度。

附核：
  (α) 向量化 Rodrigues／ZYZ 是否重現 canon (106.838°, 122.7355°, 145.0273°)
  (β) 逐角邊際機率（單角入窗）
  (γ) 獨立性基準（三邊際機率之積）對照實測聯合機率
  (δ) 鬆判據：對多面體角集合 {0,36,72,108,120,144,180} 之最近者 ±3°
"""
import math, json, os
from collections import deque
import numpy as np
from scipy.spatial import cKDTree
import mpmath as mp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
mp.mp.dps = 40

A_DEG = 26.0913
TARGET = (144.0, 108.0, 120.0)     # (γ, α, β) 命題值
TOL = 3.0
NSAMP = 10_000_000
CHUNK = 1_000_000
RNG = np.random.default_rng(20261226)

# ─── 節點 + 圖 + 著色（canon 同口徑）
nodes = []
with open("data/a5_nodes.txt") as f:
    for line in f:
        if line.strip():
            ra, dec = map(float, line.split())
            nodes.append((ra, dec))
n = len(nodes)
vecs = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
                  math.cos(math.radians(d)) * math.sin(math.radians(r)),
                  math.sin(math.radians(d))] for r, d in nodes])


def ang(v1, v2):
    return math.degrees(math.acos(np.clip(np.dot(v1, v2), -1, 1)))


dists = np.sort([ang(vecs[i], vecs[j]) for i in range(n) for j in range(i + 1, n)])
thr = (dists[119] + dists[120]) / 2
adj = {i: set() for i in range(n)}
for i in range(n):
    for j in range(i + 1, n):
        if ang(vecs[i], vecs[j]) < thr:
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
c = np.array([1 if color[i] == 1 else -1 for i in range(n)], dtype=float)

# ─── A₅ 加權慣量張量主軸
I = np.zeros((3, 3))
for i in range(n):
    v = vecs[i]
    I += c[i] * (np.dot(v, v) * np.eye(3) - np.outer(v, v))
evals, evecs = np.linalg.eigh(I)
axis_mine = evecs[:, np.argmax(np.abs(evals))]
if axis_mine[np.argmax(np.abs(axis_mine))] < 0:
    axis_mine = -axis_mine
rm = math.degrees(math.atan2(axis_mine[1], axis_mine[0])) % 360
dm = math.degrees(math.asin(axis_mine[2]))

# ── canon 軸（data/rotation_params.json 記錄之 A5_axis_icrs）
CANON_AXIS = (332.3, 18.7)
axis_a5 = np.array([math.cos(math.radians(CANON_AXIS[1])) * math.cos(math.radians(CANON_AXIS[0])),
                    math.cos(math.radians(CANON_AXIS[1])) * math.sin(math.radians(CANON_AXIS[0])),
                    math.sin(math.radians(CANON_AXIS[1]))])

print("=" * 74)
print("O19 SO1 — SO(3) 對齊 Monte-Carlo null test")
print("=" * 74)
print(f"  慣量特徵值: {np.round(evals, 8)}  （前兩者近簡併 ⟹ 主軸由 argmax|λ| 定）")
print(f"  ★ 軸之定義敏感度：")
print(f"     本支 sign-weighted 慣量 argmax|λ| → ICRS ({rm:.4f}°, {dm:.4f}°)")
print(f"     canon（data/rotation_params.json）→ ICRS ({CANON_AXIS[0]}°, {CANON_AXIS[1]}°)")
print(f"     ⟹ **軸並非唯一**：不同『加權慣量』定義給出唔同軸（本支採 canon 為主口徑）")


def zyz_from_target(v, w):
    """給固定 v 與目標 w（可批次），回 (γ, α, β) 度數 — 向量化 Rodrigues"""
    v = np.atleast_2d(v)
    w = np.atleast_2d(w)
    k = np.cross(v, w)
    nk = np.linalg.norm(k, axis=1)
    ct = np.clip((v * w).sum(axis=1), -1, 1)
    st = nk
    k = k / np.maximum(nk, 1e-300)[:, None]
    kx, ky, kz = k[:, 0], k[:, 1], k[:, 2]
    cc = (1 - ct)
    R02 = st * ky + cc * kx * kz
    R12 = -st * kx + cc * ky * kz
    R22 = ct + cc * kz * kz
    R21 = st * kx + cc * kz * ky
    R20 = -st * ky + cc * kz * kx
    beta = np.degrees(np.arccos(np.clip(R22, -1, 1)))
    alpha = np.degrees(np.arctan2(R12, R02))
    gamma = np.degrees(np.arctan2(R21, -R20))
    return gamma % 360, alpha % 360, beta % 360


# ── (α) canon 重現核（用 rotation_params.json 之全精度 Planck 軸）
import json as _json
_rp = _json.load(open("data/rotation_params.json"))
pl_ra, pl_dec = _rp["planck_axis_icrs"]           # 全精度
w_pl = np.array([math.cos(math.radians(pl_dec)) * math.cos(math.radians(pl_ra)),
                 math.cos(math.radians(pl_dec)) * math.sin(math.radians(pl_ra)),
                 math.sin(math.radians(pl_dec))])
g0, a0, b0 = [float(x[0]) for x in zyz_from_target(axis_a5, w_pl)]
th0 = math.degrees(math.acos(np.clip(np.dot(axis_a5, w_pl), -1, 1)))
ca, cb, cg = _rp["euler_angles_zyz_deg"]           # JSON 存序為 (α, β, γ)
cth = _rp["rotation_angle_deg"]
print(f"\n  (α) canon 重現核（A₅ 軸存 1 位小數、Planck 軸全精度）:")
print(f"      本支: γ={g0:.4f}° α={a0:.4f}° β={b0:.4f}° θ={th0:.4f}°")
print(f"      canon: γ={cg:.4f}° α={ca:.4f}° β={cb:.4f}° θ={cth:.4f}°")
dmax = max(abs(g0 - cg), abs(a0 - ca), abs(b0 - cb), abs(th0 - cth))
print(f"      最大偏差 = {dmax:.4f}° ⟹ {'✅ 重現（殘差由 canon 之 A₅ 軸僅存 1 位小數所致）' if dmax < 0.1 else '❌ 不一致'}")
canon_ok = dmax < 0.1
print(f"      入窗：|γ−144|={abs(g0-144):.3f}° |α−108|={abs(a0-108):.3f}° |β−120|={abs(b0-120):.3f}°"
      f" ⟹ {'全部 <3°' if max(abs(g0-144),abs(a0-108),abs(b0-120))<TOL else '非全部 <3°'}")
# 軸敏感度：同一 Planck 軸改用本支慣量軸
gm, am, bm = [float(x[0]) for x in zyz_from_target(axis_mine, w_pl)]
thm = math.degrees(math.acos(np.clip(np.dot(axis_mine, w_pl), -1, 1)))
print(f"  (α2) 軸敏感度（同一 Planck 軸、改用慣量軸）: γ={gm:.4f}° α={am:.4f}° β={bm:.4f}° θ={thm:.4f}°")
print(f"       入窗？ |γ−144|={abs(gm-144):.3f} |α−108|={abs(am-108):.3f} |β−120|={abs(bm-120):.3f}"
      f" ⟹ {'亦全部 <3°（軸選擇穩健）' if max(abs(gm-144),abs(am-108),abs(bm-120))<TOL else '不全部 <3°（對齊依賴軸選擇）'}")

# ── MC null
print(f"\n  (β) MC null test: N={NSAMP:,} 個球面均勻隨機 Planck 軸（seed 20261226）")
cnt_joint = 0
cnt_g = cnt_a = cnt_b = 0
prod_marg_num = 0.0
done = 0
POLY = np.array([0.0, 36.0, 72.0, 108.0, 120.0, 144.0, 180.0])
cnt_relaxed = 0
while done < NSAMP:
    m = min(CHUNK, NSAMP - done)
    u = RNG.random(m)
    zz = 2 * u - 1
    phh = RNG.random(m) * 2 * math.pi
    rr = np.sqrt(np.maximum(0.0, 1 - zz ** 2))
    W = np.column_stack([rr * np.cos(phh), rr * np.sin(phh), zz])
    g, a, b = zyz_from_target(axis_a5, W)
    mg = np.abs(g - TARGET[0]) < TOL
    ma = np.abs(a - TARGET[1]) < TOL
    mb = np.abs(b - TARGET[2]) < TOL
    cnt_g += int(mg.sum()); cnt_a += int(ma.sum()); cnt_b += int(mb.sum())
    cnt_joint += int((mg & ma & mb).sum())
    # 鬆判據：各角距最近多面體角 <TOL
    dg = np.min(np.abs(g[:, None] - POLY[None, :]), axis=1)
    da = np.min(np.abs(a[:, None] - POLY[None, :]), axis=1)
    db = np.min(np.abs(b[:, None] - POLY[None, :]), axis=1)
    cnt_relaxed += int(((dg < TOL) & (da < TOL) & (db < TOL)).sum())
    done += m
    print(f"      … {done:,}/{NSAMP:,}  累計入窗 {cnt_joint}")

p_g, p_a, p_b = cnt_g / NSAMP, cnt_a / NSAMP, cnt_b / NSAMP
p_joint = cnt_joint / NSAMP
p_indep = p_g * p_a * p_b
p_relax = cnt_relaxed / NSAMP
print(f"\n  邊際入窗率: P(γ)={p_g:.6f}  P(α)={p_a:.6f}  P(β)={p_b:.6f}")
print(f"  觀測聯合入窗率  p_joint = {cnt_joint}/{NSAMP:,} = {p_joint:.3e}")
print(f"  獨立性基準     p_g·p_a·p_b = {p_indep:.3e}（若 p_joint ≫ 此值 ⟹ 三角度非獨立）")
print(f"  鬆判據（對最近多面體角）p_relaxed = {cnt_relaxed}/{NSAMP:,} = {p_relax:.3e}")


def sig(p):
    """單邊 Poisson 顯著度（觀測 1 次）；p=0 → 用 1/N 上界"""
    p = max(p, 1.0 / NSAMP)
    return mp.sqrt(2) * mp.erfinv(1 - 2 * mp.mpf(str(p))) if p < 0.5 else mp.mpf(0)


s_joint = sig(p_joint)
s_relax = sig(p_relax)
p_upper = 1.0 / NSAMP
s_upper = sig(p_upper)
print(f"\n  (γ) 顯著度（單邊）: 嚴格判據 {float(s_joint):.2f}σ（p={p_joint:.3e}）")
print(f"      鬆判據 {float(s_relax):.2f}σ（p={p_relax:.3e}）")
if cnt_joint == 0:
    print(f"      嚴格判據 0 命中 ⟹ p < {p_upper:.1e} ⟹ 顯著度 > {float(s_upper):.2f}σ（上界）")

print("\n" + "=" * 74)
print("判詞（本記錄標準：MC null 10⁷ 且須 5σ ⟹ p < 2.87e-7）")
print("=" * 74)
P5 = 2.87e-7
if p_joint < P5:
    print(f"  ⟹ 🟢 SO1 閉合：p ≈ {p_joint:.2e} < {P5:.2e}（>5σ）⟹ (144°,108°,120°) 對齊非隨機")
else:
    print(f"  ⟹ 🟡 SO1 未閉合：p = {p_joint:.3e}（{float(s_joint):.2f}σ）≫ 5σ 門檻 {P5:.1e}")
    print(f"     命中 {cnt_joint} 次 / {NSAMP:,} ⟹ p 已充分量定（泊松誤差 ~{math.sqrt(cnt_joint)/NSAMP:.1e}）")
    print(f"     即：對齊**顯著但未達 5σ**；且 A₅ 軸選擇未計 look-elsewhere ⟹ 判 🟡 留待下輪")
print(f"  註：嚴格判據用命題原值 (144,108,120)±{TOL}°；鬆判據用最近多面體角（{float(s_relax):.2f}σ），兩者並報。")
print(f"  註：三角度非獨立（聯合 {p_joint:.2e} ≫ 邊際積 {p_indep:.2e}，差 {p_joint/p_indep:.0f}×）")
print(f"      ⟹ 有效自由度 ~2（最小旋轉只有 2 dof），不可把三窗當三個獨立巧合計。")
print(f"  ⚠ 軸選擇敏感度：A₅ 軸唔唯一（本支慣量軸 ({rm:.2f}°,{dm:.2f}°) vs canon ({CANON_AXIS[0]}°,{CANON_AXIS[1]}°)）")
print(f"     ⟹ 即使入窗機率極低，「軸之選定」本身仍屬本記錄內之選擇（look-elsewhere 未計入）")

with open("data/so3_null_test.json", "w") as f:
    json.dump({
        "a5_axis_icrs_canon": list(CANON_AXIS),
        "a5_axis_icrs_inertia_variant": [rm, dm],
        "axis_unique": False,
        "target": TARGET, "tol_deg": TOL,
        "nsamp": NSAMP, "seed": 20261226,
        "canon_reproduced": {"gamma": g0, "alpha": a0, "beta": b0, "theta": th0, "match": canon_ok},
        "counts": {"gamma": cnt_g, "alpha": cnt_a, "beta": cnt_b,
                   "joint": cnt_joint, "relaxed": cnt_relaxed},
        "prob": {"gamma": p_g, "alpha": p_a, "beta": p_b,
                 "joint": p_joint, "independence_benchmark": p_indep, "relaxed": p_relax},
        "sigma": {"joint": float(s_joint), "relaxed": float(s_relax),
                  "upper_bound_if_zero": float(s_upper)},
    }, f, indent=2, ensure_ascii=False)
print("\n📁 data/so3_null_test.json")