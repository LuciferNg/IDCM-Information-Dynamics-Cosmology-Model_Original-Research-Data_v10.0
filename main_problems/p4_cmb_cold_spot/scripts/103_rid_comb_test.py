#!/usr/bin/env python3
"""
103 — RID 角度梳狀檢定（docs/72 §「更有力的方法」B 路）
=========================================================
問題：P4 現有統計只讀 60 個節點（有效自由度 ≲ 60）⟹ 宇宙方差硬牆。
本檢定改讀**球面二點函數**在 RID 特徵角之值：
  若晶格以乘性方式調制場  T = T_prim·(1+εL)
  則 w(θ) 應在 RID 距離殼（26.09°、26.17°、31.68°、42.11°、42.97°…）出現梳狀增強。

信息量：每殼配對 ~1.19e9（nside 256）、有效模 ~16,380 vs 60 ⟹ 名義增益 √(16380/60) ≈ 16.5×

管線（obs 與 null **完全同一管線**，故遮罩偏差自動對消）
  ① 讀 SMICA → ud_grade 128 → 額外 2° 平滑
  ② 遮罩 |b| > 10°
  ③ anafast → pseudo-C_ℓ → w(θ)（θ 網格 0.05°，0–60°）
  ④ null：synfast(C_ℓ^obs × B_ℓ²) → 同遮罩 → 同 anafast → 同 w(θ)，N 次
  ⑤ 逐殼 z；以 null 協方差做有向 GLS 聯合
  ⑥ 對照組：5 個隨機角度（非 RID 殼）

輸出: data/rid_comb_test.txt
"""
import numpy as np, os, math, healpy as hp, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
BASE = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
SMICA = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits")

NSIDE = 128
LMAX = 256
FWHM = 2.0          # deg
MASK_B = 10.0       # |b| > 10°
NREAL = 600
SEED = 1031
GRID = np.arange(0.0, 60.0 + 1e-9, 0.05)

L = []
def P(s=""):
    L.append(s); print(s, flush=True)


# ---------- RID 距離殼 ----------
d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
              for a, b in zip(ra, dec)])
Dm = np.degrees(2*np.arcsin(np.clip(np.linalg.norm(V[:, None, :]-V[None, :, :], axis=2)/2, 0, 1)))
iu = np.triu_indices(60, 1)
vals = np.sort(Dm[iu])

# 聚類（容差 0.02°）
shells = []
cur = [vals[0]]
for x in vals[1:]:
    if x - cur[-1] < 0.01:
        cur.append(x)
    else:
        shells.append(cur); cur = [x]
shells.append(cur)
# ★ 只取**短程結構殼**：θ ≤ 45°（>50° 起距離分佈近連續，非結構角）
SHELLS = [(float(np.mean(c)), len(c)) for c in shells
          if len(c) >= 30 and float(np.mean(c)) <= 45.0]
P("# 103 — RID 角度梳狀檢定\n")
P("## RID 距離殼（多重度 ≥ 30 對）\n")
P("| θ (°) | 對數 |")
P("|--:|--:|")
for a, n in SHELLS:
    P(f"| {a:.4f} | {n} |")
P("")

# ---------- 地圖 ----------
m = hp.read_map(SMICA, field=0, verbose=False)
m = np.asarray(hp.ud_grade(m, NSIDE, pess=False), dtype=float)
m = hp.smoothing(m, fwhm=np.radians(FWHM), verbose=False)
npix = len(m)
theta_pix, phi_pix = hp.pix2ang(NSIDE, np.arange(npix))
b = 90.0 - np.degrees(theta_pix)
mask = (np.abs(b) > MASK_B).astype(float)
P(f"地圖：nside {NSIDE}（{npix} 像素）· 額外平滑 {FWHM}° · 遮罩 |b|>{MASK_B}° ⟹ f_sky = {mask.mean():.3f}\n")

# 全天空 C_ℓ（作 null 譜）
cl_sky = hp.anafast(m, lmax=LMAX)
ells = np.arange(LMAX+1)
B = hp.gauss_beam(np.radians(FWHM), lmax=LMAX)
cl_null = cl_sky * B**2


_X = np.cos(np.radians(GRID))
_PL = np.polynomial.legendre.legvander(_X, LMAX)      # (nθ, LMAX+1)
_W = (2*np.arange(LMAX+1)+1)/(4*np.pi)


def wtheta(cl):
    """w(θ) = Σ (2ℓ+1)/(4π) C_ℓ P_ℓ(cosθ)（預表 P_ℓ，快 50×）"""
    return _PL @ (cl * _W) * 1e12        # K² → μK²


def pipeline(mp):
    return wtheta(hp.anafast(mp*mask, lmax=LMAX))


w_obs = pipeline(m)
P("## 觀測 w(θ) 取樣\n")
P("| θ (°) | w(θ) (μK²) |")
P("|--:|--:|")
for a, _ in SHELLS:
    i = int(np.argmin(np.abs(GRID - a)))
    P(f"| {a:.4f} | {w_obs[i]:.4f} |")
P("")

# ---------- null ----------
np.random.seed(SEED)
idx = [int(np.argmin(np.abs(GRID - a))) for a, _ in SHELLS]
ctrl_ang = np.array([5.0, 12.5, 20.0, 35.0, 50.0])
cidx = [int(np.argmin(np.abs(GRID - a))) for a in ctrl_ang]

null_shell = np.zeros((NREAL, len(idx)))
null_ctrl = np.zeros((NREAL, len(cidx)))
for r in range(NREAL):
    sim = hp.synfast(cl_null, NSIDE, lmax=LMAX, new=True, verbose=False)
    ws = pipeline(sim)
    null_shell[r] = ws[idx]
    null_ctrl[r] = ws[cidx]
    if (r+1) % 100 == 0:
        print(f"  null {r+1}/{NREAL}", flush=True)

mu = null_shell.mean(axis=0); sd = null_shell.std(axis=0, ddof=1)
z = (w_obs[idx] - mu) / sd
P("## 逐殼結果\n")
P("| θ (°) | w_obs | null mean | null SD | z |")
P("|--:|--:|--:|--:|--:|")
for k, (a, n) in enumerate(SHELLS):
    P(f"| {a:.4f} | {w_obs[idx[k]]:.4f} | {mu[k]:.4f} | {sd[k]:.4f} | **{z[k]:+.2f}σ** |")
P("")

# 有向 GLS（用 null 協方差，含殼間相關）
C = np.cov(null_shell, rowvar=False)
try:
    Cinv = np.linalg.inv(C)
except np.linalg.LinAlgError:
    Cinv = np.linalg.pinv(C)
    P("⚠️ 協方差奇異 → 用 pinv")
one = np.ones(len(idx))
dvec = w_obs[idx] - mu
z_gls = float((dvec @ Cinv @ one) / math.sqrt(one @ Cinv @ one))
chi2 = float(dvec @ Cinv @ dvec)
from scipy.stats import chi2 as chi2dist
p_chi2 = float(chi2dist.sf(chi2, len(idx)))
P("## 聯合檢定\n")
P("```")
dg = np.sqrt(np.diag(C))
P("殼間相關矩陣（null）：")
for i_ in range(len(C)):
    P("  " + " ".join(f"{C[i_, j_]/dg[i_]/dg[j_]:+.2f}" for j_ in range(len(C))))
P(f"有向 GLS z = {z_gls:+.2f}σ")
P(f"χ² = {chi2:.2f}（dof={len(idx)}）⟹ p = {p_chi2:.4f}")
P("```\n")

# 對照組
mu_c = null_ctrl.mean(axis=0); sd_c = null_ctrl.std(axis=0, ddof=1)
zc = (w_obs[cidx] - mu_c) / sd_c
P("## 對照組（非 RID 角度）\n")
P("| θ (°) | z |")
P("|--:|--:|")
for k, a in enumerate(ctrl_ang):
    P(f"| {a:.1f} | {zc[k]:+.2f}σ |")
P(f"\n對照組 |z| 中位數 = {np.median(np.abs(zc)):.2f}σ（應 ~0.67σ，若顯著偏離則管線有偏）\n")

P("## 判讀\n")
P(f"- 逐殼最大 |z| = **{np.abs(z).max():.2f}σ**（{SHELLS[int(np.argmax(np.abs(z)))][0]:.4f}°）")
P(f"- 有向 GLS 聯合 = **{z_gls:+.2f}σ**；χ² p = {p_chi2:.4f}")
P("- 若 P4 之 1.84σ 節點信號為真（乘性調制），本檢定名義上應見 ≈30σ；見 null ⟹ 該信號大概係噪聲，或晶格非乘性。")

open(os.path.join(DATA, "rid_comb_test.txt"), "w").write("\n".join(L) + "\n")
print("\nwrote data/rid_comb_test.txt")