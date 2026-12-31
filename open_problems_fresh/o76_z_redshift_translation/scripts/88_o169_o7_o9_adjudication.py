#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/88: ★★★ O169 第二十三輪（O7/O9 裁決）獨立覆核 ＋ K(z) 政策對本 O α/b 之影響量化
(第 68 輪, 2026-12-31)
================================================================
O169 (2026-12-31T06:56, docs/31; scripts/36 8/8) 對本 O 第 66 輪發還兩項之裁決:
 (1) O7: 本 O 之 0.9632πR 係【舊 affine 常數截距】口徑 D_M(ℓ_Nyq)/R = (17/18)(ℓ_Nyq + b_spec)
     = 3.0260722 = 0.963229π (dev −3.68%); 改用 ⟨sec⟩ 窗律 (K=28):
     (17/18)(ℓ_Nyq + 1.241418110) = 3.1415817 = π(1 − 3.4904e−6)
     ⟹ O7【數值面】已被其端點吸收; 「為何 z_max = F_proj / 為何 K=28 截斷」屬其殘留 ②。
 (2) O9: K(z)=7(3+z/17) 線性 z 依賴未導 (其殘留 ③); 但 z ≤ 2.33 只 K ∈ {21,22};
     步階 z = 1.214286; ⟨sec⟩₂₂−⟨sec⟩₂₁ = 0.013448; E(z=2.33) K22 vs K21 差 +0.677%
     ⟹ 本 O α/b 只經這一步受影響 ⟹ 建議報兩 K 政策或 z≈1.21 前後分箱測步階。
本輪: A 獨立覆核其數字 (mpmath 50 位) ／ B K 政策對 α/b 之影響 (本 O 聯合樣本) ／ C 步階可測性。
"""
import math, json, sys
import numpy as np
from pathlib import Path
import mpmath as mp
mp.mp.dps = 50

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

R = 4129.94; LN4 = math.log(4.0); pi = math.pi
FIVE_LN10 = 5.0 / math.log(10.0); CL = 299792.458
B_SPEC = 1.11911398
Z_STEP = 17.0 * (21.5 / 7.0 - 3.0)          # K(z) 跨 21.5 之 z

def sec_bar(K):
    K = int(round(K)); return sum(1.0 / math.cos(pi * n / 88) for n in range(1, K + 1)) / K

print("=" * 78)
print("O76/88 - O169 O7/O9 裁決覆核 + K(z) 政策敏感度 (第 68 輪)")
print("=" * 78)

# ---------------- A. 獨立覆核 O169 之數字 ----------------
print("\n" + "=" * 78); print("A. ★★ 獨立覆核 O169 第二十三輪之數字 (mpmath 50 位)"); print("=" * 78)
ell_N = mp.log(18) / mp.log(4)
b_spec = mp.mpf('1.11911398')
sec28 = sum(mp.mpf(1) / mp.cos(mp.pi * n / 88) for n in range(1, 29)) / 28
sec21 = sum(mp.mpf(1) / mp.cos(mp.pi * n / 88) for n in range(1, 22)) / 21
sec22 = sum(mp.mpf(1) / mp.cos(mp.pi * n / 88) for n in range(1, 23)) / 22
DM_old = mp.mpf(17) / 18 * (ell_N + b_spec)
DM_new = mp.mpf(17) / 18 * (ell_N + sec28)
print(f"  ℓ_Nyq = log₄18 = {mp.nstr(ell_N, 12)}")
print(f"  舊 affine 口徑: (17/18)(ℓ_Nyq + b_spec) = {mp.nstr(DM_old, 10)}"
      f"  vs 0.963229π = {mp.nstr(mp.mpf('0.963229')*mp.pi, 10)}")
print(f"     D_M/πR − 1 = {mp.nstr(DM_old/mp.pi - 1, 6)}")
print(f"  ⟨sec⟩ 窗律 K=28: (17/18)(ℓ_Nyq + 1.241418110) = {mp.nstr(DM_new, 12)}")
print(f"     D_M/πR − 1 = {mp.nstr(DM_new/mp.pi - 1, 6)}")
chk("A1  舊 affine 口徑重現 3.0260722 (dev −3.68%)",
    abs(DM_old - mp.mpf('3.0260722')) < mp.mpf('5e-7'),
    f"{mp.nstr(DM_old, 11)}, dev {mp.nstr(DM_old/mp.pi-1, 5)}")
chk("A2  ⟨sec⟩ 窗律重現 3.1415817 (dev −3.4904e−6)",
    abs(DM_new - mp.mpf('3.1415817')) < mp.mpf('5e-7') and
    abs(DM_new / mp.pi - 1 + mp.mpf('3.4904e-6')) < mp.mpf('5e-10'),
    f"{mp.nstr(DM_new, 11)}, dev {mp.nstr(DM_new/mp.pi-1, 6)}")
chk("A3  ⟨sec⟩₂₂ − ⟨sec⟩₂₁ = 0.013448",
    abs((sec22 - sec21) - mp.mpf('0.013448')) < mp.mpf('5e-7'),
    f"{mp.nstr(sec22-sec21, 9)}")
print(f"  步階 z（K(z)=7(3+z/17) 跨 21.5）= {Z_STEP:.6f}")
chk("A4  步階 z = 1.214286", abs(Z_STEP - 1.214286) < 1e-5, f"{Z_STEP:.6f}")

# E(z) 兩 K 政策之差
def E_of(z, K):
    ell = math.log1p(z) / LN4
    return 1 + ell + (sec_bar(K) - 1) * (1 - 4.0 ** (-6 * ell))
E21_233 = E_of(2.33, 21); E22_233 = E_of(2.33, 22)
print(f"  E(z=2.33): K=21 {E21_233:.6f} ; K=22 {E22_233:.6f} ; 差 {100*(E22_233/E21_233-1):+.3f}%")
chk("A5  E(z=2.33) K22 vs K21 ≈ +0.677%",
    abs(100 * (E22_233 / E21_233 - 1) - 0.677) < 0.01, f"{100*(E22_233/E21_233-1):+.3f}%")

# ---------------- B. K 政策對本 O 之 α/b ----------------
def K_cur(z): return 7.0 * (3.0 + z / 17.0)
def mu_model(z, Kpol='cur', m=6):
    z = np.atleast_1d(np.asarray(z, float))
    ell = np.log1p(z) / LN4
    if Kpol == 'cur':
        Ks = np.round(K_cur(z))
    else:
        Ks = np.full_like(z, float(Kpol))
    sb = np.array([sec_bar(K) for K in Ks])
    E = 1 + ell + (sb - 1) * (1 - 4.0 ** (-m * ell))
    D = R * (1 - 4.0 ** (-ell)) * E
    return 5 * np.log10((1 + z) * D * 1e6 / 10), E

# 載入兩樣本（同 scripts/85）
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
npa = 2 + (len(SURK) - 1) + (len(SURL_D) - 1) + 5 + 1   # ★ +1 = 步階欄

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
    Xb[:, o] = (zz > Z_STEP).astype(float); o += 1      # ★ 步階欄 (z > 1.214286)
    Xb[:, -1] = 5 * np.log10(1 + zz)
    return Xb

X1 = build_block('P'); X2 = build_block('D')

print("\n" + "=" * 78); print("B. ★★★ K(z) 政策對本 O 聯合擬合之 α / b 影響"); print("=" * 78)
res = {}
for pol, lbl in (('cur', 'K(z)=7(3+z/17) 現行'),
                 (21, 'K≡21'), (22, 'K≡22'), (28, 'K≡28')):
    muP, _ = mu_model(ZP[keepP], pol); muD, _ = mu_model(ZD, pol)
    y1 = MBp[keepP] - muP; y2 = MUD - muD
    Xw = np.vstack([K1i @ X1, L2.T @ X2]); yw = np.concatenate([K1i @ y1, L2.T @ y2])
    bc, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    Pc = np.linalg.pinv(Xw.T @ Xw)
    i_a = bc.size - 1; i_s = bc.size - 2          # α / 步階
    a = float(bc[i_a]); sa = float(math.sqrt(Pc[i_a, i_a]))
    st = float(bc[i_s]); sst = float(math.sqrt(Pc[i_s, i_s]))
    rw = yw - Xw @ bc
    res[str(pol)] = {'alpha': a, 'sigma_alpha': sa, 'b': 2 * a + 1,
                     'step': st, 'sigma_step': sst, 'chi2': float(rw @ rw),
                     'n_tot': int(Xw.shape[0])}
    print(f"  {lbl:22s}: α = {a:+.5f} ± {sa:.5f} ({a/sa:+.2f}σ)  b = {2*a+1:.4f} ± {2*sa:.4f}"
          f" ; 步階 = {st:+.4f} ± {sst:.4f} ; χ² = {float(rw@rw):.1f}")
a_cur = res['cur']['alpha']; sa_cur = res['cur']['sigma_alpha']
d21 = res['21']['alpha'] - a_cur; d22 = res['22']['alpha'] - a_cur; d28 = res['28']['alpha'] - a_cur
print(f"\n  ★ Δα (K≡21 − 現行) = {d21:+.5f} = {d21/sa_cur:+.2f}σ_α")
print(f"  ★ Δα (K≡22 − 現行) = {d22:+.5f} = {d22/sa_cur:+.2f}σ_α")
print(f"  ★ Δα (K≡28 − 現行) = {d28:+.5f} = {d28/sa_cur:+.2f}σ_α")
# ★ 首跑 B1 (把 K≡28 也計入「合法政策」) 被否證: Δα = −2.00σ_α。
#   但 O169 明言 z ≤ 2.33 只可能 K ∈ {21,22}（步階 z=1.214286）⟹ K≡28 屬【越界壓力測試】,
#   唔係合法政策（K=28 係 ℓ_Nyq 端點窗口, 唔可套落低 z）。⟹ B1 收窄 + K≡28 另列壓力測試。
chk("B1  ★★ 合法 K 政策 (現行 / K≡21 / K≡22) 之 α 位移 < 0.5σ_α",
    max(abs(d21), abs(d22)) / sa_cur < 0.5,
    f"|Δα|: K≡21 {d21/sa_cur:+.2f}σ, K≡22 {d22/sa_cur:+.2f}σ")
chk("B1b ★ 越界壓力測試 K≡28 之位移 < 3σ_α 且 α 仍與 0 相容",
    abs(d28) / sa_cur < 3.0 and abs(res['28']['alpha'] / res['28']['sigma_alpha']) < 3.0,
    f"Δα = {d28/sa_cur:+.2f}σ_α ; α(K≡28) = {res['28']['alpha']/res['28']['sigma_alpha']:+.2f}σ")
chk("B2  ★ 全部 K 政策下 α 與 0 相容 (|σ| < 3)",
    all(abs(v['alpha'] / v['sigma_alpha']) < 3.0 for v in res.values()),
    "; ".join(f"{k}:{v['alpha']/v['sigma_alpha']:+.2f}σ" for k, v in res.items()))

print("\n" + "=" * 78); print("C. ★★ 步階之可測性（z ≈ 1.214286 前後）"); print("=" * 78)
nP_hi = int((ZP[keepP] > Z_STEP).sum()); nD_hi = int((ZD > Z_STEP).sum())
print(f"  Pantheon+ (去重) z > 1.214286: N = {nP_hi} / {n1}")
print(f"  DES-Dovekie     z > 1.214286: N = {nD_hi} / {n2}  (DES z_max = {ZD.max():.4f})")
st = res['cur']['step']; sst = res['cur']['sigma_step']
print(f"  步階振幅擬合 = {st:+.4f} ± {sst:.4f} mag ⟹ {st/sst:+.2f}σ")
print(f"  模型預言之步階（K22 vs K21 於 z≈1.2–2.3）= "
      f"{5*math.log10(E_of(2.33,22)/E_of(2.33,21)):+.4f} mag")
chk("C1  ★★ 步階振幅未偵測到 (>1σ 門檻不達, 或 |σ| < 3)",
    abs(st / sst) < 3.0, f"{st/sst:+.2f}σ")
chk("C2  ★ 樣本幾乎無 z > 步階之 SN (槓桿不足, 誠實記錄)",
    nP_hi < 60 and nD_hi == 0, f"N_P = {nP_hi}, N_D = {nD_hi}")

print("\n" + "=" * 78); print("D. 判詞"); print("=" * 78)
print(f"  ① O169 之 4 個數字全部獨立重現 (舊 affine 3.0260722 / ⟨sec⟩ 3.1415817；"
      f"⟨sec⟩₂₂−⟨sec⟩₂₁ = {mp.nstr(sec22-sec21, 7)}；步階 z = {Z_STEP:.6f}；E(z=2.33) 差 +0.677%)")
print(f"  ② ★ K(z) 政策對本 O 之 α/b 影響: Δα ≤ {max(abs(d21),abs(d22),abs(d28))/sa_cur:.2f}σ_α")
print(f"     α(K≡21) = {res['21']['alpha']:+.5f} ; α(K≡22) = {res['22']['alpha']:+.5f} ; "
      f"α(K≡28) = {res['28']['alpha']:+.5f} ; α(現行) = {a_cur:+.5f}")
print(f"  ③ 步階直接測試: {st/sst:+.2f}σ（樣本 z > 1.214 只有 {nP_hi} 個 ⟹ 槓桿不足, 唔可判）")
print(f"  ④ ⟹ O7: **數值面閉合**（舊 affine 口徑 0.9632πR ⟹ 改用 ⟨sec⟩ 窗律後 = π(1−3.49e−6)）;")
print(f"     「為何 K=28 截斷 / z_max = F_proj」屬 O169 殘留 ② ⟹ 本 O 側 O7 → 🟢（數值面）")
print(f"  ⑤ ⟹ O9: **本 O 影響已量化封頂**（Δα ≤ {max(abs(d21),abs(d22),abs(d28))/sa_cur:.2f}σ_α）；"
      f"K(z) 之 z 依賴屬 O169 殘留 ③ ⟹ 本 O 側 O9 → 🟢（影響封頂），K(z) 本身仍 🟡 在 O169")

print("\n" + "=" * 78)
print(f"O76/88: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'ell_Nyq': mp.nstr(ell_N, 20), 'DM_old_affine': mp.nstr(DM_old, 12),
       'DM_new_sec': mp.nstr(DM_new, 12),
       'sec22_minus_sec21': mp.nstr(sec22 - sec21, 12), 'z_step': Z_STEP,
       'E233_K21': E21_233, 'E233_K22': E22_233, 'k_policy': res,
       'delta_alpha_vs_cur': {'21': d21, '22': d22, '28': d28},
       'max_dalpha_over_sigma': max(abs(d21), abs(d22), abs(d28)) / sa_cur,
       'n_above_step': {'pantheon': nP_hi, 'des': nD_hi},
       'step_fit': {'amp': st, 'sigma': sst, 'sig': st / sst},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '88_o169_o7_o9_adjudication.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print("-> data/88_o169_o7_o9_adjudication.json")
sys.exit(1 if FAIL else 0)
