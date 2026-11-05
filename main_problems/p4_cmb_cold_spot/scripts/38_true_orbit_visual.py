#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 基於換錯圖之分支
# 本檔用 data/a5_nodes_true.txt = truncated dodecahedron（degree 3 / 90 邊），
# 於 2026-11-05 撤回：IDCM 正典 = Rhombicosidodecahedron（degree 4 / 120 邊）。
# 結果只作歷史，不得引用。見 docs/34_rid_correction.md。
"""
38 — AA6/AA7: 真 orbit 天圖重繪 + 材質版重建（truncated dodecahedron）
======================================================================
AA6: smica_sky_map_true.png + smica_coldspot_zoom_true.png（真 60 節點 / 90 邊 / 阻挫 20）
AA7: truncated_dodeca_color.obj/.mtl + truncated_dodeca_cmbtex.obj/.mtl/.png
"""
import math, os
import numpy as np
import healpy as hp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

nodes = np.loadtxt(os.path.join(DATA, "a5_nodes_true.txt"))
ra, dec = np.radians(nodes[:, 0]), np.radians(nodes[:, 1])
V = np.array([[math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)] for r, d in zip(ra, dec)])


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(D, 999)
E = [(i, j) for i in range(60) for j in range(i + 1, 60) if D[i, j] <= 26.5]

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)
_, emb = nx.check_planarity(G)
faces, seen = [], set()
for u, v in G.edges():
    for a, b in ((u, v), (v, u)):
        if (a, b) in seen: continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)): seen.add((f[k], f[(k + 1) % len(f)]))
        faces.append(f)

# 最優著色（AA1 結果：min frustration 20，冷30/熱30）—— 由 36 重算
from scipy.optimize import milp, LinearConstraint, Bounds
NE = len(E)

def maxcut_fixed(fix):
    n = 60 + NE
    c = np.zeros(n)
    for k, (i, j) in enumerate(E):
        c[60 + k] = 2.0; c[i] -= 1.0; c[j] -= 1.0
    rows, lb, ub = [], [], []
    for k, (i, j) in enumerate(E):
        r = np.zeros(n); r[60+k] = 1; r[i] = -1; r[j] = -1; rows.append(r); lb.append(-1); ub.append(0)
        r2 = np.zeros(n); r2[60+k] = 1; r2[i] = -1; rows.append(r2); lb.append(-np.inf); ub.append(0)
        r3 = np.zeros(n); r3[60+k] = 1; r3[j] = -1; rows.append(r3); lb.append(-np.inf); ub.append(0)
    cons = [LinearConstraint(np.array(rows), lb, ub)]
    if fix is not None:
        nd, val = fix; r = np.zeros(n); r[nd] = 1
        cons.append(LinearConstraint(r.reshape(1, -1), val, val))
    res = milp(c=c, constraints=cons, integrality=np.ones(n), bounds=Bounds(np.zeros(n), np.ones(n)))
    return np.round(res.x[:60]).astype(int)

col = maxcut_fixed((0, 0))
frust = [(i, j) for i, j in E if col[i] == col[j]]
print(f"最優著色: 冷={int((col==0).sum())} 熱={int((col==1).sum())} 阻挫={len(frust)}")

m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
fwhm = np.radians(4.17)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=fwhm / (2 * np.sqrt(2 * np.log(2)))))

# ---- AA6 天圖 ----
lonn = np.degrees(np.arctan2(V[:, 1], V[:, 0]))
latn = np.degrees(np.arcsin(V[:, 2]))
fig = plt.figure(figsize=(16, 8))
hp.mollview(m_s * 1e6, title="SMICA 4.17° + TRUE A5 orbit (60n/90e, 20 frustration edges)",
            unit="μK", fig=fig.number, cbar=True)
for i, j in E:
    p, q = V[i], V[j]
    om = ang(p, q) * math.pi / 180
    t = np.linspace(0, 1, 24)
    sl = np.array([math.sin((1-s)*om)/math.sin(om)*p + math.sin(s*om)/math.sin(om)*q for s in t])
    sl /= np.linalg.norm(sl, axis=1)[:, None]
    hp.projplot(np.degrees(np.arctan2(sl[:, 1], sl[:, 0])), np.degrees(np.arcsin(sl[:, 2])),
                color="red" if (i, j) in frust else "white", lw=0.9, lonlat=True, coord="C")
hp.projscatter(lonn, latn, lonlat=True, coord="C", marker="o", s=18,
               c=["blue" if c == 0 else "orange" for c in col], edgecolors="k", zorder=10)
hp.projscatter([lonn[0]], [latn[0]], lonlat=True, coord="C", marker="*", s=200, c="yellow", edgecolors="k", zorder=11)
plt.savefig(os.path.join(DATA, "smica_sky_map_true.png"), dpi=110, bbox_inches="tight")
plt.close(fig)
print("wrote smica_sky_map_true.png")

# ---- AA7 材質 ----
RA = nodes[:, 0] % 360
uv = np.array([RA / 360.0, (90.0 - nodes[:, 1]) / 180.0]).T

face_color = []
for f in faces:
    c = sum(1 for k in range(len(f)) if col[f[k]] == col[f[(k + 1) % len(f)]])
    face_color.append(1 if c > 0 else 0)

with open(os.path.join(DATA, "truncated_dodeca_color.obj"), "w") as fh:
    fh.write("# truncated dodecahedron — optimal 2-coloring face highlight\nmtllib truncated_dodeca_color.mtl\n")
    for v in V:
        fh.write(f"v {v[0]:.9f} {v[1]:.9f} {v[2]:.9f}\n")
    for k, f in enumerate(faces):
        fh.write("usemtl " + ("frust" if face_color[k] else "clean") + "\n")
        fh.write("f " + " ".join(str(i + 1) for i in f) + "\n")
with open(os.path.join(DATA, "truncated_dodeca_color.mtl"), "w") as fh:
    fh.write("newmtl frust\nKd 0.85 0.25 0.25\n\nnewmtl clean\nKd 0.30 0.55 0.85\n")

# CMB texture (equirectangular)
img = hp.cartview(m_s * 1e6, lonra=[-180, 180], latra=[-90, 90], xsize=1024, ysize=512,
                  return_projected_map=True, title=None)
a = np.asarray(img)
lo_, hi_ = np.percentile(a, 2), np.percentile(a, 98)
a8 = np.clip((a - lo_) / (hi_ - lo_ + 1e-12) * 255, 0, 255).astype(np.uint8)
Image.fromarray(np.stack([a8] * 3, axis=-1), "RGB").save(os.path.join(DATA, "truncated_dodeca_cmbtex.png"))


def uv_to_tex(u, v):
    lon_ = u * 360.0
    lon_ = lon_ - 360 if lon_ >= 180 else lon_
    x = (lon_ + 180) / 360 * 1023
    y = (90 - (90 - v * 180)) / 180 * 511
    return int(round(x)), int(round(y))


with open(os.path.join(DATA, "truncated_dodeca_cmbtex.obj"), "w") as fh:
    fh.write("# truncated dodecahedron — SMICA 4.17deg equirectangular texture\nmtllib truncated_dodeca_cmbtex.mtl\nusemtl cmbtex\n")
    for i, v in enumerate(V):
        fh.write(f"v {v[0]:.9f} {v[1]:.9f} {v[2]:.9f}\n")
        tx, ty = uv_to_tex(uv[i, 0], uv[i, 1])
        fh.write(f"vt {tx/1023.0:.9f} {ty/511.0:.9f}\n")
    for f in faces:
        fh.write("f " + " ".join(f"{j+1}/{j+1}" for j in f) + "\n")
with open(os.path.join(DATA, "truncated_dodeca_cmbtex.mtl"), "w") as fh:
    fh.write("newmtl cmbtex\nKa 1 1 1\nKd 1 1 1\nKs 0 0 0\nmap_Kd truncated_dodeca_cmbtex.png\n")
print("wrote truncated_dodeca_color.* + truncated_dodeca_cmbtex.*")
print(f"面: {len(faces)} (含阻挫面 {sum(face_color)})")