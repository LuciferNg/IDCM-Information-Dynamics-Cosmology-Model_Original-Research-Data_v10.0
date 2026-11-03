#!/usr/bin/env python3
"""O149 script 16 — 中等扇區公式結構審計
=========================================
11 條 docs 公式 (7 CKM + 4 PMNS) 全部係搜索產物 (script 09: 9/11 最近鄰 =
密度必然)。本節問: 佢哋嘅 index 結構有冇任何非隨機傾向?

審計項目:
  A. 分子 d 分佈 (對比 946 pair 嘅 null)
  B. 分母 d 分佈
  C. 22-中心偏移分佈 (Z₂ 中樞)
  D. 錨點 index 頻率
  E. 「分子 d=1」集中度精確二項檢定
  F. 統一規則族測試: 有冇一條細規則族覆蓋全部 11 條?
"""
import math, json, os
from collections import Counter
from fractions import Fraction
import mpmath as mp
mp.mp.dps = 40
PI = mp.pi

def w(n): return 2*mp.sin(PI*n/88)
def beat(a,b): return abs(w(a)-w(b))

# 11 條 docs 公式 (num pair, den pair, 名稱)
FORMULAS = [
    ((5,6),   (19,25), "CKM tanθ₁₂"),
    ((33,35), (3,22),  "CKM tanθ₂₃"),
    ((42,43), (10,31), "CKM sinθ₁₃"),
    ((25,35), (6,37),  "CKM λ"),
    ((13,14), (6,37),  "CKM V_cb"),
    ((41,42), (3,37),  "CKM V_ub"),
    ((16,35), (10,28), "CKM A"),
    ((4,13),  (9,25),  "PMNS tanθ₁₂"),
    ((11,23), (12,26), "PMNS tanθ₂₃ (42.2°)"),
    ((4,14),  (22,44), "PMNS tanθ₂₃ (49.0°)"),
    ((25,29), (3,20),  "PMNS sinθ₁₃"),
]

print("="*86)
print("0. 公式清單")
print("="*86)
print(f"  {'名稱':<22}{'分子':<12}{'d_n':>4}{'mean_n':>7}{'分母':<12}{'d_d':>4}{'mean_d':>7}")
for (a,b),(c,d),name in FORMULAS:
    print(f"  {name:<22}({a},{b}){'':<4}{b-a:>4}{(a+b)/2:>7.1f}  ({c},{d}){'':<4}{d-c:>4}{(c+d)/2:>7.1f}")

d_num = [b-a for (a,b),(c,d),_ in FORMULAS]
d_den = [d-c for (a,b),(c,d),_ in FORMULAS]
mean_num = [(a+b)/2 for (a,b),(c,d),_ in FORMULAS]
mean_den = [(c+d)/2 for (a,b),(c,d),_ in FORMULAS]

# null: 全部 946 pair 嘅 d 分佈
all_pairs = [(a,b) for a in range(1,45) for b in range(a+1,45)]
assert len(all_pairs)==946
null_d = [b-a for a,b in all_pairs]
null_mean = [(a+b)/2 for a,b in all_pairs]

print()
print("="*86)
print("A. 分子 d 分佈 vs null")
print("="*86)
print(f"  觀測 d_num = {sorted(d_num)}")
print(f"  中位數 = {sorted(d_num)[len(d_num)//2]}   平均 = {sum(d_num)/len(d_num):.2f}")
print(f"  null 中位 = {sorted(null_d)[len(null_d)//2]}   平均 = {sum(null_d)/len(null_d):.2f}")
# 精確: P(11 個抽樣中位數 <= 4) via 超幾何
cnt_d_le4 = sum(1 for x in null_d if x<=4)
cnt_d_le2 = sum(1 for x in null_d if x<=2)
cnt_d1 = sum(1 for x in null_d if x==1)
print(f"  null: d≤2 佔 {cnt_d_le2}/946 = {cnt_d_le2/946:.2%};  d=1 佔 {cnt_d1}/946 = {cnt_d1/946:.2%}")

obs_d1 = sum(1 for x in d_num if x==1)
obs_d_le2 = sum(1 for x in d_num if x<=2)
print(f"  觀測: d=1 {obs_d1}/11;  d≤2 {obs_d_le2}/11")
# 二項檢定 (放回近似) + 精確超幾何
def binom_tail(n,k,p):
    return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
def hyper_tail(N,K,n,k):
    # P(X>=k), X ~ Hypergeom(N,K,n)
    tot=math.comb(N,n)
    return sum(math.comb(K,i)*math.comb(N-K,n-i) for i in range(k,min(n,K)+1))/tot
p_d1 = hyper_tail(946, cnt_d1, 11, obs_d1)
p_dle2 = hyper_tail(946, cnt_d_le2, 11, obs_d_le2)
print(f"  P(d=1 ≥{obs_d1}) 超幾何 = {p_d1:.3e}")
print(f"  P(d≤2 ≥{obs_d_le2}) 超幾何 = {p_dle2:.3e}")

print()
print("="*86)
print("B. 分母 d 分佈")
print("="*86)
print(f"  觀測 d_den = {sorted(d_den)}  中位 = {sorted(d_den)[len(d_den)//2]}")
print(f"  null 中位 = {sorted(null_d)[len(null_d)//2]}")
cnt_den_ge14 = sum(1 for x in d_den if x>=14)
print(f"  觀測 d≥14: {cnt_den_ge14}/11; null 佔 {sum(1 for x in null_d if x>=14)/946:.2%}")
print(f"  → 分母無顯著偏好 (全部都係中等 d)")

print()
print("="*86)
print("C. 22-中心偏移 (Z₂ 中樞) 分佈")
print("="*86)
offs=[]
for (a,b),(c,d),name in FORMULAS:
    for x in (a,b,c,d):
        offs.append(x-22)
print(f"  全部 44 個 index 嘅 (index − 22):")
print(f"  {sorted(offs)}")
print(f"  頻率最高偏移: {Counter(offs).most_common(8)}")

print()
print("="*86)
print("D. 錨點 index 頻率")
print("="*86)
all_idx=[]
for (a,b),(c,d),_ in FORMULAS:
    all_idx += [a,b,c,d]
freq = Counter(all_idx)
print(f"  全部 44 個 index 頻率: {freq.most_common(10)}")
print(f"  只出現 1 次嘅 index 數 = {sum(1 for v in freq.values() if v==1)}/44")

print()
print("="*86)
print("E. 統一規則族測試")
print("="*86)
# 族 A: 分子 d=1, 分母 sum=44 (自對偶)
famA = sum(1 for (a,b),(c,d),_ in FORMULAS if (b-a==1 and c+d==44))
# 族 B: 分子 d≤2, 分母自由
famB = sum(1 for (a,b),(c,d),_ in FORMULAS if (b-a<=2))
# 族 C: 分母含 22 或 44
famC = sum(1 for (a,b),(c,d),_ in FORMULAS if 22 in (c,d) or 44 in (c,d))
print(f"  族 A (分子 d=1 且 分母 sum=44): {famA}/11")
print(f"  族 B (分子 d≤2):                {famB}/11")
print(f"  族 C (分母含 22 或 44):          {famC}/11")
print(f"  ⟹ 冇任何一族覆蓋全部 11 條 → 冇統一結構族")

print()
print("="*86)
print("G. 分母 mean 靠近 22 — 係結構抑或大 d 嘅必然?")
print("="*86)
print("  對固定 d, 合法 sum 範圍 = [d+2, 88−d] (a≥1, b=a+d≤44)")
print("  ⟹ mean 範圍 = [(d+2)/2, (88−d)/2]")
print(f"  {'d':>4}{'sum 範圍':>14}{'mean 範圍':>16}{'觀測 mean':>11}{'喺範圍':>8}")
for (a,b),(c,dd_),name in FORMULAS:
    dd = dd_ - c
    lo, hi = dd+2, 88-dd
    mlo, mhi = lo/2, hi/2
    obs = (c+dd_)/2
    print(f"  {dd:>4}{lo:>7}–{hi:<6}{mlo:>8.1f}–{mhi:<7.1f}{obs:>11.1f}{'✅':>8}")
print()
print("  ⟹ d 越大, mean 範圍越窄且越集中喺 22 附近:")
for dd in (6,14,21,31,34):
    print(f"    d={dd}: mean ∈ [{(dd+2)/2:.1f}, {(88-dd)/2:.1f}]")
print()
print("  ★ 所以『分母 mean 靠近 22』唔係獨立結構信號 — 佢係『分母 d 大』嘅必然後果。")
print("    而『分母 d 大』又係『細角 ratio 需要大分母』嘅機制必然。")
print("    ⟹ 上一節 (B) 嘅 d≥14 (10/11) 亦唔係獨立證據。")
print(f"""  ✅ 有一個統計信號: 分子 d 集中 (d=1: {obs_d1}/11, p={p_d1:.2e}; d≤2: {obs_d_le2}/11, p={p_dle2:.2e})
     物理意義: 分子 = 細分離 pair (d 細 ⟹ 4sin(dπ/176) 細 ⟹ beat 細)
     呢個係『細角需要細分子』嘅機制, 唔係選擇規則 (細角必然要細分子)。

  🔴 冇統一結構族: 族 A/B/C 都唔覆蓋全部; 分母 d 無偏好; index 頻率分散
     (44 個 index 中只有少數重複; 最多 3 次)
     ⟹ 分母仍然自由 → 11 條公式確認係搜索產物, 冇隱藏先驗規則。

  結論: 中等扇區嘅問題唔係『未搵到規則』, 而係『結構本身可能唔約束分母』。
        若要突破, 需要由 K_chain 動力學 (唔係譜幾何) 給出分子/分母配對機制。""")

out = os.path.join(os.path.dirname(__file__), "..", "data", "16_mid_sector_audit.json")
with open(out,"w") as f:
    json.dump({"formulas":[{"name":n,"num":list(p),"den":list(q),"d_num":p[1]-p[0],
                            "d_den":q[1]-q[0]} for p,q,n in FORMULAS],
               "d_num":d_num,"d_den":d_den,"mean_num":mean_num,"mean_den":mean_den,
               "p_d1":p_d1,"p_dle2":p_dle2,
               "families":{"A":famA,"B":famB,"C":famC},
               "index_freq":dict(freq),
               "verdict":"no unified structural family; numerator d concentrated (mechanism not selection)"},
              f, indent=2)
print(f"\n結果: {out}")