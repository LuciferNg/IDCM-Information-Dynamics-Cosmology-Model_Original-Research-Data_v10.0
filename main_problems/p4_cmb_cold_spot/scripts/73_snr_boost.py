#!/usr/bin/env python3
"""
73 — SNR 強化：全圖模板匹配 vs 點採樣
========================================
現況: 所有統計量只用 60 節點/120 邊的端點溫度（每條邊 2 點）。
CMB 有 ~5×10⁷ 像素 —— 信息量遠超 60 點。

本 script 實測三條強化路線:
  A. 沿邊連續採樣（每條五邊形邊採 N 點，非只端點）→ 降噪？
  B. 全圖模板匹配（沿邊高斯脊模板 × 全圖）→ 統計力？
  C. 最優加權（用模板自身方差歸一化）

核心問題: 五邊形邊的「低溫差」是
  (i) 端點效應（只在兩端）→ 模板無增益
  (ii) 沿線整體效應 → 模板大幅增益
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(730)
SIGMA = 2.0
NS = 256          # 模板解析度
NT = 24           # 每條邊採樣點數


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


def slerp(a, b, t):
    c = np.clip(np.dot(a, b), -1, 1); th = math.acos(c)
    if th < 1e-12:
        return a.copy()
    return (math.sin((1-t)*th)*a + math.sin(t*th)*b)/math.sin(th)


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
mid = (lens.min()+lens.max())/2
ispent = lens >= mid
print(f"邊 {len(E)}: 五邊形邊 {int(ispent.sum())}, 其他 {int((~ispent).sum())}")

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)
pl, emb = nx.check_planarity(G)
faces, seen = [], set()
for e0, e1 in G.edges():
    for a, b in ((e0, e1), (e1, e0)):
        if (a, b) in seen: continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)): seen.add((f[k], f[(k+1) % len(f)]))
        faces.append(list(f))
pents = [f for f in faces if len(f) == 5]
pent_edges = set()
for f in pents:
    for k in range(5):
        pent_edges.add(tuple(sorted((f[k], f[(k+1) % 5]))))
ispent = np.array([tuple(sorted(e)) in pent_edges for e in E])
print(f"五邊形邊（面定義）{int(ispent.sum())}, 與長筒重合: {np.array_equal(ispent, lens >= mid)}")

gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
PL = {"Commander": "commander.fits", "SMICA": "smica2.fits", "SEVEM": "sevem.fits", "NILC": "nilc.fits"}
wmp = os.path.join(DATA, "external", "wmap_ilc_9yr_v5.fits")


def load_full(path):
    m = hp.read_map(path, field=0, verbose=False)
    ns0 = hp.get_nside(m)
    m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    del m
    sc = 1e3 if 'wmap' in os.path.basename(path).lower() else 1e6
    m_low = hp.ud_grade(m_s, NS)*sc
    del m_s
    return ns0, m_low


# ---------- A. 沿邊採樣 ----------
def edge_samples(vecs_a, vecs_b, n=NT):
    ts = np.linspace(0, 1, n)
    return np.array([slerp(a, b, t) for t in ts for a, b in zip(vecs_a, vecs_b)])


def sample_pts(m_low, vecs):
    ra_ = np.degrees(np.arctan2(vecs[:, 1], vecs[:, 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[:, 2], -1, 1)))
    g = SkyCoord(ra=ra_*u.deg, dec=dec_*u.deg, frame='icrs').galactic
    return m_low[hp.ang2pix(NS, g.l.deg, g.b.deg, lonlat=True)]


# 每條邊的線積分（沿線平均）
def line_means(m_low):
    out = np.zeros(len(E))
    for k, (i, j) in enumerate(E):
        ts = np.linspace(0, 1, NT)
        pts = np.array([slerp(V[i], V[j], t) for t in ts])
        out[k] = sample_pts(m_low, pts).mean()
    return out


# ---------- B. 全圖模板 ----------
def build_template(width_deg=1.5):
    """沿五邊形邊 +1，沿其他邊 −1 的高斯脊模板"""
    npix = hp.nside2npix(NS)
    vec = np.array(hp.pix2vec(NS, np.arange(npix))).T
    f = np.zeros(npix)
    w = math.radians(width_deg)
    for k, (i, j) in enumerate(E):
        ts = np.linspace(0, 1, 20)
        pts = np.array([slerp(V[i], V[j], t) for t in ts])
        # 對每個脊點加高斯
        for p in pts:
            cosd = np.clip(vec @ p, -1, 1)
            dd = np.arccos(cosd)
            g = np.exp(-0.5*(dd/w)**2)
            f += (1.0 if ispent[k] else -1.0)*g/len(pts)
    return f


print("\n建模板中...")
fi = build_template(1.5)
print(f"模板: {len(fi)} 像素, 正值和 {fi[fi>0].sum():.1f}, 負值和 {fi[fi<0].sum():.1f}, "
      f"null 期望 (Σf == 0? {abs(fi.sum())<1e-6})")

rows = []
print(f"\n{'數據':>10} | {'A: 線積分 S7':>13} | {'B: 模板 SNR':>12} | {'C: 點採樣 S7':>12}")
for name, fname in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", fname)
    if not os.path.exists(p):
        continue
    ns0, m_low = load_full(p)
    # C: 端點點採樣（現用）
    Tpts = sample_pts(m_low, V)
    ad = np.array([abs(Tpts[i]-Tpts[j]) for i, j in E])
    s7_point = ad[~ispent].mean() - ad[ispent].mean()
    # A: 沿線平均
    lm = line_means(m_low)
    s7_line = lm[~ispent].mean() - lm[ispent].mean()
    # B: 模板匹配
    snr = float(fi @ m_low / np.sqrt(np.sum(fi**2)))
    rows.append((name, s7_line, snr, s7_point))
    print(f"{name:>10} | {s7_line:+13.2f} | {snr:12.3f} | {s7_point:+12.2f}")
    del m_low

if os.path.exists(wmp):
    ns0, m_low = load_full(wmp)
    Tpts = sample_pts(m_low, V)
    ad = np.array([abs(Tpts[i]-Tpts[j]) for i, j in E])
    s7p = ad[~ispent].mean() - ad[ispent].mean()
    lm = line_means(m_low)
    s7l = lm[~ispent].mean() - lm[ispent].mean()
    snr = float(fi @ m_low / np.sqrt(np.sum(fi**2)))
    rows.append(("WMAP", s7l, snr, s7p))
    print(f"{'WMAP':>10} | {s7l:+13.2f} | {snr:12.3f} | {s7p:+12.2f}")

a = np.array([r[1] for r in rows]); b = np.array([r[2] for r in rows]); c = np.array([r[3] for r in rows])
print(f"\n五數據集:")
print(f"  A 線積分 S7: {a.mean():+.2f} ± {a.std():.2f}")
print(f"  B 模板 SNR : {b.mean():+.2f} ± {b.std():.2f}  (若模板有效應顯著非零)")
print(f"  C 點採樣 S7: {c.mean():+.2f} ± {c.std():.2f}")

lines = ["# 73 — SNR 強化：全圖模板 vs 點採樣",
         f"σ={SIGMA}°, NS={NS}, 每邊 {NT} 點, 模板寬 1.5°",
         "", "| 數據 | A 線積分 S7 | B 模板 SNR | C 點採樣 S7 |", "|:--|:--|:--|:--|"]
lines += [f"| {r[0]} | {r[1]:+.2f} | {r[2]:+.3f} | {r[3]:+.2f} |" for r in rows]
lines += ["", f"A 平均 {a.mean():+.2f}±{a.std():.2f}; B 平均 {b.mean():+.2f}±{b.std():.2f}; C 平均 {c.mean():+.2f}±{c.std():.2f}"]
with open(os.path.join(DATA, "snr_boost.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/snr_boost.txt")