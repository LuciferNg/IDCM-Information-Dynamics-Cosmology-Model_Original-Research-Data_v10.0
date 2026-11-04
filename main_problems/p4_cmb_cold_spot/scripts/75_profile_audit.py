#!/usr/bin/env python3
"""
75 — 剖面反對稱之審計：是物理信號還是節點編號偽影？
=====================================================
scripts/74b 發現五邊形邊剖面反對稱（t=0.25 +5.3, t=0.75 −8.3），其他邊無。

🔴 危險: 邊方向由 (i, j) with i<j 決定。若節點編號與位置相關，
   則 slerp(V_i, V_j, t) 的 t 有系統偏向 ⟹ 反對稱必為偽影。

本 script 三閘:
  G1  節點編號 vs 位置（dec/ra/galactic b）之相關
  G2  隨機翻轉邊方向 2000 次 → 反對稱是否消失？（若消失 = 偽影）
  G3  幾何 null：隨機 60-邊子集 2000 次 → S8 分佈
"""
import math, os
import numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.stats import pearsonr, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(750)
NS = 64
NT = 24


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


def slerp(a, b, t):
    c = np.clip(np.dot(a, b), -1, 1); th = math.acos(c)
    if th < 1e-12:
        return a.copy()
    return (math.sin((1-t)*th)*a + math.sin(t*th)*b)/math.sin(th)


import healpy as hp

d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
dec_d = d[:, 1]
ra_d = d[:, 0]
V = np.array([[math.cos(math.radians(b))*math.cos(math.radians(a)),
               math.cos(math.radians(b))*math.sin(math.radians(a)),
               math.sin(math.radians(b))] for a, b in zip(ra_d, dec_d)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
ispent = lens >= (lens.min()+lens.max())/2

# ---------- G1 節點編號 vs 位置 ----------
gal = SkyCoord(ra=ra_d*u.deg, dec=dec_d*u.deg, frame='icrs').galactic
idx = np.arange(60)
print("[G1] 節點編號 vs 位置")
for nm, arr in [("dec", dec_d), ("ra", ra_d), ("gal_b", gal.b.deg), ("gal_l", gal.l.deg)]:
    pr = pearsonr(idx, arr); sr = spearmanr(idx, arr)
    flag = "⚠️ 強相關" if abs(pr.statistic) > 0.4 else ("🟡 中度" if abs(pr.statistic) > 0.2 else "✅ 無")
    print(f"  idx vs {nm:6s}: Pearson {pr.statistic:+.3f} (p={pr.pvalue:.4f}), "
          f"Spearman {sr.statistic:+.3f}  {flag}")

# 五邊形邊的兩端節點編號分佈
lo = np.array([i for i, j in E])[ispent]
hi = np.array([j for i, j in E])[ispent]
print(f"  五邊形邊: i 範圍 {lo.min()}–{lo.max()} (mean {lo.mean():.1f}); "
      f"j 範圍 {hi.min()}–{hi.max()} (mean {hi.mean():.1f})")
print(f"  非五邊形邊: i mean {np.array([i for i,j in E])[~ispent].mean():.1f}, "
      f"j mean {np.array([j for i,j in E])[~ispent].mean():.1f}")

# ---------- 載入快取 ----------
caches = {}
for k in ["Commander", "SMICA", "SEVEM", "NILC", "WMAP"]:
    p = os.path.join(DATA, f"cache_{k}_n64.npy")
    if os.path.exists(p) and os.path.getsize(p) > 100000:
        caches[k] = np.load(p)
print(f"\n快取 {len(caches)}: {list(caches.keys())}")

TS = np.linspace(0, 1, NT)


def pix_of(vecs):
    ra_ = np.degrees(np.arctan2(vecs[..., 1], vecs[..., 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[..., 2], -1, 1)))
    g = SkyCoord(ra=np.ravel(ra_)*u.deg, dec=np.ravel(dec_)*u.deg, frame='icrs').galactic
    return hp.ang2pix(NS, g.l.deg, g.b.deg, lonlat=True).reshape(vecs.shape[:-1])


def profile(Euse):
    """回傳 (nE, NT) 的剖面像素索引"""
    pts = np.array([[slerp(V[i], V[j], t) for t in TS] for i, j in Euse])
    return pix_of(pts)


def s8_of(T, pent_mask):
    """T: (nE, NT)。S8 = Δmid−end (五邊) − Δmid−end (其他)"""
    mid = slice(NT//2-2, NT//2+3)
    pm = T[pent_mask].mean(0); om = T[~pent_mask].mean(0)
    dp = pm[mid].mean() - 0.5*(pm[0]+pm[-1])
    do = om[mid].mean() - 0.5*(om[0]+om[-1])
    return dp - do


PP = profile(E)
print(f"\n[G2] 隨機翻轉邊方向（2000 次，五數據集平均）")
s8_base, s8_flip = [], []
for name, m in caches.items():
    T = m[PP]
    s8_base.append(s8_of(T, ispent))
    fl = []
    for _ in range(2000):
        Tf = T.copy()
        sw = rng.random(len(E)) < 0.5
        Tf[sw] = Tf[sw][:, ::-1]
        fl.append(s8_of(Tf, ispent))
    s8_flip.append(np.mean(fl))
    print(f"  {name:>10}: 原始 S8 {s8_base[-1]:+.2f}, 翻轉後平均 {np.mean(fl):+.2f} "
          f"(std {np.std(fl):.2f})")
s8_base = np.array(s8_base); s8_flip = np.array(s8_flip)
print(f"  → 原始 {s8_base.mean():+.2f}±{s8_base.std():.2f}; 翻轉 {s8_flip.mean():+.2f}±{s8_flip.std():.2f}")
if abs(s8_flip.mean()) < 0.3*abs(s8_base.mean()):
    print("  🔴 翻轉後 S8 消失 ⟹ 反對稱係邊方向（節點編號）偽影，不可用")
else:
    print("  🟡 翻轉後仍存 ⟹ 部分為物理")

print(f"\n[G3] 幾何 null：隨機 60-邊子集（2000 次）")
for name, m in list(caches.items())[:2]:
    T = m[PP]
    obs = s8_of(T, ispent)
    nl = []
    for _ in range(2000):
        pm = np.zeros(len(E), bool)
        pm[rng.choice(len(E), 60, replace=False)] = True
        nl.append(s8_of(T, pm))
    nl = np.array(nl)
    z = (obs-nl.mean())/nl.std()
    print(f"  {name:>10}: obs {obs:+.2f}, null {nl.mean():+.2f}±{nl.std():.2f}, z={z:+.2f}, "
          f"p={(np.sum(np.abs(nl-nl.mean())>=abs(obs-nl.mean()))+1)/2001:.4f}")

lines = ["# 75 — 剖面反對稱審計", ""]
lines.append("## G1 節點編號 vs 位置")
for nm, arr in [("dec", dec_d), ("ra", ra_d), ("gal_b", gal.b.deg), ("gal_l", gal.l.deg)]:
    pr = pearsonr(idx, arr)
    lines.append(f"- idx vs {nm}: Pearson {pr.statistic:+.3f} (p={pr.pvalue:.4f})")
lines += ["", "## G2 翻轉測試", f"- 原始 S8 {s8_base.mean():+.2f}±{s8_base.std():.2f}",
          f"- 翻轉後 {s8_flip.mean():+.2f}±{s8_flip.std():.2f}"]
with open(os.path.join(DATA, "profile_audit.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/profile_audit.txt")