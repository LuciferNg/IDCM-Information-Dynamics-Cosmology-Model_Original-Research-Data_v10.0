#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O229 / scripts/26 (R6) — 端點鎖殘留面（docs/31 §R5-D）之形式不變性檢定
★ 合約: docs/33_r6_contract.md（凍結；跑數後一字不改）
★ 問題: D1 「+1 常數項」是否不變量；D2 「B² 項」是否不變量
★ 基與正則化 = docs/26 §B R5-② 逐字（112 項函數正則、2–3 項式、係數 ±1/±2、f(4)=137）
"""
import json, os, itertools
import sympy as sp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = []
NP = NF = 0


def p(s=""):
    print(s)
    OUT.append(s)


def chk(n, c, d=""):
    global NP, NF
    t = "PASS" if c else "FAIL"
    NP += bool(c)
    NF += (not c)
    p(f"  [{t}] {n}" + (f"   {d}" if d else ""))
    return bool(c)


def res():
    p(f"\nRESULT: {NP}/{NP+NF} PASS")
    return NP, NF


b = sp.Symbol('B', positive=True)
p("=" * 78)
p("O229/26 (R6) — 端點鎖殘留面：形式不變量檢定（+1 / B²；目標 137, B = 4）")
p("=" * 78)

# --- 凍結基 ℱ（docs/26 §B R5-② 逐字；與 scripts/23 同一基） ---
FUN = {"1": sp.Integer(1), "B": b, "B−1": b-1, "B+1": b+1, "2B": 2*b, "B(B−1)": b*(b-1),
       "B²": b**2, "B³": b**3, "B⁴": b**4, "B²(B−1)²": b**2*(b-1)**2, "B²+1": b**2+1, "B⁴+B²": b**4+b**2,
       "C(B,2)": sp.binomial(b, 2), "C(B²,2)": sp.binomial(b**2, 2), "2^B": 2**b,
       "L₄=7": sp.Integer(7), "L₅=11": sp.Integer(11), "L₅²=121": sp.Integer(121), "N_gen=3": sp.Integer(3),
       "N_gen²=9": sp.Integer(9), "μ²=2": sp.Integer(2), "N_d=44": sp.Integer(44), "N_site=88": sp.Integer(88),
       "Σγ=90": sp.Integer(90), "L₁₀=123": sp.Integer(123), "F₇=13": sp.Integer(13), "F₁₁=89": sp.Integer(89),
       "12": sp.Integer(12), "17": sp.Integer(17), "144": sp.Integer(144)}
names = list(FUN)
val4 = {k: int(FUN[k].subs(b, 4)) for k in names}
RAW = [(c, k, c*val4[k], c*FUN[k]) for k in names for c in (1, -1, 2, -2)]
groups = []
for c, k, v, e in RAW:
    ee = sp.expand(e)
    placed = False
    for g in groups:
        if sp.simplify(ee - g[0]) == 0:
            g[1].append((c, k, v, e))
            placed = True
            break
    if not placed:
        groups.append((ee, [(c, k, v, e)]))
TT = [g[1][0] for g in groups]
p("\n[1] 凍結基與函數正則化")
p(f"    字面項 = {len(RAW)}；函數正則 = {len(TT)}（R5 凍結 = 112）")
chk("T1 函數正則基 = 112 項（與 R5 凍結類一致）", len(TT) == 112 and len(RAW) == 120, f"{len(TT)}/{len(RAW)}")

# --- 枚舉命中形式（f(4) = 137） ---
hits = []
for n in (2, 3):
    for comb in itertools.combinations(range(len(TT)), n):
        if sum(TT[i][2] for i in comb) == 137:
            hits.append(comb)
by_n = {}
for h in hits:
    by_n[len(h)] = by_n.get(len(h), 0) + 1
d23 = None
try:
    d23 = json.load(open(os.path.join(BASE, "data", "23_r5_form_class.json"), encoding="utf-8"))
except Exception:
    pass
p("\n[2] 命中形式（R5 凍結類，f(B=4) = 137）")
p(f"    命中 = {len(hits)}；項數分佈 = {by_n}；含 B = {sum(1 for h in hits if any(b in TT[i][3].free_symbols for i in h))}")
chk("T2 命中形式 = 270（2 項 9 + 3 項 261）且與 data/23 forms_hits 一致",
    len(hits) == 270 and by_n == {2: 9, 3: 261} and d23 is not None and d23.get("forms_hits") == len(hits),
    f"hits={len(hits)} by_n={by_n}")

# --- 不變量檢定 ---
def has_term(h, name):
    return any(TT[i][1] == name for i in h)


c1 = sum(1 for h in hits if has_term(h, "1"))
n1 = sum(1 for h in hits if not has_term(h, "1"))
cB2 = sum(1 for h in hits if has_term(h, "B²"))
c16 = sum(1 for h in hits if any(abs(TT[i][2]) == 16 for i in h))
trio = sum(1 for h in hits if {TT[i][1] for i in h} == {"C(B²,2)", "B²", "1"})

p("\n[3] 不變量檢定（項 T 為不變量 ⟺ 全部 270 命中形式皆含 T）")
p(f"    含常數項 `1` = {c1}；無常數項 = {n1}")
p(f"    含 `B²` 項 = {cB2}；含任一 |項值| = 16 者 = {c16}")
p(f"    canonical 三項集合 {{C(B²,2), B², 1}} 出現 = {trio} 次")
chk("T3 含常數項 1 之命中形式 = 33（P1）", c1 == 33, f"n={c1}")
chk("T4 無常數項者 = 237（P2）", n1 == 237, f"n={n1}")
chk("T5 含 B² 項者 = 23（P3a）", cB2 == 23, f"n={cB2}")
chk("T6 含任一 |項值| = 16 者 = 39（P3b）", c16 == 39, f"n={c16}")
chk("T7 canonical 三項集合 {C(B²,2), B², 1} 出現 = 1 次（P4）", trio == 1, f"n={trio}")
chk("T8 D1 判定：`+1` **非**不變量（33 < 270 ∧ 237 個命中無常數項）", c1 < 270 and n1 > 0, f"{c1}/270")
chk("T9 D2 判定：`B²` **非**不變量（23 < 270；任何值 16 之項亦只 39/270）",
    cB2 < 270 and c16 < 270, f"{cB2}/270, {c16}/270")

V = ("★ R6（形式不變量檢定，凍結類 112 項 / 270 命中）：\n"
     f"  D1 `+1`：只出現於 {c1}/270 個命中形式（{n1} 個完全無常數項）⟹ **唔係不變量** ⟹「`+1` 之結構身份」\n"
     "     只係『固定形式』（C(B²,2)+B²+1）下之言；R5-② 已證形式非唯一 ⟹ 該問法本身形式依賴（關閉）。\n"
     f"  D2 `B²`：只出現於 {cB2}/270（任何 |值| = 16 之項 = {c16}/270）⟹ **唔係不變量** ⟹「B² 項獨立性」\n"
     "     同樣只係形式選擇，唔係結構必然（關閉）。\n"
     f"  附：canonical 三項集合 {{C(B²,2), B², 1}} 於 270 命中中出現 {trio} 次 ⟹ 「三項全有結構指派」之分解唯一，\n"
     "     但『全有指派』本身並非由結構挑出（R5-③ 值層零判別力）⟹ 佐證 R5『半結構』判定，並不升級。\n"
     "  ⟹ 結論：R5-D 兩問皆 **否**（非不變量）；O229 內部殘留清零；無新增外部依賴。")
p("\n★ R6 判決")
p(V)
np_, nf_ = res()
json.dump({"script": "26_r6_leftover", "pass": np_, "fail": nf_, "total": np_ + nf_,
           "n_terms": len(TT), "hits": len(hits), "by_n": by_n,
           "has_const1": c1, "no_const1": n1, "has_B2": cB2, "has_val16": c16,
           "canonical_trio": trio, "verdict": V},
          open(os.path.join(BASE, "data", "26_r6_leftover.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(BASE, "logs", "26_r6_leftover.out"), "w", encoding="utf-8").write("\n".join(OUT) + "\n")
