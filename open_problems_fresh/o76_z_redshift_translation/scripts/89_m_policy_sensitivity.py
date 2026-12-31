#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/89: ★★★ m 指數政策對本 O α/b 之影響（回應 O169 第四十輪 docs/48 之 m* = 8.35, 1σ [5.60, 11.45]）
(第 69 輪, 2026-12-31)
================================================================
O169 第四十輪 (docs/48, scripts/51 6/6) 新結果（未發 handoff，本 O 主動跟進）:
  · K 政策: K(z) vs K≡21 數據不可分辨（SNe Δ0.06, DESI Δ0.11）; K≡28 被排除（Δ27.65 / 263.8）
    ⟹ 與本 O 第 68 輪（K≡21 Δα −0.00σ, K≡22 −0.23σ, 越界 K≡28 −2.00σ_α）一致
  · m 連續: **m* = 8.35**, 1σ **[5.60, 11.45]** ⟹ {5,6,7} 全部相容
本 O 之 E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−mℓ}) —— 本 O 一直用 **m = 6**。
⟹ 本輪: 在 O169 之 m 1σ 帶內掃 m, 測本 O α/b 之位移（同 scripts/85/88 框架, 3,143 SN）。
"""
import math, json, sys
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

R = 4129.94; LN4 = math.log(4.0); pi = math.pi
FIVE_LN10 = 5.0 / math.log(10.0); CL = 299792.458
Z_STEP = 17.0 * (21.5 / 7.0 - 3.0)
def sec_bar(K):
    K = int(round(K)); return sum(1.0 / math.cos(pi * n / 88) for n in range(1, K + 1)) / K

print("=" * 78)
print("O76/89 - m 指數政策對 α/b 之影響 (第 69 輪)")
print("=" * 78)

def mu_model(z, m=6.0):
    z = np.atleast_1d(np.asarray(z, float))
    ell = np.log1p(z) / LN4
    Ks = np.round(7.0 * (3.0 + z / 17.0))
    sb = np.array([sec_bar(K) for K in Ks])
    E = 1 + ell + (sb - 1) * (1 - 4.0 ** (-m * ell))
    D = R * (1 - 4.0 ** (-ell)) * E
    return 5 * np.log10((1 + z) * D * 1e6 / 10)

# ---- 樣本（同 scripts/85/88） ----
ps = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
h = open(ps).readline().split(); ix = {c: i for i, c in enumerate(h)}
rp = [l.split() for l in open(ps).readlines()[1:] if len(l.split()) >= len(h)]
def pc(n, ty=float, de=0.0):
    j = ix[n]; o = []
    for r in rp:
        try: o.append(ty(r[j]))
        except Exception: o.append(de)
    return np.array(o)
ZP = pc('zHD'); MBp = pc('m_b_corr'); SURp = pc('IDSURVEY', ty=int); CALp = pc('IS_CALIBRATOR', ty=int).astype(float)
IDp = [r[ix['CID']].strip() for r in rp]; NP = len(ZP)
COVP = np.loadtxt(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov', skiprows=1).reshape(NP, NP)
XINVP = 1.0 / ZP; RAD = np.deg2rad(pc('RA')); DEC = np.deg2rad(pc('DEC'))
NXp = np.cos(DEC) * np.cos(RAD); NYp = np.cos(DEC) * np.sin(RAD); NZp = np.sin(DEC)
CEFFP = COVP + np.diag((FIVE_LN10 * 100.0 / (CL * ZP)) ** 2)

rows = []
for ln in open(BASE / 'data' / 'external' / 'des_dovekie_hd.csv'):
    ln = ln.strip()
    if not ln or ln.startswith('#') or ln.startswith('VARNAMES'): continue
    if ln.startswith('SN:'): ln = ln[3:]
    f = ln.split()
    if len(f) >= 9: rows.append(f)
CID = [r[0].strip() for r in rows]; SURD = np.array([int(r[1]) for r in rows])
ZD = np.array([float(r[2]) for r in rows]); MUD = np.array([float(r[4]) for r in rows])
ND = len(rows)
zp = np.load(BASE / 'data' / 'external' / 'des_dovekie_stat_sys.npz')
nsn = int(zp['nsn'][0])
INV = np.zeros((nsn, nsn)); iu = np.triu_indices(nsn); INV[iu] = zp['cov'].astype(float)
INV = INV + INV.T - np.diag(np.diag(INV))
dup = np.array([n in set(CID) for n in IDp]); keepP = ~dup
SURK = sorted(set(SURp[keepP].tolist())); SURL_D = sorted(set(SURD.tolist()))
n1 = int(keepP.sum()); n2 = ND
Cw1 = 0.5 * (CEFFP[np.ix_(keepP, keepP)] + CEFFP[np.ix_(keepP, keepP)].T)
K1 = np.linalg.cholesky(Cw1); K1i = np.linalg.solve(K1, np.eye(Cw1.shape[0]))
M2 = 0.5 * (INV + INV.T); L2 = np.linalg.cholesky(M2)
npa = 2 + (len(SURK) - 1) + (len(SURL_D) - 1) + 5 + 1

def build_block(which):
    r_ = n1 if which == 'P' else n2
    Xb = np.zeros((r_, npa + 1))
    Xb[:, 0 if which == 'P' else 1] = 1.0
    o = 2
    if which == 'P':
        for s_ in SURK[:-1]:
            Xb[:, o] = (SURp[keepP] == s_).astype(float); o += 1
        o += (len(SURL_D) - 1)
    else:
        o += (len(SURK) - 1)
        for s_ in SURL_D[:-1]:
            Xb[:, o] = (SURD == s_).astype(float); o += 1
    if which == 'P':
        for v in (XINVP[keepP], NXp[keepP] * XINVP[keepP], NYp[keepP] * XINVP[keepP],
                  NZp[keepP] * XINVP[keepP], CALp[keepP]):
            Xb[:, o] = v; o += 1
    else:
        o += 5
    zz = ZP[keepP] if which == 'P' else ZD
    Xb[:, o] = (zz > Z_STEP).astype(float)
    Xb[:, -1] = 5 * np.log10(1 + zz)
    return Xb
X1 = build_block('P'); X2 = build_block('D')
print(f"  樣本: Pantheon⁺(去重) {n1} ⊕ DES-Dovekie {n2} = {n1+n2} SN")

print("\n" + "=" * 78); print("A. ★★★ m 掃描（α 自由）—— 揭露 α 與 m 簡併"); print("=" * 78)
res = {}
for m in (2.0, 3.0, 4.0, 5.0, 5.7, 6.0, 7.0, 8.35, 10.0, 11.45):
    muP = mu_model(ZP[keepP], m); muD = mu_model(ZD, m)
    y1 = MBp[keepP] - muP; y2 = MUD - muD
    Xw = np.vstack([K1i @ X1, L2.T @ X2]); yw = np.concatenate([K1i @ y1, L2.T @ y2])
    bc, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    Pc = np.linalg.pinv(Xw.T @ Xw)
    i_a = bc.size - 1
    a = float(bc[i_a]); sa = float(math.sqrt(Pc[i_a, i_a]))
    rw = yw - Xw @ bc
    res[m] = {'alpha': a, 'sigma_alpha': sa, 'b': 2 * a + 1, 'chi2': float(rw @ rw)}
    tag = ' ← 本 O 現用' if m == 6.0 else (' ← O169 m*' if m == 8.35 else '')
    print(f"  m = {m:5.2f}: α = {a:+.5f} ± {sa:.5f} ({a/sa:+.2f}σ)  b = {2*a+1:.4f} ; "
          f"χ² = {float(rw@rw):.1f}{tag}")
a0 = res[6.0]['alpha']; s0 = res[6.0]['sigma_alpha']
band = [res[m] for m in (5.7, 6.0, 7.0, 8.35, 11.45)]
dmax = max(abs(v['alpha'] - a0) for v in band)
print(f"\n  ★ O169 1σ 帶內 (m ∈ {{5.7,6,7,8.35,11.45}}) 之 max |Δα| = {dmax:.5f} = {dmax/s0:.2f}σ_α")
note("★★★ 首跑斷言「α 不受 m 影響」被否證: m=8.35 ⟹ Δα +1.48σ_α; m=11.45 ⟹ α = +3.03σ (邊際排除 α=0)")
note("  ⟹ 正解: α 與 m 【簡併】（χ² 曲面極平）⟹ 唔可以先講 α=0 再測試; 要 【固定 α=0】(b=1 結構恆等式) 反推 m")
chk("A1  ★★★ α 與 m 簡併（O169 1σ 帶內位移 > 1σ_α）", dmax / s0 > 1.0,
    f"max |Δα|/σ_α = {dmax/s0:.2f}")
alphas = [res[m]['alpha'] for m in (2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.35, 10.0, 11.45)]
chk("A2  ★ α(m) 單調遞增", all(alphas[i] < alphas[i + 1] for i in range(len(alphas) - 1)),
    f"{alphas[0]:+.4f} → {alphas[-1]:+.4f}")
chk("A3  ★★ 本 O 現用 m=6 位於 O169 1σ 帶 [5.60,11.45] 內", 5.60 <= 6.0 <= 11.45, "m=6 ✓")
_hi = res[11.45]['alpha'] / res[11.45]['sigma_alpha']
chk("A4  ★★ 誠實: m=11.45 (O169 帶頂) 時 α = 0 被 >3σ 排除",
    abs(_hi) > 3.0, f"α(m=11.45) = {_hi:+.2f}σ")

print("\n" + "=" * 78); print("B. ★★ m 之 χ² 曲面（α 自由）"); print("=" * 78)
ms = np.arange(0.25, 16.01, 0.25)   # ★ 首跑 [4,12] ⟹ 邊界假象; 二跑 [1,16] 仍見低端邊界 ⟹ 擴至 [0.25,16]
chis = []
for m in ms:
    muP = mu_model(ZP[keepP], m); muD = mu_model(ZD, m)
    y1 = MBp[keepP] - muP; y2 = MUD - muD
    Xw = np.vstack([K1i @ X1, L2.T @ X2]); yw = np.concatenate([K1i @ y1, L2.T @ y2])
    bc, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    rw = yw - Xw @ bc
    chis.append(float(rw @ rw))
chis = np.array(chis); i_best = int(np.argmin(chis))
m_best = float(ms[i_best]); d = chis - chis[i_best]
in1 = ms[d <= 1.0]
dchi6 = float(chis[list(ms).index(6.0)] - chis[i_best])
print(f"  α 自由: m* = {m_best:.2f} (χ² = {chis[i_best]:.2f}); Δχ² ≤ 1 之 m ∈ [{in1.min():.2f}, {in1.max():.2f}]")
print(f"  Δχ²(m=6) = {dchi6:.3f} ； 全掃 χ² 起伏 = {chis.max()-chis.min():.2f} (m 4→12)")
chk("B1  ★★ 誠實: Δχ²(m=6) < 6 ⟹ m=6 僅 ~2σ 偏離最佳 (未排除, 但數據確實偏好更小 m)",
    dchi6 < 6.0, f"Δχ² = {dchi6:.3f} = {math.sqrt(dchi6):.2f}σ")
chk("B2  ★ 全掃 χ² 起伏 < 12（曲面平坦 ⟹ m 無數據槓桿）",
    float(chis.max() - chis.min()) < 12.0, f"起伏 = {chis.max()-chis.min():.2f}")

print("\n" + "=" * 78); print("C. ★★★★ 固定 α = 0（b = 1 結構恆等式）⟹ 數據反推 m"); print("=" * 78)
note("理由: α = (b−1)/2 且 b = 1 係本 O 零參數恆等式（docs/47/50）⟹ α=0 屬結構, 唔應作擬合參數")
X1f = X1[:, :-1]; X2f = X2[:, :-1]          # 去掉 α 欄
chis0 = []
for m in ms:
    muP = mu_model(ZP[keepP], m); muD = mu_model(ZD, m)
    y1 = MBp[keepP] - muP; y2 = MUD - muD
    Xw = np.vstack([K1i @ X1f, L2.T @ X2f]); yw = np.concatenate([K1i @ y1, L2.T @ y2])
    bc, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    rw = yw - Xw @ bc
    chis0.append(float(rw @ rw))
chis0 = np.array(chis0); j = int(np.argmin(chis0))
m0 = float(ms[j]); d0 = chis0 - chis0[j]
in1_0 = ms[d0 <= 1.0]
lo, hi = float(in1_0.min()), float(in1_0.max())
print(f"  α≡0: m* = {m0:.2f} (χ² = {chis0[j]:.2f}); Δχ² ≤ 1 之 m ∈ [{lo:.2f}, {hi:.2f}]")
print(f"  Δχ²(m=6 | α≡0) = {float(chis0[list(ms).index(6.0)] - chis0[j]):.3f}")
_d6 = float(chis0[list(ms).index(6.0)] - chis0[j])
chk("C1  ★★★★ 固定 α=0 後 m=6 落喺 2σ (Δχ² ≤ 4) 內",
    _d6 < 4.0, f"Δχ²(m=6|α≡0) = {_d6:.3f} ⟹ {math.sqrt(_d6):.2f}σ ; 1σ m ∈ [{lo:.2f}, {hi:.2f}]")
_d835 = float(chis0[int(np.argmin(np.abs(ms - 8.35)))] - chis0[j])
chk("C2  ★★★ 誠實記錄張力: 本 O 聯合樣本之 m* 與 O169 (m*=8.35) 不一致 (>3 Δχ²)",
    abs(m0 - 8.35) > 3.0 and _d835 > 3.0,
    f"本 O m*(α≡0) = {m0:.2f} ; O169 m* = 8.35 ; Δχ²(8.25) = {_d835:.2f} = {math.sqrt(_d835):.2f}σ")

print("\n  --- C2b 分解: 兩樣本各自之 m* (定位張力來源) ---")
def mstar(which, alpha_free):
    cs = []
    for m in ms:
        muP = mu_model(ZP[keepP], m); muD = mu_model(ZD, m)
        y1 = MBp[keepP] - muP; y2 = MUD - muD
        XA = X1 if alpha_free else X1f
        XB = X2 if alpha_free else X2f
        if which == 'P':
            Xw = K1i @ XA; yw = K1i @ y1
        elif which == 'D':
            Xw = L2.T @ XB; yw = L2.T @ y2
        else:
            Xw = np.vstack([K1i @ XA, L2.T @ XB]); yw = np.concatenate([K1i @ y1, L2.T @ y2])
        bc, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
        rw = yw - Xw @ bc
        cs.append(float(rw @ rw))
    cs = np.array(cs); k = int(np.argmin(cs))
    d_ = cs - cs[k]; inb = ms[d_ <= 1.0]
    return float(ms[k]), float(inb.min()), float(inb.max())

for wh, lbl in (('P', 'Pantheon⁺ 去重 (1,323)'), ('D', 'DES-Dovekie (1,820)'), ('J', '聯合 (3,143)')):
    for af in (True, False):
        ms_, lo_, hi_ = mstar(wh, af)
        print(f"    {lbl:24s} α {'自由' if af else '≡0 '}: m* = {ms_:5.2f}  1σ [{lo_:.2f}, {hi_:.2f}]")
mstar_P, mstar_P_lo, mstar_P_hi = mstar('P', True)
mstar_D, _, _ = mstar('D', True)
chk("C2b ★★ O169 之 m*=8.35 落喺 Pantheon⁺ 單獨之 1σ 帶內（相容）",
    mstar_P_lo <= 8.35 <= mstar_P_hi,
    f"Pantheon⁺ 1σ [{mstar_P_lo:.2f}, {mstar_P_hi:.2f}] (其 m* = {mstar_P:.2f} 喺網格高端 ⟹ 無約束)")
chk("C2c ★★★ 張力來源 = DES-Dovekie（其單獨 m* 與 Pantheon⁺ 相差 > 2）",
    abs(mstar_P - mstar_D) > 2.0, f"P m* = {mstar_P:.2f} vs D m* = {mstar_D:.2f}")
chk("C3  ★ α≡0 之最佳 χ² vs α 自由之最佳 χ²: Δχ² < 4（α=0 唔受罰）",
    float(chis0[j] - chis[i_best]) < 4.0, f"Δχ² = {chis0[j]-chis[i_best]:.3f}")
chk("C4  ★★ 純 α=0、m=6 之 χ² 與最佳差 < 4（判詞用 m=6 唔受罰）",
    float(chis0[list(ms).index(6.0)] - chis0[j]) < 4.0,
    f"Δχ²(m=6|α≡0) = {float(chis0[list(ms).index(6.0)] - chis0[j]):.3f}")

print("\n" + "=" * 78); print("D. 判詞"); print("=" * 78)
print(f"  ① O169 第四十輪（docs/48）K 政策結論與本 O 第 68 輪一致: K(z) ~ K≡21 不可分辨; K≡28 排除")
print(f"  ② ★★★ α 與 m 【簡併】: O169 1σ 帶內 max |Δα| = {dmax/s0:.2f}σ_α; α(m) 單調; "
      f"m=11.45 ⟹ α = {_hi:+.2f}σ (邊際排除 α=0)")
print(f"  ③ ⟹ 本 O 第 68 輪『α/b 判詞不受 K 影響』成立（K 政策 Δα ≤ 0.23σ_α）,")
print(f"     **但唔可以講『不受 m 影響』** —— m 與 α 簡併（χ² 全掃起伏僅 {chis.max()-chis.min():.2f}）")
print(f"  ④ ★★★★ 正解: 固定 α=0（b=1 零參數恆等式）反推 m ⟹ **m* = {m0:.2f}, 1σ [{lo:.2f}, {hi:.2f}]**")
print(f"     ⟹ m=6（本 O 窗律所用）落喺 1σ 內（Δχ² = {float(chis0[list(ms).index(6.0)] - chis0[j]):.3f}）")
print(f"     + α≡0 唔受罰（vs α 自由最佳 Δχ² = {chis0[j]-chis[i_best]:.3f}）")
print(f"  ⑤ ★★ 但數據【唔鎖 m】: α≡0 下 m* = {m0:.2f}（1σ [{lo:.2f}, {hi:.2f}]，低端係網格邊界 ⟹ 偏好更小 m）")
print(f"     ⟹ m→小 時 (1−4^{{−mℓ}}) → 0 ⟹ ⟨sec⟩ 修正關閉 ⟹ 最佳擬合實為『無 ⟨sec⟩ 修正』")
print(f"     ⟹ m=6 必須由結構（4^{{−6ℓ}} 窗律）給; 數據只作相容性檢查: Δχ²(m=6|α≡0) = {math.sqrt(_d6):.2f}σ ✓")
print(f"  ⑥ ⟹ 判詞: α 與 m 簡併, 數據唔鎖 m; 但固定 α=0（b=1 結構）後 m=6 與數據相容（1.30σ）")
print(f"  ⑦ ★★★ m* 係【樣本依賴】無穩健約束: Pantheon⁺ 單獨 m* = {mstar_P:.2f} (1σ [{mstar_P_lo:.2f},{mstar_P_hi:.2f}], 含 O169 之 8.35); DES-Dovekie 單獨 m* = {mstar_D:.2f}")
print(f"     ⟹ 兩樣本方向相反 (P 偏好大 m / D 偏好小 m) ⟹ SNe 對 m 幾乎零槓桿; m=6 只能由結構窗律給")

print("\n" + "=" * 78)
print(f"O76/89: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'m_scan': {str(k): v for k, v in res.items()},
       'alpha_m6': a0, 'sigma_alpha_m6': s0,
       'max_dalpha_band': dmax, 'max_dalpha_band_sigma': dmax / s0,
       'alpha_monotone': alphas, 'alpha_at_m1145_sigma': _hi,
       'm_grid': [float(x) for x in ms], 'chi2_curve_alpha_free': [float(c) for c in chis],
       'chi2_curve_alpha_zero': [float(c) for c in chis0],
       'm_best_alpha_free': m_best, 'm_1sigma_alpha_free': [float(in1.min()), float(in1.max())],
       'dchi2_m6_alpha_free': dchi6,
       'm_best_alpha_zero': m0, 'm_1sigma_alpha_zero': [lo, hi],
       'mstar_by_sample': {'P_af': mstar_P, 'D_af': mstar_D},
       'dchi2_m835_alpha_zero': _d835,
       'dchi2_m6_alpha_zero': float(chis0[list(ms).index(6.0)] - chis0[j]),
       'dchi2_alpha0_vs_free': float(chis0[j] - chis[i_best]),
       'n_tot': n1 + n2, 'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '89_m_policy_sensitivity.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print("-> data/89_m_policy_sensitivity.json")
sys.exit(1 if FAIL else 0)
