import numpy as np, os, math, healpy as hp, sys
from astropy.coordinates import SkyCoord
import astropy.units as u

# 2026-11-06 對賬：把 stdout 落檔，令 docs/50 之數字可回溯
_OUT = []
_orig_print = print
def print(*a, **k):
    _orig_print(*a, **k)
    _OUT.append(" ".join(str(x) for x in a))
BASE = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
D = os.path.join(BASE, "main_problems/p4_cmb_cold_spot/data")
rng = np.random.default_rng(510)
d = np.loadtxt(os.path.join(D, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])


def ang(a, b):
    return math.degrees(math.acos(max(-1, min(1, float(np.dot(a, b))))))


Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
ispent = lens >= (lens.min()+lens.max())/2
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic

sig = np.radians(2.0)/(2*np.sqrt(2*np.log(2)))
p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits")
m = hp.read_map(p, field=0, verbose=False)
ns = hp.get_nside(m)
m = hp.remove_dipole(hp.smoothing(m, sigma=sig))
pix = hp.ang2pix(ns, gal.l.deg, gal.b.deg, lonlat=True)
T = m[pix]*1e6
del m

ad = np.array([abs(T[i]-T[j]) for i, j in E])
per = np.sqrt((ad[ispent].var()+ad[~ispent].var())/2)
s = ad[~ispent].mean()-ad[ispent].mean()

print("=== 全解析度 (nside %d) 單條邊 ===" % ns)
print(f"|dT| 120 條: mean {ad.mean():.1f} +- {ad.std():.1f} uK")
print(f"  五邊形邊 60: mean {ad[ispent].mean():.1f} +- {ad[ispent].std():.1f}")
print(f"  其他邊   60: mean {ad[~ispent].mean():.1f} +- {ad[~ispent].std():.1f}")
print(f"\n信號 = {s:.2f} uK")
print(f"單條邊噪聲 (pooled) = {per:.1f} uK")
print(f"-> 單條邊 SNR = {s/per:.3f}   (信號 = 噪聲的 {100*s/per:.0f}%)")

se = per*np.sqrt(2/60)
print(f"\n60+60 平均: 噪聲 {per:.1f} -> {se:.2f} uK  (x{math.sqrt(30):.1f} 降噪)")
print(f"-> z = {s/se:.2f} sigma")

print("\n=== 5 sigma 需要 ===")
print(f"(a) 信號: {s:.2f} -> {5*se:.2f} uK  (x{5*se/s:.2f})  [物理固定]")
nn = (per/(s/5))**2
print(f"(b) 樣本: 每組 60 -> {nn:.0f} 條  (x{nn/60:.1f})  [圖只有 120 條, 不可能]")

print("\n=== 對照: nside 64 快取 ===")
m64 = np.load(os.path.join(D, "cache_SMICA_n64.npy"))
pix64 = hp.ang2pix(64, gal.l.deg, gal.b.deg, lonlat=True)
T64 = m64[pix64]
ad64 = np.array([abs(T64[i]-T64[j]) for i, j in E])
per64 = np.sqrt((ad64[ispent].var()+ad64[~ispent].var())/2)
s64 = ad64[~ispent].mean()-ad64[ispent].mean()
print(f"  |dT| std {per64:.1f} vs 全解析度 {per:.1f}  (像素化增噪 x{per64/per:.2f})")
print(f"  z = {s64/(per64*np.sqrt(2/60)):.2f} vs 全解析度 {s/se:.2f}")
print(f"  -> nside 64 快取低估 SNR, 只能用於剖面形狀, 不可用於顯著度")

print("\n=== 多重比較代價 ===")
def p2(z): return 2*(1-0.5*(1+math.erf(z/math.sqrt(2))))
z5 = 2.51
print(f"z={z5}: 單次雙尾 p = {p2(z5):.4f}")
print(f"Bonferroni x56    = {min(1,p2(z5)*56):.3f}")

open(os.path.join(D, "snr_accounting.txt"), "w").write("\n".join(_OUT) + "\n")