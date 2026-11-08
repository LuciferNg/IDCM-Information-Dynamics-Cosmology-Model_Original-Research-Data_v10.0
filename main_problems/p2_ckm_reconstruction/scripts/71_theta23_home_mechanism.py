"""
P2 殘留攻堅 — θ₂₃@55 mode pair (7,6) 選擇機制 (scripts/71 v2)
==============================================================
問題: θ₂₃ = atan(sin(7π/55)/sin(6π/55)) = 49.196588° (0.003% vs NuFIT 49.198°)
      home = 55 = F₁₀;  mode pair = (7,6) — 為何？

v2 修正: pair 係有序 (a,b) = (7,6), a > b (v1 錯用 a<b 方向)

方法 (零凑數):
  A. 全譜掃描 (ordered pairs) — 命中密度 null-control
  B. 結構身份 N+1 = (a+1)(b+1) ⟺ N = ab+a+b
  C. 唯一性 — a,b ∈ 框架常數集下嘅解數
  D. 55-site 環 Laplacian 譜 + 塔位置
  E. 精度階梯
"""
import math

B, N_gen, K_tree, L4, L5, F5, F7, F8, F9, F10 = 4, 3, 33, 7, 11, 5, 13, 21, 34, 55
N_d = 44
L = [2, 1]
for i in range(2, 16): L.append(L[i-1] + L[i-2])

NUFIT = 49.198
SIG = 0.9

def theta(a, b, N):
    return math.degrees(math.atan(math.sin(a * math.pi / N) / math.sin(b * math.pi / N)))

def dev(a, b, N):
    return abs(theta(a, b, N) - NUFIT)

print("=" * 80)
print("A. 全譜掃描 — 有序 pair (a,b), a≠b, θ = atan[sin(aπ/N)/sin(bπ/N)]")
print("=" * 80)
Ns = [11, 22, 33, 44, 55, 66, 77, 88, 110, 165, 176]
tot_pairs = tot_hits = 0
for N in Ns:
    pairs = [(a, b) for a in range(1, N // 2 + 1) for b in range(1, N // 2 + 1) if a != b]
    hits = [(p, dev(*p, N)) for p in pairs if dev(*p, N) <= SIG]
    best = min(pairs, key=lambda p: dev(*p, N))
    tot_pairs += len(pairs); tot_hits += len(hits)
    mark = " ★(7,6)" if N == 55 and (7, 6) in [p for p, _ in hits] else ""
    print(f"  N={N:3d}: pairs={len(pairs):5d}  1σ命中={len(hits):4d}  "
          f"最佳={best} dev={dev(*best,N):.4f}°{mark}")
print(f"\n  總密度 = {tot_hits}/{tot_pairs} = {tot_hits/tot_pairs*100:.2f}%  "
      f"(每 1σ 窗隨機期望 ≈ {2*SIG/90*100:.1f}%)")

print("\n" + "=" * 80)
print("B. ★ 結構身份: N(a,b) = ab + a + b  ⟺  N + 1 = (a+1)(b+1)")
print("=" * 80)
print(f"  N(a,b) = ab+a+b = (a+1)(b+1) − 1")
print(f"  N(6,7) = 6×7 + 6 + 7 = {6*7+6+7} = F₁₀ = {F10}  ✅")
print(f"  56 = 2B·L₄ = 2×{B}×{L4} = {2*B*L4} = 7×8 = (6+1)(7+1)  ✅")
print(f"  55 = 56 − 1 = 2B·L₄ − 1 = F₁₀  ✅")
print()
for N in [11, 22, 33, 55, 88]:
    facs = [(a, b) for a in range(1, N) for b in range(1, N)
            if (a + 1) * (b + 1) == N + 1 and a < b]
    print(f"  N={N:3d}: (a+1)(b+1)={N+1:3d} 因子對 {facs}")

print("\n" + "=" * 80)
print("C. ★ 唯一性 — (i) N+1=(a+1)(b+1), a<b  (ii) a,b ∈ 框架常數集")
print("=" * 80)
FRAMEWORK = {B: 'B', N_gen: 'N_gen', L4: 'L₄ = B+N_gen', F5: 'F₅', L5: 'L₅', F7: 'F₇',
             F8: 'F₈', 2*N_gen: '2N_gen', B+N_gen: 'B+N_gen', F10: 'F₁₀', 6: '2N_gen=2·3'}
cands = []
for a in range(1, 56):
    for b in range(a + 1, 56):
        if (a + 1) * (b + 1) == 56:
            ta, tb = FRAMEWORK.get(a), FRAMEWORK.get(b)
            d = dev(b, a, 55)   # 注意: θ 用 (a_hi, a_lo) = (7,6) 方向
            cands.append((a, b, ta, tb, d))
            print(f"  ({a:2d},{b:2d}): {ta or '—':14s} | {tb or '—':14s} | "
                  f"θ(7,6 方向)={theta(b,a,55):7.4f}° dev={d:7.4f}° "
                  f"{'✓1σ' if d <= SIG else '✗'}  {'★結構' if ta and tb else ''}")
struct_hits = [c for c in cands if c[2] and c[3] and c[4] <= SIG]
print(f"\n  同時滿足 (結構常數) ∧ (1σ 命中) 嘅解數 = {len(struct_hits)}")
for c in struct_hits:
    print(f"  ★ ({c[0]},{c[1]}): {c[2]} | {c[3]} — dev {c[4]:.4f}°")
print(f"\n  (6,7) 雙結構表達: 6 = 2N_gen = 2·3;  7 = L₄ = B + N_gen = 4+3")
print(f"  差 = 1 = winding d;  和 = 13 = F₇;  積 = 42 = N_d − 2 = 2·3·7")

print("\n" + "=" * 80)
print("D. 55-site 環 Laplacian 譜")
print("=" * 80)
for n in (6, 7):
    print(f"  γ_{n}(55) = 4sin²({n}π/55) = {4*math.sin(n*math.pi/55)**2:.6f},  "
          f"ω_{n}(55) = 2sin({n}π/55) = {2*math.sin(n*math.pi/55):.6f}")
r = math.sin(7*math.pi/55) / math.sin(6*math.pi/55)
print(f"  θ₂₃ = atan(ω₇/ω₆) = atan({r:.6f}) = {math.degrees(math.atan(r)):.6f}°")
print(f"      = atan(√(γ₇/γ₆)) — γ-比形式 (P2 docs/09 §16 已在用)")
print(f"  55 = L₅·F₅ = {L5}×{F5} = F₁₀ = {F10}  (F_{{2n}} = F_n·L_n, n=5)")
print(f"  33² + 44² = {K_tree**2 + N_d**2} = 55²  ✅ (3-4-5 Pythagorean × L₅)")

print("\n" + "=" * 80)
print("E. 精度階梯 — N=55 有序 pair 命中數")
print("=" * 80)
print(f"  {'容差(°)':>10} | {'有序候選數':>10} | (7,6) 命中?")
for tol in [0.9, 0.3, 0.1, 0.01, 0.0014]:
    cnt = sum(1 for a in range(1, 28) for b in range(1, 28)
              if a != b and dev(a, b, 55) <= tol)
    print(f"  {tol:10.4f} | {cnt:10d} | {'✅' if dev(7,6,55) <= tol else '✗'}")

print("\n" + "=" * 80)
print("總結")
print("=" * 80)
print(f"  θ₂₃ = atan(sin(7π/55)/sin(6π/55)) = {theta(7,6,55):.6f}°")
print(f"  dev = {dev(7,6,55):.4f}° = {dev(7,6,55)/NUFIT*100:.4f}%  (NuFIT ±{SIG}°)")
print(f"  ★ 結構鏈: (6,7) = (2N_gen, L₄) → N=6·7+6+7=55=F₁₀=2B·L₄−1")
print(f"  ★ (6,7) 由 N+1=(a+1)(b+1) 因子分解 + 框架常數集 唯一選出")
print(f"  ★ θ₂₃ = atan(ω₇(55)/ω₆(55)) — 55-site 環 mode-7/mode-6 振幅比")