#!/usr/bin/env python3
"""
89 — P4 預註冊檢驗管線（FROZEN 2026-11-05）
==============================================
⚠️ 本檔為**預註冊凍結管線**。一旦 Simons Observatory DR1 數據落地，
   只准把輸入換成 SO 圖，其餘（節點集、統計量、null、平面、閾值）**一律不得修改**。
   任何修改 = 破壞預註冊，該輪結果作廢。

用法:
    /usr/bin/python3 scripts/89_prereg_pipeline.py <map.fits> [--field 0] [--nside 512]
        [--beam-fwhm DEG] [--mask <mask.fits>]

輸出（stdout + data/prereg_run_<標籤>.txt）:
    S2 / S3 / S7 之觀測值
    GRF null (10^5) 之 mean/SD/z（單項與 2D 聯合）
    手性鏡像 D = S7(原) − S7(鏡像)，平面固定為 **ICRS 赤道面（z → −z）**
    D 之 GRF z

判決規則見 docs/58_preregistration.md §五（寫死，不得事後更改）。
"""
import math, os, sys, hashlib, argparse
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
import networkx as nx
from scipy.stats import chi2

# ---------------- 凍結參數（不得修改）----------------
SIGMA_DEG = 2.0            # 高斯平滑 σ（非 FWHM）
NMC = 100000               # GRF 實現數
THRESH_EDGE_DEG = 28.0     # 邊閾值
RNG_SEED = 890
MIRROR = "ICRS z -> -z"    # 手性鏡像平面（凍結）
# -----------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.dirname(HERE)
DATA = os.path.join(O, "data")


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


# 節點集（正典，凍結）
_d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
_ra, _dec = np.radians(_d[:, 0]), np.radians(_d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
              for a, b in zip(_ra, _dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= THRESH_EDGE_DEG]
_lens = np.array([Dm[i, j] for i, j in E])
ISPENT = _lens >= (_lens.min() + _lens.max())/2
_G = nx.Graph(); _G.add_nodes_from(range(60)); _G.add_edges_from(E)
_pl, _emb = nx.check_planarity(_G)
_faces, _seen = [], set()
for _e0, _e1 in _G.edges():
    for _a, _b in ((_e0, _e1), (_e1, _e0)):
        if (_a, _b) in _seen:
            continue
        _f = _emb.traverse_face(_a, _b)
        for _k in range(len(_f)):
            _seen.add((_f[_k], _f[(_k+1) % len(_f)]))
        _faces.append(list(_f))
PENTS = [f for f in _faces if len(f) == 5]
DIAG = sorted({tuple(sorted((f[k], f[(k+m) % 5]))) for f in PENTS for k in range(5) for m in (2, 3)})
PENT_IDX = np.array(PENTS)
DG_I = np.array([i for i, j in DIAG]); DG_J = np.array([j for i, j in DIAG])
EI = np.array([i for i, j in E]); EJ = np.array([j for i, j in E])


def stats_batch(Tb):
    """Tb: (N, 60) → (N, 3) = [S2, S3, S7]"""
    v = Tb[:, PENT_IDX]
    s2 = -np.abs(v - np.roll(v, -1, axis=2)).mean(axis=(1, 2))
    s3 = -np.abs(Tb[:, DG_I] - Tb[:, DG_J]).mean(1)
    ad = np.abs(Tb[:, EI] - Tb[:, EJ])
    s7 = ad[:, ~ISPENT].mean(1) - ad[:, ISPENT].mean(1)
    return np.stack([s2, s3, s7], axis=1)


def pix_of(Vset):
    ra = np.degrees(np.arctan2(Vset[:, 1], Vset[:, 0])) % 360
    dec = np.degrees(np.arcsin(np.clip(Vset[:, 2], -1, 1)))
    g = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='icrs').galactic
    return hp.ang2pix(NS, g.l.deg, g.b.deg, lonlat=True)


def node_cov(P, cl, lmax):
    n = len(P)
    D = np.array([[ang(P[i], P[j]) for j in range(n)] for i in range(n)])
    np.fill_diagonal(D, 0.0)
    x = np.cos(np.radians(D))
    C = np.zeros((n, n))
    P2 = np.ones_like(x); C += (2*0+1)/(4*math.pi)*cl[0]*P2
    P1 = x;               C += (2*1+1)/(4*math.pi)*cl[1]*P1
    for l in range(2, lmax+1):
        Pl = ((2*l-1)*x*P1 - (l-1)*P2)/l
        C += (2*l+1)/(4*math.pi)*cl[l]*Pl
        P2, P1 = P1, Pl
    return (C + C.T)/2 + np.eye(n)*1e-12


ap = argparse.ArgumentParser()
ap.add_argument("mapfile")
ap.add_argument("--field", type=int, default=0)
ap.add_argument("--nside", type=int, default=512)
ap.add_argument("--beam-fwhm", type=float, default=None,
                help="若圖未平滑至此 FWHM，需額外平滑（與 σ=2° 合成）")
ap.add_argument("--mask", default=None)
ap.add_argument("--label", default=None)
a = ap.parse_args()
NS = a.nside
label = a.label or os.path.basename(a.mapfile).replace(".fits", "")
print(f"[89 FROZEN] map={a.mapfile} field={a.field} nside={NS} σ={SIGMA_DEG}° "
      f"NMC={NMC} mirror={MIRROR}")

m = hp.read_map(a.mapfile, field=a.field, verbose=False)
nin = hp.get_nside(m)
sig = np.radians(SIGMA_DEG)/(2*np.sqrt(2*np.log(2)))
if a.beam_fwhm:
    s_beam = np.radians(a.beam_fwhm)/(2*np.sqrt(2*np.log(2)))
    sig = math.sqrt(sig**2 + s_beam**2)
    print(f"  額外平滑：beam {a.beam_fwhm}° FWHM ⟹ 合成 σ={math.degrees(sig):.4f}°")
if nin != NS:
    m = hp.ud_grade(m, NS)
m = hp.remove_dipole(hp.smoothing(m, sigma=sig))
M = m*1e6
print(f"  map rms = {M.std():.2f} μK")

PIX = pix_of(V)
PIXm = pix_of(V*np.array([1, 1, -1.0]))
T = M[PIX]
valid = np.ones(60, bool) if a.mask is None else None
if a.mask is not None:
    mk = hp.read_map(a.mask, verbose=False)
    if hp.get_nside(mk) != NS:
        mk = hp.ud_grade(mk, NS)
    valid = mk[PIX] > 0.95
    print(f"  mask: 60 節點中 {valid.sum()} 個有效（≥95% 覆蓋）")

obs = stats_batch(T[None, :])[0]
obsm = stats_batch(M[PIXm][None, :])[0]
D_obs = obs - obsm

cl = hp.anafast(M if a.mask is None else M*mk, lmax=3*NS-1)
lmax = len(cl)-1
rng = np.random.default_rng(RNG_SEED)
C = node_cov(V, cl, lmax)
draws = rng.multivariate_normal(np.zeros(60), C, size=NMC)
grf = stats_batch(draws)
print(f"\n觀測: S2 {obs[0]:+.2f} | S3 {obs[1]:+.2f} | S7 {obs[2]:+.2f} μK")
print(f"  GRF null: " + " | ".join(f"S{k+2} {grf[:,k].mean():+.2f}±{grf[:,k].std():.2f}" for k in range(3)))
z = (obs-grf.mean(0))/grf.std(0)
print(f"  z: S2 {z[0]:+.2f} | S3 {z[1]:+.2f} | S7 {z[2]:+.2f}")
C2 = np.cov(grf[:, :2].T); Ci = np.linalg.inv(C2)
dM = float(np.sqrt((obs[:2]-grf.mean(0)[:2]) @ Ci @ (obs[:2]-grf.mean(0)[:2])))
p2 = chi2.sf(dM**2, 2)
z2 = float(np.sqrt(chi2.isf(p2, 1)))
print(f"  2D 聯合 (S2,S3): z = {z2:.2f}σ")

# 手性（鏡像平面凍結：ICRS z -> -z）
P = np.vstack([V, V*np.array([1, 1, -1.0])])
C120 = node_cov(P, cl, lmax)
draws120 = rng.multivariate_normal(np.zeros(120), C120, size=NMC)
D_null = stats_batch(draws120[:, :60]) - stats_batch(draws120[:, 60:])
zD = (D_obs - D_null.mean(0))/D_null.std(0)
Cd = np.cov(D_null[:, :2].T); Cid = np.linalg.inv(Cd)
dMd = float(np.sqrt((D_obs[:2]-D_null[:, :2].mean(0)) @ Cid @ (D_obs[:2]-D_null[:, :2].mean(0))))
pd = chi2.sf(dMd**2, 2)
print(f"\n手性 D (原−鏡像): S2 {D_obs[0]:+.2f} | S3 {D_obs[1]:+.2f} | S7 {D_obs[2]:+.2f} μK")
print(f"  GRF null D: " + " | ".join(f"{D_null[:,k].mean():+.2f}±{D_null[:,k].std():.2f}" for k in range(3)))
print(f"  z(D): S2 {zD[0]:+.2f} | S3 {zD[1]:+.2f} | S7 {zD[2]:+.2f}")
print(f"  2D 聯合: z = {float(np.sqrt(chi2.isf(pd, 1))):.2f}σ")

VERDICT = "TBD"
if z2 >= 3.0:
    VERDICT = "CONFIRM(φ 結構 ≥3σ)"
elif z2 <= 1.0:
    VERDICT = "NULL(φ 結構 ≤1σ)"
print(f"\nP4 PREREG VERDICT: {VERDICT}")

out = os.path.join(DATA, f"prereg_run_{label}.txt")
with open(out, "w") as f:
    f.write(f"# 89 預註冊管線執行: {label}\n")
    f.write(f"map={a.mapfile} nside={NS} sigma={SIGMA_DEG} NMC={NMC} mirror={MIRROR}\n")
    f.write(f"obs S2 {obs[0]:+.3f} S3 {obs[1]:+.3f} S7 {obs[2]:+.3f}\n")
    f.write(f"grf S2 {grf[:,0].mean():+.3f}±{grf[:,0].std():.3f} S3 {grf[:,1].mean():+.3f}±{grf[:,1].std():.3f} "
            f"S7 {grf[:,2].mean():+.3f}±{grf[:,2].std():.3f}\n")
    f.write(f"z {z[0]:+.3f} {z[1]:+.3f} {z[2]:+.3f} | 2D {z2:.3f}\n")
    f.write(f"chirality D {D_obs[0]:+.3f} {D_obs[1]:+.3f} {D_obs[2]:+.3f}\n")
    f.write(f"z(D) {zD[0]:+.3f} {zD[1]:+.3f} {zD[2]:+.3f}\n")
    f.write(f"VERDICT {VERDICT}\n")
print(f"\nwrote {out}")