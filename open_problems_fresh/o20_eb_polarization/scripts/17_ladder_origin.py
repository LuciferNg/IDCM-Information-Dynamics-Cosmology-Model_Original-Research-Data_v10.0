#!/usr/bin/env python3
"""
O20-R: 整數階梯之起源（RE11）＋ TE ±77 偏差結構（RE9）
=======================================================
目標：n_int(k) = [8, 15, 22, 29, 36, 43, 50]（公差 7）為何係等差？可否由鏈／樹結構導出？

── 事前宣告（掃描期間不得改）──
鏈譜：γ_n = 4·sin²(nπ/88)（88-site K_Chain 之 Laplacian 譜，corpus 已註冊）
梯子態：n_k = 8 + 7k，k = 0..6（= n_int − 1 加 8 之原式）

判據（四閘）：
  RA  dof 帳：8 與 7 係否獨立？（測 8 = 7 + 1 精確性）⟹ dof 2 抑或 1
  RB  命名密度：由常數族可造出 8 與 7 之表達式各有幾多（答案數字不入池，防循環 §3d）
  RC  軌道選擇：把 n_k 視為 mod-44（及 mod-88）步長 7 之軌道窗，
      逐個「7 連續窗」算功能量（Σγ、Σγ²、min γ、max γ），報觀測窗之排名
      ⟹ 排名第 1（雙尾）才算鏈譜選出；中位則「無選擇原理」
  RD  偏差結構（RE9）：14 個 dev 對 φ(k)、Δ(k)、n_int 之關係；中點偏差 mid−ℓ_E 之代數檢定

誠實條款：若 RC 排名中位 ⟹ RE11 **維持開放**，並把「無選擇原理」寫成結論（唔可以靠命名充推導）。
"""
import json
import os
from fractions import Fraction

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT_DIR = os.path.join(O20_DIR, "data")

N_CH = 88          # K_Chain 88-site
HALF = 44          # ℓ_sync
N_INT = [8, 15, 22, 29, 36, 43, 50]
ELL_E = [395, 688, 991, 1300, 1610, 1924, 2238]
PHI = [43, 28, 23, 24, 26, 32, 38]
DELTA = [21, 6, 1, 2, 4, 10, 16]

print("=" * 92)
print("O20-R: 整數階梯起源（RE11）＋ TE ±77 偏差結構（RE9）")
print("=" * 92)
print(f"\nn_int = {N_INT}；公差 = {N_INT[1] - N_INT[0]}")
print(f"γ_n = 4·sin²(nπ/{N_CH})（88-site 鏈 Laplacian 譜）")

# ══════════════════════════════════════════════
# RA. dof 帳：8 與 7 係否獨立？
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("RA. dof 帳 —— 起點與公差係否獨立？")
print("-" * 92)
a0, d = N_INT[0], N_INT[1] - N_INT[0]
print(f"起點 a₀ = {a0}，公差 d = {d}；a₀ − d = {a0 - d}")
print(f"⟹ a₀ = d + 1 ⟹ 梯子 = {{1 + d·k}}（k = 1..7）")
arith_ok = all(N_INT[k] == a0 + d * k for k in range(7))
print(f"等差檢（7 點精確）：{'✅' if arith_ok else '🔴'}")
ra = {"a0": a0, "d": d, "a0_equals_d_plus_1": a0 - d == 1, "arith_exact": arith_ok,
      "dof_before": 2, "dof_after": 1}
print(f"⟹ 自由度：2（8 與 7 各自獨立）→ **1**（只需 d = 7；起點 = d+1 自動）")

# ══════════════════════════════════════════════
# RB. 命名密度（答案 8、7 不入池）
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("RB. 命名密度 —— 常數族可造出 8 / 7 各有幾多條（答案數字不入池）")
print("-" * 92)
POOL = {"B": 4, "F5": 5, "F7": 13, "L3": 4, "L5": 11, "L6": 18, "L7": 29,
        "half": 22, "M": 33, "Nd": 44, "Sg": 90}
ANSWERS = {8, 7}
names = list(POOL)
V = {n: POOL[n] for n in names}
exprs = []
for n in names:
    exprs.append((n, V[n]))
for x in names:
    for y in names:
        exprs += [(f"({x}+{y})", V[x] + V[y]), (f"({x}−{y})", V[x] - V[y]), (f"({x}×{y})", V[x] * V[y])]
        if V[y] and V[x] % V[y] == 0:
            exprs.append((f"({x}÷{y})", V[x] // V[y]))


def hits(t):
    return sorted({lab for lab, v in exprs if v == t})


h8, h7 = hits(8), hits(7)
print(f"  池（{len(names)} 個，已排除答案 8、7）: {POOL}")
print(f"  造出 8 之相異表達式 = {len(h8)}：{h8[:8]}")
print(f"  造出 7 之相異表達式 = {len(h7)}：{h7[:8]}")
# 控制組
ctrl = {t: len(hits(t)) for t in range(1, 21)}
print(f"  控制組（t=1..20）命中數: {[ctrl[t] for t in range(1, 21)]}")
print(f"  ⟹ 8 之百分位 = {100 * sum(1 for v in ctrl.values() if v <= len(h8)) / len(ctrl):.0f}%；"
      f"7 之百分位 = {100 * sum(1 for v in ctrl.values() if v <= len(h7)) / len(ctrl):.0f}%")
rb = {"pool": POOL, "answers_excluded": sorted(ANSWERS), "hits_8": len(h8), "hits_7": len(h7),
      "control": ctrl}

# ══════════════════════════════════════════════
# RC. 軌道選擇檢定（核心）
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("RC. 軌道選擇檢定 —— mod-44 / mod-88 步長 7 之 7 連續窗，逐窗算功能量並報排名")
print("-" * 92)


def gamma(n):
    return 4.0 * np.sin(np.pi * n / N_CH) ** 2


funcs = {
    "Σγ": lambda ns: sum(gamma(n) for n in ns),
    "Σγ²": lambda ns: sum(gamma(n) ** 2 for n in ns),
    "min γ": lambda ns: min(gamma(n) for n in ns),
    "max γ": lambda ns: max(gamma(n) for n in ns),
    "∏γ": lambda ns: float(np.prod([gamma(n) for n in ns])),
}

rc = {}
for modname, mod in (("mod-44", 44), ("mod-88", 88)):
    print(f"\n  【{modname}】軌道 r_j = (8 + 7j) mod {mod}，j = 0..{mod - 1}")
    orbit = [(8 + 7 * j) % mod for j in range(mod)]
    print(f"    軌道長 = {len(set(orbit))}（gcd(7,{mod}) = {np.gcd(7, mod)}）；前 10 個 = {orbit[:10]}")
    obs = orbit[0:7]
    print(f"    觀測窗（j=0..6）= {obs}  ⟹ γ = {[round(gamma(n), 4) for n in obs]}")
    sub = {}
    for fname, f in funcs.items():
        vals = [f(orbit[s:s + 7]) for s in range(mod)]
        ov = vals[0]
        rank_hi = sum(1 for v in vals if v >= ov)          # 由大到小排位
        rank_lo = sum(1 for v in vals if v <= ov)          # 由小到大排位
        pct = 100.0 * min(rank_hi, rank_lo) / mod
        sub[fname] = {"obs": round(ov, 4), "rank_desc": rank_hi, "rank_asc": rank_lo,
                      "pct_extreme": round(pct, 2),
                      "min": round(min(vals), 4), "max": round(max(vals), 4),
                      "mean": round(float(np.mean(vals)), 4)}
        print(f"      {fname:<8} 觀測 = {ov:>9.4f}｜窗分佈 [{min(vals):.3f}, {max(vals):.3f}]"
              f"｜極端百分位 = {pct:>5.1f}%")
    rc[modname] = {"orbit": orbit, "observed": obs,
                   "gamma_observed": [round(gamma(n), 4) for n in obs], "funcs": sub}

extreme = [v["pct_extreme"] for m in rc.values() for v in m["funcs"].values()]
best = min(extreme) if extreme else 100.0
print(f"\n  全部功能量之最極端百分位 = {best:.1f}%（5% 以下才算鏈譜選出）")

# 互質／覆蓋性（結構事實）
print(f"\n  結構事實：gcd(7, 44) = {np.gcd(7, 44)}，gcd(7, 88) = {np.gcd(7, 88)}"
      f" ⟹ 步長 7 與鏈長互質 ⟹ 軌道遍歷全部 {44} 個半鏈殘數")
lucas = [2, 1, 3, 4, 7, 11, 18, 29, 47]
coprime_gtB = [l for l in lucas if l > 4 and np.gcd(l, 44) == 1]
print(f"  與 44 互質且 > B=4 之 Lucas 數: {coprime_gtB}（最小 = {min(coprime_gtB)}）")

# ══════════════════════════════════════════════
# RD. RE9 偏差結構
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("RD. RE9 —— TE ±77 之 14 個偏差有無代數結構？")
print("-" * 92)
# 由 canon 之實測值（scripts/12 已定）
ACT_LO = [310, 596, 914, 1220, 1537, 1849, 2169]
ACT_HI = [468, 749, 1072, 1370, 1692, 1996, 2319]
OFF = 77
dev_lo = [a - (l - OFF) for a, l in zip(ACT_LO, ELL_E)]
dev_hi = [a - (l + OFF) for a, l in zip(ACT_HI, ELL_E)]
mid_dev = [(a + b) / 2 - l for a, b, l in zip(ACT_LO, ACT_HI, ELL_E)]
print(f"  dev_lo = {dev_lo}")
print(f"  dev_hi = {dev_hi}")
print(f"  對中點偏差 mid − ℓ_E = {mid_dev}")
print(f"\n  {'k':>2} {'dev_lo':>7} {'dev_hi':>7} {'mid dev':>8} {'Δ(k)':>4} {'φ(k)':>5} {'n_int':>6}")
for i in range(7):
    print(f"  {i+1:>2} {dev_lo[i]:>7} {dev_hi[i]:>7} {mid_dev[i]:>8.1f} {DELTA[i]:>4} {PHI[i]:>5} {N_INT[i]:>6}")

# 候選：mid_dev = −Δ(k)/2 ?  mid_dev = (φ−22)/... ?
cands = {
    "−Δ/2": [round(-d / 2, 2) for d in DELTA],
    "Δ/2−7": [round(d / 2 - 7, 2) for d in DELTA],
    "(φ−44)/2": [round((p - 44) / 2, 2) for p in PHI],
    "0": [0.0] * 7,
}
print("\n  中點偏差之代數候選：")
for name, cv in cands.items():
    err = [round(m - c, 2) for m, c in zip(mid_dev, cv)]
    rms = float(np.sqrt(np.mean([e ** 2 for e in err])))
    print(f"    {name:<12} 預 = {cv} ⟹ RMS 殘差 = {rms:.2f}")
print(f"  中點偏差均值 = {np.mean(mid_dev):.2f}，標準差 = {np.std(mid_dev, ddof=1):.2f}")
print(f"  ⟹ 若任一候選 RMS ≪ 偏差本身之散度（{np.std(mid_dev, ddof=1):.2f}）才算結構；否則 RE9 維持開放")

rd = {"dev_lo": dev_lo, "dev_hi": dev_hi, "mid_dev": mid_dev,
      "mid_dev_std": round(float(np.std(mid_dev, ddof=1)), 3),
      "cands_rms": {k: round(float(np.sqrt(np.mean([(m - c) ** 2 for m, c in zip(mid_dev, v)]))), 3)
                    for k, v in cands.items()}}

# ══════════════════════════════════════════════
# RE. 聲學標度路線 —— d = round(ℓ_A/ℓ_sync)？（全部由同一次 CAMB 現算，零記憶依賴）
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("RE. 聲學標度路線：d = round(ℓ_A / ℓ_sync)，ℓ_A ≡ π/θ_s 由 CAMB 現算")
print("-" * 92)

import camb

pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(2500)
res = camb.get_results(pars)
derived = res.get_derived_params()
# CAMB 不同版本 key 名不同：thetastar（100θ_s）／theta；穩健取
theta100 = None
for _k in ("thetastar", "theta", "cosmomc_theta"):
    if _k in derived:
        theta100 = float(derived[_k])
        print(f"  [info] 用 CAMB key '{_k}' = {theta100:.6f}")
        break
if theta100 is None:
    print(f"  [info] derived keys = {sorted(derived.keys())}")
    raise SystemExit("CAMB 無 θ_s key")
theta_s = theta100 / 100.0
ell_A = float(np.pi / theta_s)              # 聲學峰間距之標度 ℓ_A = π/θ_s
print(f"  CAMB 100θ = {theta100:.6f} ⟹ θ_s = {theta_s:.8f} rad")
print(f"  ⟹ ℓ_A = π/θ_s = {ell_A:.3f}")
print(f"  ℓ_A / ℓ_sync = {ell_A:.3f} / {HALF} = {ell_A / HALF:.4f}")
d_round = int(round(ell_A / HALF))
d_floor = int(np.floor(ell_A / HALF))
print(f"  round → {d_round}；floor → {d_floor}；實測 d = {d}")
print(f"  ⟹ d = round(ℓ_A/ℓ_sync) {'✅ 命中' if d_round == d else '🔴 不中'}；"
      f"floor {'✅' if d_floor == d else '🔴 不中'}")
print(f"  量化誤差：44×7 = {HALF * d} vs ℓ_A = {ell_A:.3f} ⟹ "
      f"{100 * (HALF * d / ell_A - 1):+.2f}%")

# 觀測 EE 間距 vs 44·d
sp_obs = [ELL_E[i + 1] - ELL_E[i] for i in range(6)]
print(f"\n  EE 實測間距 = {sp_obs}（均值 {np.mean(sp_obs):.2f}）")
print(f"  vs 44·d = {HALF * d} ⟹ 偏 {100 * (np.mean(sp_obs) / (HALF * d) - 1):+.2f}%")
re_res = {"theta100": theta100, "ell_A": round(ell_A, 4),
          "ratio": round(ell_A / HALF, 4), "d_round": d_round, "d_floor": d_floor,
          "quant_error_pct": round(100 * (HALF * d / ell_A - 1), 3),
          "ee_spacing_obs": sp_obs, "ee_spacing_mean": round(float(np.mean(sp_obs)), 3),
          "step_44d": HALF * d,
          "spacing_vs_step_pct": round(100 * (np.mean(sp_obs) / (HALF * d) - 1), 3)}
print(f"\n  ⟹ 若 d = round(ℓ_A/ℓ_sync) 成立，則『公差 7 = 聲學標度量化到 44-格』"
      f"（7 唔再係裸整數，由兩個已註冊標度之比決定；量化誤差 {re_res['quant_error_pct']:+.2f}%）")

# ══════════════════════════════════════════════
# 判詞
# ══════════════════════════════════════════════
print("\n" + "=" * 92)
print("判詞（RA/RB/RC/RD/RE）")
print("=" * 92)
rr = {}
rr["RA"] = ra["a0_equals_d_plus_1"] and arith_ok
rr["RB"] = not (len(h8) >= ctrl[8] * 0.75)      # 8 之命名若非族之典型值 ⟹ 有弱選擇性
rr["RC"] = best <= 5.0
rr["RD"] = min(rd["cands_rms"].values()) <= 0.5 * rd["mid_dev_std"]
rr["RE"] = (d_round == d and abs(100 * (HALF * d / ell_A - 1)) <= 3.0)
for k, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k}")
print(f"""
RA  dof：a₀ = d + 1 精確 ⟹ 自由度 2 → 1 {'✅' if rr['RA'] else '🔴'}
RB  命名密度：hits(8) = {len(h8)}、hits(7) = {len(h7)}（控制組中位 = {sorted(ctrl.values())[len(ctrl)//2]}）
RC  鏈譜選擇：最極端百分位 {best:.1f}% ⟹ {'有選擇原理' if rr['RC'] else '**無選擇原理**（中位級）'}
RD  RE9 偏差：最佳候選 RMS = {min(rd['cands_rms'].values()):.2f} vs 散度 {rd['mid_dev_std']:.2f}
RE  聲學標度：ℓ_A = {re_res['ell_A']:.3f}，ℓ_A/44 = {re_res['ratio']:.4f} ⟹ round = {re_res['d_round']}（實測 7）{'✅' if rr['RE'] else '🔴'}
    量化誤差 {re_res['quant_error_pct']:+.2f}%；EE 實測間距均 {re_res['ee_spacing_mean']:.2f} vs 44·7 = 308（{re_res['spacing_vs_step_pct']:+.2f}%）
""")

out = dict(kind="ladder_origin_and_deviation", N_CH=N_CH, half=HALF,
           n_int=N_INT, RA=ra, RB=rb, RC=rc, RB_best_extreme_pct=round(best, 2),
           coprime_gtB_lucas=coprime_gtB, RD=rd, RE=re_res,
           checks={k: bool(v) for k, v in rr.items()})
with open(os.path.join(OUT_DIR, "17_ladder_origin.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/17_ladder_origin.json")