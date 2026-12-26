#!/usr/bin/env python3
"""
O19 殘留攻堅第三輪 — CL5：單尺度 tessellation 族之譜形 no-go
==============================================================
CL4 已判死「±1 二值節點場」。CL5 問：換個 sub-structure（20 三角洲面心 / 30 方
面心 / 12 五邊形面心 / 32 阻挫邊中點）能否得 Planck 式平台譜？

本支用**結構枚舉**（斜二十面體之 4 個 sub-structure 族，全部由圖自身定義，零自由參數）：
  F1 N60  60 節點 ±1（canon）
  F2 T20  20 三角形面心 ±1（按節點色多數票）
  F3 S30  30 四邊形面心 ±1
  F4 P12  12 五邊形面心 ±1
  F5 E32  32 阻挫邊中點 ±1（按母邊色）
每個族以同一零參數羽化建場（δ = a/2π、tanh 有號測地距離），計算：
  ℓ_peak（raw 譜峰位）、對比度 max/min over ℓ=2..10、χ²_σ（ℓ=2 定標、Planck 誤差加權）、
  ℓ_char = 180/θ_char（θ_char = 族內最近鄰平均角距）
判據（寫死，不事後調整）：
  ① ℓ_peak 與 ℓ_char 相符（|Δ| ≤ 1）
  ② 對比度 ≤ 2 × Planck 之 6.11
  ③ χ²_σ < 2
三條全中才算「該族可解釋譜形」。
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
PL = {2: 168, 3: 605, 4: 1026, 5: 840, 6: 1010, 7: 880, 8: 950, 9: 860, 10: 900}
SG = {2: 212, 3: 176, 4: 175, 5: 157, 6: 150, 7: 140, 8: 130, 9: 120, 10: 110}
PL_CONTRAST = max(PL[l] for l in range(2, 11)) / min(PL[l] for l in range(2, 11))
PL_CONTRAST = PL[4] / PL[2]

nodes = []
with open("data/a5_nodes.txt") as f:
    for line in f:
        if line.strip():
            ra, dec = map(float, line.split())
            nodes.append((ra, dec))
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
edges = sorted({(min(i, j), max(i, j)) for i in adj for j in adj[i]})

# ── BFS 著色
color = {0: 1}
q = deque([0])
while q:
    u = q.popleft()
    for v in adj[u]:
        if v not in color:
            color[v] = 1 - color[u]
            q.append(v)
sign = np.array([1.0 if color[i] == 1 else -1.0 for i in range(n)])


# ── 面遍歷（與 01 同口徑）
def face_traversal(adj, vecs):
    order, pos = {}, {}
    for v in range(len(vecs)):
        vv = vecs[v]
        e1 = np.array([-vv[1], vv[0], 0.0])
        if np.linalg.norm(e1) < 1e-9:
            e1 = np.array([1.0, 0.0, 0.0])
        e1 = e1 / np.linalg.norm(e1)
        e2 = np.cross(vv, e1)
        angles = {u: math.atan2(np.dot(vecs[u], e2), np.dot(vecs[u], e1)) for u in adj[v]}
        order[v] = sorted(adj[v], key=lambda u: angles[u])
        for idx, u in enumerate(order[v]):
            pos[(v, u)] = idx
    nxt = {}
    for u in adj:
        for v in adj[u]:
            w = order[v][(pos[(v, u)] + 1) % len(order[v])]
            nxt[(u, v)] = (v, w)
    faces, seen = [], set()
    for u in adj:
        for v in adj[u]:
            for start in [(u, v), (v, u)]:
                if start in seen:
                    continue
                path, cur = [], start
                while cur not in seen:
                    seen.add(cur)
                    path.append(cur[0])
                    cur = nxt[cur]
                faces.append(path)
    uniq = {}
    for f in faces:
        uniq[frozenset(f)] = f
    return list(uniq.values())


faces = face_traversal(adj, V)
census = {}
for f in faces:
    census[len(f)] = census.get(len(f), 0) + 1


def centroid(idxs):
    c = np.sum([V[i] for i in idxs], axis=0)
    return c / np.linalg.norm(c)


def majority_sign(idxs):
    s = sum(sign[i] for i in idxs)
    return 1.0 if s >= 0 else -1.0


# ── 族枚舉
families = {}
families["F1_N60"] = [(V[i], sign[i]) for i in range(n)]
for L, name in ((3, "F2_T20"), (4, "F3_S30"), (5, "F4_P12")):
    fam = []
    for f in faces:
        if len(f) == L:
            fam.append((centroid(f), majority_sign(f)))
    families[name] = fam
# 阻挫邊中點（母邊色）
fam_e = []
for (i, j) in edges:
    if sign[i] == sign[j]:
        mid = V[i] + V[j]
        fam_e.append((mid / np.linalg.norm(mid), sign[i]))
families["F5_E32"] = fam_e

print("=" * 82)
print("O19 CL5 — 單尺度 tessellation 族之譜形掃描")
print("=" * 82)
print(f"  A₅ 圖：V={n} E={len(edges)} F={sum(census.values())} 面普查={census}")
print(f"  δ = a/2π = {DELTA:.4f}°    Planck 對比度基準（ℓ=4/ℓ=2）= {PL_CONTRAST:.3f}")
print(f"  判據（寫死）：① |ℓ_peak − ℓ_char| ≤ 1  ② 對比度 ≤ 2×{PL_CONTRAST:.2f} = {2*PL_CONTRAST:.2f}"
      f"  ③ χ²_σ < 2")

npix = hp.nside2npix(NSIDE)
th, ph = hp.pix2ang(NSIDE, np.arange(npix))
pix = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)]).T

rows = []
for name, fam in families.items():
    P = np.array([p for p, _ in fam])
    S = np.array([s for _, s in fam])
    if not (S > 0).any() or not (S < 0).any():
        print(f"\n  {name}: 單色族（無反號）⟹ 跳過（無 tanh 兩集構造）")
        continue
    tpos = cKDTree(P[S > 0])
    tneg = cKDTree(P[S < 0])
    dp, _ = tpos.query(pix)
    dn, _ = tneg.query(pix)
    delta = np.radians(np.degrees(dp) - np.degrees(dn))
    field = np.tanh(delta / (2 * math.radians(DELTA)))
    cl = hp.alm2cl(hp.map2alm(field, lmax=LMAX))
    # 族內最近鄰平均角距（>0.1° 以避自身）
    nn = []
    for i in range(len(P)):
        d = [math.degrees(math.acos(np.clip(np.dot(P[i], P[j]), -1, 1)))
             for j in range(len(P)) if j != i]
        nn.append(min(d))
    theta_char = float(np.mean(nn))
    l_char = 180.0 / theta_char if theta_char > 0 else float("inf")
    band = cl[2:11]
    l_peak = int(np.argmax(band)) + 2
    contrast = float(band.max() / band.min())
    scale = PL[2] / cl[2]
    per = {l: (scale * cl[l] - PL[l]) / SG[l] for l in range(2, 11)}
    chi = sum(per[l] ** 2 for l in range(3, 11)) / 8
    c1 = abs(l_peak - l_char) <= 1
    c2 = contrast <= 2 * PL_CONTRAST
    c3 = chi < 2
    ok = c1 and c2 and c3
    rows.append(dict(name=name, npts=len(P), n_pos=int((S > 0).sum()), n_neg=int((S < 0).sum()),
                     theta_char=theta_char, l_char=l_char, l_peak=l_peak, contrast=contrast,
                     chi2=chi, c1=bool(c1), c2=bool(c2), c3=bool(c3), pass_all=bool(ok),
                     cl_norm={str(l): float(cl[l] / cl[2]) for l in range(2, 11)}))
    print(f"\n  {name}: {len(P)} 點（+{int((S>0).sum())}/−{int((S<0).sum())}）"
          f"  θ_char={theta_char:.3f}°  ℓ_char={l_char:.2f}")
    print(f"    ℓ_peak={l_peak}  對比度={contrast:.2f}  χ²_σ={chi:.2f}"
          f"  ⟹ ①{'✅' if c1 else '❌'} ②{'✅' if c2 else '❌'} ③{'✅' if c3 else '❌'}")
    print("    r_ℓ = " + ", ".join(f"ℓ{l}:{cl[l]/cl[2]:.3f}" for l in range(2, 11)))

# ── 判詞
print("\n" + "=" * 82)
print("判詞")
print("=" * 82)
n_pass = sum(1 for r in rows if r["pass_all"])
skipped = [k for k in families if k not in {r["name"] for r in rows}]
for r in rows:
    print(f"  {r['name']:8s}: ℓ_peak={r['l_peak']:2d} (ℓ_char={r['l_char']:5.2f})"
          f"  對比度={r['contrast']:7.2f}  χ²_σ={r['chi2']:8.2f}  "
          f"{'🟢 可解釋' if r['pass_all'] else '🔴 不可解釋'}")
for k in skipped:
    print(f"  {k:8s}: 結構性無號（四邊形面各 2+2 平衡 ⟹ 多數票全部平手）⟹ 無零參數場，不列入判據")
print(f"\n  可解釋譜形之族：{n_pass} / {len(rows)} 實測族（另有 {len(skipped)} 族結構性無號）")
print(f"  Planck 譜形：對比度 {PL_CONTRAST:.2f}（ℓ=4 峰 / ℓ=2 谷），r_ℓ = "
      + ", ".join(f"{PL[l]/PL[2]:.2f}" for l in range(2, 11)))
if n_pass == 0:
    print(f"  ⟹ 🔴 CL5 no-go 已確立：**全部 {len(rows)} 個可測 sub-structure 族皆不可解釋譜形**")
    print(f"     實測 ℓ_peak = " + ", ".join(f"{r['name']}→ℓ{r['l_peak']}" for r in rows))
    print(f"     實測對比度 = " + ", ".join(f"{r['name']}:{r['contrast']:.1f}" for r in rows)
          + f"（Planck {PL_CONTRAST:.2f}）")
    print("     機制：任一族之 ℓ_char = 180/θ_char 由 tessellation 尺度固定，")
    print("          單尺度離散結構必然在自身尺度出峰（或出完美相消谷）；")
    print("          Planck 譜係跨 ℓ=3..10 之平台（對比度 6.11、無峰）")
    print("          ⟹ 需要尺度無關（scale-free）機制，非任何單尺度離散結構可給。")
else:
    print(f"  ⟹ 🟡 有 {n_pass} 族存活，需進一步核（含 look-elsewhere）。")

with open("data/cl5_family_scan.json", "w") as f:
    json.dump({"delta_deg": DELTA, "planck_contrast": PL_CONTRAST,
               "criteria": {"peak_match_tol_ell": 1, "contrast_max": 2 * PL_CONTRAST, "chi2_max": 2.0},
               "families": rows, "skipped_signfree": skipped,
               "n_pass": n_pass, "n_tested": len(rows), "n_enumerated": len(families)},
              f, indent=2, ensure_ascii=False)
print("\n📁 data/cl5_family_scan.json")