#!/usr/bin/env python3
"""
O256 — Script 19: 殘留 Q1「譜密度/連續化」— O83 A3′ ℓ 對映可否做 γ→ℓ 密度映射?
=====================================================================
觸發: O83 2026-12-30 19:17 handoff「IDCM 離散譜最低峰 ℓ₁=220 ⟹ ℓ<220 0 模」
      + O83 12-30 A3′ ℓ 對映 (docs/09): 週期 ℓ=44n (n=1..44), 反週期 ℓ=44(n+½).

核 6 件事:
  A. A3′ ℓ=44n 應用落 O256 44 週期模態 → ℓ 值 range; ℓ<220 有冇模?
  B. rung-law 峰模 index q_m = M−C(9−m,2) vs O256 S1「峰=n=1..7」
  C. rung-law 峰位 vs 44q_m (對照 frac)
  D. 若權重 G_n(0) 平配 ℓ=44n → 隱含 λ(ℓ) = 1232 tan(πℓ/3872) 同觀測比
  E. 88 模格 (44週期+44反週期) = ℓ=22k, k=1..88 上 G 公式一致?
  F. 判決: A3′ ℓ 對映 = γ→ℓ 密度映射 候選 → 成立定排除?
"""
import math, sys

PASS, FAIL, TOTAL = 0, 0, 0
def check(name, cond, detail=""):
    global PASS, FAIL, TOTAL
    TOTAL += 1
    if cond:
        PASS += 1
        print(f"  [PASS] {name} {detail}")
    else:
        FAIL += 1
        print(f"  [FAIL] {name} {detail}")

N_d = 44
def G0(n):
    return 1.0/(4.0*math.sin(n*math.pi/88.0))
TOT = sum(G0(n) for n in range(1, 45))
print(f"  ΣG0[1..44] = {TOT:.4f}")

print("="*76)
print("A. A3′ ℓ=44n 落 O256 44 週期模態 → ℓ 分佈 / ℓ<220 有冇模?")
print("="*76)
ell44 = [44*n for n in range(1, 45)]
print(f"  ℓ_n=44n (n=1..44): {ell44[0]} .. {ell44[-1]}")
below220 = [n for n in range(1, 45) if 44*n < 220]
print(f"  ℓ<220: n = {below220} → ℓ = {[44*n for n in below220]}")
check("A3′ map 下 ℓ<220 有 4 模 (n=1..4)", below220 == [1,2,3,4])
s_w4 = sum(G0(n) for n in below220)
print(f"  呢 4 模 ΣG = {s_w4:.3f} = {s_w4/TOT*100:.1f}% total")
check("ℓ<220 4 模權重 ≥40%", s_w4/TOT >= 0.40, f"{s_w4/TOT*100:.1f}%")
print("  ⟹ 若 A3′ ℓ 對映成立 → ℓ<220 唔係 0 模; 同 O83 19:17「ℓ<220 0 模」矛盾")

print("\n" + "="*76)
print("B. rung-law 峰模 index q_m vs O256 S1「峰 = n=1..7」")
print("="*76)
M, F6, F8 = 33, 8, 21
qm = []
for m in range(1, 8):
    if m == 5:
        qm.append(M - F6)
    else:
        qm.append(M - math.comb(9-m, 2))
print(f"  q_m = M−C(9−m,2) (m=5: M−F6) = {qm}")
print(f"  44·q_m = {[44*q for q in qm]}")
check("q_m 係 7 個相異 index (1..44)", len(set(qm)) == 7 and all(1 <= q <= 44 for q in qm))
check("q_m ≠ n=1..7", qm != list(range(1, 8)), f"{qm}")
s7_first = sum(G0(n) for n in range(1, 8))/TOT*100
s7_qm = sum(G0(q) for q in qm)/TOT*100
print(f"  ΣG(1..7)/ΣG   = {s7_first:.1f}%  (O256 S1 數字 56.2%)")
print(f"  ΣG(q_m)/ΣG    = {s7_qm:.1f}%  (rung-law peak set)")
check("S1 56.2% 用 n=1..7", abs(s7_first-56.2) < 0.5, f"{s7_first:.1f}%")
check("rung-law peak set 得 11.3%", abs(s7_qm-11.3) < 0.5, f"{s7_qm:.1f}%")

print("\n" + "="*76)
print("C. rung-law 峰位 = 44·q_m + frac")
print("="*76)
frac = [21 if m == 5 else (m-1)*9 % 25 for m in range(1, 8)]
print(f"  frac = {frac}  (m=5 特例 F₈=21)")
print(f"  44q+frac = {[44*qm[i]+frac[i] for i in range(7)]}")
print("  vs 觀測/聲稱峰位 220,537,810,1014,1121,1340,1412")
check("44q+frac 重現 rung-law 7 峰", [44*qm[i]+frac[i] for i in range(7)] == [220,537,810,1014,1121,1340,1412])

print("\n" + "="*76)
print("D. ℓ=44n + 權重 G_n(0) → 隱含 λ(ℓ); 同觀測 308 比")
print("="*76)
# ln G = −ln(4 sin(πℓ/3872)) → d lnG/dℓ = −(π/3872)·cot(πℓ/3872)
# λ = −1/(d lnG/dℓ) = (3872/π)·tan(πℓ/3872) = 1232.6·tan(πℓ/3872)
def lam_model(ell):
    x = math.pi*ell/3872.0
    return 1232.6*math.tan(x)
for ell, obs in [(968, None), (1418, 308), (1700, 410), (2000, 420)]:
    lm = lam_model(ell)
    print(f"  ℓ={ell}: λ_model={lm:8.1f}   obs={obs}")
check("λ_model(1418) ≈ 2753", abs(lam_model(1418)-2753) < 30, f"{lam_model(1418):.0f}")
check("λ_model/obs at 1418 ≈ 8.9× (≠ close)", abs(lam_model(1418)/308 - 8.94) < 0.3)
print("  ⟹ 平權重假設下 λ 大 ~9× — 唔匹配觀測 (308-646)")

print("\n" + "="*76)
print("E. 88 模格 (週期44 + 反週期44) = ℓ=22k, k=1..88; G 公式一致?")
print("="*76)
# 週期 n → ℓ=44n (k=2n); 反週期 n → ℓ=44(n+1/2)=22(2n+1) (k odd)
ells88 = sorted([44*n for n in range(1,45)] + [22*(2*n+1) for n in range(44)])
check("88 值 = 22·k, k=1..88", ells88 == [22*k for k in range(1, 89)])
# G on lattice: periodic k=2n → G0(n)=1/(4sin(nπ/88)) = 1/(4 sin(πℓ/3872)) with ℓ=44n → ℓ/3872 = n/88 ✓
# antiperiodic k odd: G_anti(n) = 1/(4 sin((2n+1)π/176)) = 1/(4 sin(πℓ/3872)) with ℓ=22(2n+1) → ℓ/3872=(2n+1)/176 ✓
maxdev = 0.0
for k in range(1, 89):
    ell = 22*k
    g_c = 1/(4*math.sin(math.pi*ell/3872.0))
    if k % 2 == 0:
        g = G0(k//2)
    else:
        g = 1/(4*math.sin((k)*math.pi/176.0))
    maxdev = max(maxdev, abs(g-g_c)/g_c)
print(f"  格上 G vs 1/(4 sin(πℓ/3872)): max rel dev = {maxdev:.2e}")
check("88 格上 G 統一公式 (dev<1e-12)", maxdev < 1e-12)
print("  ⟹ 88 模間距 22ℓ; 連續化需要 mode 密度 1/22 per ℓ → 若等權 = 平譜, 唔係觀測形狀")

print("\n" + "="*76)
print("F. 判決")
print("="*76)
print("""  A3′ ℓ 對映 (ℓ=44n) 作為 O256 γ→ℓ 密度映射候選 → ✗ 排除:
    1. ℓ<220 有 4 模 (n=1..4, 45% 權重) — 同 O83「ℓ<220 0 模」相反
    2. rung-law 峰模 q_m={5,12,18,23,25,30,32} ≠ n=1..7 (ΣG 11.3% vs 56.2%)
    3. 平權重 G→ λ(1418)=2753 vs 觀測 308 (9× 差)
  ⟹ Q1 譜密度/連續化 仍 🔴; 解閘不變。""")
print(f"\nRESULT: {PASS}/{TOTAL} PASS (FAIL={FAIL})")
sys.exit(0 if FAIL == 0 else 1)
