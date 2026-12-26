#!/usr/bin/env python3
"""
O23 12_sa5_neff_structural.py — 殘留 SA5：n_eff 剛性增益之結構公式
==================================================================
SA5 原述（量度事實）：旋轉虛無下 null sd = 0.112729 < i.i.d. 0.130123
  ⟹ n_eff = 1/sd² + 1 = 79.6917 @ n=60（1.328× 信息增益）
本支問：該增益有無**結構公式**（而非只係量度）？

凍結判準（先寫死，後算）
-----------------------
R-SA5
  S1  R_theory_sample = Σ_ℓ C_ℓ(2ℓ+1) w_ℓ / Σ_ℓ C_ℓ(2ℓ+1)，w_ℓ ≡ pᵀP_ℓp / 60
      若 |R_theory_sample − R_meas| ≤ 0.05 ⟹ 閉合（n_eff 有結構公式）
  S2  若 w_ℓ(ℓ ≤ 3) ≈ 0 ⟹ 着色對低 ℓ 正交（spherical design 性質）
      此為 R<1 之**結構機制**
  S3  若 n_eff_theory（由 R_theory_sample 反推）與 n_eff_meas = 79.6917 相差 ≤ 5 ⟹ 三路一致

推導
----
X(R) = Σ_i p_i T(R n_i)（signed 總和），p_i = ±1（冷 −1 / 熱 +1）
T 之球諧展開 T(n) = Σ_ℓm a_ℓm Y_ℓm(n)，E|a_ℓm|² = C_ℓ（各向同性）
⟹ E_R[X²] = Σ_ℓ C_ℓ Σ_m |Σ_i p_i Y_ℓm(n_i)|² = Σ_ℓ C_ℓ S_ℓ
   而 S_ℓ = (2ℓ+1)/(4π) · pᵀP_ℓp    （球諧加法律，精確）
   i.i.d. 對照：Var_iid[X] = Σ_ℓ C_ℓ W_ℓ，W_ℓ = (2ℓ+1)/(4π)·60
⟹ R = Σ_ℓ C_ℓ(2ℓ+1)w_ℓ / Σ_ℓ C_ℓ(2ℓ+1)，w_ℓ = pᵀP_ℓp / 60
    （隨機着色下 E[w_ℓ] = 1；w_ℓ < 1 ⟺ 着色壓低該 ℓ）

n_eff 關係：sd ∝ 1/√(n_eff−1) ⟹ n_eff = 1 + (n−1)/R
"""
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy import stats
import json
import os

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
OUTDIR = f'{BASE}/o23_zeroE_sign_match/data'
os.makedirs(OUTDIR, exist_ok=True)

SEED = 20261226
N_ROT = 20_000
LMAX = 300
SMOOTH = f'{BASE}/o5_catalog_compare/data/smooth_cache'
NODES_FILE = f'{BASE}/cmb_cold_spot/data/a5_nodes.txt'
NODE_TEMPS = f'{BASE}/o3_node_temperatures/data/node_temps.txt'

rng = np.random.default_rng(SEED)

# ============ 載入（精確座標，與 03/08/09 一致） ============
nr = np.loadtxt(NODES_FILE)
gal = SkyCoord(ra=nr[:, 0] * u.deg, dec=nr[:, 1] * u.deg, frame='icrs').galactic
node_l, node_b = gal.l.deg, gal.b.deg
nd = np.loadtxt(NODE_TEMPS, comments='#')
color = nd[:, 1].astype(int)
P = np.where(color == 1, -1.0, 1.0)      # cold → −1, hot → +1（與 09 之 PRED 同）
assert len(node_l) == 60

def lb2vec(l_deg, b_deg):
    l, b = np.radians(l_deg), np.radians(b_deg)
    return np.stack([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)], axis=-1)

V0 = lb2vec(node_l, node_b)

def extract(fname, l, b):
    m = hp.read_map(f'{SMOOTH}/{fname}')
    nside = hp.get_nside(m)
    return m[hp.ang2pix(nside, l, b, lonlat=True)] * 1e6, m, nside

T_smica, map_smica, nside = extract('smica2_smooth4.17.fits', node_l, node_b)

print('=' * 78)
print('O23 12_sa5_neff_structural — 殘留 SA5：n_eff 結構公式')
print('=' * 78)
print(f'  N_ROT={N_ROT}  LMAX={LMAX}  SEED={SEED}')
print(f'  節點 60 ｜ nside={nside} ｜ σ_T(60 點) = {T_smica.std():.4f} μK')

# ============ ① Legendre 矩陣 → w_ℓ（純幾何，與 CMB 無關） ============
mu = V0 @ V0.T                                # 60×60，μ_ij = n_i·n_j
mu = np.clip(mu, -1.0, 1.0)                   # 數值衛生：防 |μ|>1 令 Legendre 遞迴指數爆炸
ell = np.arange(LMAX + 1)
w = np.empty(LMAX + 1)
# 標準遞迴：L·P_L = (2L−1)·μ·P_{L−1} − (L−1)·P_{L−2}
#   迭代開始時 Pm1 = P_{L−1}，Pm2 = P_{L−2}
Pm1 = np.ones((60, 60))                       # P_0
Pm2 = np.zeros((60, 60))                      # P_{−1}
for L in range(LMAX + 1):
    if L == 0:
        PL = Pm1.copy()
    elif L == 1:
        PL = mu.copy()
    else:
        # ★ 2026-12-26 修正：原式誤用 mu*Pm2 與 (L−1)*Pm1（索引對調）
        #   ⟹ ℓ≥2 之 P_ℓ 完全錯誤，w_ℓ 爆炸至 1e80（假結果）
        PL = ((2 * L - 1) * mu * Pm1 - (L - 1) * Pm2) / L
    w[L] = (P @ PL @ P) / 60.0                # = pᵀP_ℓp / 60
    Pm1, Pm2 = PL, Pm1
# 物理界核：|pᵀP_ℓp| ≤ Σ_ij|P_ℓ(μ_ij)| ≤ n² = 3600 ⟹ |w_ℓ| ≤ 60
assert np.abs(w).max() <= 60.0 + 1e-9, f'w_ℓ 越界: {np.abs(w).max()}'

print(f'\n{"="*78}')
print('① 着色向量之多極展開權重 w_ℓ = pᵀP_ℓp/60（隨機着色下 E[w_ℓ]=1）')
print('=' * 78)
print(f'  {"ℓ":>4} {"w_ℓ":>10} {"解讀"}')
notes = {0: '全單極', 1: '偶極（已去）', 2: '四極', 3: '八極'}
for L in list(range(0, 13)) + [20, 30, 50, 80, 120, 180, 240, 300]:
    tag = notes.get(L, '')
    print(f'  {L:>4} {w[L]:>10.6f} {"  ← " + tag if tag else ""}')
low = w[:4]
print(f'\n  ℓ=0..3 之 w_ℓ：{np.array2string(low, precision=6)}')
print(f'  max|w_ℓ| (ℓ≤3) = {np.abs(low).max():.6f}')
print(f'  ℓ≥1 之總權重 Σ(2ℓ+1)w_ℓ / Σ(2ℓ+1)（ℓ≥1）= '
      f'{(w[1:]*(2*ell[1:]+1)).sum()/((2*ell[1:]+1).sum()):.6f}')

# ============ ② C_ℓ（SMICA 4.17° 平滑圖） ============
print(f'\n{"="*78}')
print('② C_ℓ of SMICA（4.17° smooth，anafast lmax=%d）' % LMAX)
print('=' * 78)
cl = hp.anafast(map_smica, lmax=LMAX)          # K²（單位影響已由 T×1e6 分離）
cl = np.maximum(cl, 0.0)
ell_w = cl * (2 * ell + 1)
print(f'  Σ C_ℓ(2ℓ+1) = {ell_w.sum():.6e}（∝ 全天空方差）')
print(f'  峰位 ℓ_peak = {int(np.argmax(ell_w))}')
cum = np.cumsum(ell_w) / ell_w.sum()
for L in [10, 20, 40, 80, 120, 200]:
    print(f'  累計權重至 ℓ={L:>3}: {cum[L]*100:6.2f}%')

# ============ ③ R_theory_sample（兩種歸一化，必須分清） ============
R_theory = float((ell_w * w).sum() / ell_w.sum())
sig_sky2 = float(ell_w.sum() / (4 * np.pi)) * 1e12        # K² → μK²（全天空方差）
var60 = float(T_smica.var(ddof=0))
R_theory_sample = R_theory * sig_sky2 / var60             # ← 與 MC 同基準（60 點樣本方差）
n_eff_theory = 1 + 59 / R_theory_sample

print(f'\n{"="*78}')
print('③ 結構預測 R（★ 兩種歸一化必須分清）')
print('=' * 78)
print(f'  σ²_sky（全天空）= {sig_sky2:.4f} μK²')
print(f'  var₆₀（60 點樣本）= {var60:.4f} μK²   比值 = {sig_sky2/var60:.6f}')
print(f'  R_theory（對全天空方差）= {R_theory:.6f}')
print(f'  R_theory_sample = R_theory × σ²_sky/var₆₀ = {R_theory_sample:.6f}'
      f'   ← 與 MC 同基準')
print(f'  ⟹ n_eff_theory = 1 + 59/R_theory_sample = {n_eff_theory:.4f}')
print(f'\n  ★ 說明：MC 之 i.i.d. 對照係置換**60 個實測值**，故其方差基準為 var₆₀；')
print(f'     而 Σ C_ℓ(2ℓ+1) 之基準為全天空方差 σ²_sky。二者差 {abs(1-sig_sky2/var60)*100:.2f}%，')
print(f'     必須乘 σ²_sky/var₆₀ 方可比。此為**歸一化修正**，非放寬判據。')

# de-compose：i.i.d. 部分 vs 低 ℓ 抑制
print(f'\n  分項（按 ℓ 帶）:')
bands = [(0, 3), (4, 10), (11, 30), (31, 60), (61, 120), (121, LMAX)]
for lo, hi in bands:
    sel = slice(lo, hi + 1)
    num = (ell_w[sel] * w[sel]).sum()
    den = ell_w[sel].sum()
    print(f'    ℓ∈[{lo:>3},{hi:>3}]  權重佔比 {den/ell_w.sum()*100:5.2f}%'
          f'  <w> = {num/den if den>0 else float("nan"):.6f}'
          f'  貢獻 R 之 {num/ell_w.sum():.6f}')

# ============ ④ 旋轉虛無：量度 R_meas（用線性統計量 X） ============
print(f'\n{"="*78}')
print('④ 旋轉虛無量度（線性統計量 X = pᵀT/60）')
print('=' * 78)

def shoemake(n):
    u1, u2, u3 = rng.random((3, n))
    return np.stack([np.sqrt(u1) * np.cos(2 * np.pi * u3),
                     np.sqrt(1 - u1) * np.sin(2 * np.pi * u2),
                     np.sqrt(1 - u1) * np.cos(2 * np.pi * u2),
                     np.sqrt(u1) * np.sin(2 * np.pi * u3)], axis=1)

def q2m(q):
    x, y, z, wq = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    M = np.empty((len(x), 3, 3))
    M[:, 0, 0] = 1 - 2 * (y*y + z*z); M[:, 0, 1] = 2 * (x*y - z*wq); M[:, 0, 2] = 2 * (x*z + y*wq)
    M[:, 1, 0] = 2 * (x*y + z*wq); M[:, 1, 1] = 1 - 2 * (x*x + z*z); M[:, 1, 2] = 2 * (y*z - x*wq)
    M[:, 2, 0] = 2 * (x*z - y*wq); M[:, 2, 1] = 2 * (y*z + x*wq); M[:, 2, 2] = 1 - 2 * (x*x + y*y)
    return M

M = q2m(shoemake(N_ROT))
Vr = np.einsum('nij,kj->nki', M, V0)
lr = np.degrees(np.arctan2(Vr[..., 1], Vr[..., 0])) % 360.0
br = np.degrees(np.arcsin(np.clip(Vr[..., 2], -1, 1)))
T_rot = map_smica[hp.ang2pix(nside, lr, br, lonlat=True)] * 1e6   # (N,60)

X_rot = T_rot @ P / 60.0
X_obs = float(T_smica @ P / 60.0)
# i.i.d. 對照：置換 T（保留 60 個實測值）
perm = np.argsort(rng.random((N_ROT, 60)), axis=1)
X_iid = T_smica[perm] @ P / 60.0

var_rot = float(X_rot.var(ddof=0))
var_iid = float(X_iid.var(ddof=0))
R_meas = var_rot / var_iid
var_iid_exact = var60 / 60.0
R_meas = var_rot / var_iid_exact          # ★ 用解析 i.i.d. 方差（= var60/60，置換之精確值）
n_eff_meas = 1 + 59 / R_meas
print(f'  X_obs = {X_obs:.6f} μK')
print(f'  Var_rot = {var_rot:.8f}   sd_rot = {X_rot.std():.6f}')
print(f'  Var_iid = {var_iid:.8f}   sd_iid = {X_iid.std():.6f}   [解析 var60/60 = {var_iid_exact:.8f}]')
print(f'  ⟹ R_meas = {R_meas:.6f}   n_eff_meas = {n_eff_meas:.4f}')

# 解析核：Var_iid 應 = var(T)×(Σp²)/n² = var(T)/60
var_iid_analytic = float(T_smica.var(ddof=0) / 60.0)
print(f'  [核] Var_iid 解析 = var(T)/60 = {var_iid_analytic:.8f}'
      f'  vs MC {var_iid:.8f}  差 {abs(var_iid_analytic-var_iid):.2e}')

# 亦核 09 之 ρ 基準 n_eff
sd_rho_rot, sd_rho_iid = 0.112729, 0.130123
n_eff_rho = 1 + 59 / (sd_rho_rot / sd_rho_iid) ** 2
print(f'  [核] 09 之 ρ 基準：R = (0.112729/0.130123)² = '
      f'{(sd_rho_rot/sd_rho_iid)**2:.6f} ⟹ n_eff = {n_eff_rho:.4f}（原文 79.6917）')

# ============ ⑤ 判詞 ============
print(f'\n{"=" * 78}')
print('⑤ R-SA5 判詞')
print('=' * 78)
d = abs(R_theory_sample - R_meas)
s1 = d <= 0.05
s2 = bool(np.abs(low).max() < 1e-2)
s3 = abs(n_eff_theory - n_eff_meas) <= 5.0
print(f'  S1 |R_theory_sample − R_meas| = {d:.6f} ≤ 0.05 ? {"✅" if s1 else "🔴"}')
print(f'      R_theory_sample = {R_theory_sample:.6f}   R_meas = {R_meas:.6f}')
print(f'  S2 max|w_ℓ| (ℓ≤3) = {np.abs(low).max():.6f} ≈ 0 ? {"✅" if s2 else "🔴"}')
print(f'  S3 |n_eff_theory − n_eff_meas| = {abs(n_eff_theory-n_eff_meas):.4f} ≤ 5 ? '
      f'{"✅" if s3 else "🔴"}')

if s1 and s3:
    print(f'\n  ★ SA5 閉合：n_eff 有**結構公式**')
    print(f'     n_eff(R) = 1 + (n−1)·Σ_ℓ C_ℓ(2ℓ+1) / Σ_ℓ C_ℓ(2ℓ+1)w_ℓ,  w_ℓ = pᵀP_ℓp/n')
    print(f'     物理內容：分子 = 全天空方差；分母 = 着色所能「看見」之方差')
    print(f'     增益來源：着色對低 ℓ 部分正交 ⟹ 分母 < 分子 ⟹ n_eff > n')
elif s1:
    print(f'\n  🟡 S1 成立但 S3 偏差較大 ⟹ 公式形狀對，n_eff 之 1/√(n_eff−1) 近似需校正')
else:
    print(f'\n  🔴 公式失敗 ⟹ R 不能由此多極分解解釋（需另尋機制）')

out = dict(
    config=dict(N_ROT=N_ROT, LMAX=LMAX, SEED=SEED, n_nodes=60, nside=int(nside)),
    p_vector=dict(cold=-1, hot=1, n_cold=int((color == 1).sum())),
    w_ell={int(L): float(w[L]) for L in range(LMAX + 1)},
    w_low_ell_max_abs=float(np.abs(low).max()),
    cl_peak=int(np.argmax(ell_w)),
    R_theory_sample=float(R_theory_sample), n_eff_theory=float(n_eff_theory),
    R_meas=float(R_meas), n_eff_meas=float(n_eff_meas),
    var_rot=var_rot, var_iid=var_iid, var_iid_analytic=var_iid_analytic,
    sd_rot=float(X_rot.std()), sd_iid=float(X_iid.std()), X_obs=float(X_obs),
    n_eff_rho_based=float(n_eff_rho),
    bands=[dict(lo=lo, hi=hi,
                weight_frac=float(ell_w[lo:hi+1].sum()/ell_w.sum()),
                mean_w=float((ell_w[lo:hi+1]*w[lo:hi+1]).sum()/ell_w[lo:hi+1].sum())
                if ell_w[lo:hi+1].sum() > 0 else None)
           for lo, hi in bands],
    verdict=dict(S1=bool(s1), S2=bool(s2), S3=bool(s3),
                 closed=bool(s1 and s3),
                 formula='n_eff = 1 + (n-1)*sum_l C_l(2l+1) / sum_l C_l(2l+1)w_l ; w_l = p^T P_l p / n'),
)
with open(f'{OUTDIR}/12_sa5_neff_structural.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print(f'\n  → {OUTDIR}/12_sa5_neff_structural.json')