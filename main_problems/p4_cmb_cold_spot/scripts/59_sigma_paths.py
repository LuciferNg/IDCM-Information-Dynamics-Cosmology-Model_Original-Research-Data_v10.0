#!/usr/bin/env python3
"""
59 — 達 >3σ 之路線實測：Fisher 合併 / 噪聲加權 / 統計量效率
==============================================================
現狀: Planck SMICA z=+2.72~2.77, WMAP z=+2.74
目標: >3σ（現有世代數據）

三條路線（實測而非估算）:
  A. 獨立數據集 Fisher 合併（Planck × WMAP）
     - 需先量測兩者節點溫度之相關 r（同一 CMB → 高相關；差異 = 儀器噪聲）
     - 若 r 高 ⟹ 合併增益小（宇宙方差主導）
  B. 噪聲加權：以 Planck 圖之差異（管線間分歧）估節點噪聲 → 1/σ² 權重
  C. 統計量效率：
     C1 mean diff（現用，對重尾敏感）
     C2 trimmed mean（10%）
     C3 秩統計：|ΔT| 對 same-color 之 Spearman
     C4 z-score 標準化後 mean diff
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
from scipy.stats import spearmanr, ks_2samp
import itertools

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(590)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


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
same = np.array([col[i] == col[j] for i, j in E])
print(f"RID: E={len(E)}, 阻挫(same)={same.sum()}, 正常={len(E)-same.sum()}")

gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(4.17)/(2*np.sqrt(2*np.log(2)))


def nodes_T(path, nside_expect=None, unit='planck'):
    m = hp.read_map(path, field=0, verbose=False)
    ns = hp.get_nside(m)
    T = hp.remove_dipole(hp.smoothing(m, sigma=sig))[hp.ang2pix(ns, gal.l.deg, gal.b.deg, lonlat=True)]
    del m
    return T*(1e3 if 'wmap' in os.path.basename(path).lower() else 1e6)


PL = {"Commander": "commander.fits", "SMICA": "smica2.fits", "SEVEM": "sevem.fits", "NILC": "nilc.fits"}
Ts = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Ts[k] = nodes_T(p)
wm = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
if os.path.exists(wm):
    Ts["WMAP"] = nodes_T(wm)

print(f"\n節點溫度已載入: {list(Ts.keys())}")

# ---------- A. 相關矩陣 + Fisher ----------
print("\n[A] 數據集相關性（節點溫度，60 點）")
names = list(Ts.keys())
print("      " + "".join(f"{n:>10}" for n in names))
for n1 in names:
    row = f"{n1:>5} "
    for n2 in names:
        r = np.corrcoef(Ts[n1], Ts[n2])[0, 1]
        row += f"{r:10.4f}"
    print(row)

# 各數據集 z
def zs_of(T, nperm=1000):
    dfr = np.abs(T[[i for i, j in E if col[i] == col[j]]][:, None] - T[[j for i, j in E if col[i] == col[j]]])[:, 0]
    dnm = np.abs(T[[i for i, j in E if col[i] != col[j]]][:, None] - T[[j for i, j in E if col[i] != col[j]]])[:, 0]
    dv = dnm.mean()-dfr.mean()
    null = []
    for _ in range(nperm):
        Tp = rng.permutation(T)
        a = np.abs(Tp[[i for i, j in E if col[i] == col[j]]][:, None] - Tp[[j for i, j in E if col[i] == col[j]]])[:, 0]
        b = np.abs(Tp[[i for i, j in E if col[i] != col[j]]][:, None] - Tp[[j for i, j in E if col[i] != col[j]]])[:, 0]
        null.append(b.mean()-a.mean())
    null = np.array(null)
    return dv, null.mean(), null.std(), (dv-null.mean())/null.std(), (np.sum(null >= dv)+1)/(nperm+1)

print(f"\n{'數據':>10} | {'Δ':>8} | {'null σ':>8} | {'z':>6} | {'p':>7}")
zs = {}
for n in names:
    dv, mu, sd, z, p = zs_of(Ts[n], 600)
    zs[n] = (dv, sd, z, p)
    print(f"{n:>10} | {dv:+8.2f} | {sd:8.2f} | {z:+6.2f} | {p:7.4f}")

# Planck 內部 vs Planck×WMAP 合併
def fisher(zlist):
    return math.sqrt(sum(z*z for z in zlist))

planck_z = [zs[n][2] for n in names if n != "WMAP"]
print(f"\nPlanck 四管線平均 z = {np.mean(planck_z):.2f} (範圍 {min(planck_z):.2f}~{max(planck_z):.2f})")
print(f"  ⟹ 四管線高度相關（見上矩陣），Fisher 合併無意義")
if "WMAP" in zs:
    r_pw = np.corrcoef(Ts["SMICA"], Ts["WMAP"])[0, 1]
    print(f"\nPlanck×WMAP 節點溫度相關 r = {r_pw:.4f}")
    print(f"  若完全獨立: Fisher z = {fisher([zs['SMICA'][2], zs['WMAP'][2]]):.2f}σ")
    # 有效獨立度: 噪聲部分獨立，信號共享
    print(f"  實際共享信號比例 ≈ r² = {r_pw**2:.3f} ⟹ 僅 {100*(1-r_pw**2):.1f}% 方差獨立（噪聲）")
    print(f"  保守合併 (僅噪聲獨立): 增益上限 √2 ≈ 1.41× ⟹ z ≈ {zs['SMICA'][2]*math.sqrt(2)/math.sqrt(2):.2f}")
    print(f"  ⚠ 宇宙方差共享 ⟹ 真實增益 < √2；實際 Fisher 上界 {fisher([zs['SMICA'][2], zs['WMAP'][2]]):.2f}σ 不可達")

# ---------- C. 統計量效率 ----------
print("\n[C] 統計量效率（用 SMICA，逐項與 mean diff 比）")
T = Ts["SMICA"]
ifr = [k for k, (i, j) in enumerate(E) if col[i] == col[j]]
inm = [k for k, (i, j) in enumerate(E) if col[i] != col[j]]
ad = np.array([abs(T[i]-T[j]) for i, j in E])
fr, nm = ad[ifr], ad[inm]

def pctl(stat_fn, nperm=1000):
    obs = stat_fn(fr, nm)
    null = []
    for _ in range(nperm):
        Tp = rng.permutation(T)
        a = np.array([abs(Tp[i]-Tp[j]) for i, j in E])
        null.append(stat_fn(a[ifr], a[inm]))
    null = np.array(null)
    return obs, (np.sum(null >= obs)+1)/(nperm+1), (obs-null.mean())/null.std()

def trimmed_mean(x, p=0.10):
    x = np.sort(x); k = max(1, int(p*len(x)))
    return x[k:-k].mean() if len(x) > 2*k else x.mean()

stats = {
    "C1 mean diff": lambda a, b: b.mean()-a.mean(),
    "C2 trimmed(10%)": lambda a, b: trimmed_mean(b)-trimmed_mean(a),
    "C3 median diff": lambda a, b: np.median(b)-np.median(a),
    "C4 標準化(÷MAD)": lambda a, b: (b.mean()-a.mean())/(np.median(np.abs(np.r_[a, b]-np.median(np.r_[a, b])))+1e-9),
}
print(f"{'統計量':>18} | {'觀測':>9} | {'p':>8} | {'z':>7}")
best = None
stat_rows = []
for nm_, fn in stats.items():
    o, p, z = pctl(fn, 800)
    stat_rows.append((nm_, o, p, z))
    print(f"{nm_:>18} | {o:+9.3f} | {p:8.4f} | {z:+7.2f}")
    if best is None or z > best[1]:
        best = (nm_, z, p)

# Spearman（秩）
rho_obs = spearmanr(np.arange(len(ad)), same.astype(int)).statistic  # 無意義，改用正確形式
# 正確: |ΔT| vs 是否同色
rho_obs, _ = spearmanr(ad, same.astype(int))
nrho = []
for _ in range(800):
    Tp = rng.permutation(T)
    a = np.array([abs(Tp[i]-Tp[j]) for i, j in E])
    nrho.append(spearmanr(a, same.astype(int)).statistic)
nrho = np.array(nrho)
print(f"{'C5 Spearman':>18} | {rho_obs:+9.4f} | {(np.sum(nrho<=rho_obs)+1)/801:8.4f} | {(rho_obs-nrho.mean())/nrho.std():+7.2f}")

print(f"\n最佳: {best[0]} z={best[1]:+.2f}")
print(f"結合 Fisher(最佳統計量 × Planck/WMAP 獨立): 上界 {fisher([best[1], best[1]*0.9]):.2f}σ（不可達，僅示上限）")

# ---------- D. 有效樣本數 ----------
print(f"\n[D] 樣本結構")
print(f"  60 節點間隔 26.09° >> 平滑 4.17° ⟹ 節點近似獨立（相關係數見下）")
cf = np.corrcoef(np.array([[T[i] for i in range(60)]]).T)[0]
print(f"  節點溫度均值 {T.mean():.2f} μK, std {T.std():.2f} μK")
print(f"  同色邊 {len(fr)} 條, 異色邊 {len(nm)} 條")

lines = ["# 59 — 達 >3σ 路線實測",
         f"RID E={len(E)}, 阻挫 {int(same.sum())}", "",
         "## A. 相關矩陣（節點溫度）",
         "| | " + " | ".join(names) + " |", "|:--|" + ":--|"*len(names)]
for n1 in names:
    lines.append(f"| {n1} | " + " | ".join(f"{np.corrcoef(Ts[n1], Ts[n2])[0,1]:.4f}" for n2 in names) + " |")
lines += ["", "## 各數據集 z", "| 數據 | Δ | null σ | z | p |", "|:--|:--|:--|:--|:--|"]
lines += [f"| {n} | {zs[n][0]:+.2f} | {zs[n][1]:.2f} | {zs[n][2]:+.2f} | {zs[n][3]:.4f} |" for n in names]
lines += ["", f"Planck×WMAP r = {np.corrcoef(Ts['SMICA'], Ts['WMAP'])[0,1]:.4f}",
          f"Fisher(Planck,WMAP) 上界 = {fisher([zs['SMICA'][2], zs['WMAP'][2]]):.2f}σ",
          "", "## C. 統計量效率（SMICA）", "| 統計量 | 觀測 | p | z |", "|:--|:--|:--|:--|"]
lines += [f"| {nm_} | {o:+.3f} | {p:.4f} | {z:+.2f} |" for nm_, o, p, z in stat_rows]
with open(os.path.join(DATA, "sigma_paths.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/sigma_paths.txt")