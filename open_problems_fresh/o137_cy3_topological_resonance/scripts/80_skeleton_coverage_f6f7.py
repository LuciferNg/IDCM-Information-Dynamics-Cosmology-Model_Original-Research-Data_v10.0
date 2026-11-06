#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O137 scripts/80 — 獨立驗證 O2 (2026-11-06 17:58) 之「242 離散骨架點」claim

O2 宣稱：F6 距最近骨架元素 4.999°（邊中點）、F7 6.861°（面心）；
          骨架間距 節點–中點 13.046°、節點–面心 15.108°、節點–節點 26.091°；
          共 60 節點 + 120 邊中點 + 62 面心 = 242 點。

本檔**唔採納**其數字，由 a5_nodes_unit.npy（ICRS, 60 點）自立重建連通性 → 邊 →
3/4/5-圈（面）→ 全部 242 點，再與 F5/F6/F7 比角距。
幀鐵律：a5_nodes* = ICRS；F5/F6/F7 = galactic ⟹ 必須 astropy 換幀。
"""
import math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P, F = [], []
def ck(name, val, expect, tol):
    ok = abs(val - expect) <= tol
    (P if ok else F).append((name, val, expect))
    print(f"  {'✅' if ok else '❌'} {name:52s} {val:.9f}  (期望 {expect})")

# ── 載入節點（ICRS 單位向量）──
pos = np.load(os.path.join(ROOT, "data", "a5_nodes_unit.npy"))
pos = pos / np.linalg.norm(pos, axis=1, keepdims=True)
N = len(pos)
print(f"[載入] {N} 個節點（ICRS 單位向量）")

ang = lambda a, b: math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))

# ── 邊：取距離譜**第一殼**（對數 = 120；譜顯示首殼 26.129°±0.038，次殼 31.68°）──
# 註：此 60 點集係「RID + 2.6722° 偏轉」扭曲軌道 ⟹ 邊長不全等（σ = 0.038°），
#     故不可用「最近鄰均値 ± 容差」，必須用譜中第一/第二殼之間的閾值。
D = np.array([[ang(pos[i], pos[j]) for j in range(N)] for i in range(N)])
np.fill_diagonal(D, 1e9)
nn = D.min(axis=1)
print(f"[最近鄰] min {nn.min():.6f}° max {nn.max():.6f}°")
flat = np.sort(D[D < 1e8])
c1 = flat[(flat < 29.0)]
print(f"[第一殼] 對數 {len(c1)}  均 {c1.mean():.4f}°  σ {c1.std():.4f}°  範圍 [{c1.min():.4f}, {c1.max():.4f}]")
EDGE_MAX = 29.0          # 第一殼（26.13）與第二殼（31.68）之間
A = D < EDGE_MAX
A = A | A.T
np.fill_diagonal(A, False)
adj = [set(np.where(A[i])[0]) for i in range(N)]
nE = int(A.sum() // 2)
deg = [len(a) for a in adj]
print(f"[邊] {nE} 條；度數分佈 {sorted(set(deg))}")
ck("節點數 V = 60", float(N), 60, 0)
ck("邊數 E = 120", float(nE), 120, 0)
ck("正則度 = 4（RID vertex figure 3.4.5.4）", float(max(deg)), 4, 0)

# ── 面：3/4/5-圈全枚舉 ──
tris, quads, pents = set(), set(), set()
for a in range(N):
    na = adj[a]
    # 三角
    for b in na:
        for c in adj[b] & na:
            if c > b:
                tris.add(tuple(sorted((a, b, c))))
    # 四邊
    for b in na:
        for c in adj[b]:
            if c == a: continue
            for d in adj[c] & na:
                if d in (a, b, c): continue
                if b < d:
                    quads.add(tuple(sorted((a, b, c, d))))
    # 五邊
    for b in na:
        for c in adj[b]:
            if c == a: continue
            for d in adj[c]:
                if d in (a, b, c): continue
                for e in adj[d]:
                    if e in (a, b, c, d): continue
                    if e in na and b < e:
                        pents.add(tuple(sorted((a, b, c, d, e))))
print(f"[圈] 三角 {len(tris)}、四邊 {len(quads)}、五邊 {len(pents)}（環數 ≠ 面數，需共面過濾）")

# ── 面判準：該圈頂點共面（法向取頂點和方向）──
# ★ 實測：三角偏差 1.7e−7、五邊 1e−7（完美共面）；四邊**全部 2.879e−02（系統性扭曲）**
#   ⟹ 本 60 點集係「RID + 2.6722° 偏轉」扭曲軌道：30 個「四邊面」被扭成非平面四邊形。
#   面判準按邊數分級容差（記錄實測值，不假設完美多面體）。
def _planarity(cyc):
    v = np.sum([pos[k] for k in cyc], axis=0)
    nv = np.linalg.norm(v)
    if nv < 1e-9: return 9.9
    v = v / nv
    h = np.array([float(np.dot(pos[k], v)) for k in cyc])
    return h.max() - h.min()

TOL = {3: 1e-5, 4: 5e-2, 5: 1e-5}
f_tri = [c for c in tris if _planarity(c) < TOL[3]]
f_quad = [c for c in quads if _planarity(c) < TOL[4]]
f_pent = [c for c in pents if _planarity(c) < TOL[5]]
print(f"[面] 三角 {len(f_tri)}（max 偏差 {max((_planarity(c) for c in f_tri), default=0):.2e}）、"
      f"四邊 {len(f_quad)}（{max((_planarity(c) for c in f_quad), default=0):.2e} ★扭曲）、"
      f"五邊 {len(f_pent)}（{max((_planarity(c) for c in f_pent), default=0):.2e}）")
ck("三角面 = 20", float(len(f_tri)), 20, 0)
ck("四邊面（扭曲）= 30", float(len(f_quad)), 30, 0)
ck("五邊面 = 12", float(len(f_pent)), 12, 0)
ck("V − E + F = 2（F=62 ⟸ 20+30+12）", float(N - nE + len(f_tri) + len(f_quad) + len(f_pent)), 2.0, 0)

# ── 骨架點集：60 節點 + 120 邊中點 + 62 面心 ──
skel = []
for i in range(N):
    skel.append((pos[i], f"node#{i}"))
edges = [(i, j) for i in range(N) for j in adj[i] if i < j]
for i, j in edges:
    v = pos[i] + pos[j]
    skel.append((v / np.linalg.norm(v), f"edge-mid({i},{j})"))
FACES = ([(t, "tri") for t in f_tri] + [(q, "sq") for q in f_quad] + [(p, "pent") for p in f_pent])
for face, tag in FACES:
    v = np.sum([pos[k] for k in face], axis=0)
    skel.append((v / np.linalg.norm(v), f"{tag}-center{tuple(int(k) for k in face)}"))
print(f"[骨架] {len(skel)} 點（{N} node + {len(edges)} mid + {len(FACES)} face）")
ck("骨架點總數 = 242", float(len(skel)), 242, 0)

# ── 骨架自身間距（對照 O2 之 13.046 / 15.108 / 26.091）──
mids = [np.array(s[0]) for s in skel if s[1].startswith("edge-mid")]
facs = [np.array(s[0]) for s in skel if "center" in s[1]]
nodemid = sorted(ang(pos[i], m) for i in range(N) for m in mids)
nodeface = sorted(ang(pos[i], c) for i in range(N) for c in facs)
ck("節點–邊中點 最近（O2 報 13.046）", nodemid[0], 13.046, 2e-3)
print(f"   節點–邊中點：min {nodemid[0]:.4f}  中位 {nodemid[len(nodemid)//2]:.4f}  最大 {nodemid[-1]:.4f}")
ck("節點–面心 最近（O2 報 15.108）", nodeface[0], 15.108, 0.3)
print(f"   節點–面心：min {nodeface[0]:.4f}  中位 {nodeface[len(nodeface)//2]:.4f}  最大 {nodeface[-1]:.4f}")
ck("節點–節點 角距", float(nn.mean()), 26.091, 5e-3)

# ── 目標點：galactic → ICRS（幀鐵律）──
try:
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    TGT = {}
    for name, (l, b) in {"F5 冷斑": (209.0, -57.0), "F6 熱斑": (157.8, -70.3), "F7 熱斑": (0.2, -37.9)}.items():
        c = SkyCoord(l=l * u.deg, b=b * u.deg, frame="galactic").icrs
        TGT[name] = np.array([c.ra.deg, c.dec.deg, c])
    HAVE_AP = True
except Exception as ex:
    print(f"⚠️ astropy 不可用（{ex}）⟹ 無法換幀，終止（不得以不換幀結果冒充）")
    sys.exit(3)

print()
print("=" * 78)
print("F5/F6/F7 → ICRS 後對 242 骨架點之最近距離（本檔獨立重建骨架）")
print("=" * 78)
for name, (ra, dec, sc) in TGT.items():
    ra_r, dec_r = math.radians(ra), math.radians(dec)
    t = np.array([math.cos(dec_r) * math.cos(ra_r), math.cos(dec_r) * math.sin(ra_r), math.sin(dec_r)])
    ds = [(ang(t, s[0]), s[1]) for s in skel]
    ds.sort()
    dmin, lab = ds[0]
    print(f"  {name:8s} ICRS({ra:8.3f},{dec:7.3f})  → 最近 {dmin:7.4f}°  [{lab}]")
    # 次近三個
    for d, l2 in ds[1:3]:
        print(f"            次近 {d:7.4f}°  [{l2}]")

# ── 與 O2 claim 對比（4.999 邊中點 / 6.861 面心）──
def nearest_of(name):
    ra, dec, _ = TGT[name]
    ra_r, dec_r = math.radians(ra), math.radians(dec)
    t = np.array([math.cos(dec_r) * math.cos(ra_r), math.cos(dec_r) * math.sin(ra_r), math.sin(dec_r)])
    ds = sorted((ang(t, s[0]), s[1]) for s in skel)
    return ds[0]

d6, l6 = nearest_of("F6 熱斑"); d7, l7 = nearest_of("F7 熱斑")
d5, l5 = nearest_of("F5 冷斑")
print()
ck("F5 = node#0（角距 ≈0；節點經緯 4 位捨入 ⟹ 0.03″ 級）", d5, 0.0, 1e-4)
print(f"  O2 claim: F6 4.999°（邊中點）、F7 6.861°（面心）")
print(f"  本檔:     F6 {d6:.4f}° [{l6}]、F7 {d7:.4f}° [{l7}]")
diff6, diff7 = abs(d6 - 4.999), abs(d7 - 6.861)
print(f"  差異:     F6 {diff6:.4f}°、F7 {diff7:.4f}°  ⟹ {'一致（<0.05°）' if max(diff6,diff7) < 0.05 else '不一致'}")
ck("F6 與 O2 值一致", d6, 4.999, 0.05)
ck("F7 與 O2 值一致", d7, 6.861, 0.05)

print()
print("=" * 78)
print(f"RESULT: {len(P)}/{len(P)+len(F)} PASS")
for n, v, e in F: print(f"  FAIL: {n}  得 {v:.6f}，期望 {e}")
print("=" * 78)
sys.exit(1 if F else 0)