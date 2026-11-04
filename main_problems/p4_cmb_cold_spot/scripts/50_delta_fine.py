#!/usr/bin/env python3
"""
50 — δ 細網格：判「平台」vs「尖峰」（決定有無精確預言力）
=========================================================
script 49 粗掃 (δ=0,0.5,1,1.5,2,2.6722,3.5,5) 顯示 δ≈2–3.5 皆 p=0.0066（平台）。
本 script: δ ∈ [1.4, 3.6] step 0.1 (23 點) × 400 null，看 Δ(δ) 形狀。
判準:
  尖峰 @2.6722 (單點最優，鄰點顯著下降) ⟹ 結構值有精確預言力
  平台 (2–3.5 同高) ⟹ 只能說「chirality 方向正確」，無精確預言
"""
import math, os, itertools
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(515)
phi = (1 + 5**0.5) / 2


def norm1(v):
    return v / np.linalg.norm(v)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


ico = set()
for b in [(0, 1, phi), (0, 1, -phi), (0, -1, phi), (0, -1, -phi)]:
    for p in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
        ico.add(tuple(round(b[i], 10) for i in p))
ICO = np.array(sorted(ico), float); ICO /= np.linalg.norm(ICO[0])
dd = np.linalg.norm(ICO[:, None, :] - ICO[None, :, :], axis=2)
ee = np.min(dd[dd > 1e-9])
faces = [c for c in itertools.combinations(range(12), 3)
         if all(abs(dd[i, j] - ee) < 1e-6 for i, j in itertools.combinations(c, 2))]
R_rh = 2*math.sqrt(11+4*math.sqrt(5))/2
th3 = math.acos(math.sqrt(R_rh**2 - (2/math.sqrt(3))**2)/R_rh)
pts = []
for f in faces:
    c = ICO[list(f)].sum(0); c /= np.linalg.norm(c)
    for i in f:
        v = ICO[i]; p = v - (v @ c)*c; p /= np.linalg.norm(p)
        pts.append(math.cos(th3)*c + math.sin(th3)*p)
uniq = []
for p in pts:
    if not any(np.allclose(p, q, atol=1e-9) for q in uniq):
        uniq.append(p)
RH = np.array([norm1(p) for p in uniq])

txt = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
Vt = np.array([norm1([math.cos(math.radians(b))*math.cos(math.radians(a)),
                      math.cos(math.radians(b))*math.sin(math.radians(a)),
                      math.sin(math.radians(b))]) for a, b in txt[:, :2]])
Dt = np.array([[ang(Vt[i], RH[j]) for j in range(60)] for i in range(60)])
RH_al = RH[Dt.argmin(axis=1)]
DS = 2.6722


def slerp(a, b, t):
    c = np.clip(np.dot(a, b), -1, 1); th = math.acos(c)
    if th < 1e-12:
        return a.copy()
    return (math.sin((1-t)*th)*a + math.sin(t*th)*b)/math.sin(th)


def nodes_at(d):
    t = d/DS
    return np.array([norm1(slerp(RH_al[i], Vt[i], t)) for i in range(60)])


m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=np.radians(4.17)/(2*np.sqrt(2*np.log(2)))))


def T_of(V):
    ra = np.degrees(np.arctan2(V[:, 1], V[:, 0])) % 360
    dec = np.degrees(np.arcsin(np.clip(V[:, 2], -1, 1)))
    gal = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)]*1e6


def graph_of(V):
    D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
    np.fill_diagonal(D, 999)
    return [(i, j) for i in range(60) for j in range(i+1, 60) if D[i, j] <= 28.0]


def bfs_col(E):
    adj = {i: set() for i in range(60)}
    for i, j in E:
        adj[i].add(j); adj[j].add(i)
    col = np.full(60, -1, int); col[0] = 0; q = deque([0])
    while q:
        i = q.popleft()
        for j in adj[i]:
            if col[j] < 0:
                col[j] = 1-col[i]; q.append(j)
    return col


grid = np.round(np.arange(1.4, 3.61, 0.1), 2)
out = []
keep = None
for d in grid:
    V = nodes_at(d)
    E = graph_of(V)
    deg = np.zeros(60, int)
    for i, j in E:
        deg[i] += 1; deg[j] += 1
    if len(E) != 120 or set(deg.tolist()) != {4}:
        out.append((d, len(E), np.nan, np.nan, np.nan))
        continue
    T = T_of(V)
    col = bfs_col(E)
    fr = np.array([abs(T[i]-T[j]) for i, j in E if col[i] == col[j]])
    nm = np.array([abs(T[i]-T[j]) for i, j in E if col[i] != col[j]])
    dv = nm.mean() - fr.mean()
    if keep is None:
        keep = (E, T, col)
    null = []
    for _ in range(400):
        Tp = rng.permutation(T)
        f2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] == col[j]])
        n2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] != col[j]])
        null.append(n2.mean()-f2.mean())
    null = np.array(null)
    p = (np.sum(null >= dv)+1)/401
    out.append((d, len(E), dv, p, (dv-null.mean())/null.std()))

print(f"{'δ(°)':>6} | {'E':>4} | {'Δ':>7} | {'p':>7} | {'z':>6}   曲線")
for d, nE, dv, p, z in out:
    if np.isnan(dv):
        print(f"{d:6.2f} | {nE:4d} | 圖非4-正則")
        continue
    bar = "#" * int(max(0, (dv+2)*2.2))
    mark = "  ← δ_struct" if abs(d-DS) < 0.06 else ""
    print(f"{d:6.2f} | {nE:4d} | {dv:+7.2f} | {p:7.4f} | {z:+6.2f}   {bar}{mark}")

valid = [(d, dv, p) for d, nE, dv, p, z in out if not np.isnan(dv)]
dvs = np.array([v[1] for v in valid])
ds = np.array([v[0] for v in valid])
imax = int(np.argmax(dvs))
print(f"\nΔ 最大 @ δ={ds[imax]:.2f}° (Δ={dvs[imax]:+.2f}); δ_struct=2.67° 之 Δ={dvs[np.argmin(np.abs(ds-2.7))]:+.2f}")
print(f"峰值相對平台高度: {dvs[imax]-np.median(dvs):+.2f} μK (median {np.median(dvs):+.2f})")
near = dvs[np.abs(ds-DS) < 0.5]
print(f"δ_struct±0.5 範圍: mean {near.mean():+.2f}, 全網格 max {dvs.max():+.2f}, median {np.median(dvs):+.2f}")

lines = ["# 50 — δ 細網格 [1.4,3.6]/0.1 × 400 null",
         "| δ | E | Δ | p | z |", "|:--|:--|:--|:--|:--|"]
lines += [f"| {d:.2f} | {nE} | " + ("— | — | — |" if np.isnan(dv) else f"{dv:+.2f} | {p:.4f} | {z:+.2f} |")
          for d, nE, dv, p, z in out]
lines += ["", f"Δ 最大 @ {ds[imax]:.2f}° ({dvs[imax]:+.2f}); median {np.median(dvs):+.2f}",
          f"δ_struct±0.5 mean {near.mean():+.2f}"]
with open(os.path.join(DATA, "delta_fine.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/delta_fine.txt")