#!/usr/bin/env python3
"""
54 — 全圖最大似然：RID 冷/熱分區之全天空 Voronoi 檢驗
=======================================================
先前所有統計只用 60 個節點採樣（n=60，統計力低）。
本 script 改用**全天空像素**：每個像素歸屬最近 RID 節點 → 繼承該節點之冷/熱色 →
比較「冷區」與「熱區」之全圖平均溫度。

統計量: Δ_full = mean(T | 熱區) − mean(T | 冷區)   [μK]
Null A: 打亂 60 節點顏色（保持 30/30 分佈 + 圖結構）1000 次
Null B: 打亂節點溫度（保留顏色）— 間接以 60 節點置換近似

像素解析度: nside=64（~0.9°），配合 4.17° 平滑 → 有效獨立像元 ~10³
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
rng = np.random.default_rng(8888)
NS = 64


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(D, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if D[i, j] <= 28.0]
adj = {i: set() for i in range(60)}
for i, j in E:
    adj[i].add(j); adj[j].add(i)
col = np.full(60, -1, int); col[0] = 0; q = deque([0])
while q:
    i = q.popleft()
    for j in adj[i]:
        if col[j] < 0:
            col[j] = 1-col[i]; q.append(j)
print(f"RID: E={len(E)}, 阻挫={sum(1 for i,j in E if col[i]==col[j])}, 冷{int((col==0).sum())}/熱{int((col==1).sum())}")

# 像素 → 最近節點
pixvec = np.array(hp.pix2vec(NS, np.arange(hp.nside2npix(NS)))).T
owner = np.argmax(pixvec @ V.T, axis=1)      # (npix,)
print(f"nside={NS}: {len(owner)} 像素 → 60 節點; 每區像素數 min/median/max = "
      f"{np.bincount(owner, minlength=60).min()}/{int(np.median(np.bincount(owner, minlength=60)))}/"
      f"{np.bincount(owner, minlength=60).max()}")

MAPS = {
    "Commander": os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/commander.fits"),
    "SMICA": os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits"),
    "SEVEM": os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/sevem.fits"),
    "NILC": os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/nilc.fits"),
}
MASK = os.path.join(BASE, "open_problems_fresh/o27_node47_foreground/data/COM_Mask_CMB-common-Mask-Int_2048_R3.00.fits")
mk = hp.read_map(MASK, verbose=False) if os.path.exists(MASK) else None


def analyse(name, path):
    m = hp.read_map(path, field=0, verbose=False)
    sig = np.radians(4.17)/(2*np.sqrt(2*np.log(2)))
    ms = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    del m
    m64 = hp.ud_grade(ms, NS)
    del ms
    T = m64 * 1e6
    # 全天空
    cold = T[col[owner] == 0]; hot = T[col[owner] == 1]
    obs = hot.mean() - cold.mean()
    # null A: 打亂顏色
    nullA = []
    for _ in range(1000):
        cp = rng.permutation(col)
        nullA.append(T[cp[owner] == 1].mean() - T[cp[owner] == 0].mean())
    nullA = np.array(nullA)
    # mask 版
    res = dict(name=name, obs=obs, cold=cold.mean(), hot=hot.mean(),
               pA=(np.sum(nullA >= obs)+1)/1001, zA=(obs-nullA.mean())/nullA.std())
    if mk is not None:
        mk64 = hp.ud_grade(mk, NS)
        good = mk64 > 0.9
        cold_g = T[(col[owner] == 0) & good]; hot_g = T[(col[owner] == 1) & good]
        obs_g = hot_g.mean() - cold_g.mean()
        res.update(obs_g=obs_g, fsky=good.mean(), ngood=int(good.sum()))
    return res


rows = []
print(f"\n{'地圖':>10} | {'冷區':>8} | {'熱區':>8} | {'Δ_full':>8} | {'p(顏色null)':>11} | {'z':>6} | {'Δ(mask版)':>10} | fsky")
for name, path in MAPS.items():
    if not os.path.exists(path):
        print(f"{name:>10} | 缺失")
        continue
    r = analyse(name, path)
    rows.append(r)
    print(f"{r['name']:>10} | {r['cold']:8.2f} | {r['hot']:8.2f} | {r['obs']:+8.2f} | {r['pA']:11.4f} | "
          f"{r['zA']:+6.2f} | {r.get('obs_g', float('nan')):+10.2f} | {r.get('fsky', float('nan')):.3f}")

if rows:
    ob = np.array([r['obs'] for r in rows]); og = np.array([r.get('obs_g', np.nan) for r in rows])
    pa = np.array([r['pA'] for r in rows])
    print(f"\nΔ_full: mean {ob.mean():+.2f} ± {ob.std():.2f} (range {ob.min():+.2f}..{ob.max():+.2f})")
    print(f"Δ(mask): mean {np.nanmean(og):+.2f} (range {np.nanmin(og):+.2f}..{np.nanmax(og):+.2f})")
    print(f"p 全部 <0.05: {bool((pa<0.05).all())}; 全部 <0.01: {bool((pa<0.01).all())}; 符號全正: {bool((ob>0).all())}")
    print(f"有效獨立樣本估計: 冷區像素 {int((col[owner]==0).sum())}, 熱區 {int((col[owner]==1).sum())}, "
          f"但 4.17° 平滑 → 相關長度 ~4° ⟹ 獨立像元 ~{(180/4.17)**2*4:.0f}")

lines = ["# 54 — 全圖 Voronoi 冷/熱分區檢驗（nside 64）",
         f"RID: E={len(E)}, 阻挫={sum(1 for i,j in E if col[i]==col[j])}, 冷{int((col==0).sum())}/熱{int((col==1).sum())}",
         "", "| 地圖 | 冷區 μK | 熱區 μK | Δ_full | p(顏色null) | z | Δ(mask版) |",
         "|:--|:--|:--|:--|:--|:--|:--|"]
lines += [f"| {r['name']} | {r['cold']:.2f} | {r['hot']:.2f} | {r['obs']:+.2f} | {r['pA']:.4f} | {r['zA']:+.2f} | "
          f"{r.get('obs_g', float('nan')):+.2f} |" for r in rows]
if rows:
    lines += ["", f"Δ_full mean {ob.mean():+.2f}±{ob.std():.2f}; mask 版 {np.nanmean(og):+.2f}; "
                  f"p 全 <0.05 = {bool((pa<0.05).all())}"]
with open(os.path.join(DATA, "full_sky_voronoi.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/full_sky_voronoi.txt")