#!/usr/bin/env python3
"""O149 script 09 — 中等扇區後驗性量化：docs 公式 vs 全空間最近鄰
==================================================================
問題: docs 11 條 beat 公式（1e-7 精度）係咪「唯一/自然」選擇？
方法:
  1. 對每個觀測目標，計全空間 831,713 個 ratio 中嘅最近鄰 δ
  2. docs 公式嘅 δ 同排名（有幾多候選更近）
  3. 1e-7 / 1e-6 窗內候選數（密度）
  4. 「公式係最近鄰」嘅比例 → 若 <100%, 選擇任意性成立
  5. 對照: 受抑制 2 角（k-ladder）vs 中等 9 角
"""
import math, json, os
import numpy as np

PI = math.pi
w  = lambda n: 2*math.sin(PI*n/88)
beat = lambda a,b: abs(w(a)-w(b))
pairs = [(i,j) for i in range(1,45) for j in range(i+1,45)]

# 全空間 ratio（同 script 04 一致）
B = np.array(sorted(beat(i,j) for i,j in pairs))
R_all = np.array([b1/b2 for b1 in B for b2 in B if b2 > 1e-6])
R_all = R_all[R_all < 10]
R_all.sort()
N_all = len(R_all)
print(f"全空間 ratios = {N_all:,}")

FORMULAS = [
 # name, target(obs), num pair, den pair, sector
 ("CKM tanθ₁₂",  0.231604,    (5,6),   (19,25), "mid"),
 ("CKM tanθ₂₃",  0.041563,    (33,35), (3,22),  "mid"),
 ("CKM sinθ₁₃",  0.003508,    (42,43), (10,31), "supp"),
 ("CKM λ",       0.22500,     (25,35), (6,37),  "mid"),
 ("CKM V_cb",    0.04182,     (13,14), (6,37),  "mid"),
 ("CKM V_ub",    0.00369,     (41,42), (3,37),  "supp"),
 ("CKM A",       0.830,       (16,35), (10,28), "mid"),
 ("PMNS tanθ₁₂", 0.659629,    (4,13),  (9,25),  "mid"),
 ("PMNS tanθ₂₃", 0.906745,    (11,23), (12,26), "mid"),
 ("PMNS tanθ₂₃b",1.150368,    (4,14),  (22,44), "mid"),
 ("PMNS sinθ₁₃", 0.148500,    (25,29), (3,20),  "mid"),
]

print()
print("="*92)
print("docs 公式 vs 全空間最近鄰（δ = 相對誤差）")
print("="*92)
print(f"{'量':<13}{'docs δ':>11}{'最近鄰 δ':>11}{'排名':>8}{'1e-7窗':>8}{'1e-6窗':>8}  判定")
rows=[]
for name, t, npair, dpair, sector in FORMULAS:
    v_doc = beat(*npair)/beat(*dpair)
    d_doc = abs(v_doc - t)/t
    d_all = np.abs(R_all - t)/t
    order = np.argsort(d_all)
    d_best = d_all[order[0]]
    # docs 公式喺全空間嘅排名（有幾多 ratio 更近）
    rank = int(np.searchsorted(np.sort(d_all), d_doc, side='left'))
    n7 = int((d_all <= 1e-7).sum())
    n6 = int((d_all <= 1e-6).sum())
    is_best = rank == 0
    tag = "✅ 最近鄰" if is_best else f"🔴 排名{rank+1}"
    print(f"{name:<13}{d_doc:>11.2e}{d_best:>11.2e}{rank+1:>8d}{n7:>8d}{n6:>8d}  {tag}")
    rows.append({"name":name,"sector":sector,"doc_delta":float(d_doc),
                 "best_delta":float(d_best),"rank":rank+1,
                 "n_1e7":n7,"n_1e6":n6,"is_best":bool(is_best)})

n_best = sum(1 for r in rows if r["is_best"])
n_mid = [r for r in rows if r["sector"]=="mid"]
n_mid_best = sum(1 for r in n_mid if r["is_best"])
print()
print(f"docs 公式係最近鄰: {n_best}/11 (全部), {n_mid_best}/{len(n_mid)} (中等扇區)")

# 密度期望：若公式選擇隨機, P(係最近鄰) ≈ ?
print()
print("="*92)
print("密度分析")
print("="*92)
med_n7 = float(np.median([r["n_1e7"] for r in rows]))
med_n6 = float(np.median([r["n_1e6"] for r in rows]))
print(f"  1e-7 窗候選數中位: {med_n7:.0f}   1e-6 窗候選數中位: {med_n6:.0f}")
print(f"  → 每個目標有 ~{med_n6:.0f} 個 1e-6 級候選; docs 公式只係其中一個")
print(f"  → 若隨機揀, P(top-1) = 1/{med_n6:.0f} ≈ {1/max(med_n6,1):.1e}")

# 中等 vs 受抑制比較
print()
sup = [r for r in rows if r["sector"]=="supp"]
sup_txt = [(r['name'], 'rank%d' % r['rank']) for r in sup]
mid_txt = [(r['name'], 'rank%d' % r['rank']) for r in n_mid]
print(f"  受抑制角 (k-ladder): {sup_txt}")
print(f"  中等角: {mid_txt}")

# 結論
print()
print("="*92)
print("結論")
print("="*92)
if n_mid_best < len(n_mid):
    print(f"  🔴 中等角 {len(n_mid)-n_mid_best}/{len(n_mid)} 唔係全空間最近鄰 —")
    print(f"     docs 公式嘅『選擇』有任意性: 存在更精確嘅 ratio 被忽略。")
    print(f"     1e-7 級精度係 831,713 候選嘅密度產物, 唔係唯一鎖定。")
else:
    print("  中等角全部係最近鄰 — 但 1e-7 窗候選數仍需對照密度。")
print()
print("  呢個量化 O146 §10 嘅『後驗搜索產物』判定:")
print("  若 docs 公式唔係最近鄰且 1e-6 窗有多個候選 → 選擇不可由數據唯一決定。")

out = os.path.join(os.path.dirname(__file__), "..", "data", "09_posterior_audit.json")
with open(out,"w") as f:
    json.dump({"N_all":N_all,"rows":rows,
               "summary":{"n_best":n_best,"n_mid_best":n_mid_best,
                          "median_n_1e7":med_n7,"median_n_1e6":med_n6}}, f, indent=2)
print(f"\n結果: {out}")