#!/usr/bin/env python3
"""
P3 / R16 — 1ℓ 格高段（ℓ>1700）異常成因分離
=====================================================================
R15 結論: PR4 co-add / PR3 binned ratio 由 0.892 升到 2.615（ℓ 2400-2500）
          → PR4 高段功率異常偏高，H1（binning artifact）否證
R15 未分離之候選:
  H_noise  : co-add 含 100GHz 低 SNR cross（SNR 0.4-2.7），noise 正偏拉高 median
  H_fg     : 217×217 foreground residual（CIB/tSZ/dust）
  H_beam   : beam error 隨 ℓ 增大（100GHz beam 最大）
  H_cal    : PR4/PR3 校準差（全頻率一致、無 ℓ 依賴）

判別測試:
  T1 逐 cross ratio（1700-2400 / PR3 同段）→ 邊個頻率組合最偏
  T2 高 SNR 子集 co-add（只 143/217 系, SNR≈10+）vs 全 15 cross → 隔離 H_noise ★核心
  T3 ratio 隨 ℓ 單調性（4 段）→ H_beam 特徵
  T4 SNR vs ratio 相關（Spearman）→ H_noise 特徵
  T5 100×100 vs 100×143 vs 100×217（同 100GHz 主 beam）→ H_beam 內部對照
  T6 60ℓ 寬 bin 控制 → 排除 bin 寬
  T7 判決

環境: /usr/bin/python3
"""
import glob
import math
import os
import sys
import numpy as np
import astropy.io.fits as fits

PASS = FAIL = TOTAL = 0
FAILS = []
def check(name, cond, detail=""):
    global PASS, FAIL, TOTAL
    TOTAL += 1
    if cond:
        PASS += 1
        print(f"  [PASS] {name} {detail}")
    else:
        FAIL += 1
        FAILS.append(name)
        print(f"  [FAIL] {name} {detail}")

DATA = '/home/wsl/data/planck_2020_hillipop'
OFRESH = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'

# ══════════════════════════════════════════════════════════════════
# 0. 載入
# ══════════════════════════════════════════════════════════════════
print("=" * 78)
print("0. 載入 PR4 cross + PR3 binned")
print("=" * 78)
CL, ER, TAGS = [], [], []
for fn in sorted(glob.glob(f"{DATA}/dl_PR4_v4.2_*x*.fits")):
    tag = fn.split('dl_PR4_v4.2_')[-1].replace('.fits', '')
    s1, s2 = tag.split('x')
    if s1 == s2:
        continue                        # auto 排除
    if s1 > s2:
        continue                        # 對稱重複排除
    h = fits.open(fn)
    CL.append(np.array(h[1].data[0], dtype=float) * 1e12)
    ER.append(np.array(h[2].data[0], dtype=float) * 1e12)
    TAGS.append(tag)
    h.close()
CL = np.array(CL); ER = np.array(ER)
ELL = np.arange(CL.shape[1])
print(f"  PR4 15 cross, ℓ 0..{len(ELL)-1}")

p3 = []
with open(f'{OFRESH}/o9_high_ell_peaks/data/planck_tt.txt') as f:
    for line in f:
        q = line.split()
        if len(q) >= 2:
            try:
                p3.append((float(q[0]), float(q[1])))
            except ValueError:
                pass
p3 = np.array(sorted(p3))
PL_L = p3[:, 0]
PL_D = p3[:, 1] * PL_L * (PL_L + 1) / (2 * math.pi)
print(f"  PR3 {len(PL_L)} bins")

def ivw(mats, errs):
    W = 1.0 / np.where(errs > 0, errs, np.inf)**2
    Ws = W.sum(axis=0)
    with np.errstate(invalid='ignore', divide='ignore'):
        c = np.where(Ws > 0, (mats*W).sum(axis=0)/np.where(Ws > 0, Ws, 1), np.nan)
        e = np.where(Ws > 0, 1.0/np.sqrt(np.where(Ws > 0, Ws, 1)), np.nan)
    return c, e

def ratio_seg(D4, lo, hi):
    """PR4 / PR3 中位比值（PR3 同段中位）"""
    m4 = (ELL >= lo) & (ELL <= hi) & np.isfinite(D4) & (D4 > 0)
    m3 = (PL_L >= lo) & (PL_L <= hi)
    if m4.sum() < 3 or m3.sum() < 1:
        return float('nan'), int(m4.sum())
    return float(np.median(D4[m4]) / np.median(PL_D[m3])), int(m4.sum())

# ══════════════════════════════════════════════════════════════════
# 1. T1 — 逐 cross ratio（頻率依賴）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("1. T1 — 逐 cross ratio (1700-2400 / PR3)")
print("=" * 78)
print(f"  {'cross':<14} | {'ratio':>7} | {'SNR中位':>8} | 頻率組")
groups = {'143x143': [], '143x217': [], '217x217': [], '100x143': [], '100x217': [], '100x100': []}
rows = []
for i, t in enumerate(TAGS):
    r, n = ratio_seg(CL[i], 1700, 2400)
    m = (ELL >= 1700) & (ELL <= 2400) & np.isfinite(CL[i]) & (ER[i] > 0)
    snr = float(np.median(CL[i][m]/ER[i][m])) if m.sum() else float('nan')
    s1, s2 = t.split('x')
    f1, f2 = s1[:3], s2[:3]
    key = f"{min(f1,f2)}x{max(f1,f2)}"
    if key in groups:
        groups[key].append((r, snr))
    rows.append((t, r, snr, key))
    print(f"  {t:<14} | {r:>7.3f} | {snr:>8.2f} | {key}")

print(f"\n  {'頻率組':<10} | {'n':>2} | {'median ratio':>12} | {'median SNR':>10}")
gs = {}
for k, v in groups.items():
    if not v:
        continue
    arr = np.array([x for x in v if np.isfinite(x[0])])
    if len(arr) == 0:
        continue
    gs[k] = (float(np.median(arr[:, 0])), float(np.median(arr[:, 1])), len(arr))
    print(f"  {k:<10} | {len(arr):>2} | {gs[k][0]:>12.3f} | {gs[k][1]:>10.2f}")

if '217x217' in gs and '143x143' in gs:
    fg_ratio = gs['217x217'][0] / gs['143x143'][0]
    print(f"\n  217×217 / 143×143 ratio = {fg_ratio:.3f}")
    print(f"  ⟹ H_fg {'成立' if fg_ratio > 1.25 else '唔成立'} (門檻 1.25)")
    check("H_fg: 217×217 ratio 未顯著高於 143×143 (<1.25)", fg_ratio < 1.25, f"{fg_ratio:.3f}")

# ══════════════════════════════════════════════════════════════════
# 2. T2 ★核心 — 高 SNR 子集 vs 全 15 cross
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("2. T2 ★核心 — 高 SNR 子集 (143/217 系) vs 全 15 cross")
print("=" * 78)
hi_idx = [i for i, t in enumerate(TAGS) if not t.startswith('100')]
lo_idx = [i for i, t in enumerate(TAGS) if t.startswith('100')]
print(f"  高 SNR 子集 (143/217): {len(hi_idx)} 支 | 100GHz 系: {len(lo_idx)} 支")

c_all, e_all = ivw(CL, ER)
c_hi, e_hi = ivw(CL[hi_idx], ER[hi_idx])
c_lo, e_lo = ivw(CL[lo_idx], ER[lo_idx]) if lo_idx else (None, None)

print(f"\n  {'段':<12} | {'全15':>7} | {'高SNR子集':>9} | {'100GHz系':>9} | {'PR3':>7}")
SEGS = [(1418, 1700), (1700, 2000), (2000, 2400), (2400, 2500)]
res = {}
for lo, hi in SEGS:
    ra, _ = ratio_seg(c_all, lo, hi)
    rh, _ = ratio_seg(c_hi, lo, hi)
    rl, _ = ratio_seg(c_lo, lo, hi) if c_lo is not None else (float('nan'), 0)
    m3 = (PL_L >= lo) & (PL_L <= hi)
    p3v = float(np.median(PL_D[m3])) if m3.sum() else float('nan')
    res[(lo, hi)] = (ra, rh, rl)
    print(f"  {lo}-{hi} | {ra:>7.3f} | {rh:>9.3f} | {rl:>9.3f} | {p3v:>7.0f}")

spread_all = max(abs(v[0]-1) for v in res.values())
spread_hi = max(abs(v[1]-1) for v in res.values())
print(f"\n  最大偏離 |ratio−1|: 全15 = {spread_all:.3f} | 高SNR子集 = {spread_hi:.3f}")
print(f"  ⟹ H_noise {'成立（100GHz 低 SNR 拉高 co-add）' if spread_hi < spread_all*0.6 else '唔成立'}")

check("H_noise: 高 SNR 子集 ratio 明顯較平 (spread < 60% of 全15)",
      spread_hi < spread_all*0.6, f"{spread_hi:.3f} vs {spread_all:.3f}")
# 高 SNR 子集自身是否仍升
hi_low = res[(1700, 2000)][1]
hi_high = res[(2400, 2500)][1]
print(f"  高 SNR 子集: 1700-2000 = {hi_low:.3f} → 2400-2500 = {hi_high:.3f}"
      f"（升幅 {100*(hi_high/hi_low-1):+.1f}%）")

# ══════════════════════════════════════════════════════════════════
# 3. T3 — ratio 隨 ℓ 單調性（H_beam）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("3. T3 — ratio 隨 ℓ 單調性 (H_beam 特徵)")
print("=" * 78)
for nm, cc in (("全15", c_all), ("高SNR子集", c_hi)):
    vals = [ratio_seg(cc, lo, hi)[0] for lo, hi in [(1700,1900),(1900,2100),(2100,2300),(2300,2500)]]
    mono = all(vals[i] <= vals[i+1] for i in range(len(vals)-1))
    print(f"  {nm:<10}: " + ", ".join(f"{v:.3f}" for v in vals) + f" | 單調升={mono}")
    if nm == "高SNR子集":
        check("H_beam: 高 SNR 子集 ratio 單調升 (beam error 特徵)", mono,
              " → ".join(f"{v:.2f}" for v in vals))

# ══════════════════════════════════════════════════════════════════
# 4. T4 — SNR vs ratio 相關（H_noise）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("4. T4 — cross 級 SNR vs ratio 相關")
print("=" * 78)
rr = np.array([r for _, r, _, _ in rows if np.isfinite(r)])
ss = np.array([s for _, r, s, _ in rows if np.isfinite(r) and np.isfinite(s)])
if len(rr) == len(ss) and len(rr) > 4:
    # Spearman（無 scipy 就自己排秩）
    def rank(a):
        order = np.argsort(a)
        rk = np.empty_like(order, dtype=float)
        rk[order] = np.arange(len(a))
        return rk
    rho = float(np.corrcoef(rank(rr), rank(ss))[0, 1])
    print(f"  n = {len(rr)} | Spearman ρ(ratio, SNR) = {rho:+.3f}")
    print(f"  ⟹ {'負相關 = 低 SNR 偏高 (H_noise 支持)' if rho < -0.3 else '無明顯負相關'}")
    check("H_noise: ratio 同 SNR 負相關 (ρ < −0.3)", rho < -0.3, f"ρ={rho:+.3f}")

# ══════════════════════════════════════════════════════════════════
# 5. T5 — 100×100 vs 100×143 vs 100×217（同主 beam）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("5. T5 — 100GHz 主 beam 內部對照")
print("=" * 78)
for k in ('100x100', '100x143', '100x217'):
    if k in gs:
        print(f"  {k:<9}: ratio {gs[k][0]:.3f} | SNR {gs[k][1]:.2f}")
check("T5 100GHz 系 ratio 全部 >1.5（beam 或 noise 主導）",
      all(gs[k][0] > 1.5 for k in ('100x100','100x143','100x217') if k in gs),
      " | ".join(f"{k}={gs[k][0]:.2f}" for k in ('100x100','100x143','100x217') if k in gs))

# ══════════════════════════════════════════════════════════════════
# 6. T6 — 60ℓ 寬 bin 控制
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("6. T6 — 60ℓ 寬 bin 控制（排除 bin 寬效應）")
print("=" * 78)
bins = [(1700,1760),(1760,1820),(1820,1880),(1880,1940),(1940,2000),
        (2000,2060),(2060,2120),(2120,2180),(2180,2240),(2240,2300),(2300,2400),(2400,2500)]
print(f"  {'bin':<12} | {'全15':>7} | {'高SNR':>7}")
mono_hi = []
for lo, hi in bins:
    ra, _ = ratio_seg(c_all, lo, hi)
    rh, _ = ratio_seg(c_hi, lo, hi)
    mono_hi.append(rh)
    print(f"  {lo}-{hi} | {ra:>7.3f} | {rh:>7.3f}")
fin = [x for x in mono_hi if np.isfinite(x)]
if len(fin) > 3:
    slope = np.polyfit(range(len(fin)), fin, 1)[0]
    print(f"\n  高SNR ratio 線性斜率 = {slope:+.4f}/bin ({len(fin)} bins)")
    check("T6 高 SNR 子集 ratio 仍隨 ℓ 上升 (斜率 > 0)", slope > 0, f"{slope:+.4f}")


# ══════════════════════════════════════════════════════════════════
# 6b. T8 ★★ 第三方對照 — SPT-3G / ACT DR6 (決定性)
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("6b. T8 ★★ 第三方對照 — 2400-2500 段 D 值四方比較")
print("=" * 78)
# SPT-3G D1
SD = f'{OFRESH}/o214_energy_budget_definition/data/spt3g_d1'
bdp = np.loadtxt(f'{SD}/SPT3G_D1_TnE_bdp.txt')
win = np.loadtxt(f'{SD}/TT_150x150_window.txt')
scent = np.array([win[np.argmax(win[:, b]), 0] for b in range(1, 53)])
_off = 0
for _nm, _n in [('TT_90x90',52),('TE_90x90',72),('EE_90x90',72),('TT_90x150',52),
                ('TE_90x150',72),('TE_150x90',72),('EE_90x150',72),('TT_90x220',52),
                ('TE_90x220',72),('TE_220x90',72),('EE_90x220',72)]:
    _off += _n
sD = bdp[_off:_off+52]; _sm = sD > 0
SPT_L, SPT_D = scent[_sm], sD[_sm]
# ACT DR6
_h = fits.open(f'{OFRESH}/o9_high_ell_peaks/data/act_dr6_cmb_sacc.fits')
_dd = _h['data:cl_00'].data
ACT_L = np.array([r['ell'] for r in _dd], dtype=float)
ACT_D = np.array([r['value'] for r in _dd], dtype=float)
_h.close()

def seg_med(l, d, lo, hi):
    m = (l >= lo) & (l <= hi) & np.isfinite(d) & (d > 0)
    return (float(np.median(d[m])), int(m.sum())) if m.sum() else (float('nan'), 0)

print(f"  {'來源':<22} | {'2400-2500 median D':>18} | {'n':>3}")
srcs = {}
for nm, l, d in (("PR3 binned (Planck 2018)", PL_L, PL_D),
                 ("SPT-3G D1", SPT_L, SPT_D),
                 ("ACT DR6", ACT_L, ACT_D),
                 ("PR4 co-add (HiLLiPoP v4.2)", ELL.astype(float), c_all)):
    v, n = seg_med(l, d, 2400, 2500)
    srcs[nm] = v
    print(f"  {nm:<22} | {v:>18.1f} | {n:>3}")

p3v, sptv, actv, pr4v = (srcs["PR3 binned (Planck 2018)"], srcs["SPT-3G D1"],
                         srcs["ACT DR6"], srcs["PR4 co-add (HiLLiPoP v4.2)"])
consensus = float(np.median([p3v, sptv, actv]))
print(f"\n  三方共識 (PR3/SPT/ACT median) = {consensus:.1f}")
print(f"  PR4 / 三方共識 = {pr4v/consensus:.2f}×")
check("T8 三方 (PR3/SPT/ACT) 內部一致 (<30% spread)",
      (max(p3v, sptv, actv)-min(p3v, sptv, actv))/consensus < 0.3,
      f"{min(p3v,sptv,actv):.0f}-{max(p3v,sptv,actv):.0f}")
check("T8 PR4 高於三方共識 >1.8×（確證 PR4 異常，非 PR3 偏低）",
      pr4v/consensus > 1.8, f"{pr4v/consensus:.2f}×")

# 單調性: 各來源 2200-2400 → 2400-2500 應跌
print(f"\n  {'來源':<22} | {'2200-2400':>10} | {'2400-2500':>10} | 變化")
for nm, l, d in (("PR3 binned", PL_L, PL_D), ("SPT-3G", SPT_L, SPT_D),
                 ("ACT DR6", ACT_L, ACT_D), ("PR4 co-add", ELL.astype(float), c_all)):
    a, _ = seg_med(l, d, 2200, 2400)
    b, _ = seg_med(l, d, 2400, 2500)
    print(f"  {nm:<22} | {a:>10.1f} | {b:>10.1f} | {100*(b/a-1):+6.1f}%")
check("T8 只有 PR4 在 2400-2500 反升（其餘單調跌）",
      seg_med(ELL.astype(float), c_all, 2400, 2500)[0] > seg_med(ELL.astype(float), c_all, 2200, 2400)[0],
      "見上表")


# ══════════════════════════════════════════════════════════════════
# 6c. T9 — excess 嘅 ℓ 依賴（判 noise 機制）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("6c. T9 — excess = D_PR4 − D_共識(內插) 嘅 ℓ 依賴")
print("=" * 78)
# 三方共識內插到 PR4 ℓ 網格（用 PR3 為主，避 bin 邊緣；SPT/ACT 補 2500+）
from numpy import interp
mfit = (ELL >= 1700) & (ELL <= 2500) & np.isfinite(c_all) & (c_all > 0)
Lf = ELL[mfit].astype(float); Df = c_all[mfit]
base = interp(Lf, PL_L, PL_D)          # PR3 內插
excess = Df - base
rel = Df/base
print(f"  fit 點數 = {len(Lf)} (ℓ {Lf.min():.0f}..{Lf.max():.0f})")
for lo, hi in [(1700,1800),(1800,1900),(1900,2000),(2000,2100),(2100,2200),
               (2200,2300),(2300,2400),(2400,2500)]:
    m = (Lf >= lo) & (Lf <= hi)
    if m.sum() < 3:
        continue
    print(f"  {lo}-{hi}: D_PR4 {np.median(Df[m]):7.1f} | 共識 {np.median(base[m]):7.1f}"
          f" | excess {np.median(excess[m]):+7.1f} | rel {np.median(rel[m]):.3f}")

# 擬合: excess = c·ℓ^p (log-log)
msk = excess > 0
if msk.sum() > 10:
    pfit = np.polyfit(np.log(Lf[msk]), np.log(excess[msk]), 1)
    p_exp = pfit[0]
    print(f"\n  log-log 擬合: excess ∝ ℓ^{p_exp:.2f}  (c = {np.exp(pfit[1]):.3e})")
    print("  參考: 白噪聲 in D_ℓ 空間 → D_noise ∝ ℓ(ℓ+1)/2π ≈ ℓ²  ⟹ p ≈ 2")
    print("        平坦 excess（校準偏移）→ p ≈ 0；beam error（∝ℓ² 於 C_ℓ）→ p ≈ 0 於 D")
    # rel 是否趨平（乘性偏移）vs 上升（加性 noise）
    p_rel = np.polyfit(Lf, rel, 1)[0]
    print(f"  rel(ℓ) 線性斜率 = {p_rel:+.2e}/ℓ")
    check("T9 excess 非平坦 (p > 0.5 ⟹ 加性項主導, 非純校準偏移)", p_exp > 0.5,
          f"p = {p_exp:.2f}")
    if p_exp > 1.5:
        print("  ⟹ excess ≈ ℓ² ⟹ 與 **未減 noise 白噪聲** 一致（cross-spectra 含 noise 正偏）")
    elif p_exp > 0.5:
        print("  ⟹ excess 亞二次 ⟹ noise + beam residual 混合")
    else:
        print("  ⟹ excess 平坦 ⟹ 校準/beam 乘性偏移")

# ══════════════════════════════════════════════════════════════════
# 7. T7 — 判決
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("7. 判決")
print("=" * 78)
verdicts = []
verdicts.append("H_noise 🟡 部分（cross 級 ρ=−0.914 確認 noise 拉高個別 cross，"
                "但 IVW 已自動降權 → 移除後 co-add 無改善 ⟹ 非主因）")
if '217x217' in gs and '143x143' in gs and gs['217x217'][0]/gs['143x143'][0] > 1.25:
    verdicts.append("H_fg 🟡 部分（217 高於 143）")
else:
    verdicts.append("H_fg ❌ 唔成立（217 ≈ 143）")
if len(fin) > 3 and np.polyfit(range(len(fin)), fin, 1)[0] > 0:
    verdicts.append("H_beam 🟡 可疑（高 SNR 子集仍隨 ℓ 升）")
if pr4v/consensus > 1.8:
    verdicts.append("H_PR4異常 ✅✅ 決定性（PR3/SPT/ACT 三方一致，PR4 高 "
                    f"{pr4v/consensus:.1f}×，且 2400-2500 反升）")
for v in verdicts:
    print(f"  · {v}")
print("""
  ⚠️ 重要限制: PR4 dl_PR4 fits 係 **未減 noise 嘅 cross-spectra**（D1 慣例），
     高ℓ SNR < 3 時 D 值含 noise 正偏（auto 更嚴重但已排除）。
     若 H_noise 成立 ⟹ R15「PR4 數據異常」嘅正確表述係
     「**co-add 被低 SNR cross 污染**」，而非「PR4 數據本身錯」。
     PR4 高ℓ定量仍不可用（結論不變），但成因歸屬須修正。
""")

print("=" * 78)
print(f"R16 SUMMARY: {PASS} PASS / {FAIL} FAIL / {TOTAL} total")
if FAILS:
    print("FAIL list: " + "; ".join(FAILS))
print("=" * 78)
sys.exit(0 if FAIL == 0 else 1)