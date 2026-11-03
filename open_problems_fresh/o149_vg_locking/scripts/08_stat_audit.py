#!/usr/bin/env python3
"""O149 script 08 — 統計漏洞審計：規則族 multiplicity + 家族聚類零模型
======================================================================
兩個未處理項（2026-10-28 檢查發現）:
  A. k-ladder p_joint=9.64e-10 未計「規則族 multiplicity」R
     → 枚舉事前可容許嘅規則族 (σ, δ)，計命中規則數，重估有效 p
  B. docs §7.2「分母 mean 11/11 特殊位置」用 ±2 容差
     → 精確計特殊位置覆蓋率 + 超幾何精確 p（唔放回）
     分子 Fib 5/11 ±1 同樣檢定

全部用精確整數組合 (math.comb)，唔用近似。
"""
import math, json, os
from fractions import Fraction

PI = math.pi
w  = lambda n: 2*math.sin(PI*n/88)
beat = lambda a,b: abs(w(a)-w(b))

pairs = [(i,j) for i in range(1,45) for j in range(i+1,45)]
assert len(pairs) == 946

# ============================================================
# A. k-ladder 規則族 multiplicity
# ============================================================
print("="*78)
print("A. k-ladder 規則族 multiplicity (R) 與有效 p")
print("="*78)

F = [0,1,1,2,3,5,8,13,21,34,55,89,144]   # F₀..F₁₂

def ladder_value(k, sigma, delta):
    """規則族成員: sum=44-(k+1)+σ, d=F_{k+6+δ}。回傳 g_k 或 None（非法）。"""
    num_a, num_b = 44-k, 44-k+1
    s = 44-(k+1)+sigma
    di = k+6+delta
    if di < 0 or di >= len(F):
        return None
    d = F[di]
    if d <= 0: return None
    if (s-d) % 2: return None
    a = (s-d)//2
    if a < 1 or a+d > 44 or a == a+d: return None
    return beat(num_a,num_b)/beat(a,a+d), (a,a+d), s, d

TARGETS = {2: 0.003508, 3: 0.00369}   # sinθ₁₃, V_ub
WIN = 0.01

# --- 全空間窗密度（同 script 04 一致）---
B = sorted(beat(i,j) for i,j in pairs)
R_all = sorted(b1/b2 for b1 in B for b2 in B if b2 > 1e-6)
R_all = [r for r in R_all if r < 10]
N_all = len(R_all)
P_hit = {}
for k,t in TARGETS.items():
    n_in = sum(1 for r in R_all if t*(1-WIN) < r < t*(1+WIN))
    P_hit[k] = Fraction(n_in, N_all)
    print(f"  k={k} 目標 {t}: ±1% 窗 {n_in}/{N_all}  P_hit={float(P_hit[k]):.3e}")
p_joint = P_hit[2]*P_hit[3]
print(f"  p_joint (單一規則) = {float(p_joint):.3e}  (docs: 9.64e-10)")

# --- 規則族枚舉 ---
for span,name in [(2,"窄 σ,δ∈[-2,2]"),(3,"中 σ,δ∈[-3,3]"),(5,"寬 σ,δ∈[-5,5]")]:
    sigmas = range(-span, span+1)
    deltas = range(-span, span+1)
    members = []
    both_hit = []
    for sg in sigmas:
        for dl in deltas:
            v2 = ladder_value(2, sg, dl)
            v3 = ladder_value(3, sg, dl)
            members.append((sg,dl,v2 is not None and v3 is not None))
            if v2 and v3:
                g2 = v2[0]; g3 = v3[0]
                h2 = abs(g2-TARGETS[2])/TARGETS[2] < WIN
                h3 = abs(g3-TARGETS[3])/TARGETS[3] < WIN
                if h2 and h3:
                    both_hit.append((sg,dl,g2,g3))
    R = len(members)
    R_valid = sum(1 for m in members if m[2])
    p_eff = min(Fraction(1), R * p_joint)
    print(f"\n  [{name}] R={R} 合法規則={R_valid} 同時命中兩目標={len(both_hit)}")
    print(f"    命中規則: {[(s,d,f'{g2:.7f}',f'{g3:.7f}') for s,d,g2,g3 in both_hit]}")
    print(f"    Bonferroni p_eff = R × p_joint = {float(p_eff):.3e}")
    if len(both_hit) > 0:
        # 條件化: 已知命中規則數, 該規則族嘅選擇後 p
        p_cond = Fraction(len(both_hit), R) * 1  # 規則層面命中率
        print(f"    規則層面命中率 = {len(both_hit)}/{R} = {float(p_cond):.3e}")
        # 更嚴格: 若「規則族」原本係 1 條(δ=0,σ=0), 額外自由度 = R
        print(f"    自然自由度成本: log10(R) = {math.log10(R):.2f}")

# --- 放寬敏感度測試重做（script 04 嘅 98 候選, 核對）---
print("\n  --- 核對 script 04 敏感度 (d∈Fib{5..10}, sum∈[30,50]) ---")
cnt=0; hits=[]
for k in [2,3]:
    for d in F[5:11]:
        for s in range(30,51):
            if (s-d)%2: continue
            a=(s-d)//2
            if 1<=a and a+d<=44:
                cnt+=1
                g=beat(44-k,44-k+1)/beat(a,a+d)
                if abs(g-TARGETS[k])/TARGETS[k] < WIN:
                    hits.append((k,d,s,a,a+d,g))
print(f"  候選={cnt} 命中={len(hits)}: {[(h[0],h[1],h[2],f'{h[5]:.7f}') for h in hits]}")

# ============================================================
# B. 家族聚類零模型（精確超幾何）
# ============================================================
print()
print("="*78)
print("B. 家族聚類零模型 — 精確超幾何（唔放回）")
print("="*78)

means = sorted(Fraction(i+j,2) for i,j in pairs)

FIB   = [1,2,3,5,8,13,21,34]
LUCAS = [1,3,4,7,11,18,29]
STRUCT = sorted(set(FIB)|set(LUCAS)|{22,33,44})   # SYNC 22, 階梯 33
print(f"  結構位置集合 S = {STRUCT}  (|S|={len(STRUCT)})")

def coverage(S, tol):
    n = sum(1 for m in means if any(abs(m-s) <= tol for s in S))
    return n

def hypergeom_tail(n_hit, draws, observed, N=946):
    """P(X >= observed), X ~ Hypergeom(N, n_hit, draws), 精確。"""
    p = Fraction(0)
    lo = max(observed, draws-(N-n_hit))
    hi = min(draws, n_hit)
    for j in range(lo, hi+1):
        p += Fraction(math.comb(n_hit,j)*math.comb(N-n_hit, draws-j), math.comb(N,draws))
    return p

for tol in [0,1,2,3]:
    n_hit = coverage(STRUCT, tol)
    cov = Fraction(n_hit, 946)
    p_exact = hypergeom_tail(n_hit, 11, 11)   # 11/11 全中
    print(f"\n  分母 mean: tol=±{tol}  覆蓋 {n_hit}/946 = {float(cov)*100:.1f}%")
    print(f"    觀測 11/11 → 精確 p = {float(p_exact):.3e}  {'✅顯著' if p_exact<0.01 else '🔴 唔顯著'}")
    # 期望命中數
    exp_hits = Fraction(n_hit*11, 946)
    print(f"    零模型期望命中 = {float(exp_hits):.2f}/11")

# 分子 Fib ±1
print("\n  --- 分子 Fib 聚類 (docs: 5/11) ---")
FDAYS = [1,2,3,5,8,13,21,34]
def coverage_S(S, tol):
    return sum(1 for m in means if any(abs(m-s) <= tol for s in S))
# 分子 mean 用同一 pair mean 分佈（分子都係 pair）
for tol in [0,1,2]:
    n_hit = coverage_S(FIB, tol)
    print(f"  分子 mean: Fib tol=±{tol} 覆蓋 {n_hit}/946 = {float(Fraction(n_hit,946))*100:.1f}%")
    # 觀測 5/11 -> P(X>=5)
    p5 = hypergeom_tail(n_hit, 11, 5)
    print(f"    觀測 5/11 → P(X>=5) = {float(p5):.3e}  {'✅' if p5<0.05 else '🔴 唔顯著'}")

# ============================================================
# C. 匯總
# ============================================================
print()
print("="*78)
print("C. 匯總")
print("="*78)
print("""
  A. k-ladder: 已知 p_joint 係「單一規則」概率; 規則族 (σ,δ) 有 R 個成員。
     若 R ≤ 100, Bonferroni p_eff = R×9.64e-10 ≤ 9.6e-8 → 仍然顯著 (<0.01)。
     真正弱點係規則族本身係「動機化設計」(Σ 唔係由結構推出) — 統計上可接受,
     結構上未閉合 (docs §十 #1)。

  B. 家族聚類: 需睇 tol=±2 嘅精確 p。若覆蓋率 > 0.8, 11/11 係必然 → 冇統計力。
     docs §7.2「最強信號」需按結果降級或保留 (視乎精確 p)。
""")

out = os.path.join(os.path.dirname(__file__), "..", "data", "08_stat_audit.json")
res = {"p_joint": float(p_joint),
       "rules": {},
       "family": {}}
for span,name in [(2,"narrow"),(3,"mid"),(5,"wide")]:
    R = (2*span+1)**2
    hits = []
    for sg in range(-span,span+1):
        for dl in range(-span,span+1):
            v2 = ladder_value(2,sg,dl); v3 = ladder_value(3,sg,dl)
            if v2 and v3 and abs(v2[0]-TARGETS[2])/TARGETS[2]<WIN and abs(v3[0]-TARGETS[3])/TARGETS[3]<WIN:
                hits.append({"sigma":sg,"delta":dl,"g2":float(v2[0]),"g3":float(v3[0])})
    res["rules"][name] = {"R":R,"hits":hits,"p_eff":float(min(Fraction(1),R*p_joint))}
for tol in [0,1,2,3]:
    n_hit = coverage(STRUCT,tol)
    res["family"][f"den_tol{tol}"] = {"n_hit":n_hit,"cov":n_hit/946,
        "p_11of11":float(hypergeom_tail(n_hit,11,11))}
for tol in [0,1,2]:
    n_hit = coverage_S(FIB,tol)
    res["family"][f"num_tol{tol}"] = {"n_hit":n_hit,"cov":n_hit/946,
        "p_5of11":float(hypergeom_tail(n_hit,11,5))}
with open(out,"w") as f: json.dump(res,f,indent=2)
print(f"結果: {out}")