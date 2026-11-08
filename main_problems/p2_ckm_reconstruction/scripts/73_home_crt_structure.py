"""
P2 殘留終局 v3 — home 算子起源: C₅₅ = C₅ × C₁₁ 分量結構 (scripts/73)
====================================================================
docs/13 §5 殘留: home = (a+1)(b+1) − 1 嘅算子起源。

本輪假說 (H1): 55 = F₅ × L₅ = 5 × 11 → 55-環 C₅₅ ≅ C₅ × C₁₁ (CRT)
   mode n ↦ (n mod 5, n mod 11) 雙分量標籤;
   pair (6,7) ↦ Z₅ 分量 (1,2)、Z₁₁ 分量 (6,7) — **雙分量各相鄰 (winding 1)**。
   ⟹ home N = ab+a+b 可能係「雙分量相鄰 pair 嘅最小承載環」。

檢驗閘:
  G1. 列舉 all (a,b) on C₅₅，條件: Z₅ 相鄰 ∧ Z₁₁ 相鄰 (雙 winding 1)
      → 候選數? (6,7) 係咪唯一命中 θ₂₃?
  G2. CRT 唯一性: a ≡ 2N_gen (mod L₅), a ≡ 1 (mod F₅) → a 唯一?
  G3. 反向檢驗: 條件放寬到單分量相鄰 → 候選爆炸 (證明雙條件必要)
  G4. N = ab+a+b 嘅 C₅×C₁₁ 讀數: (a+1)(b+1) = 7×8 = (2N_gen+1)(2B)
"""
import math

B, N_gen, K_tree, L4, L5, F5, F7, F10, N_d = 4, 3, 33, 7, 11, 5, 13, 55, 44
NUFIT = 49.198
TOL_BEST = 0.01     # 0.01° 區分 (docs/13: N=55 下唯一)

def theta(a, b, N=55):
    return math.degrees(math.atan(math.sin(b * math.pi / N) / math.sin(a * math.pi / N)))

def dev(a, b, N=55):
    return abs(theta(a, b, N) - NUFIT)

print("=" * 84)
print("H1. C₅₅ ≅ C₅ × C₁₁ (CRT) — 分量標籤")
print("=" * 84)
print(f"  55 = F₅ × L₅ = {F5} × {L5}     gcd(5,11)=1 ⟹ C₅₅ ≅ C₅ × C₁₁ ✅")
for n in (6, 7):
    print(f"  mode {n} ↦ (Z₅={n%5}, Z₁₁={n%11})")
print(f"  pair (6,7): Z₅ 分量 (1,2) 差 1;  Z₁₁ 分量 (6,7) 差 1  ⟹ **雙分量各 winding 1**")

print("\n" + "=" * 84)
print("G1. 列舉 C₅₅ 上「雙分量相鄰」pair (winding 1 in both)")
print("=" * 84)
pairs = []
for a in range(1, 55):
    b = a + 1
    if b >= 55:
        break
    dm5 = (b % 5) - (a % 5)
    dm11 = (b % 11) - (a % 11)
    # 相鄰 pair (a,a+1) 永遠 winding 1 (mod 分量除非跨界)
    if abs(dm5) == 1 and abs(dm11) == 1:
        pairs.append((a, b, a % 5, b % 5, a % 11, b % 11))
print(f"  連續 pair (a,a+1) 總數 = 54; 雙分量皆相鄰 = {len(pairs)}")
if len(pairs) <= 20:
    for p in pairs:
        print(f"    ({p[0]:2d},{p[1]:2d}): Z₅ ({p[2]},{p[3]}) | Z₁₁ ({p[4]},{p[5]})  θ={theta(p[0],p[1]):7.4f}°")
else:
    print(f"    (跨界時分量差 ≠1 → 排除部分; 樣本前 10: {[(p[0],p[1]) for p in pairs[:10]]})")

print("\n" + "=" * 84)
print("G2. ★ CRT 唯一性 — a ≡ 2N_gen (mod L₅), a ≡ 1 (mod F₅)")
print("=" * 84)
sols = [a for a in range(1, 55) if a % L5 == 2 * N_gen % L5 and a % F5 == 1]
print(f"  a ≡ {2*N_gen} (mod {L5}) ∧ a ≡ 1 (mod {F5})")
print(f"  解 (1..54): {sols}")
print(f"  {'✅ 唯一 a = ' + str(sols[0]) + ' = 2N_gen' if sols == [2*N_gen] else '⚠️ 多解/無解'}")
print(f"  CRT 驗算: a = 6 + 11k, 6+11k ≡ 1 (mod 5) ⟹ 1+k ≡ 1 ⟹ k ≡ 0 (mod 5) ⟹ k=0, a=6 ✅")

print("\n" + "=" * 84)
print("G3. ★ 反向檢驗 — 若只要求單分量相鄰 (證明雙條件必要)")
print("=" * 84)
for label, cond in [
    ("只用 Z₅ 相鄰", lambda a, b: abs((b % 5) - (a % 5)) == 1),
    ("只用 Z₁₁ 相鄰", lambda a, b: abs((b % 11) - (a % 11)) == 1),
    ("雙分量相鄰", lambda a, b: abs((b % 5) - (a % 5)) == 1 and abs((b % 11) - (a % 11)) == 1),
]:
    cands = [(a, a + 1) for a in range(1, 55) if cond(a, a + 1)]
    hits = [p for p in cands if dev(*p) <= TOL_BEST]
    print(f"  {label:>14}: 候選 {len(cands):2d} 個, 0.01° 命中 {len(hits)} 個 {hits if hits else ''}")
    if label.startswith("只用 Z₅"):
        cnt5 = len(cands)

print("\n" + "=" * 84)
print("G4. N = ab+a+b 嘅 C₅×C₁₁ 讀數")
print("=" * 84)
print(f"  (a+1)(b+1) = 7 × 8 = 56")
print(f"    7 = 2N_gen+1 = {2*N_gen+1}  ← (N_gen 對 doublet) + 1")
print(f"    8 = 2B = {2*B}              ← 每樹跡模數 (docs/09 §28.2: 88 = 2B·L₅)")
print(f"  ⟹ N + 1 = (2N_gen+1) · 2B = L₄ · 2B = 2B·L₄")
print(f"  ⟹ N = 2B·L₄ − 1 = {2*B*L4-1}")
print(f"  另一讀數: N = (2N_gen+1)(2B) − 1 = 費米子 doublet 自由度 × 樹跡模數 − 共同基態")

print("\n" + "=" * 84)
print("G5. 完整候選空間 — 55-環所有 pair vs 三重約束")
print("=" * 84)
all_pairs = [(a, b) for a in range(1, 28) for b in range(a + 1, 28)]
print(f"  (a,b) 1..27 共 {len(all_pairs)} 對")
for tol_name, tol in [("1σ 0.9°", 0.9), ("0.3°", 0.3), ("0.1°", 0.1), ("0.01°", 0.01)]:
    hits = [p for p in all_pairs if dev(*p) <= tol]
    print(f"    {tol_name:>8}: {len(hits):3d} 命中 {hits[:6] if len(hits) <= 6 else str(hits[:3]) + '...'}")
print(f"  ⟹ 只有 @0.01° 才收窄到 (7,6) 附近 — 但 docs/13 已證 1σ 唔係區分器，")
print(f"     真正約束 = 結構常數 + N(a,b) 恆等式")

print("\n" + "=" * 84)
print("總結 v3")
print("=" * 84)
print(f"  ★ H1 檢驗結果:")
print(f"    - C₅₅ ≅ C₅ × C₁₁ ✅ (gcd=1)")
print(f"    - pair (6,7) 雙分量各 winding 1 ✅")
print(f"    - CRT: a ≡ 2N_gen (mod L₅) ∧ a ≡ 1 (mod F₅) → **a = 6 唯一** ✅")
print(f"    - N+1 = (2N_gen+1)(2B) = L₄·2B = 7×8 ✅")
print(f"  ★ 剩餘判斷: H1 給出 (6,7) 嘅 CRT 唯一性 + N 嘅乘積讀數，")
print(f"    但仍需獨立論證「為何 Z₅ 分量起點 = 1 且 Z₁₁ 分量 = 2N_gen」")
print(f"    ⟹ 若呢個 Z₁₁ 分量身份可由 operator 推出，則 home 起源閉合")