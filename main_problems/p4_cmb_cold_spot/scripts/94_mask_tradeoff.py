#!/usr/bin/env python3
"""
94 — 銀緯遮罩的權衡曲線：清潔度 vs 統計力
==============================================
用戶判斷：「只有一小片垂直於銀河的區域有觀測價值，其他被銀心塵埃阻擋/污染」。

可量化為：|b| 門檻提高 ⟹ 前景污染下降，但節點數下降 ⟹ 統計力下降。
本檔掃描 |b| = 0/10/20/30/40/50/60°，每點量：
  · 天空佔比、保留節點、保留邊（五邊形/其他）
  · 節點處 353 GHz（塵埃）rms ⟹ 污染程度
  · S7 與 GRF null 之 z
  · S7 之 null SD（統計力代理）

輸出: data/mask_tradeoff.txt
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
P14 = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3")
HFI = os.path.join(BASE, "open_problems_fresh/o27_node47_foreground/data")
SIGMA, NS, NMC = 2.0, 512, 20000
rng = np.random.default_rng(940)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
              for a, b in zip(ra, dec)])
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
GB = gal.b.deg
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
ISP = lens >= (lens.min()+lens.max())/2

sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))


def mjy_to_uk(nu_ghz):
    """MJy/sr → μK_CMB（除以 dB/dT at T_cmb）"""
    from scipy.constants import h, k, c
    T = 2.7255
    x = h*nu_ghz*1e9/(k*T)
    B = 2*h*(nu_ghz*1e9)**3/c**2/np.expm1(x)          # W/m²/Hz/sr
    dBdT = B*x/(T*(1-np.exp(-x)))                     # W/m²/Hz/sr/K
    return 1e-20/dBdT*1e6                              # 1 MJy = 1e-20 W/m²/Hz → μK


def load(p, unit="uk"):
    m = hp.read_map(p, field=0, verbose=False)
    if hp.get_nside(m) != NS:
        m = hp.ud_grade(m, NS)
    m = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    if unit == "uk":
        return m*1e6                                   # SMICA 等：K_CMB → μK
    return m*mjy_to_uk(353.0)                          # HFI 353：MJy/sr → μK


print("讀圖…")
CMB = load(os.path.join(P14, "smica2.fits"))
# ⚠️ 353 GHz FITS header TUNIT1 = Kcmb ⟹ 與 SMICA 同單位，直接 ×1e6（勿用 MJy 換算）
DUST = load(os.path.join(HFI, "HFI_SkyMap_353_2048_R3.01_full.fits"), unit="uk")
PIX = hp.ang2pix(NS, gal.l.deg, gal.b.deg, lonlat=True)
TC, TD = CMB[PIX], DUST[PIX]

cl = hp.anafast(CMB, lmax=3*NS-1)
lmax = len(cl)-1


def cov(Vs):
    n = len(Vs)
    if n < 4:
        return None
    D = np.array([[ang(Vs[i], Vs[j]) for j in range(n)] for i in range(n)])
    np.fill_diagonal(D, 0.0)
    x = np.cos(np.radians(D))
    C = np.zeros((n, n))
    P2 = np.ones_like(x); C += (2*0+1)/(4*math.pi)*cl[0]*P2
    P1 = x;               C += (2*1+1)/(4*math.pi)*cl[1]*P1
    for l in range(2, lmax+1):
        Pl = ((2*l-1)*x*P1 - (l-1)*P2)/l
        C += (2*l+1)/(4*math.pi)*cl[l]*Pl
        P2, P1 = P1, Pl
    return (C+C.T)/2 + np.eye(n)*1e-12


def s7_of(T, keep):
    idx = np.where(keep)[0]
    pe = [k for k, (i, j) in enumerate(E) if keep[i] and keep[j] and ISP[k]]
    oe = [k for k, (i, j) in enumerate(E) if keep[i] and keep[j] and not ISP[k]]
    if not pe or not oe:
        return np.nan
    ad = np.array([abs(T[i]-T[j]) for i, j in E])
    return ad[oe].mean() - ad[pe].mean()


print(f"\n{'|b|>':>6} {'天空%':>7} {'節點':>5} {'邊(五/他)':>11} {'|b|均值':>9} {'353GHz rms':>11} "
      f"{'S7':>8} {'null SD':>8} {'z':>6}")
rows = []
for bl in [0, 10, 20, 30, 40, 50, 60]:
    keep = np.abs(GB) > bl
    n = int(keep.sum())
    fsky = (1 - math.sin(math.radians(bl)))
    npe = sum(1 for k, (i, j) in enumerate(E) if keep[i] and keep[j] and ISP[k])
    noe = sum(1 for k, (i, j) in enumerate(E) if keep[i] and keep[j] and not ISP[k])
    if n < 10 or npe < 3 or noe < 3:
        print(f"{bl:>6} {100*fsky:>6.1f}% {n:>5} {npe:>5}/{noe:<5} — 節點不足，跳過")
        continue
    obs = s7_of(TC, keep)
    C = cov(V[keep])
    draws = rng.multivariate_normal(np.zeros(n), C, size=NMC)
    full = np.zeros((NMC, 60)); full[:, np.where(keep)[0]] = draws
    nl = np.array([s7_of(t, keep) for t in full])
    nl = nl[~np.isnan(nl)]
    z = (obs-nl.mean())/nl.std()
    dust_rms = TD[keep].std()
    rows.append((bl, fsky, n, npe, noe, np.abs(GB[keep]).mean(), dust_rms, obs, nl.std(), z))
    print(f"{bl:>6} {100*fsky:>6.1f}% {n:>5} {npe:>5}/{noe:<5} {np.abs(GB[keep]).mean():>8.1f}° "
          f"{dust_rms:>10.1f} {obs:>+8.2f} {nl.std():>8.2f} {z:>+6.2f}")

lines = ["# 94 — 銀緯遮罩權衡", "",
         "| \\|b\\|> | 天空% | 節點 | 邊(五/他) | \\|b\\|均值 | 353GHz rms | S7 | null SD | z |",
         "|:--|--:|--:|:--|--:|--:|--:|--:|--:|"]
for r in rows:
    lines.append(f"| {r[0]}° | {100*r[1]:.1f}% | {r[2]} | {r[3]}/{r[4]} | {r[5]:.1f}° | "
                 f"{r[6]:.1f} | {r[7]:+.2f} | {r[8]:.2f} | {r[9]:+.2f} |")
open(os.path.join(DATA, "mask_tradeoff.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/mask_tradeoff.txt")

# ================= 方向性遮罩 =================
print("\n=== 方向性遮罩（銀河南 / 北 / 單側清潔區）===")
print(f"{'遮罩':>22} {'節點':>5} {'邊(五/他)':>11} {'353rms':>9} {'S7':>8} {'SD':>7} {'z':>6}")
dirrows = []
CASES = [
    ("|b|>20, b>+20（北）", lambda b: (np.abs(b) > 20) & (b > 0)),
    ("|b|>20, b<-20（南）", lambda b: (np.abs(b) > 20) & (b < 0)),
    ("b<-30（南深）", lambda b: b < -30),
    ("b<-40（南極區）", lambda b: b < -40),
    ("b>+40（北極區）", lambda b: b > 40),
    ("|b|>20 且 353 乾淨<10mK", None),
]
for nm, fn in CASES:
    if fn is None:
        keep = (np.abs(GB) > 20) & (np.abs(TD) < 10.0)
    else:
        keep = fn(GB)
    n = int(keep.sum())
    npe = sum(1 for k, (i, j) in enumerate(E) if keep[i] and keep[j] and ISP[k])
    noe = sum(1 for k, (i, j) in enumerate(E) if keep[i] and keep[j] and not ISP[k])
    if n < 8 or npe < 3 or noe < 3:
        print(f"{nm:>22} {n:>5} {npe:>5}/{noe:<5} — 不足，跳過"); continue
    obs = s7_of(TC, keep)
    C = cov(V[keep]); draws = rng.multivariate_normal(np.zeros(n), C, size=NMC)
    full = np.zeros((NMC, 60)); full[:, np.where(keep)[0]] = draws
    nl = np.array([s7_of(t, keep) for t in full]); nl = nl[~np.isnan(nl)]
    z = (obs-nl.mean())/nl.std()
    dr = np.std(TD[keep])
    dirrows.append((nm, n, npe, noe, dr, obs, nl.std(), z))
    print(f"{nm:>22} {n:>5} {npe:>5}/{noe:<5} {dr:>8.0f} {obs:>+8.2f} {nl.std():>7.2f} {z:>+6.2f}")

with open(os.path.join(DATA, "mask_tradeoff.txt"), "a") as f:
    f.write("\n## 方向性遮罩\n\n| 遮罩 | 節點 | 邊(五/他) | 353rms(μK) | S7 | SD | z |\n")
    f.write("|:--|--:|:--|--:|--:|--:|--:|\n")
    for r in dirrows:
        f.write(f"| {r[0]} | {r[1]} | {r[2]}/{r[3]} | {r[4]:.0f} | {r[5]:+.2f} | {r[6]:.2f} | {r[7]:+.2f} |\n")

# 塵埃隨銀緯衰減
npix = hp.nside2npix(NS)
th, ph = hp.pix2ang(NS, np.arange(npix))
g = SkyCoord(ra=np.degrees(ph)*u.deg, dec=(90-np.degrees(th))*u.deg, frame='icrs').galactic
print("\n=== 全天 353 GHz vs 銀緯（用 median 與 p75，避開亮尾巴）===")
print(f"{'|b| 帶':>10} {'天空%':>7} {'median':>10} {'p75':>10} {'rms':>10}")
for lo, hi in [(0, 10), (10, 20), (20, 30), (30, 45), (45, 60), (60, 90)]:
    m = (np.abs(g.b.deg) >= lo) & (np.abs(g.b.deg) < hi)
    v = DUST[m]
    print(f"  {lo:>2}–{hi:<2}° {100*m.mean():>6.1f}% {np.median(v):>10.1f} "
          f"{np.percentile(v, 75):>10.1f} {np.std(v):>10.1f}")