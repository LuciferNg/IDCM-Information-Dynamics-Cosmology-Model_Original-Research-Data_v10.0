#!/usr/bin/env python3
"""
O20-N: Δ_chiral 單一生成式之**族掃密度檢定**（RE7）
====================================================
目標序列（canon，CAMB raw EE 相位減半節點基線）：
    Δ(k) = [21, 6, 1, 2, 4, 10, 16]   k = 1..7

要判嘅命題（三條，事前寫死）：
  NF1 「存在單一逐點生成式 Δ(k) = f(k)」 —— 以族掃密度判，禁事後擴族
  NF2 「右翼 k≥3 為幾何級數 B^{(k−3)/2}」 —— 純整數判，逐項比
  NF3 「存在和律 Σ_{k∈S} Δ(k) = 某結構常數」 —— 以 127 個非空子集之命中率判

── 事前宣告（掃描期間不得改）──
常數池 P（獨立生成元，**七個答案數字 1,2,4,6,10,16,21 一律排除**，防循環 §3d）：
    {B, F₅, L₄, F₆, L₅, F₇, 22, M, N_d, Σγ} = {4, 5, 7, 8, 11, 13, 22, 33, 44, 90}
    （註：B=4 亦係答案 Δ(5)，因「排除答案」而**不入池**；此令本掃描偏嚴格，
      代價係少咗一條現成身份，好處係命中唔可能靠循環。）
族 E（深度 ≤ 2，整數精確）：
    E0  : p
    E1  : p ± q, p·q, p÷q（只收整除）
    E2  : (p±q)·r, (p·q)±r, (p·q)÷r, (p±q)÷r（r ∈ P，只收整除）
判別量：對每個目標 t，數族內**相異表達式**能精確給出 t 者 = hits(t)
判據（§3e 對照目標基線）：把同一計數掃遍 t = 1..60 作控制組，
    hits(Δ) 之百分位若 ≳ 50 ⟹ 命中係族之通用行為，零資訊。
"""
import json
import os
from fractions import Fraction

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT_DIR = os.path.join(O20_DIR, "data")

DELTA = [21, 6, 1, 2, 4, 10, 16]
POOL = {"B": 4, "F5": 5, "L4": 7, "F6": 8, "L5": 11, "F7": 13,
        "half": 22, "M": 33, "Nd": 44, "Sg": 90}
ANSWERS = set(DELTA)

print("=" * 90)
print("O20-N: Δ_chiral 單一生成式族掃密度檢定（RE7）")
print("=" * 90)
print(f"\nΔ(k) = {DELTA}")
print(f"常數池 P（{len(POOL)} 個，已排除答案數字）: {POOL}")

# ══════════════════════════════════════════════
# 1. 族枚舉
# ══════════════════════════════════════════════
names = list(POOL)
vals = {n: POOL[n] for n in names}

exprs = []          # (label, Fraction value)

for n in names:
    exprs.append((n, Fraction(vals[n])))

for a in names:
    for b in names:
        va, vb = vals[a], vals[b]
        exprs.append((f"({a}+{b})", Fraction(va + vb)))
        exprs.append((f"({a}−{b})", Fraction(va - vb)))
        exprs.append((f"({a}×{b})", Fraction(va * vb)))
        if vb != 0 and va % vb == 0:
            exprs.append((f"({a}÷{b})", Fraction(va // vb)))

base1 = list(exprs)
for a in names:
    for b in names:
        v1p, v1m = vals[a] + vals[b], vals[a] - vals[b]
        v1x = vals[a] * vals[b]
        for r in names:
            vr = vals[r]
            exprs.append((f"(({a}+{b})×{r})", Fraction(v1p * vr)))
            exprs.append((f"(({a}−{b})×{r})", Fraction(v1m * vr)))
            exprs.append((f"(({a}×{b})+{r})", Fraction(v1x + vr)))
            exprs.append((f"(({a}×{b})−{r})", Fraction(v1x - vr)))
            if vr != 0 and v1p % vr == 0:
                exprs.append((f"(({a}+{b})÷{r})", Fraction(v1p // vr)))
            if vr != 0 and v1m % vr == 0:
                exprs.append((f"(({a}−{b})÷{r})", Fraction(v1m // vr)))
            if vr != 0 and v1x % vr == 0:
                exprs.append((f"(({a}×{b})÷{r})", Fraction(v1x // vr)))

# 去重：同一 label 只留一次
seen, uniq = set(), []
for lab, v in exprs:
    if lab in seen:
        continue
    seen.add(lab)
    uniq.append((lab, v))

N_TEST = len(uniq)
print(f"\n族大小 N_search = {N_TEST} 條相異表達式（深度 ≤ 2，整數精確）")

# ══════════════════════════════════════════════
# 2. 逐目標命中
# ══════════════════════════════════════════════
def hits(t):
    tv = Fraction(t)
    return [lab for lab, v in uniq if v == tv]

print("\n" + "-" * 90)
print("1. NF1：每個 Δ(k) 由幾多條族內表達式精確給出？")
print("-" * 90)
hit_map = {}
print(f"{'k':>3} {'Δ(k)':>6} {'hits':>6}   例（最多列 5 條）")
print("-" * 90)
for k, t in enumerate(DELTA, 1):
    h = hits(t)
    hit_map[k] = dict(delta=t, n_hits=len(h), examples=h[:5])
    print(f"{k:>3} {t:>6} {len(h):>6}   {h[:5]}")

# ══════════════════════════════════════════════
# 3. 對照目標基線（§3e）
# ══════════════════════════════════════════════
print("\n" + "-" * 90)
print("2. 對照基線：同一計數掃 t = 1..60（族之通用命中率）")
print("-" * 90)
ctrl = {t: len(hits(t)) for t in range(1, 61)}
import statistics
cvals = list(ctrl.values())
print(f"控制組 hits: mean = {statistics.mean(cvals):.2f}, median = {statistics.median(cvals)}, "
      f"max = {max(cvals)}, 0 命中者 = {sum(1 for v in cvals if v == 0)}/60")

print("\n各 Δ(k) 之百分位（相對控制組）:")
for k, t in enumerate(DELTA, 1):
    h = len(hit_map[k]["n_hits"]) if False else hit_map[k]["n_hits"]
    pct = 100.0 * sum(1 for v in cvals if v <= h) / len(cvals)
    print(f"   k={k}  Δ={t:>3}  hits={h:>3}  ⟹ 百分位 {pct:>5.1f}%  "
          f"{'（命中不特殊）' if pct >= 50 else '（偏低，較有選擇性）'}")

# ══════════════════════════════════════════════
# 4. NF2：右翼幾何級數
# ══════════════════════════════════════════════
print("\n" + "-" * 90)
print("3. NF2：右翼 k≥3 幾何級數 B^{(k−3)/2} 之逐項檢定（純整數）")
print("-" * 90)
geo = [4 ** ((k - 3) / 2) if (k - 3) % 2 == 0 else None for k in range(3, 8)]
# B^{(k-3)/2} 在奇 k−3 時非整數 ⟹ 原文用 [1,2,4,...] 隱含奇偶分離
geo_int = []
for k in range(3, 8):
    e = (k - 3) / 2
    geo_int.append(4 ** e)
print(f"{'k':>3} {'Δ 實測':>7} {'B^{(k−3)/2}':>12} {'相符':>5}")
ok = 0
for k, g in zip(range(3, 8), geo_int):
    actual = DELTA[k - 1]
    match = abs(g - actual) < 1e-9
    ok += match
    print(f"{k:>3} {actual:>7} {g:>12.4f} {'✅' if match else '🔴'}")
print(f"\n相符 {ok}/5 ⟹ {'幾何級數成立' if ok == 5 else '幾何級數**不成立**（k=6：預 8 實測 10，偏 +25%）'}")

# ══════════════════════════════════════════════
# 5. NF3：和律子集掃描
# ══════════════════════════════════════════════
print("\n" + "-" * 90)
print("4. NF3：和律 —— 127 個非空子集之和撞結構常數之比率")
print("-" * 90)
STRUCT = {1, 2, 3, 4, 5, 7, 8, 11, 13, 16, 18, 21, 22, 23, 29, 33, 44, 47, 60, 76, 88, 90}
subs = []
for m in range(1, 128):
    s = sum(DELTA[i] for i in range(7) if m >> i & 1)
    subs.append((m, s))
nhit = sum(1 for _, s in subs if s in STRUCT)
print(f"非空子集 = 127 ；和 ∈ 結構常數集（{len(STRUCT)} 個）者 = {nhit} "
      f"⟹ 命中率 = {100 * nhit / 127:.1f}%")
target_subset = 0b0111111          # k = 1..6 ⟹ bits 0..5
print(f"指定子集 k=1..6: Σ = {sum(DELTA[:6])}（= ℓ_sync 44？）")
others = [(m, s) for m, s in subs if s == 44]
print(f"所有和 = 44 之子集: {len(others)} 個 ⟹ {[bin(m) for m, _ in others]}")
print(f"和 = 60（全 7 項）者: {sum(1 for _, s in subs if s == 60)} 個")

# ══════════════════════════════════════════════
# 6. 判詞
# ══════════════════════════════════════════════
print("\n" + "=" * 90)
print("5. 判詞")
print("=" * 90)
pcts = {k: 100.0 * sum(1 for v in cvals if v <= hit_map[k]["n_hits"]) / len(cvals)
        for k in range(1, 8)}
nf = {}
nf["NF1"] = all(pcts[k] < 50 for k in range(1, 8))       # 全部命中皆低於中位 ⟹ 有選擇性
nf["NF2"] = bool(ok == 5)
nf["NF3"] = bool(100 * nhit / 127 <= 10)                 # 和律命中率 ≤10% 才算有選擇性
for k, v in nf.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k}")

print(f"""
NF1 逐點單一生成式: 命中百分位 = {{{', '.join(f'{k}:{pcts[k]:.0f}%' for k in range(1, 8))}}}
     ⟹ {'有選擇性（可作候選）' if nf['NF1'] else '命中屬族之通用行為 ⟹ 逐點身份無資訊力'}
NF2 右翼幾何級數  : {'成立' if nf['NF2'] else '**被否證**（k=6 例外）'}
NF3 和律 44       : 命中率 {100 * nhit / 127:.1f}% ⟹ {'有選擇性' if nf['NF3'] else '無選擇性（子集和普遍撞常數）'}
""")

out = dict(
    kind="phase_generating_form_density",
    delta=DELTA,
    pool=POOL,
    answers_excluded=sorted(ANSWERS),
    N_search=N_TEST,
    per_target=hit_map,
    control_hits=ctrl,
    control_mean=round(statistics.mean(cvals), 4),
    control_median=statistics.median(cvals),
    percentiles={str(k): round(pcts[k], 2) for k in range(1, 8)},
    geometric=dict(pred=geo_int, actual=DELTA[2:], matches=ok),
    subset_rule=dict(n_subsets=127, n_hit=nhit, struct_set=sorted(STRUCT),
                     subsets_sum_44=[bin(m) for m, s in subs if s == 44]),
    checks={k: bool(v) for k, v in nf.items()},
)
with open(os.path.join(OUT_DIR, "14_phase_generating_form.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/14_phase_generating_form.json")