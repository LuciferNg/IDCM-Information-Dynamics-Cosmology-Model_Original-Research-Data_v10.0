#!/usr/bin/env python3
"""
80 — 可讀性交付：SMICA 全天圖 + RID 網絡疊圖（v2）
=====================================================
v1 問題：CJK 字型缺字、邊線越界、節點過小。
v2：改用 healpy 原生投影函數（projscatter/projplot，自動裁剪至 Mollweide 邊界）
    並全用英文標註。
"""
import math, os
import numpy as np
import healpy as hp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
FIG = os.path.join(os.path.dirname(HERE), "figures")
os.makedirs(FIG, exist_ok=True)
NS = 256
plt.rcParams.update({"figure.dpi": 140, "font.size": 9})


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
ispent = lens >= (lens.min()+lens.max())/2
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
GL, GB = gal.l.deg, gal.b.deg

MAP = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits")
print("reading map ...")
m = hp.read_map(MAP, field=(0, 1, 2), verbose=False)
m = hp.ud_grade(m, NS)
sig = np.radians(4.17)/(2*np.sqrt(2*np.log(2)))
m = hp.smoothing(m, sigma=sig, pol=True)
I = hp.remove_dipole(m[0])*1e6
alms = hp.map2alm_spin([m[1]*1e6, m[2]*1e6], spin=2, lmax=3*NS-1)
Ep = hp.alm2map(alms[0], NS, verbose=False)
Bp = hp.alm2map(alms[1], NS, verbose=False)
Tn = I[hp.ang2pix(NS, GL, GB, lonlat=True)]

print("plotting T map ...")
fig = plt.figure(figsize=(10, 6.2))
hp.mollview(I, fig=fig.number, title="", unit="uK (SMICA, 4.17 deg FWHM)",
            cmap="RdYlBu_r", min=-150, max=150, cbar=True, notext=False)
ax = fig.axes[0]
# 邊：五邊形邊（綠，粗）/ 其他（灰，細）
for k, (i, j) in enumerate(E):
    a, b = V[i], V[j]
    th = math.acos(max(-1, min(1, float(np.dot(a, b)))))
    ts = np.linspace(0, 1, 30)
    pts = [(math.sin((1-t)*th)*a + math.sin(t*th)*b)/math.sin(th) for t in ts]
    P = np.array(pts)
    lon = np.degrees(np.arctan2(P[:, 1], P[:, 0]))
    lat = np.degrees(np.arcsin(np.clip(P[:, 2], -1, 1)))
    # 只保留可在同一半球連續繪製之段
    if np.any(np.abs(np.diff(lon)) > 180):
        continue
    hp.projplot(lon, lat, lonlat=True,
                color="#00d000" if ispent[k] else "0.30",
                lw=1.1 if ispent[k] else 0.5,
                alpha=0.95 if ispent[k] else 0.5, zorder=6)

hp.projscatter(GL, GB, lonlat=True, s=26, c=Tn, cmap="RdYlBu_r",
               vmin=-150, vmax=150, edgecolors="black", linewidths=0.55, zorder=10)
# 冷斑
cs = hp.ang2pix(NS, 209.0, -57.0, lonlat=True)
hp.projscatter([209.0], [-57.0], lonlat=True, s=150, marker="o", facecolors="none",
               edgecolors="magenta", linewidths=1.8, zorder=12)
hp.projtext(209.0 - 42, -57.0 + 26, "Cold Spot\n(209,-57)\n%.0f uK" % I[cs],
            lonlat=True, color="magenta", fontsize=8.5, zorder=13)

from matplotlib.lines import Line2D
fig.axes[0].legend(handles=[
    Line2D([0], [0], color="#00d000", lw=1.6, label="pentagon edges (60, phi-bearing)"),
    Line2D([0], [0], color="0.30", lw=0.8, label="other edges (60)"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor="0.6", markeredgecolor="k",
           markersize=6, label="RID nodes (60)"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor="none", markeredgecolor="magenta",
           markersize=9, markeredgewidth=1.6, label="cold spot (node 0)"),
], loc="lower left", fontsize=7.5, framealpha=0.9)
fig.text(0.5, 0.955, "P4 - Rhombicosidodecahedron network over Planck SMICA (60 nodes / 120 edges)",
         ha="center", fontsize=10.5)
fig.text(0.5, 0.915, "node colour = local temperature; green edges = pentagon edges (diagonal/edge = phi)",
         ha="center", fontsize=8, color="0.3")
plt.savefig(os.path.join(FIG, "p4_smica_network.png"), bbox_inches="tight")
plt.close(fig)

print("plotting E/B panels ...")
fig2 = plt.figure(figsize=(13, 4.6))
for k, (dat, name) in enumerate([
        (I, "T  (rms %.1f uK)" % I.std()),
        (Ep, "E-mode  (rms %.2f uK)" % Ep.std()),
        (Bp, "B-mode  (rms %.2f uK)  [null control]" % Bp.std())]):
    hp.mollview(dat, fig=fig2.number, sub=(1, 3, k+1), title=name, unit="",
                cmap="RdYlBu_r", min=-np.percentile(np.abs(dat), 99),
                max=np.percentile(np.abs(dat), 99), cbar=True, notext=True)
    axp = fig2.axes[2*k]
    tn = dat[hp.ang2pix(NS, GL, GB, lonlat=True)]
    hp.projscatter(GL, GB, lonlat=True, s=14, c=tn, cmap="RdYlBu_r",
                   vmin=-np.percentile(np.abs(dat), 99), vmax=np.percentile(np.abs(dat), 99),
                   edgecolors="black", linewidths=0.3, zorder=10)
fig2.text(0.5, 0.96, "P4 - non-temperature channels: same 60 nodes in T / E / B "
                     "(low-l E amplitude is intrinsically ~100x below T)",
          ha="center", fontsize=9.5)
plt.savefig(os.path.join(FIG, "p4_eb_panels.png"), bbox_inches="tight")
plt.close(fig2)

print("wrote figures/p4_smica_network.png, figures/p4_eb_panels.png")
print("  T rms %.2f uK | E rms %.3f uK | B rms %.3f uK" % (I.std(), Ep.std(), Bp.std()))
print("  node T range: %.1f .. %.1f uK" % (Tn.min(), Tn.max()))