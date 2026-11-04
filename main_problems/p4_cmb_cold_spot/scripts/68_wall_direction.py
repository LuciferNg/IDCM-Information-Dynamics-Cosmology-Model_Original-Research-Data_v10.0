#!/usr/bin/env python3
"""
68 — 域壁方向性：溫度梯度是否垂直於域壁？
=============================================
結構預言（向量形式，與標量統計獨立）:
  若域壁（異色邊）是「等溫線」，則溫度沿壁方向平坦、垂直方向劇變：
      |∂T/∂t|  ≪  |∂T/∂n|        t̂ = 沿邊切向, n̂ = 壁法向（切平面內垂直）

方法: 在每個邊中點取切平面四方向 ±ε（ε=1°），有限差分求方向導數。
對照: 內部點（同色邊中點）不應有此性質。
統計量 S6 = mean(|∂T/∂n| − |∂T/∂t|) over 域壁   （正向預期）
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(680)
SIGMA = 2.0
EPS = 1.0     # 度


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


def nrm1(v):
    return v/np.linalg.norm(v, axis=-1, keepdims=True)


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
adj = {i: set() for i in range(60)}
for i, j in E:
    adj[i].add(j); adj[j].add(i)
col = np.full(60, -1, int); col[0] = 0; q = deque([0])
while q:
    i = q.popleft()
    for j in adj[i]:
        if col[j] < 0:
            col[j] = 1-col[i]; q.append(j)
wall = np.array([col[i] != col[j] for i, j in E])
print(f"邊 120: 域壁 {int(wall.sum())}, 內部 {int((~wall).sum())}")

# ---------- 幾何：中點 + 切平面基 ----------
mids, that, nhat = [], [], []
for i, j in E:
    m = V[i]+V[j]; m /= np.linalg.norm(m)
    t = V[j]-V[i]
    t = t - np.dot(t, m)*m; t /= np.linalg.norm(t)      # 沿邊切向
    n = np.cross(m, t); n /= np.linalg.norm(n)           # 壁法向（切平面內）
    mids.append(m); that.append(t); nhat.append(n)
mids = np.array(mids); that = np.array(that); nhat = np.array(nhat)


def rot_on_sphere(v, t, eps_deg):
    """沿切向 t 從 v 走 eps 度（測地線）"""
    e = math.radians(eps_deg)
    return np.cos(e)*v + np.sin(e)*t


pts = []
for k in range(len(E)):
    for dirn in (that[k], -that[k], nhat[k], -nhat[k]):
        pts.append(rot_on_sphere(mids[k], dirn, EPS))
pts = np.array(pts)


def load_T(path):
    m = hp.read_map(path, field=0, verbose=False)
    ns = hp.get_nside(m)
    sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
    m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    del m
    return ns, m_s, (1e3 if 'wmap' in os.path.basename(path).lower() else 1e6)


def sample(m_s, ns, vecs, scale):
    ra_ = np.degrees(np.arctan2(vecs[:, 1], vecs[:, 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[:, 2], -1, 1)))
    g = SkyCoord(ra=ra_*u.deg, dec=dec_*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(ns, g.l.deg, g.b.deg, lonlat=True)]*scale


PL = {"Commander": "commander.fits", "SMICA": "smica2.fits", "SEVEM": "sevem.fits", "NILC": "nilc.fits"}
Tsets = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Tsets[k] = p
wmp = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
if os.path.exists(wmp):
    Tsets["WMAP"] = wmp

dconv = math.radians(2*EPS)   # 差分分母（弧度）


def s6_of(Tp):
    """Tp = 4*npairs 的採樣值, 順序 [+t, -t, +n, -n]"""
    n = len(E)
    dt_ = (Tp[0::4] - Tp[1::4])/(2*math.radians(EPS))
    dn_ = (Tp[2::4] - Tp[3::4])/(2*math.radians(EPS))
    g = np.abs(dn_) - np.abs(dt_)
    return g[wall].mean(), g[~wall].mean(), g


print(f"\n[A] σ={SIGMA}°, ε={EPS}° — 域壁方向性")
print(f"{'數據':>10} | {'|∂T/∂n|壁':>10} | {'|∂T/∂t|壁':>10} | {'S6(壁)':>8} | {'S6(內部)':>9}  |  p")
rows = []
for name, path in Tsets.items():
    ns, m_s, sc = load_T(path)
    Tp = sample(m_s, ns, pts, sc)
    s6w, s6i, g = s6_of(Tp)
    # null: 打亂採樣值
    nl = []
    for _ in range(500):
        s6w2, _, _ = s6_of(rng.permutation(Tp))
        nl.append(s6w2)
    nl = np.array(nl)
    p = (np.sum(nl >= s6w)+1)/501
    rows.append((name, s6w, s6i, p, (s6w-nl.mean())/nl.std()))
    print(f"{name:>10} | {np.mean(np.abs(g)):10.3f} | {'—':>10} | {s6w:+8.3f} | {s6i:+9.3f}  |  {p:.4f} z={(s6w-nl.mean())/nl.std():+.2f}")
    del m_s

z = np.array([r[4] for r in rows])
print(f"\n五數據集 S6(壁) z 平均 = {z.mean():+.2f} ± {z.std():.2f}")

if "SMICA" in Tsets:
    ns, m_s, sc = load_T(Tsets["SMICA"])
    Tp = sample(m_s, ns, pts, sc)
    s6w, s6i, g = s6_of(Tp)
    n = len(E)
    dt_ = (Tp[0::4]-Tp[1::4])/(2*math.radians(EPS))
    dn_ = (Tp[2::4]-Tp[3::4])/(2*math.radians(EPS))
    print(f"\n[B] SMICA 詳細（單位 μK/rad）")
    print(f"  域壁 (n=88): |∂T/∂t| = {np.abs(dt_[wall]).mean():.2f}, |∂T/∂n| = {np.abs(dn_[wall]).mean():.2f}, "
          f"比 = {np.abs(dn_[wall]).mean()/np.abs(dt_[wall]).mean():.3f}")
    print(f"  內部 (n=32): |∂T/∂t| = {np.abs(dt_[~wall]).mean():.2f}, |∂T/∂n| = {np.abs(dn_[~wall]).mean():.2f}, "
          f"比 = {np.abs(dn_[~wall]).mean()/np.abs(dt_[~wall]).mean():.3f}")
    # 方向一致性: 梯度方向 vs 法向（cos）
    cosang = dn_/np.sqrt(dt_**2+dn_**2+1e-30)
    print(f"  梯度-法向 cos 平均（域壁） = {np.abs(cosang[wall]).mean():.4f} (1 = 完全垂直於壁)")
    print(f"  梯度-法向 cos 平均（內部） = {np.abs(cosang[~wall]).mean():.4f}")
    nl = []
    for _ in range(500):
        s_, _, _ = s6_of(rng.permutation(Tp))
        nl.append(s_)
    nl = np.array(nl)
    print(f"  S6 壁 = {s6w:+.3f}, null {nl.mean():+.3f}±{nl.std():.3f} → p={(np.sum(nl>=s6w)+1)/501:.4f}, "
          f"z={(s6w-nl.mean())/nl.std():+.2f}")

    lines = ["# 68 — 域壁方向性（梯度垂直性）",
             f"σ={SIGMA}°, ε={EPS}°; 域壁 {int(wall.sum())} / 內部 {int((~wall).sum())}",
             "", "| 數據 | S6(壁) | S6(內部) | p | z |", "|:--|:--|:--|:--|:--|"]
    lines += [f"| {r[0]} | {r[1]:+.3f} | {r[2]:+.3f} | {r[3]:.4f} | {r[4]:+.2f} |" for r in rows]
    lines += ["", f"五數據集 z 平均 {z.mean():+.2f}±{z.std():.2f}",
              f"SMICA 域壁: |∂T/∂t| {np.abs(dt_[wall]).mean():.2f}, |∂T/∂n| {np.abs(dn_[wall]).mean():.2f}",
              f"SMICA 內部: |∂T/∂t| {np.abs(dt_[~wall]).mean():.2f}, |∂T/∂n| {np.abs(dn_[~wall]).mean():.2f}",
              f"梯度-法向 |cos|: 域壁 {np.abs(cosang[wall]).mean():.4f}, 內部 {np.abs(cosang[~wall]).mean():.4f}"]
    with open(os.path.join(DATA, "wall_directionality.txt"), "w") as f:
        f.write("\n".join(lines)+"\n")
    print("\nwrote data/wall_directionality.txt")