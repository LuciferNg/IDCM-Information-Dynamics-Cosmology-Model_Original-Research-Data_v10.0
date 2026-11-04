#!/usr/bin/env python3
"""
42 — CMB 大尺度異常方向 vs A₅ 對稱軸（真觀測檢驗）
====================================================
唔係數學：檢驗 Planck 觀測到嘅異常**方向**係咪落喺 A₅ dodecahedron 對稱軸上。
軸係事前固定（A₅ 群幾何），異常方向係觀測輸入 ⟹ 可盲測。

A₅ 軸: 6 × 5-fold（面心對）+ 10 × 3-fold（頂點對）+ 15 × 2-fold（邊中點對）= 31 條
CMB 異常方向（Galactic l,b）:
  1. 半球不對稱 A_LV  (226, -37)  [Planck 2018 scale-dependent best fit]
                     (229, -40)  [mean vector, A=0.209±0.083, 2.5σ]
  2. 四極 l=2        (240, 54)   [SMICA, power tensor]
  3. 八極 l=3        (238, 63)   [SMICA]
  4. Cold Spot       (209, -57)  [Vielva 2004 / Planck 2013]
  5. CMB dipole      (264, 48)   [Planck 2018]
Null: 隨機方向 → 到最近 A₅ 軸角距分佈（Monte Carlo 10⁵）
"""
import math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(42)

phi = (1 + 5**0.5) / 2
ip = 1 / phi


def norm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


# dodecahedron 頂點
vs = []
for sx in [-1, 1]:
    for sy in [-1, 1]:
        for sz in [-1, 1]:
            vs.append((sx, sy, sz))
for sx in [-1, 1]:
    for sy in [-1, 1]:
        vs.append((0, sx*ip, sy*phi)); vs.append((sx*ip, sy*phi, 0)); vs.append((sx*phi, 0, sy*ip))
V = np.array([norm(v) for v in vs])
ED = min(ang(V[i], V[j]) for i in range(20) for j in range(i+1, 20))
adj = [[j for j in range(20) if j != i and abs(ang(V[i], V[j]) - ED) < 1e-9] for i in range(20)]
fs = set()
for st in range(20):
    def dfs(p):
        if len(p) == 5:
            if p[0] in adj[p[-1]]:
                fs.add(tuple(sorted(p)))
            return
        for w in adj[p[-1]]:
            if w in p or w < st: continue
            if len(p) >= 2 and w in adj[p[-2]]: continue
            dfs(p + [w])
    dfs([st])
FC = np.array([norm(np.mean([V[k] for k in f], axis=0)) for f in sorted(fs)])

# 軸（去 ±）
def uniq_axes(vecs):
    out = []
    for v in vecs:
        v = norm(v)
        if not any(abs(ang(v, u)) < 1e-6 or abs(ang(v, u) - 180) < 1e-6 for u in out):
            out.append(v)
    return np.array(out)


ax5 = uniq_axes(FC)                                   # 6
ax3 = uniq_axes(V)                                    # 10
ax2 = uniq_axes([V[i] + V[j] for i in range(20) for j in range(i+1, 20)
                 if abs(ang(V[i], V[j]) - ED) < 1e-9])  # 15
AX = np.vstack([ax5, ax3, ax2])
print(f"A₅ 軸: 5-fold {len(ax5)} + 3-fold {len(ax3)} + 2-fold {len(ax2)} = {len(AX)} 條")


from astropy.coordinates import SkyCoord
import astropy.units as u


def lb2vec(l, b):
    """Galactic (l,b) → ICRS 笛卡爾（P4 隱含假設：A₅ 晶體軸 = ICRS 笛卡爾軸）"""
    ic = SkyCoord(l=l*u.deg, b=b*u.deg, frame='galactic').icrs
    ra, dec = math.radians(ic.ra.deg), math.radians(ic.dec.deg)
    return np.array([math.cos(dec)*math.cos(ra), math.cos(dec)*math.sin(ra), math.sin(dec)])


anomalies = [
    ("半球不對稱 (best fit)", 226, -37),
    ("半球不對稱 (mean vec)", 229, -40),
    ("四極 l=2 (SMICA)", 240, 54),
    ("八極 l=3 (SMICA)", 238, 63),
    ("Cold Spot", 209, -57),
    ("CMB dipole", 264, 48),
]

print(f"\n{'異常':28s} | {'最近軸':>8s} | {'軸類型':>6s} | {'null mean':>9s} | {'pct':>6s}")
results = []
# null: 隨機方向到最近軸
N = 100000
uv = rng.normal(size=(N, 3))
uv /= np.linalg.norm(uv, axis=1)[:, None]
# 向量化：最大 |dot| 對所有軸
DOT = np.abs(uv @ AX.T).max(axis=1)
null_ang = np.degrees(np.arccos(np.clip(DOT, -1, 1)))
print(f"\n[null] 隨機方向到最近 A₅ 軸: mean={null_ang.mean():.2f}°, median={np.median(null_ang):.2f}°, "
      f"5%={np.percentile(null_ang,5):.2f}°")

for name, l, b in anomalies:
    v = lb2vec(l, b)
    dots = np.abs(AX @ v)
    k = int(np.argmax(dots))
    d0 = ang(v, AX[k])
    d = min(d0, 180.0 - d0)   # 軸無向：取 ± 較近者
    kind = "5-fold" if k < len(ax5) else ("3-fold" if k < len(ax5)+len(ax3) else "2-fold")
    pct = 100 * (null_ang < d).mean()
    results.append((name, d, kind, pct))
    print(f"{name:28s} | {d:7.2f}° | {kind:>6s} | {null_ang.mean():8.2f}° | {pct:5.1f}%")

# 多重比較：6 個異常
print(f"\n[多重比較] 6 個異常最小 pct = {min(r[3] for r in results):.1f}%")
print(f"  Bonferroni 門檻 (α=0.05/6) = {100*0.05/6:.2f}%")
best = min(results, key=lambda r: r[3])
print(f"  最顯著: {best[0]} 角距 {best[1]:.2f}°, pct {best[3]:.1f}%")

# 額外：Cold Spot 已知位置 formula vs 軸
print(f"\n[附] Cold Spot 到最近 A₅ 軸 = {[r for r in results if r[0]=='Cold Spot'][0][1]:.2f}°")

lines = [
    "# 42 — CMB 大尺度異常方向 vs A₅ 對稱軸（真觀測檢驗）",
    f"A₅ 軸: 5-fold {len(ax5)} + 3-fold {len(ax3)} + 2-fold {len(ax2)} = {len(AX)}",
    f"null (10⁵ 隨機方向 → 最近軸): mean={null_ang.mean():.2f}°, median={np.median(null_ang):.2f}°, 5%={np.percentile(null_ang,5):.2f}°",
    "",
    "⚠️ 隱含假設: A₅ 晶體軸 = ICRS 笛卡爾軸（P4 從未論證；若取向自由則本檢驗失效）",
    "| 異常 | 角距 | 軸類型 | pct |",
    "|:--|:--|:--|:--|",
] + [f"| {n} | {d:.2f}° | {k} | {p:.1f}% |" for n, d, k, p in results] + [
    "",
    f"多重比較 (6 異常): 最小 pct {min(r[3] for r in results):.1f}%; Bonferroni 門檻 {100*0.05/6:.2f}%",
    f"最顯著: {best[0]} {best[1]:.2f}° ({best[3]:.1f}%)",
]
with open(os.path.join(DATA, "cmb_anomaly_axis_test.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/cmb_anomaly_axis_test.txt")