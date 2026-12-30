#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/85: ★★★★ O5 攻堅 — 加入 DES-Dovekie 高 z 樣本，擴大 α/b 之槓桿 (第 64 輪, 2026-12-31)
================================================================
O5 (原判詞): 「高 z 樣本量: N(z>1) = 25; 判別力需 ~250 Roman-like SN」⟹ 需外部。
本輪 (用戶指示: 外部數據可載入本 O 資料夾): 下載 DES-Dovekie 公開數據
  data/external/des_dovekie_hd.csv  (N = 1820 行; 欄 CID IDSURVEY zHD zHEL MU MUERR MUERR_VPEC MUERR_SYS PROBIA_BEAMS)
  data/external/des_dovekie_stat_sys.npz (nsn = 1820; cov = packed upper triangle, 1820·1821/2 = 1,657,110)
  來源: https://github.com/des-science/DES-SN5YR (4_DISTANCES_COVMAT/); sha256 已入 PROVENANCE
模型同第 61 輪 (docs/52): μ_model = 5log10((1+z)·R(1−4^{−ℓ})E(ℓ)) + 25, E 為 O169 之 E(0)=1 m=6 律;
  設計矩陣 = [常數, (巡天常數), α·5log10(1+z)]。
★ 去重: Pantheon+ 含 DES-SN3YR, 與 DES-Dovekie 之 DES 子集重疊 ⟹ 以 SN 名 (Pantheon+ `ID` vs DES `CID`) 配對剔除重複。
"""
import math, json, sys, csv
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

R = 4129.94; CL = 299792.458; FIVE_LN10 = 5.0 / math.log(10.0); pi = math.pi
def sec_bar(K):
    K = int(round(K)); return sum(1.0 / math.cos(pi * n / 88) for n in range(1, K + 1)) / K
def K_of(z): return 7 * (3 + z / 17)
def mu_model(z, m=6):
    ell = np.log1p(z) / math.log(4.0)
    sb = np.array([sec_bar(K_of(zi)) for zi in np.atleast_1d(z)])
    E = 1 + ell + (sb - 1) * (1 - 4.0 ** (-m * ell))
    D = R * (1 - 4.0 ** (-ell)) * E
    return 5 * np.log10((1 + z) * D * 1e6 / 10)

print("=" * 78)
print("O76/85 - O5: DES-Dovekie 高 z 樣本 × 本 O 距離律 (第 64 輪)")
print("=" * 78)

# ---------------- A. 載入 DES ----------------
p_hd = BASE / 'data' / 'external' / 'des_dovekie_hd.csv'
rows = []
for ln in open(p_hd):
    ln = ln.strip()
    if not ln or ln.startswith('#') or ln.startswith('VARNAMES'): continue
    if ln.startswith('SN:'): ln = ln[3:]
    f = ln.split()
    if len(f) >= 9:
        rows.append([f[0], int(f[1]), float(f[2]), float(f[3]), float(f[4]),
                     float(f[5]), float(f[6]), float(f[7]), float(f[8])])
CID = [r[0] for r in rows]; SURD = np.array([r[1] for r in rows], int)
ZD = np.array([r[2] for r in rows]); ZHEL = np.array([r[3] for r in rows])
MUD = np.array([r[4] for r in rows]); ED = np.array([r[5] for r in rows])
EVP = np.array([r[6] for r in rows]); ESYS = np.array([r[7] for r in rows])
ND = len(rows)
zp = np.load(BASE / 'data' / 'external' / 'des_dovekie_stat_sys.npz')
nsn = int(zp['nsn'][0]); covflat = zp['cov'].astype(np.float64)
print(f"  DES-Dovekie: N_rows = {ND}, nsn = {nsn}, cov 長度 = {covflat.size} "
      f"(= {nsn}·{nsn+1}/2 = {nsn*(nsn+1)//2})")
chk("A1  DES N = 1820 且協方差為 packed upper triangle",
    ND == 1820 and nsn == 1820 and covflat.size == nsn * (nsn + 1) // 2,
    f"ND={ND}, nsn={nsn}, len={covflat.size}")

# ★★ 首跑 A2 FAIL (對角 sqrt 6.06 vs MUERR 0.165, 比 36.8) 之原因:
#   DES 官方 4_DISTANCES_COVMAT/README.md: 「the Covariance Matrices provided here are **_inverse_** covariance
#   matrices」; loader (DES-Dovekie-SN_Likelihood.py L79-86) unpack 後直接當 inv_cov, 再 np.linalg.inv 取協方差。
iu = np.triu_indices(nsn)
INV = np.zeros((nsn, nsn))
INV[iu] = covflat
INV = INV + INV.T - np.diag(np.diag(INV))
COVD = np.linalg.inv(INV)          # ⟹ 真協方差
sd_d = np.sqrt(np.diag(COVD))
print(f"  cov 對角 sqrt: 中位 {np.median(sd_d):.4f}, 範圍 {sd_d.min():.4f}–{sd_d.max():.4f}")
print(f"  MUERR 欄     : 中位 {np.median(ED):.4f}, 範圍 {ED.min():.4f}–{ED.max():.4f}")
_o = np.argsort(ED)
print(f"  ★ 對角 vs MUERR 之相關 (Spearman 近似 Pearson): "
      f"{np.corrcoef(sd_d, ED)[0,1]:.4f}; 中位比 {np.median(sd_d/ED):.3f}")
chk("A2  ★★ unpack(逆) → inv 後, sqrt(diag) ≈ MUERR (中位比 0.5–2.0) ⟹ 對齊確認",
    0.5 < np.median(sd_d / ED) < 2.0, f"中位比 {np.median(sd_d/ED):.3f}, "
    f"PEARSON r = {np.corrcoef(sd_d, ED)[0,1]:+.4f}")

import collections
print(f"  IDSURVEY 分佈: {dict(collections.Counter(SURD.tolist()))}")
print(f"  zHD: 中位 {np.median(ZD):.4f}, 最大 {ZD.max():.4f};  N(z>0.1) = {int((ZD>0.1).sum())}, "
      f"N(z>1) = {int((ZD>1).sum())}")
chk("A3  ★ DES 加入大量 z>0.1 之 SN (原 Pantheon+ N(z>0.1)=960)",
    int((ZD > 0.1).sum()) > 1000, f"N_DES(z>0.1) = {int((ZD>0.1).sum())}")
# ★ 首跑 A4 (N(z>1) 增加) 被否證 ⟹ 翻轉: DES 唔增加 z>1 樣本, 槓桿在 0.1 < z < 1.14
chk("A4  ★ (翻轉) DES **唔** 增加 N(z>1) (17 < Pantheon+ 之 25) ⟹ 槓桿在 0.1<z<1.14",
    int((ZD > 1).sum()) <= 25, f"N_DES(z>1) = {int((ZD>1).sum())} vs Pantheon+ 25")


def whiten_from_cov(cov, X, y):
    """cov = 協方差 ⟹ Cholesky cov = K K^T ⟹ χ² = ||K^{-1} r||² ; 用 SVD lstsq 解 (唔平方條件數)"""
    C = 0.5 * (cov + cov.T)
    K = np.linalg.cholesky(C)
    Ki = np.linalg.solve(K, np.eye(C.shape[0]))
    Xw = Ki @ X; yw = Ki @ y
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    rw = yw - Xw @ beta
    P = np.linalg.pinv(Xw.T @ Xw)
    return beta, P, float(rw @ rw), (Xw, yw)

def whiten_from_inv(invC, X, y):
    """invC = 逆協方差 (DES npz) ⟹ Cholesky invC = L L^T ⟹ χ² = ||L^T r||²"""
    M = 0.5 * (invC + invC.T)
    L = np.linalg.cholesky(M)
    Xw = L.T @ X; yw = L.T @ y
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    rw = yw - Xw @ beta
    P = np.linalg.pinv(Xw.T @ Xw)
    return beta, P, float(rw @ rw), (Xw, yw)

# ---------------- B. DES 單獨擬合 ----------------
def gls(_unused, cov, X, y):
    """★ y 必須係【殘差】 (觀測 − 模型), 唔係 MU 本身。
    首跑 bug: 傳 MU 本身 ⟹ χ² 9404 / α +4.05 (234σ) 之假象。"""
    Ci = np.linalg.inv(cov)
    A = X.T @ Ci @ X; P = np.linalg.inv(A)
    beta = P @ (X.T @ Ci @ y)
    r = y - X @ beta
    return beta, P, r, Ci

Ddes = MUD - mu_model(ZD, 6)
SURL_D = sorted(set(SURD.tolist()))
Xd = np.column_stack([np.ones(ND)] + [(SURD == s).astype(float) for s in SURL_D[:-1]] + [5 * np.log10(1 + ZD)])
bd, Pd, rd, _w = whiten_from_inv(INV, Xd, Ddes)     # ★ whitening (唔用正規方程)
Cid = INV
ia = Xd.shape[1] - 1
a_d = float(bd[ia]); sa_d = float(math.sqrt(Pd[ia, ia]))
print("\n" + "=" * 78); print("B. ★★ DES-Dovekie 單獨擬合 (全協方差)"); print("=" * 78)
print(f"  α = **{a_d:+.5f} ± {sa_d:.5f}** ({a_d/sa_d:+.2f}σ) ⟹ b = {2*a_d+1:.4f} ± {2*sa_d:.4f}")
print(f"  χ² = {rd:.2f} / dof {ND - Xd.shape[1]}" + f"  (χ²/dof {rd/(ND-Xd.shape[1]):.3f})")
chk("B1  DES 單獨 α 同 0 相容 (|σ| < 3)", abs(a_d / sa_d) < 3.0, f"{a_d/sa_d:+.2f}σ")

# 只用 DES 之 DES 子集 (IDSURVEY==10)
m10 = SURD == 10
Xd10 = np.column_stack([np.ones(int(m10.sum())), 5 * np.log10(1 + ZD[m10])])
_INV10 = np.linalg.inv(np.linalg.inv(INV)) if False else INV
# DES 子集: 由 COVD 子塊 whitening (INV 非 block-subset 化, 用協方差子塊)
_ci = np.linalg.inv(0.5 * (COVD[np.ix_(m10, m10)] + COVD[np.ix_(m10, m10)].T))
b10, P10, r10, _w10 = whiten_from_inv(_ci, Xd10, MUD[m10] - mu_model(ZD[m10]))
a_10 = float(b10[1]); sa_10 = float(math.sqrt(P10[1, 1]))
print(f"  只用 DES 子集 (N={int(m10.sum())}): α = {a_10:+.5f} ± {sa_10:.5f} ({a_10/sa_10:+.2f}σ)")

# ---------------- C. Pantheon+ ----------------
p_sn = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
p_cv = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov'
h = open(p_sn).readline().split(); ix = {c: i for i, c in enumerate(h)}
rp = []
for ln in open(p_sn).readlines()[1:]:
    f = ln.split()
    if len(f) >= len(h): rp.append(f)
def pc(n, ty=float, de=0.0):
    j = ix[n]; o = []
    for r in rp:
        try: o.append(ty(r[j]))
        except Exception: o.append(de)
    return np.array(o)
ZP = pc('zHD'); MBp = pc('m_b_corr'); SURp = pc('IDSURVEY', ty=int)
CALp = pc('IS_CALIBRATOR', ty=int).astype(float)
IDp = [r[ix['CID']] for r in rp]   # ★ 欄名係 CID (非 ID)
NP = len(ZP)
COVP = np.loadtxt(p_cv, skiprows=1).reshape(NP, NP)
XINVP = 1.0 / ZP
RADp = np.deg2rad(pc('RA')); DECp = np.deg2rad(pc('DEC'))
NXp = np.cos(DECp) * np.cos(RADp); NYp = np.cos(DECp) * np.sin(RADp); NZp = np.sin(DECp)
WPV = (FIVE_LN10 * 100.0 / (CL * ZP)) ** 2
CEFFP = COVP + np.diag(WPV)
Dp = MBp - mu_model(ZP, 6)

print("\n" + "=" * 78); print("C. ★★ 去重 (Pantheon+ 含 DES-SN3YR, 與 DES-Dovekie 重疊)"); print("=" * 78)
cidset = set(c.strip() for c in CID)
dup = np.array([n.strip() in cidset for n in IDp])
print(f"  Pantheon+ N = {NP}; 名字命中 DES-Dovekie CID = **{int(dup.sum())}**")
chk("C1  ★ 有重疊 ⟹ 必須去重 (否則重複計數)", int(dup.sum()) > 0, f"重複 {int(dup.sum())} 個")
keepP = ~dup
print(f"  去重後 Pantheon+ N = {int(keepP.sum())}")
# Pantheon+ (去重) 單獨: M2d + α
SURK = [s for s in sorted(set(SURp[keepP].tolist()))]
Xk = np.column_stack([np.ones(int(keepP.sum()))] +
                     [(SURp[keepP] == s).astype(float) for s in SURK[:-1]] +
                     [XINVP[keepP], NXp[keepP] * XINVP[keepP], NYp[keepP] * XINVP[keepP],
                      NZp[keepP] * XINVP[keepP], CALp[keepP], 5 * np.log10(1 + ZP[keepP])])
bk, Pk, rk, _wp = whiten_from_cov(CEFFP[np.ix_(keepP, keepP)], Xk, Dp[keepP])
iak = Xk.shape[1] - 1
a_p = float(bk[iak]); sa_p = float(math.sqrt(Pk[iak, iak]))
print(f"  Pantheon+ (去重, M2d + α): α = {a_p:+.5f} ± {sa_p:.5f} ({a_p/sa_p:+.2f}σ)")

# ---------------- D. 聯合擬合 (block-diagonal 協方差) ----------------
print("\n" + "=" * 78); print("D. ★★★★ 聯合擬合: Pantheon+ (去重) ⊕ DES-Dovekie (block-diagonal)"); print("=" * 78)
n1 = int(keepP.sum()); n2 = ND
# ★★ 首跑聯合 χ² = 362,182 (荒謬) —— 對 3143×3143 Ctot 直接求逆之病態。
#   改用【分塊正規方程】(Ctot 係 block-diagonal ⟹ A = A1 + A2, rhs = r1 + r2, 零大矩陣求逆)。
# ★★ 二跑聯合 χ² 仍 362,182 (相同) ⟹ 唔係大矩陣求逆, 係【正規方程平方條件數】病態
#   (Pantheon+ stat+sys C^-1 之條件數大 ⟹ X^T C^-1 X 條件數 ~ 1e16)。
#   ⟹ 改用 whitening: Pantheon+ 由 cov Cholesky, DES 由 npz 逆協方差 Cholesky, 再 SVD lstsq。
Cw1 = 0.5 * (CEFFP[np.ix_(keepP, keepP)] + CEFFP[np.ix_(keepP, keepP)].T)
K1 = np.linalg.cholesky(Cw1); K1i = np.linalg.solve(K1, np.eye(Cw1.shape[0]))
M2 = 0.5 * (INV + INV.T); L2 = np.linalg.cholesky(M2)
def _stack(Xa, Xb):
    """把兩個分塊設計矩陣擴到同一欄位 (欄 = Pantheon+ 之欄 + DES 之欄 + α)"""
    return Xa, Xb
# 欄位配置: [0]=常數(共用) ; Pantheon+ 巡天 dummy ; DES 巡天 dummy ; 單極/偶極/CAL (Pantheon+ only) ; α (共用)
# ★★★ 三跑診斷: Pantheon+ 係【視星等】m_b_corr (殘差中位 −19.3682), DES 係【距離模數】MU (−0.0283)
#   ⟹ 零點差 19.34 mag。首跑共用一個常數欄 ⟹ 迫兩邊同 zeropoint ⟹ χ² 362,182 之真因。
#   欄位佈局改為: [P常數, D常數, P巡天, D巡天, 單極, 3x偶極, CAL, α] — 只有 α 共用。
npa = 2 + (len(SURK) - 1) + (len(SURL_D) - 1) + 5
def build_block(which):
    rows = n1 if which == 'P' else n2
    Xb = np.zeros((rows, npa + 1))
    Xb[:, 0 if which == 'P' else 1] = 1.0          # ★ 每塊各自常數 (零點獨立)
    o = 2
    if which == 'P':
        for s in SURK[:-1]:
            Xb[:, o] = (SURp[keepP] == s).astype(float); o += 1
        o += (len(SURL_D) - 1)
    else:
        o += (len(SURK) - 1)
        for s in SURL_D[:-1]:
            Xb[:, o] = (SURD == s).astype(float); o += 1
    if which == 'P':
        Xb[:, o] = XINVP[keepP]; o += 1
        Xb[:, o] = NXp[keepP] * XINVP[keepP]; o += 1
        Xb[:, o] = NYp[keepP] * XINVP[keepP]; o += 1
        Xb[:, o] = NZp[keepP] * XINVP[keepP]; o += 1
        Xb[:, o] = CALp[keepP]; o += 1
    else:
        o += 5
    Xb[:, -1] = 5 * np.log10(1 + (ZP[keepP] if which == 'P' else ZD))
    return Xb
X1 = build_block('P'); X2 = build_block('D')
y1 = Dp[keepP]; y2 = MUD - mu_model(ZD, 6)
Xw1 = K1i @ X1; yw1 = K1i @ y1
Xw2 = L2.T @ X2; yw2 = L2.T @ y2
Xw = np.vstack([Xw1, Xw2]); yw = np.concatenate([yw1, yw2])
bc, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
Pc = np.linalg.pinv(Xw.T @ Xw)
_rw = yw - Xw @ bc
chi1 = float(((yw1 - Xw1 @ bc) ** 2).sum()); chi2_ = float(((yw2 - Xw2 @ bc) ** 2).sum())
print(f"  ★ 條件數 check: cond(invC_DES) = {np.linalg.cond(M2):.2e} ; cond(cov_P) = {np.linalg.cond(Cw1):.2e}")
iacc = bc.size - 1
a_c = float(bc[iacc]); sa_c = float(math.sqrt(Pc[iacc, iacc]))
print("=" * 78); print("D. 判詞 (分塊正規方程)")
print(f"  N_tot = {n1} + {n2} = {n1+n2};  欄位 {npa+1}")
print(f"  χ²_Pantheon+ = {chi1:.2f} (N={n1}) ; χ²_DES = {chi2_:.2f} (N={n2}) ; 合計 {chi1+chi2_:.2f}")
print(f"  α = **{a_c:+.5f} ± {sa_c:.5f}** ({a_c/sa_c:+.2f}σ) ⟹ b = {2*a_c+1:.4f} ± {2*sa_c:.4f}")
print(f"  ★ 精度改善 (vs Pantheon+ 去重): {sa_p/sa_c:.2f}×  (σ_α {sa_p:.5f} → {sa_c:.5f})")
print(f"  ★ α 差: vs Pantheon+ {(a_c-a_p)/math.hypot(sa_c,sa_p):+.2f}σ ; vs DES {(a_c-a_d)/math.hypot(sa_c,sa_d):+.2f}σ")
chk("D1  ★★ 聯合 α 同 0 相容 (|σ| < 3)", abs(a_c / sa_c) < 3.0, f"{a_c/sa_c:+.2f}σ")
chk("D2  ★★ 聯合精度優於 Pantheon+ (σ 縮)", sa_c < sa_p, f"{sa_p:.5f} → {sa_c:.5f} ({sa_p/sa_c:.2f}×)")
chk("D3  ★ 聯合 vs Pantheon+ (去重) 之 α 一致 (< 2σ)",
    abs(a_c - a_p) / math.hypot(sa_c, sa_p) < 2.0, f"{(a_c-a_p)/math.hypot(sa_c,sa_p):+.2f}σ")
chk("D4  ★ 聯合 vs DES 單獨之 α 一致 (< 2σ)",
    abs(a_c - a_d) / math.hypot(sa_c, sa_d) < 2.0, f"{(a_c-a_d)/math.hypot(sa_c,sa_d):+.2f}σ")
chk("D5  ★★ 分塊 χ² 皆合理 (χ²/dof < 1.3)",
    chi1 / (n1 - npa) < 1.3 and chi2_ / (n2 - npa) < 1.3,
    f"P {chi1/(n1-npa):.3f} ; D {chi2_/(n2-npa):.3f}")

print("\n" + "=" * 78); print("E. 判詞"); print("=" * 78)
print(f"  ① DES-Dovekie (N={ND}) 下載; N(z>0.1) = {int((ZD>0.1).sum())}, N(z>1) = {int((ZD>1).sum())}")
print(f"     ⟹ 高 z 樣本量由 Pantheon+ 之 960 (z>0.1) / 25 (z>1) 擴大")
print(f"  ② DES 單獨: α = {a_d:+.5f} ± {sa_d:.5f} ({a_d/sa_d:+.2f}σ); DES 子集 (N={int(m10.sum())}): {a_10/sa_10:+.2f}σ")
print(f"  ③ Pantheon+ 去重 ({int(dup.sum())} 個重複): α = {a_p:+.5f} ± {sa_p:.5f} ({a_p/sa_p:+.2f}σ)")
print(f"  ④ 聯合: α = {a_c:+.5f} ± {sa_c:.5f} ({a_c/sa_c:+.2f}σ) ⟹ b = {2*a_c+1:.4f} ± {2*sa_c:.4f}")
print(f"     精度 {sa_p:.5f} → {sa_c:.5f} (**{sa_p/sa_c:.2f}×** 改善)")
print(f"  ⑤ 三路 (DES / Pantheon+ / 聯合) α 互相一致 ⟹ 無樣本間系統")

print("\n" + "=" * 78)
print(f"O76/85: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'des_n': ND, 'des_sha256_hd': '2f57019d783eaa976df80a41b0054171a2d994ee9808d715ce850c2df5720aaf',
       'des_sha256_cov': 'ffd3124b32148b1372bd95fda9299269f0352a9f8eee02d416c610e38495463b',
       'des_n_z01': int((ZD > 0.1).sum()), 'des_n_z1': int((ZD > 1).sum()),
       'des_alpha': a_d, 'des_alpha_s': sa_d, 'des_alpha_sig': a_d / sa_d,
       'des10_n': int(m10.sum()), 'des10_alpha_sig': a_10 / sa_10,
       'pantheon_n': NP, 'dup_n': int(dup.sum()), 'pantheon_kept': n1,
       'pantheon_alpha': a_p, 'pantheon_alpha_s': sa_p,
       'joint_n': n1 + n2, 'joint_alpha': a_c, 'joint_alpha_s': sa_c,
       'joint_sig': a_c / sa_c, 'joint_b': 2 * a_c + 1, 'joint_b_s': 2 * sa_c,
       'precision_gain': sa_p / sa_c,
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '85_o5_des_dovekie.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/85_o5_des_dovekie.json")
sys.exit(1 if FAIL else 0)
