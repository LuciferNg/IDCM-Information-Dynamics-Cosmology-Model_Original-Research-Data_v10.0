#!/usr/bin/env python3
"""
104 — 注入校準：梳狀檢定 vs 節點檢定 之**實測**靈敏度
=========================================================
背景：docs/72 提案曾估「梳狀檢定增益 ≈16.5×」（有效模 16,380 vs 60）。
      該估法只數 ℓ 空間模數，**未扣模板本身之信息量**（信號只有 60 個獨立振幅）⟹ 可能高估。
本檔用注入法實測：對同一批 GRF 加入同一個晶格信號 A·L，比較兩個檢定的 z 隨 A 之斜率。

檢定
  N 節點對比：mean(T at 60 nodes) / SD
  C 梳狀：w(θ) 於 4 個獨立角（26.09/26.17 於 2° 平滑下簡併為 1；故取 26.1、31.68、42.11、42.97）
輸出: data/injection_calibration.txt
"""
import numpy as np, os, math, healpy as hp

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
BASE = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
SMICA = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits")

NSIDE, LMAX, FWHM, MASK_B = 128, 256, 2.0, 10.0
NREAL, SEED = 60, 1041
GRID = np.arange(0.0, 60.0+1e-9, 0.05)
ANGLES = [26.1, 31.6787, 42.1087, 42.9712]
AS = [0.0, 10.0, 20.0, 40.0, 80.0]      # μK（節點中心振幅）

L = []
def P(s=""):
    L.append(s); print(s, flush=True)

d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
              for a, b in zip(ra, dec)])
npix = hp.nside2npix(NSIDE)
pix_vec = np.array(hp.pix2vec(NSIDE, np.arange(npix))).T

# 節點模板 L（60 個 2° 高斯，中心值 1）
sig = math.radians(FWHM)/2.3548
Tpl = np.zeros(npix)
for v in V:
    c = np.clip(pix_vec @ v, -1, 1)
    Tpl += np.exp(-(np.arccos(c)**2)/(2*sig**2))
# 節點像素值（供節點檢定用）
node_pix = hp.ang2pix(NSIDE, np.arccos(V[:, 2]), np.arctan2(V[:, 1], V[:, 0]))

m = np.asarray(hp.ud_grade(hp.read_map(SMICA, field=0), NSIDE, pess=False), dtype=float)
m = hp.smoothing(m, fwhm=np.radians(FWHM))
th, ph = hp.pix2ang(NSIDE, np.arange(npix))
mask = (np.abs(90.0-np.degrees(th)) > MASK_B).astype(float)
cl_sky = hp.anafast(m, lmax=LMAX)
B = hp.gauss_beam(np.radians(FWHM), lmax=LMAX)
cl_null = cl_sky*B**2

_PL = np.polynomial.legendre.legvander(np.cos(np.radians(GRID)), LMAX)
_W = (2*np.arange(LMAX+1)+1)/(4*np.pi)
idx = [int(np.argmin(np.abs(GRID-a))) for a in ANGLES]

def w_of(mp):
    return _PL @ (hp.anafast(mp*mask, lmax=LMAX)*_W)*1e12      # K² → μK²

P("# 104 — 注入校準：兩種檢定之實測靈敏度\n")
P("注入：`T = GRF + A·L`，L = 60 個 2° 高斯（中心值 1）\n")
P("| A (μK) | 節點對比 z | 梳狀 GLS z |")
P("|--:|--:|--:|")

np.random.seed(SEED)
res = {}
# 先算 null（A=0）之分佈
for A in AS:
    zn, zc = [], []
    for r in range(NREAL):
        sim = hp.synfast(cl_null, NSIDE, lmax=LMAX, new=True)
        sim = sim + (A*1e-6)*Tpl        # ★ 地圖單位為 K；A 為 μK ⟹ ×1e-6
        zn.append(sim[node_pix].mean())
        zc.append(w_of(sim)[idx].mean())
    res[A] = (np.array(zn), np.array(zc))
    P(f"| {A:g} | {zn[-1]:.2f}* | {zc[-1]:.2f}* |")

# 以 A=0 之分佈標準化，得 z 對 A 之斜率
mu0n, sd0n = res[0.0][0].mean(), res[0.0][0].std(ddof=1)
mu0c, sd0c = res[0.0][1].mean(), res[0.0][1].std(ddof=1)
P("")
P("## 標準化後（相對 A=0 null）\n")
P("| A (μK) | 節點 z | 梳狀 z | 梳狀／節點 |")
P("|--:|--:|--:|--:|")
sl_n, sl_c = [], []
for A in AS:
    zn = (res[A][0].mean()-mu0n)/sd0n
    zc = (res[A][1].mean()-mu0c)/sd0c
    sl_n.append(zn); sl_c.append(zc)
    P(f"| {A:g} | {zn:+.2f}σ | {zc:+.2f}σ | {(zc/zn if abs(zn)>1e-9 else float('nan')):.2f} |")

# 線性擬合斜率（每 μK）
kn = np.polyfit(AS, sl_n, 1)[0]
kc = np.polyfit(AS, sl_c, 1)[0]
P("")
P("## 判讀\n")
P(f"- 節點檢定斜率 = **{kn:.4f} σ/μK**")
P(f"- 梳狀檢定斜率 = **{kc:.4f} σ/μK**")
P(f"- 靈敏度比（梳狀／節點）= **{kc/kn:.2f}×**")
P("")
P("- 提案時之「16.5×」係**只數 ℓ 模數**、未扣模板信息量 ⟹ 以此處實測為準。")
P("- 觀測 w(θ) 之梳狀 GLS 為 +0.43σ（scripts/103）⟹ 反推 A 之上限 = 0.43/|kc| μK。")
P(f"- 反推：A_lim ≈ **{abs(0.43/kc):.1f} μK**（1σ；95% CL 約 ×2）")

open(os.path.join(DATA, "injection_calibration.txt"), "w").write("\n".join(L)+"\n")
print("\nwrote data/injection_calibration.txt")