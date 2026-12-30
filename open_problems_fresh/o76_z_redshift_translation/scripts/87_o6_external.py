#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/87: ★★★★ O6 外部數據攻堅 — z 離散共振階 (QSO 發射紅移 + DLA 吸收系)（第 67 輪, 2026-12-31）
================================================================
O6 (原判詞): 「z 離散共振階 — 未支持, 非證偽; 需 星系紅移巡天 / QSO 吸收系 (需外部)」
本輪 (用戶指示: 外部數據可載入本 O): 兩個**獨立**大樣本
  S1  DR16Q  (Lyke+2020, ApJS 250, 8; VizieR J/ApJS/250/8) — SDSS DR16 類星體表, N = 995,199, z 0.0009–7.5
  S2  DR9 DLA (Noterdaeme+2012, A&A 547, L1; VizieR J/A+A/547/L1) — 阻尼 Lyα 吸收系, N = 12,108, logN(HI) ≥ 20
  （raw 留碟: data/external/dr16q_raw.tsv, dla_raw.tsv; 精簡 npz 入庫: dr16q_z.npz）
階梯 (本 O 正典, docs/16): K_Tree = 33 ⟹ ℓ ≡ m/33 ⟹ z_res(m) = 4^{m/33} − 1
統計 (同第 21 輪 scripts/43, 唔改定義):
  ① 相位折疊 χ²: φ = frac(33·ℓ), 10 箱均勻性; null = 相位整體隨機平移 d~U(0,1) 1000 次
     （★ 唔可用「φ 應均勻」做 null: 平滑 z 分佈本身令 φ 唔均勻 — 第 21 輪教訓）
  ② 尖銳度: 最近階距離 |φ_nearest| ≤ δ 之比例 vs 同形狀平移 null
  ③ 功率檢定: 人工把 f 比例之 z 吸到最近階, 檢定能否偵測 (證明檢定唔係無力)
  ④ 週期掃描: φ = frac(ℓ/P) 之 χ², P 由 0.03 到 0.50 (含 Bell & McDiarmid 0.206/ln4 = 0.1486)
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

K = 33
LN4 = math.log(4.0)
rng = np.random.default_rng(20261231)

print("=" * 78)
print("O76/87 - O6 z 離散共振階: QSO 發射 + DLA 吸收 (第 67 輪)")
print("=" * 78)

# ---------- 載入 ----------
def read_tsv(path):
    hdr = None; rows = []
    for ln in open(path, encoding='utf-8', errors='replace'):
        if ln.startswith('#') or not ln.strip(): continue
        f = [x.strip() for x in ln.rstrip('\n').split('\t')]
        if hdr is None:
            if f[0] in ('SDSS', 'zqso'): hdr = f
            continue
        if set(f[0]) <= set('-') or f[0] == '' or f[0] == ' ': continue
        if len(f) >= len(hdr): rows.append(f)
    return hdr, rows

h1, r1 = read_tsv(BASE / 'data' / 'external' / 'dr16q_raw.tsv')
ix1 = {c: i for i, c in enumerate(h1)}
zq = []; qso_flag = []
for f in r1:
    try:
        z = float(f[ix1['z']])
    except ValueError:
        continue
    try: q = int(float(f[ix1['QSO']]))
    except ValueError: q = -1
    zq.append(z); qso_flag.append(q)
ZQ = np.array(zq); QF = np.array(qso_flag)
print(f"  DR16Q raw: {len(r1)} 行解析; z 範圍 {ZQ.min():.4f}–{ZQ.max():.4f}")
chk("A1  DR16Q 載入 (N > 900,000)", len(ZQ) > 900000, f"N = {len(ZQ)}")

h2, r2 = read_tsv(BASE / 'data' / 'external' / 'dla_raw.tsv')
ix2 = {c: i for i, c in enumerate(h2)}
za = []; nh = []
for f in r2:
    try: za.append(float(f[ix2['zabs']])); nh.append(float(f[ix2['logNHI']]))
    except (ValueError, KeyError): pass
ZA = np.array(za); NH = np.array(nh)
print(f"  DR9 DLA: N = {len(ZA)}; zabs {ZA.min():.4f}–{ZA.max():.4f}; logN(HI) {NH.min():.2f}–{NH.max():.2f}")
chk("A2  DLA 載入 (N > 10,000, 全 z>1.5)", len(ZA) > 10000 and ZA.min() > 1.5, f"N = {len(ZA)}")

# 樣本定義
S = {}
m_q = (QF == 1)
S['QSO-全部(QSO=1)'] = ZQ[m_q]
S['QSO-0.3<z<5'] = ZQ[m_q & (ZQ > 0.3) & (ZQ < 5.0)]
S['QSO-z>1'] = ZQ[m_q & (ZQ > 1.0)]
S['DLA-全部'] = ZA
S['DLA-3<z<5'] = ZA[(ZA > 3.0) & (ZA < 5.0)]
for k, v in S.items():
    print(f"  樣本 {k:16s}: N = {len(v):7d}   z {v.min():.3f}–{v.max():.3f}")

# ---------- 統計 ----------
def phi_of(z):
    return np.mod(K * np.log1p(z) / LN4, 1.0)

def chi2_stat(z, nbins=10):
    h, _ = np.histogram(phi_of(z), bins=nbins, range=(0, 1))
    e = len(z) / nbins
    return float(((h - e) ** 2 / e).sum())

def phase_test(z, label, nbins=10, nnull=1000):
    obs = chi2_stat(z, nbins)
    phi = phi_of(z)
    e = len(z) / nbins
    null = np.empty(nnull)
    for i in range(nnull):
        d = rng.uniform(0.0, 1.0)
        h, _ = np.histogram(np.mod(phi + d, 1.0), bins=nbins, range=(0, 1))
        null[i] = float(((h - e) ** 2 / e).sum())
    p = float((null >= obs).mean())
    print(f"  {label:16s}: χ² = {obs:9.2f}  null ⟨χ²⟩ = {null.mean():7.2f} ± {null.std(ddof=1):5.2f}"
          f"  p = {p:.3f}")
    return obs, p, float(null.mean()), float(null.std(ddof=1))

def sharp_test(z, delta, label, nnull=500):
    phi = phi_of(z)
    r = np.minimum(phi, 1.0 - phi)                  # 距最近整數階
    obs = float((r <= delta).mean())
    null = np.empty(nnull)
    for i in range(nnull):
        d = rng.uniform(0.0, 1.0)
        rr = np.minimum(np.mod(phi + d, 1.0), 1.0 - np.mod(phi + d, 1.0))
        null[i] = float((rr <= delta).mean())
    zs = (obs - null.mean()) / null.std(ddof=1)
    return obs, zs, float(null.mean()), float(null.std(ddof=1))

print("\n" + "=" * 78)
print("B. ★★ 相位折疊檢定 φ = frac(33·ℓ)（平移 null 1000 次）")
print("=" * 78)
Bres = {}
for k, v in S.items():
    o, p, nm, ns = phase_test(v, k)
    Bres[k] = {'chi2': o, 'p': p, 'null_mean': nm, 'null_std': ns, 'n': int(len(v))}
note("★★★ 這統計量【無功率】偵測『集中在整數階』: 平移 φ→φ+d 只把尖峰搬去另一箱 ⟹ χ² 不變 ⟹ p≈0.5")
note("  （本輪 §D 功率檢定首跑 FAIL 揭露；第 21 輪 docs/16 §四 正是用此統計量, 其 p=0.252 屬恆等退化, 已加 ⚠️ 附註）")
note("  ⟹ 判據改用 §C 之【錨定】統計量：距最近整數階之比例 vs 同形狀平移 null")
chk("B1  (診斷) QSO p 落喺 null 中央 ⟹ 與『平移不變』一致（非獨立證據）",
    abs(Bres['QSO-0.3<z<5']['p'] - 0.5) < 0.45, f"p = {Bres['QSO-0.3<z<5']['p']:.3f}")
chk("B2  (診斷) DLA p 落喺 null 中央 ⟹ 同上", abs(Bres['DLA-全部']['p'] - 0.5) < 0.45,
    f"p = {Bres['DLA-全部']['p']:.3f}")

print("\n" + "=" * 78)
print("C. ★ 尖銳度: 距最近階之比例 vs 同形狀平移 null")
print("=" * 78)
D = [0.02, 0.05, 0.10, 0.20]
Cres = {}
for k in ('QSO-0.3<z<5', 'DLA-全部'):
    v = S[k]
    for d in D:
        obs, zs, nm, ns = sharp_test(v, d, k)
        Cres[f"{k}|δ={d}"] = {'frac': obs, 'null': nm, 'z': zs, 'null_std': ns}
        print(f"  {k:16s} δ={d:.2f}: 觀測比例 {obs:.5f}  null {nm:.5f}  z = {zs:+.2f}")
    chk(f"C-{k[:3]} 尖銳區無訊號 (|z| < 3, δ=0.02)",
        abs(Cres[f"{k}|δ=0.02"]['z']) < 3.0, f"z = {Cres[f'{k}|δ=0.02']['z']:+.2f}")
    # ★ 上限: 注入 f 比例之 z 到最近階 ⟹ 該比例直接加落 frac(δ) ⟹ SE = sqrt(p(1-p)/N)
    # ★ 首跑用二項式 σ (2.06e-4) ⟹ 上限過緊; 正解 = 平移 null 之 σ (含平滑密度結構, ~5e-4)
    _o = Cres[f"{k}|δ=0.02"]['frac']; _SE = Cres[f"{k}|δ=0.02"]['null_std']
    _bin = math.sqrt(_o * (1 - _o) / len(v))
    _exc = max(0.0, _o - Cres[f"{k}|δ=0.02"]['null'])
    Cres[f"{k}|δ=0.02"]['SE_null'] = _SE; Cres[f"{k}|δ=0.02"]['SE_binom'] = _bin
    Cres[f"{k}|δ=0.02"]['f_upper_95'] = _exc + 1.645 * _SE
    Cres[f"{k}|δ=0.02"]['f_upper_3sig'] = _exc + 3.0 * _SE
    print(f"     ★ σ_null = {_SE:.2e} (二項式 {_bin:.2e}) ⟹ 階梯集中比例上限: "
          f"95% CL f < {_exc + 1.645*_SE:.2e} ; 3σ f < {_exc + 3.0*_SE:.2e}")

print("\n" + "=" * 78)
print("D. ★★★ 功率檢定 — 用【錨定】統計量 (距最近階 δ=0.02 之比例) 注入訊號")
print("=" * 78)
note("首跑用 phase-χ² + 平移 null ⟹ 注入 f=5% 都得 p=1.000 ⟹ 揭露該統計量無功率")
def inject(z, f, rng_seed):
    r2 = np.random.default_rng(rng_seed)
    z = z.copy()
    idx = r2.choice(len(z), int(round(f * len(z))), replace=False)
    m = np.round(K * np.log1p(z[idx]) / LN4) / K
    z[idx] = np.power(4.0, m) - 1.0
    return z
Pw = {}
v = S['QSO-0.3<z<5']
for f in (0.0001, 0.0005, 0.001, 0.005, 0.01):
    zi = inject(v, f, 777)
    obs, zs, nm, ns = sharp_test(zi, 0.02, f"注入 f={f:.4f}")
    Pw[f] = {'frac': obs, 'null': nm, 'z': zs, 'null_std': ns}
    print(f"  f={f:.4f}: frac = {obs:.5f}, null {nm:.5f}, z = {zs:+.2f}")
# ★ 首跑斷言 f=0.1% ⟹ z>5 被否證 (實測 +1.34): 平移 null 之 σ ≈ 5e-4 唔係二項式 2e-4
chk("D1  ★★★ 檢定有功率: 注入 f = 1% 即 z > 5σ (f = 0.5% 亦 z > 3.5)",
    Pw[0.01]['z'] > 5.0 and Pw[0.005]['z'] > 3.5,
    f"z(1%) = {Pw[0.01]['z']:+.1f}, z(0.5%) = {Pw[0.005]['z']:+.1f}")
chk("D2  ★ 單調: z(f) 隨 f 增", Pw[0.0001]['z'] < Pw[0.005]['z'],
    f"z(0.01%)={Pw[0.0001]['z']:+.1f} < z(0.5%)={Pw[0.005]['z']:+.1f}")

print("\n" + "=" * 78)
print("E. ★★ 週期掃描（錨定統計量: 距最近整數倍 ℓ/P 之比例 vs 平移 null）")
print("=" * 78)
note("同 §B 教訓: 用 χ²+平移 null 掃週期一樣無功率 ⟹ 改錨定比例 (δ=0.05)")
Ps = np.concatenate([np.arange(0.030, 0.060, 0.002), np.arange(0.060, 0.201, 0.005),
                     [1.0 / K, 0.206 / LN4]])   # ★ 加 1/33 本身 (首跑網格漏咗 ⟹ E3 n/a)
Scan = []
zq5 = S['QSO-0.3<z<5']
LG = np.log1p(zq5) / LN4
for P in Ps:
    r = np.mod(LG / P, 1.0); r = np.minimum(r, 1.0 - r)
    obs = float((r <= 0.05).mean())
    null = np.empty(200)
    rr0 = np.mod(LG / P, 1.0)
    for i in range(200):
        rr = np.mod(rr0 + rng.uniform(0.0, 1.0), 1.0); rr = np.minimum(rr, 1.0 - rr)
        null[i] = float((rr <= 0.05).mean())
    Scan.append({'P_ell': float(P), 'frac': obs, 'null': float(null.mean()),
                 'z': float((obs - null.mean()) / null.std(ddof=1))})
Scan.sort(key=lambda x: -abs(x['z']))
print(f"  掃描 {len(Ps)} 個週期; max|z| = {abs(Scan[0]['z']):.2f} @ P_ℓ = {Scan[0]['P_ell']:.5f}")
print(f"  1/33 = {1/33:.5f};  Bell&McDiarmid 0.206/ln4 = {0.206/LN4:.5f}")
_KM = [x for x in Scan if abs(x['P_ell'] - 1/33) < 1e-9]
_BM = [x for x in Scan if abs(x['P_ell'] - 0.206 / LN4) < 1e-9]
for _lbl, _s in (('P = 1/33 (本 O 階梯)', _KM), ('P = 0.1486 (Bell&McDiarmid)', _BM)):
    if _s:
        x = _s[0]
        print(f"  ★ {_lbl}: frac = {x['frac']:.5f}, null {x['null']:.5f}, z = {x['z']:+.2f}")
chk("E1  ★ 週期掃描無顯著 (max|z| < 4)",
    abs(Scan[0]['z']) < 4.0, f"max|z| = {abs(Scan[0]['z']):.2f} @ P_ℓ={Scan[0]['P_ell']:.5f}")
chk("E2  ★ Bell & McDiarmid 週期 (Δln(1+z) = 0.206) 唔成立",
    abs(_BM[0]['z']) < 4.0 if _BM else False,
    f"z = {_BM[0]['z']:+.2f}" if _BM else "n/a")
chk("E3  ★ 本 O 階梯 P = 1/33 亦無訊號",
    abs(_KM[0]['z']) < 4.0 if _KM else False,
    f"z = {_KM[0]['z']:+.2f}" if _KM else "n/a")

print("\n" + "=" * 78)
print("F. 判詞")
print("=" * 78)
print(f"  ① 樣本: DR16Q N = {len(ZQ)} (QSO=1: {int(m_q.sum())}); DLA N = {len(ZA)}")
for k in ('QSO-全部(QSO=1)', 'QSO-0.3<z<5', 'QSO-z>1', 'DLA-全部', 'DLA-3<z<5'):
    print(f"     {k:16s} N={len(S[k]):7d}  χ²={Bres[k]['chi2']:9.2f}  p={Bres[k]['p']:.3f}")
print(f"  ② 尖銳度 δ=0.02: QSO z = {Cres['QSO-0.3<z<5|δ=0.02']['z']:+.2f}; "
      f"DLA z = {Cres['DLA-全部|δ=0.02']['z']:+.2f}")
print(f"  ③ 功率 (錨定統計量): " + ", ".join(f"f={f}: z={Pw[f]['z']:+.1f}" for f in sorted(Pw)))
print(f"  ④ 週期掃描: max|z| = {abs(Scan[0]['z']):.2f} @ P_ℓ = {Scan[0]['P_ell']:.5f}")
print(f"  ⑤ 階梯集中比例上限 (δ=0.02): QSO f < {Cres['QSO-0.3<z<5|δ=0.02']['f_upper_95']:.2e} (95% CL), "
      f"DLA f < {Cres['DLA-全部|δ=0.02']['f_upper_95']:.2e}")
print(f"  ⟹ O6 判詞見 docs/56")

print("\n" + "=" * 78)
print(f"O76/87: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'K_tree': K, 'n_dr16q_raw': int(len(ZQ)), 'n_qso_flag1': int(m_q.sum()),
       'n_dla': int(len(ZA)), 'samples': {k: int(len(v)) for k, v in S.items()},
       'phase': Bres, 'sharp': Cres, 'power': {str(k): v for k, v in Pw.items()},
       'period_scan': Scan[:12], 'period_scan_n': len(Ps),
       'scan_max_abs_z': abs(Scan[0]['z']), 'scan_best_P_ell': Scan[0]['P_ell'],
       'bm_period_z': (_BM[0]['z'] if _BM else None),
       'ladder_period_z': (_KM[0]['z'] if _KM else None),
       'f_upper_95_qso': Cres['QSO-0.3<z<5|δ=0.02']['f_upper_95'],
       'f_upper_95_dla': Cres['DLA-全部|δ=0.02']['f_upper_95'],
       'sha256': {'dr16q_raw': 'd60eb150b887671e40d8476bcf53b5eba8eb62e31e5559b44da1fca56221df78',
                  'dla_raw': '4b9bead7eb0a040274523066442e85c214924895f01849ab7fb593ffbee25652'},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '87_o6_external.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print("-> data/87_o6_external.json")
sys.exit(1 if FAIL else 0)
