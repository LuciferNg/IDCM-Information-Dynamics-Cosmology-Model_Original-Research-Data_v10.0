#!/usr/bin/env python3
"""
99 — 獨立覆核 O182 docs/11 EG1 交付（四項主張）
==================================================
不在 O182 目錄寫任何東西；只用 P4 自己的 data + 管道重算，逐項對賬。

V1 邊類分解 60T + 60P（T = 屬 3-cycle；P = 其餘）
V2 30 代表元：union / intersection / 88 格組成 40T+48P / 透明邊度分佈
V3 幾何不變量：T60 / P60 中點最近鄰、中點→節點最近距
V4 EG1-T / EG1-P / EG1-U 統計量 + GRF(C_ℓ) null → z
   （P4 管道：σ=2°、nside 512；另加 4.17° 以直接對賬 O182 數值）

輸出: data/o182_eg1_verify.txt
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
P14 = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3")
NS, NMC = 512, 2000
rng = np.random.default_rng(990)
# ⚠️ hp.synfast(new=True) 用 **numpy 全局 RNG**，唔受 default_rng 影響 ⟹ 必須另播
np.random.seed(990)
A_NORM = 134.2      # O182 之正規化常數（μK）


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
              for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
adj = {i: sorted(j for j in range(60) if j != i and Dm[i, j] <= 28.0) for i in range(60)}

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)
pl, emb = nx.check_planarity(G)
faces, seen = [], set()
for e0, e1 in G.edges():
    for a, b in ((e0, e1), (e1, e0)):
        if (a, b) in seen:
            continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)):
            seen.add((f[k], f[(k+1) % len(f)]))
        faces.append(list(f))
TRIS = [f for f in faces if len(f) == 3]
print(f"RID: V=60 E={len(E)} F={len(faces)} (三角 {len(TRIS)}, 四邊 {sum(1 for f in faces if len(f)==4)}, 五邊 {sum(1 for f in faces if len(f)==5)})")

# ---------- V1 邊類分解 ----------
eidx = {tuple(sorted(e)): k for k, e in enumerate(E)}
TSET = set()
for f in TRIS:
    for k in range(3):
        TSET.add(eidx[tuple(sorted((f[k], f[(k+1) % 3])))])
IS_T = np.array([k in TSET for k in range(len(E))])
print(f"\n[V1] 邊類：T(三角) = {IS_T.sum()} | P(五邊/其餘) = {(~IS_T).sum()}")
print(f"     O182 主張 60 / 60 ⟹ {'✅' if IS_T.sum() == 60 and (~IS_T).sum() == 60 else '❌'}")

# ---------- 中點 ----------
MIDS = np.array([(V[i]+V[j])/np.linalg.norm(V[i]+V[j]) for i, j in E])

# ---------- V3 幾何不變量 ----------
def nn_stats(P, label):
    n = len(P)
    dv = sorted(ang(P[i], P[j]) for i in range(n) for j in range(i+1, n))
    return dv[0], dv[-1]


tmin, tmax = nn_stats(MIDS[IS_T], "T")
pmin, pmax = nn_stats(MIDS[~IS_T], "P")
mn = min(ang(V[i], MIDS[k]) for k in range(120) for i in range(60))
mx = max(min(ang(V[i], MIDS[k]) for i in range(60)) for k in range(120))
print(f"\n[V3] T60 中點最近鄰 {tmin:.4f}°  (O182: 13.3058°) ⟹ {'✅' if abs(tmin-13.3058)<1e-3 else '❌'}")
print(f"     P60 中點最近鄰 {pmin:.4f}°  (O182: 21.6738°) ⟹ {'✅' if abs(pmin-21.6738)<1e-3 else '❌'}")
print(f"     中點→最近節點 {mn:.4f}–{mx:.4f}°  (O182: 13.0457–13.0832°) ⟹ "
      f"{'✅' if abs(mn-13.0457)<1e-3 and abs(mx-13.0832)<1e-3 else '❌'}")


# ---------- V2 30 代表元 ----------
def bfs(root):
    col = np.full(60, -1, int); col[root] = 0; q = deque([root])
    while q:
        i = q.popleft()
        for j in adj[i]:
            if col[j] < 0:
                col[j] = 1-col[i]; q.append(j)
    return col


def sat_color():
    """飽和著色（與 scripts/69 同法）"""
    col = np.full(60, -1, int)
    order = sorted(range(60), key=lambda v: -len(adj[v]))
    for start in order:
        if col[start] >= 0:
            continue
        col[start] = 0; q = deque([start])
        while q:
            i = q.popleft()
            for j in adj[i]:
                if col[j] < 0:
                    col[j] = 1-col[i]; q.append(j)
    return col


# ⚠️ 定義釐清（本輪自查發現）：
#   同色邊 = 阻挫邊（32 條）· 異色邊 = 「透明」邊 = **88 格**（120−32）
reps = {}
for root in range(60):
    col = bfs(root)
    frust = tuple(sorted(k for k, (i, j) in enumerate(E) if col[i] == col[j]))
    reps.setdefault(frust, []).append(root)
print(f"\n[V2] 相異代表元 = {len(reps)}（每集出現次數 {sorted(set(len(v) for v in reps.values()))}）")

frust_sets = [set(s) for s in reps]
sets = [set(range(len(E)))-s for s in frust_sets]     # 88 格 = 異色邊 = 補集
print(f"     阻挫邊 {len(frust_sets[0])} 條 · 88 格 {len(sets[0])} 條（120−32）")
print(f"     阻挫組成（T,P）：{sorted(set((sum(1 for k in s if IS_T[k]), len(s)-sum(1 for k in s if IS_T[k])) for s in frust_sets))}"
      f"  (O182: 20T+12P)")
union = set().union(*sets)
inter = set.intersection(*sets)
print(f"     union = {len(union)}  (O182: 120) ⟹ {'✅' if len(union) == 120 else '❌'}")
print(f"     intersection = {len(inter)}  (O182: ∅) ⟹ {'✅' if len(inter) == 0 else '❌'}")

comp = []
for s in sets:
    t = sum(1 for k in s if IS_T[k])
    comp.append((t, len(s)-t))
print(f"     88 格組成（T,P）：{sorted(set(comp))}  (O182: 40T+48P) ⟹ "
      f"{'✅' if set(comp) == {(40, 48)} else '❌'}")

# 透明邊度分佈（「透明」= 同色邊；其端點在 88 格內之度數）
degdist = []
for s in sets:
    nodes = set()
    for k in s:
        nodes.add(E[k][0]); nodes.add(E[k][1])
    dd = sorted(sum(1 for k in s if E[k][0] == v or E[k][1] == v) for v in nodes)
    degdist.append(tuple(dd))
print(f"     透明邊端點度分佈（各代表元是否全同）：{len(set(degdist))} 種 ⟹ "
      f"{'✅ 全同' if len(set(degdist)) == 1 else '❌'}")

# ---------- V4 EG1 統計量 + GRF null ----------
m0 = hp.read_map(os.path.join(P14, "smica2.fits"), field=0, verbose=False)
m0 = hp.ud_grade(m0, NS)
m0 = hp.remove_dipole(m0)


def pix(Vs):
    r = np.degrees(np.arctan2(Vs[:, 1], Vs[:, 0])) % 360
    de = np.degrees(np.arcsin(np.clip(Vs[:, 2], -1, 1)))
    g = SkyCoord(ra=r*u.deg, dec=de*u.deg, frame='icrs').galactic
    return hp.ang2pix(NS, g.l.deg, g.b.deg, lonlat=True)


PIDX = pix(MIDS)
PT = PIDX[IS_T]; PP = PIDX[~IS_T]; PU = PIDX


def m1(T):
    """O182 定義：mean|T − mean(T)| / A"""
    return float(np.mean(np.abs(T - T.mean()))/A_NORM)


cl = hp.anafast(m0, lmax=500)
cl[:2] = 0.0
print(f"\n[V4] C_ℓ 由 map 自身（lmax=500，C_0=C_1=0）")

def beam_sq(fwhm, lmax):
    """高斯 beam 之功率：exp(−ℓ(ℓ+1)σ²)，σ = fwhm/(2√(2ln2)) [弧度]"""
    import scipy.special as sp
    sig = np.radians(fwhm)/(2*np.sqrt(2*np.log(2)))
    ell = np.arange(lmax+1, dtype=float)
    return np.exp(-ell*(ell+1)*sig**2)


rows = []
for fwhm in (2.0, 4.17):
    sig = np.radians(fwhm)/(2*np.sqrt(2*np.log(2)))
    ms = hp.smoothing(m0, sigma=sig)*1e6
    obs = [m1(ms[PT]), m1(ms[PP]), m1(ms[PU])]
    # ⚠️ 等價加速：beam² 乘入 C_ℓ 後 synfast，免每輪再做一次 smoothing 變換
    clb = cl*beam_sq(fwhm, len(cl)-1)
    nulls = np.zeros((NMC, 3))
    for it in range(NMC):
        gs = hp.synfast(clb, NS, new=True)*1e6      # 已含 beam ⟹ 即平滑後場
        nulls[it] = [m1(gs[PT]), m1(gs[PP]), m1(gs[PU])]
        if (it+1) % 500 == 0:
            print(f"     {fwhm}° … {it+1}/{NMC}", flush=True)
    for k, lab in enumerate(["EG1-T", "EG1-P", "EG1-U"]):
        z = (obs[k]-nulls[:, k].mean())/nulls[:, k].std()
        rows.append((fwhm, lab, obs[k], nulls[:, k].mean(), nulls[:, k].std(), z))
        print(f"     {fwhm:>4.2f}° {lab}: obs {obs[k]:.5f} | null {nulls[:,k].mean():.5f}±{nulls[:,k].std():.5f} | z {z:+.2f}σ")
    if fwhm == 4.17:
        print(f"     （O182 4.17° SMICA: T 0.26920 +0.30σ / P 0.27894 +0.63σ / U 0.27607 +0.68σ）")

zmax = max(abs(r[5]) for r in rows)
print(f"\n[V4] 全部 6 個 z 之最大 |z| = {zmax:.2f}σ  （O182 18/18 |z| ≤ 0.70σ；本方 6/6）")

lines = ["# 99 — 獨立覆核 O182 docs/11 EG1 交付", "",
         f"[V1] T={int(IS_T.sum())} P={int((~IS_T).sum())}（O182 60/60）",
         f"[V2] 代表元 {len(reps)} | union {len(union)} | ∩ {len(inter)} | 88 格組成 {sorted(set(comp))} | 度分佈 {len(set(degdist))} 種",
         f"[V3] T60 NN {tmin:.4f}° | P60 NN {pmin:.4f}° | 中點→節點 {mn:.4f}–{mx:.4f}°",
         "", "| 平滑 | 統計量 | obs | null | z |", "|:--|:--|--:|:--|--:|"]
for r in rows:
    lines.append(f"| {r[0]:.2f}° | {r[1]} | {r[2]:.5f} | {r[3]:.5f}±{r[4]:.5f} | {r[5]:+.2f}σ |")
lines.append(f"\n最大 |z| = {zmax:.2f}σ")
open(os.path.join(DATA, "o182_eg1_verify.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/o182_eg1_verify.txt")