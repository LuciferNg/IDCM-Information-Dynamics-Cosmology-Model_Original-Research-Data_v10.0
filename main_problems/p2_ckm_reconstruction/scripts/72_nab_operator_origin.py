"""
P2 殘留終局 v2 — θ₂₃ 極限結構分解 + N(a,b) 形式批判 (scripts/72)
==================================================================
v1 發現嘅負結果 (重要):
  F1: 固定 pair (6,7)，任何結構 N ∈ {27,29,43,55,56,57,89,111} 全部命中 1σ
      ⟹ 「1σ 命中」唔係區分器 (docs/12 §2.3 三重約束需降為雙重)
  F3: 55 = L₄²+2N_gen 亦成立 ⟹ 多表達性 → 過擬合警告

v2 目標:
  A. 極限結構: N → ∞ 時 θ → atan(b/a) = atan(L₄/2N_gen) — 主結構定值
  B. home 修正量: 55 vs ∞ 嘅差 = 精修貢獻
  C. 為何 (6,7): winding 1 + 世代乘積 (非唯一性論證，改為身份論證)
  D. F2 修正: 其他混合角掃描 (allow b<a) — sector 分離驗證
  E. N(a,b)=ab+a+b 形式嘅來源檢驗: 邊啲 pair 計數會出 ab+a+b?
"""
import math

B, N_gen, K_tree, L4, L5, F5, F7, F8, F10, N_d = 4, 3, 33, 7, 11, 5, 13, 21, 55, 44
NUFIT = 49.198

def theta(a, b, N):
    """θ = atan[sin(bπ/N)/sin(aπ/N)]; b → 節點數較多者"""
    return math.degrees(math.atan(math.sin(b * math.pi / N) / math.sin(a * math.pi / N)))

print("=" * 82)
print("A. ★ 極限結構 — θ∞ = atan(b/a) with (a,b) = (2N_gen, L₄)")
print("=" * 82)
a0, b0 = 2 * N_gen, L4
th_inf = math.degrees(math.atan(b0 / a0))
print(f"  (a,b) = (2N_gen, L₄) = ({a0},{b0}),  b − a = 1 = winding d")
print(f"  θ∞ = atan(L₄/2N_gen) = atan({b0}/{a0}) = {th_inf:.6f}°")
print(f"  vs NuFIT {NUFIT}° → dev {abs(th_inf-NUFIT):.4f}° = {abs(th_inf-NUFIT)/NUFIT*100:.3f}%")
print(f"  ⟹ 主結構 = L₄/2N_gen 比 (純框架常數，無 home)")
print()
print(f"  {'N':>5} | {'θ':>10} | {'dev':>8} | 修正量 vs θ∞")
for N in [11, 22, 33, 44, 55, 56, 57, 66, 88, 110, 176, 352]:
    th = theta(a0, b0, N)
    print(f"  {N:5d} | {th:9.4f}° | {abs(th-NUFIT):7.4f}° | {th-th_inf:+8.4f}°")
print(f"\n  ★ N=55 (home): θ = {theta(a0,b0,55):.6f}°, 修正量 {theta(a0,b0,55)-th_inf:+.4f}°")
print(f"  ★ 修正量效應: 將 0.4% 主結構誤差壓到 0.0029%")

print("\n" + "=" * 82)
print("B. home 修正量嘅結構形式")
print("=" * 82)
th55 = theta(a0, b0, 55)
print(f"  θ(N) − θ∞ ≈ −(b²−a²)π²/(6N²)·... (小角展開)")
print(f"  實測 Δ = θ(55) − θ∞ = {th55-th_inf:+.6f}°")
for expr, val in [("(b²−a²)/N²", (b0**2-a0**2)/55**2), ("(b−a)(b+a)/N²", (b0-a0)*(b0+a0)/55**2),
                  ("13/55²", F7/55**2), ("(L₄²−4N_gen²)/F₁₀²", (L4**2-4*N_gen**2)/55**2)]:
    print(f"  {expr:>22} = {val:.8f}  (× 180/π = {val*180/math.pi:.6f}°)")

print("\n" + "=" * 82)
print("C. (6,7) 身份論證 (唔用唯一性，用身份)")
print("=" * 82)
print(f"  a = 2N_gen = {a0} = g₂·g₃ = 2·3   ← ν_μ(2)·ν_τ(3) 世代乘積")
print(f"  b = L₄ = {b0} = 2N_gen+1 = B+N_gen  ← 相鄰 (winding d=1)")
print(f"  三重身份: b = a+1 = L₄ = 2N_gen+1 = B+N_gen")
print(f"  N = ab+a+b = {a0*b0}+{a0}+{b0} = {a0*b0+a0+b0}")
print(f"  檢驗: 有冇其他 (a,b) 給相同 N 且 a,b 都結構?")
FR = {B: 'B', N_gen: 'N_gen', L4: 'L₄', L5: 'L₅', F5: 'F₅', F7: 'F₇', 2*N_gen: '2N_gen'}
sols = []
for a in range(1, 56):
    for b in range(a, 56):
        if a*b + a + b == 55:
            sols.append((a, b, FR.get(a), FR.get(b)))
for s in sols:
    print(f"    (a,b)=({s[0]},{s[1]}): {s[2] or '—'} | {s[3] or '—'}  → θ={theta(s[0],s[1],55):8.4f}°")
print(f"  ⟹ N=55 嘅 (a,b) 分解共 {len(sols)} 個; 結構解 = "
      f"{[ (s[0],s[1]) for s in sols if s[2] and s[3] ]}")

print("\n" + "=" * 82)
print("D. F2 修正 — 其他混合角掃描 (b 可 < a)")
print("=" * 82)
targets = [("θ₁₂ PMNS", 33.454), ("θ₂₃ PMNS", 49.198), ("θ₁₃ PMNS", 8.617),
           ("θ₁₂ CKM", 13.04), ("θ₂₃ CKM", 2.38), ("θ₁₃ CKM", 0.2115)]
print(f"  {'角':>10} | {'0.5°內候選(全N)':>16} | {'最佳':>20}")
for name, val in targets:
    cnt = 0
    best = (1e9, None, None, None)
    for N in [11, 22, 33, 44, 55, 66, 88, 110, 176]:
        for a in range(1, N // 2 + 1):
            for b in range(1, N // 2 + 1):
                if a == b:
                    continue
                d = abs(theta(a, b, N) - val)
                if d <= 0.5:
                    cnt += 1
                if d < best[0]:
                    best = (d, N, a, b)
    print(f"  {name:>10} | {cnt:16d} | N={best[1]},({best[2]},{best[3]}) dev {best[0]:.3f}°")

print("\n" + "=" * 82)
print("E. N(a,b) = ab+a+b 嘅組合來源檢驗")
print("=" * 82)
print("  候選算子讀數 (邊個計數會出 ab+a+b?):")
print(f"  (i) 完整二部圖 K_{{a,b}} 邊數 = ab            → ab       ≠ ab+a+b")
print(f"  (ii) 格點 cartesian P_{{a+1}}□P_{{b+1}} 頂點 = (a+1)(b+1) = ab+a+b+1  → −1 = 55")
print(f"  (iii) 路徑 P_a 加 P_b 加全連接 = a+b+ab      → ab+a+b ✓")
print(f"  (iv) a×b 矩形格點 + a 行 + b 列 = ab+a+b     → ✓ (矩形 + 邊界)")
print(f"  ⟹ 讀數 (iii)/(iv): N = 兩個子結構 + 全部交叉項 = (a+1)(b+1)−1")
print(f"  ★ 結構意義: 55 = (a+1)(b+1)−1 ⟺ 55+1 = 7×8 格點 = (L₄+1)(2B)")
print(f"  ⚠️ 但『為何 home = 頂點數−1』仍未被獨立推導 → 🟡 保留")

print("\n" + "=" * 82)
print("總結 (v2)")
print("=" * 82)
print(f"  ★★ 主結構: θ₂₃ = atan(L₄/2N_gen) = {th_inf:.4f}° (0.4%) — 無限 home 極限")
print(f"  ★★ home 修正: N = 2B·L₄−1 = 55 → {th55:.6f}° (dev 0.0014° = 0.0029%)")
print(f"  ★ 純常數閉式: θ₂₃ = atan[sin(L₄π/(2B·L₄−1))/sin(2N_genπ/(2B·L₄−1))]")
print(f"  ⚠️ 負結果: 任何結構 N (27..111) 都 1σ 命中 → 1σ 唔係區分器")
print(f"  ⚠️ 過擬合: 55 = L₄²+2N_gen 亦成立 → 多表達性, 靠 (a,b) 恆等式定 pair 而非靠 N 表達")
print(f"  🟡 剩餘: home = (a+1)(b+1)−1 嘅算子起源 (候選: 矩形格點−1)")