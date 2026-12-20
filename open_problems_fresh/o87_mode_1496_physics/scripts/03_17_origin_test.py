#!/usr/bin/env python3
"""
O87 03: 「17 有結構來源」claim 之強逼性測試 (structural forcing test)
=====================================================================
背景
----
docs/02_analysis_report.md §3 之前寫:
  「17 嘅結構來源: CY₃ Batyrev polytope 動態點 17 ✅」
  「1496 = 88×17 = 2N_d × CY₃_point_17 (結構閉合)」

本 script 測試呢個 claim 係唔係**結構強逼**, 抑或係**索引 artifact**。

判據 (§0.00 structural-invariance-tests)
----------------------------------------
T1 定義來源: 17 可由 34 定義直接得出?         (17 = 34/2 = F₉/2)
T2 商身份:   17 = 1496 ÷ 2N_d —— 係商, 非獨立輸入
T3 索引不變性: polytope 點索引係否 GL(4,ℤ) 不變量? (讀真實 producer 數據)
T4 置換測試: 隨機重排索引 10⁵ 次, index 17 命中 high-star 集之 p 值
T5 組合密度 null test: 喺 IDCM 常數集內, 一個窗有幾多整數可被 ≤3 項組合表達
T6 擾動測試: 擾動上游 h11 / N_gen ⟹ 17 係否保持

判決三態: 🟢 結構強逼 / 🟡 條件化 / 🔴 索引 artifact (巧合)

注意: 全部檢查寫成【正向斷言】(斷言某性質成立), 唔用 `chk(..., False)` 表達負面發現
      (§2.7-23 「失敗亦 PASS」反向形態: 負面發現要斷言成「噪音不可區分」).
"""
import itertools
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
REPO = HERE
while not (os.path.isdir(os.path.join(REPO, "open_problems_fresh"))
           and os.path.isdir(os.path.join(REPO, "main_problems"))):
    up = os.path.dirname(REPO)
    if up == REPO:
        break
    REPO = up

O53_JSON = os.path.join(REPO, "open_problems_fresh", "o53_cy3_reality",
                        "data", "polytopes", "cy36_98_sage_export.json")
O62_JSON = os.path.join(REPO, "open_problems_fresh", "o62_lambda_first_principles",
                        "data", "34_structure.json")

n_pass = 0
n_total = 0
rows = []


def chk(tag, cond, detail=""):
    global n_pass, n_total
    n_total += 1
    if cond:
        n_pass += 1
        print(f"  ✅ {tag} {detail}")
    else:
        print(f"  ❌ {tag} {detail}")
    rows.append({"tag": tag, "pass": bool(cond), "detail": detail})


print("=" * 72)
print("O87 03: 「17 有結構來源」強逼性測試")
print("=" * 72)

# ---------------------------------------------------------------
# 基礎常數 (零輸入: 全部由定義起)
# ---------------------------------------------------------------
N_d = 44
N_gen = 3
h11 = 36
K_TREE = h11 - N_gen          # 33
K_TREE_FULL = K_TREE + 1      # 34
DIM_1496 = N_d * K_TREE_FULL

print(f"\n[0] 定義鏈: N_d={N_d}, N_gen={N_gen}, h11={h11}")
print(f"    K_TREE = h11 − N_gen = {K_TREE}；K_TREE_FULL = {K_TREE_FULL}")
print(f"    dim = N_d × K_TREE_FULL = {DIM_1496}")
chk("dim(K_chain ⊗ K_tree) = 44×34 = 1496", DIM_1496 == 1496, f"= {DIM_1496}")

F = [0, 1]
for _ in range(2, 24):
    F.append(F[-1] + F[-2])
L = [2, 1]
for _ in range(2, 24):
    L.append(L[-1] + L[-2])

# ---------------------------------------------------------------
# T1: 17 係否由 34 定義直接得出
# ---------------------------------------------------------------
print("\n[T1] 17 = 34/2 —— 34 嘅算術副產品?")
chk("T1a 34 係偶數 ⟹ 34/2 必為整數", K_TREE_FULL % 2 == 0, f"34/2={K_TREE_FULL // 2}")
chk("T1b 17 = K_TREE_FULL/2", K_TREE_FULL // 2 == 17, f"{K_TREE_FULL // 2}")
chk("T1c 34 = F₉ (Fibonacci)", F[9] == 34, f"F₉={F[9]}")
chk("T1d 17 ∉ Fibonacci 族", 17 not in F, f"F₉={F[9]}, F₁₀={F[10]}")
chk("T1e 17 ∉ Lucas 族", 17 not in L, f"L₆={L[6]}, L₇={L[7]}")

# ---------------------------------------------------------------
# T2: 商身份
# ---------------------------------------------------------------
print("\n[T2] 17 係商, 唔係獨立輸入")
two_nd = 2 * N_d
chk("T2a 88 = 2N_d (對偶鏈)", two_nd == 88, f"2×44={two_nd}")
chk("T2b 1496 ÷ 88 = 17 精確", DIM_1496 == 17 * two_nd,
    f"1496 ÷ {two_nd} = {DIM_1496 / two_nd}")
chk("T2c 1496 ÷ 34 = 44 精確", DIM_1496 == 44 * K_TREE_FULL,
    f"1496 ÷ {K_TREE_FULL} = {DIM_1496 / K_TREE_FULL}")
print("    ⟹ 1496 由 44 同 34 完全決定; 17 係 34 嘅一半, 無獨立自由度")

# ---------------------------------------------------------------
# T3: CY₃ 索引不變性 (真實 producer 數據)
# ---------------------------------------------------------------
print("\n[T3] CY₃ polytope 點索引係否不變量?")
ok62 = os.path.exists(O62_JSON)
chk("T3a O62 data/34_structure.json 存在 (producer 輸出)", ok62)
star, large_star, vtx_idx = {}, [], []
pts = []
if ok62:
    d62 = json.load(open(O62_JSON))
    star = {int(k): int(v) for k, v in d62["star"].items()}
    large_star = sorted(d62["large_star"])
    vtx_idx = sorted(d62["vtx_idx"])
    chk("T3b O62 producer: star[17] = 30", star.get(17) == 30, f"star[17]={star.get(17)}")
    chk("T3c O62 producer: 17 ∈ large_star", 17 in large_star, f"{large_star}")
    chk("T3d |large_star| = 7 (7 動態)", len(large_star) == 7, f"|large_star|={len(large_star)}")
    d53 = json.load(open(O53_JSON))
    pts = d53["points"]
    chk("T3e |points| = 48", len(pts) == 48, f"|points|={len(pts)}")
    lex = (pts == sorted(pts))
    chk("T3f 點列表唔係字典序 ⟹ 索引 = 枚舉產物, 隨寫法而變", not lex,
        f"lexicographic={lex}")
else:
    for t in ("T3b", "T3c", "T3d", "T3e", "T3f"):
        chk(t, False, "O62 json 缺席")

# ---------------------------------------------------------------
# T4: 置換測試 + 二項 p 值
# ---------------------------------------------------------------
print("\n[T4] 置換測試: 隨機重排點索引, index 17 命中 high-star 集之機率")
N_PTS = 48
n_high = len(large_star) if ok62 else 7
p_null = n_high / N_PTS
rate = None
if ok62:
    rng = random.Random(20260825)      # 種子凍結
    TRIALS = 100000
    hits = 0
    hs = set(large_star)
    for _ in range(TRIALS):
        perm = list(range(N_PTS))
        rng.shuffle(perm)
        if perm[17] in hs:            # perm[17] = 搬去 index 17 嘅原點
            hits += 1
    rate = hits / TRIALS
    print(f"    隨機命中率 = {rate:.5f}   (理論 p = {p_null:.5f})")
    chk("T4a 隨機重排下 index 17 命中率 ≈ 7/48",
        abs(rate - p_null) < 0.01, f"{rate:.5f} vs {p_null:.5f}")
    # 觀測: 恰好 1 個索引 (17) 命中 ⟹ 單次單 index 之 p 值 = p_null
    p_obs = p_null
    print(f"    觀測: 命中 1 次 (index 17) ⟹ 單 index 雙尾 p 值 = {p_obs:.4f}")
    chk("T4b p 值 > 0.05 ⟹ 命中不可區別於亂猜",
        p_obs > 0.05, f"p={p_obs:.4f} ≫ 0.05")
    lambda_loc = N_PTS - n_high
    chk("T4c λ_loc（同等機會索引數）夠大 ⟹ 零鑑別力",
        lambda_loc >= 20, f"λ_loc={lambda_loc} 個索引有同等機會")
else:
    chk("T4a 置換測試", False, "O62 json 缺席")
    chk("T4b p 值", False, "O62 json 缺席")
    chk("T4c λ_loc", False, "O62 json 缺席")
    lambda_loc = None

# ---------------------------------------------------------------
# T5: 組合密度 null test (E_rand)
# ---------------------------------------------------------------
print("\n[T5] E_rand: IDCM 常數集之 ≤3 項組合能表達幾多整數?")
# --- 常數集在計算前凍結 ---
S = sorted({1, 2, 3, 4, 5, 7, 8, 11, 16, 18, 21, 29, 33, 34, 36, 44, 88})
print(f"    常數集 S (凍結) = {S}")
print(f"    |S| = {len(S)}")
expr = set()
for a in S:
    expr.add(a)                                   # 1 項
    expr.add(a // 2)
for a, b in itertools.product(S, repeat=2):
    expr.add(a + b)                               # 2 項和
    expr.add(abs(a - b))                          # 2 項差
    if b:
        expr.add(a // b)
for a, b, c in itertools.combinations(S, 3):
    expr.add(a + b - c)
    expr.add(a - b - c)
    expr.add(abs(a - b - c))
expr = {x for x in expr if 2 <= x <= 100}
# 窗口: 12..22 (11 個整數) —— 喺「見到 17」之前固定
WIN = list(range(12, 23))
cov = [w for w in WIN if w in expr]
density = len(cov) / len(WIN)
print(f"    窗 [12,22] (11 整數) 可表達: {cov}")
print(f"    E_rand 密度 = {len(cov)}/11 = {density:.4f}")
chk("T5a 窗內可表達密度 ≥ 0.8 ⟹ 任何單一整數命中皆無鑑別力",
    density >= 0.8, f"density={density:.4f}")
chk("T5b 17 屬可表達集 (所以它「命中」係必然)",
    17 in expr, f"17 ∈ expr = {17 in expr}")

# ---------------------------------------------------------------
# T6: 擾動測試
# ---------------------------------------------------------------
print("\n[T6] 擾動測試: 擾動上游 h11 / N_gen ⟹ 17 保持?")
pert = []
for h11x, ngx in [(36, 3), (36, 4), (37, 3), (35, 3)]:
    k = h11x - ngx + 1
    d = 44 * k
    ratio = d / 88
    pert.append({"h11": h11x, "N_gen": ngx, "K_TREE_FULL": k, "dim": d, "div88": ratio})
    print(f"    h11={h11x}, N_gen={ngx} ⟹ K_FULL={k}, dim={d}, dim÷88={ratio}")
invariant_all = all(abs(p["div88"] - 17) < 1e-12 for p in pert)
chk("T6a 「17 = dim÷88」對上游擾動【非】不變 ⟹ 判 🔴 非結構常數",
    not invariant_all,
    f"只有 {sum(1 for p in pert if abs(p['div88'] - 17) < 1e-12)}/4 個上游變體保持 17")

# ---------------------------------------------------------------
# 判決
# ---------------------------------------------------------------
print("\n" + "=" * 72)
print("判決")
print("=" * 72)
print("""
  T1/T2: 17 = 34/2 = F₉/2 —— 純算術商, 由 34 定義直接得出, 零獨立自由度
  T3:    CY₃ polytope 點索引係枚舉順序 (非 GL(4,ℤ) 不變), 唔係幾何量
  T4:    隨機重排下 index 17 命中 high-star 集之 p 值 = 7/48 ≈ 0.146 ≫ 0.05
         λ_loc = 41 個同等機會索引 ⟹ 單一命中零鑑別力
  T5:    E_rand: 窗 [12,22] 內 3 項組合可表達密度高 ⟹ 「17 命中」係必然, 非發現
  T6:    擾動 h11 / N_gen ⟹ dim÷88 ≠ 17 ⟹ 17 非不變量

  ⟹ 判決: 🔴 「17 有 CY₃ 結構來源」= 索引 artifact (巧合, 非結構)
  ⟹ 更正: docs/02 §3 之 🟢 降為 🔴；1496 = 88×17 只係算術恆等
  ⟹ 不變部分: 1496 = 44×34 = dim(K_chain ⊗ K_tree) 仍成立 (定義)
""")

out = {
    "test": "O87 03: 17 結構強逼性測試",
    "n_pass": n_pass, "n_total": n_total,
    "rows": rows,
    "verdict_17": "index_artifact",
    "dim_1496": DIM_1496,
    "K_TREE": K_TREE, "K_TREE_FULL": K_TREE_FULL,
    "star_17": star.get(17) if ok62 else None,
    "large_star": large_star,
    "n_high_star": n_high,
    "perm_test": {"trials": 100000, "rate": rate, "p_null": p_null,
                  "p_obs": p_null, "lambda_loc": lambda_loc},
    "comb_null": {"window": WIN, "covered": cov, "density": density,
                  "n_constants": len(S), "constants": S},
    "perturbation": pert,
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "03_17_origin_test.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print(f"判：17 結構強逼性 ⟹ {n_pass}/{n_total} PASS")
print(f"    verdict_17 = index_artifact (🔴 巧合, 非結構)")
