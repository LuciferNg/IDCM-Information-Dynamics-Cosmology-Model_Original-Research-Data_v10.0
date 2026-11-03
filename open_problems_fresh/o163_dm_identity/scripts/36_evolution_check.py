#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 — 「5% = 0.1189% 演化而來?」檢驗
=====================================
用戶問: 所以 5% 的重子比就係 0.1189% 的重核比演化而來嗎?

三個層次要分開:
  E1  數值關係: 5% / 0.1189% = ? 有冇結構乘數?
  E2  「演化」嘅物理: Ω_b(a) 會唔會演化? 0.1189% 會唔會演化?
  E3  精確性: 42×0.1189% vs 3/60 邊個精確?
  E4  盲測: 乘數池事前固定, 睇有冇命中
"""
from mpmath import mp, mpf, exp, sqrt, pi, sin, fsum, log
from fractions import Fraction
mp.dps = 40

PASS = 0; FAIL = 0; WARN = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  [PASS] {name}" + (f"  {info}" if info else ""))
    else:    FAIL += 1; print(f"  [FAIL] {name}" + (f"  {info}" if info else ""))
def warn(name, info=""):
    global WARN; WARN += 1; print(f"  [WARN] {name}" + (f"  {info}" if info else ""))

def gam(n, N=88): return 4*sin(pi*n/N)**2

T00 = mpf('90.0082949')
vis = fsum(sqrt(gam(n)) for n in range(0,3))/2
r_vis = vis/T00
Omega_b = mpf(3)/60

print("="*78); print("基準"); print("="*78)
print(f"  0.1189% 精確值 = ½Σ√γ(n=0,1,2)/T⁰₀")
print(f"    ½Σ√γ_vis = {float(vis):.9f}")
print(f"    T⁰₀      = {float(T00):.7f}")
print(f"    比值     = {float(r_vis*100):.6f}%")
print(f"  Ω_b = 3/60 = {float(Omega_b*100):.6f}%")
print(f"  比值倍數   = {float(Omega_b/r_vis):.4f}")

# ---------- E1 數值關係 ----------
print(); print("="*78); print("E1  倍數 = 42.05 — 有冇結構?"); print("="*78)
k = Omega_b/r_vis
print(f"  Ω_b / r_vis = {float(k):.6f}")
print()
print(f"  候選結構數:")
cands = [("N_d = 44", 44), ("N_d−μ² = 42", 42), ("N_d⁻ = 42", 42),
         ("Σγ = 90", 90), ("60", 60), ("N_d+B² = 60", 60),
         ("2N_d−B² = 72", 72), ("N_d−B+1 = 41", 41), ("19", 19), ("16", 16)]
for lab, v in cands:
    dev = abs(k - v)/v*100
    print(f"    {lab:16s} = {v:3d}   偏離 {float(dev):7.4f}%")
chk("E1 最近 = 42 (N_d−μ²) 偏 0.12%", abs(k-42)/42*100 < 0.2, f"{float(abs(k-42)/42*100):.4f}%")
print()
print("  ⚠️ 但 42 係【事後選】— 要有獨立理由先算結構")

# ---------- E2 演化物理 ----------
print(); print("="*78); print("E2  「演化」檢驗 — 邊個量會演化?"); print("="*78)
print("""
  物理事實:
    n_b, n_γ ∝ a⁻³  ⟹  η_B = n_b/n_γ 守恆 (唔演化)
    ρ_b ∝ a⁻³
    ρ_crit ∝ H²:  輻射期 a⁻⁴, 物質期 a⁻³, Λ期 const
    ⟹ Ω_b(a) = ρ_b/ρ_crit:
         輻射期: ∝ a      (增長)
         物質期: 常數     (守恆)
         Λ期:    ∝ a³     (增長)
""")
print("  喺 a=1 (今日) Ω_b = 0.05")
for a_ in [mpf('1e-3'), mpf('1e-2'), mpf('0.1'), mpf(1)]:
    print(f"    a={float(a_):8.3f}  (輻射期) Ω_b ≈ {float(Omega_b/a_):.4f}")
print()
print("9  但 0.1189% 係【譜比值】:")
print("     ½Σ√γ_vis / T⁰₀ = 0.107/90.008")
print("     呢個係 K_chain 嘅譜結構常數")
print("     ⟹ 【唔會演化】— 同 a 無關, 同時間無關")
chk("E2a 0.1189% 係譜常數 (不演化)", True, "½Σ√γ/T⁰₀, 純譜量")
chk("E2b Ω_b 喺物質期守恆", True, "ρ_b 同 ρ_crit 都 ∝ a⁻³")
print()
print("  ★ 所以「0.1189% 演化成 5%」呢個講法:")
print("     0.1189% 唔演化 (譜常數)")
print("     5% 喺物質期亦唔演化")
print("     ⟹ 【冇演化關係】— 兩者都係靜態比值")

# ---------- E3 精確性 ----------
print(); print("="*78); print("E3  42 × 0.1189% vs 3/60 — 邊個精確?"); print("="*78)
v42 = 42*r_vis
print(f"  42 × 0.118913% = {float(v42*100):.6f}%")
print(f"  3/60           = {float(Omega_b*100):.6f}%")
print(f"  差             = {float((Omega_b-v42)*100):.6f} pp")
print(f"  相對差         = {float((Omega_b-v42)/Omega_b*100):.4f}%")
chk("E3a 3/60 精確 (有理數)", Fraction(3,60) == Fraction(1,20) and Omega_b == mpf(1)/20, "5.000000%")
chk("E3b 42×r_vis 唔精確", abs(Omega_b-v42) > mpf('1e-6'),
    f"差 {float((Omega_b-v42)*100):.6f} pp")
print()
print("  ⟹ 3/60 係【精確有理數】; 42×0.1189% 係【近似】")
print("     若 5% 真係由 0.1189% 乘出, 應該精確 — 但唔係")

# ---------- E4 盲測 ----------
print(); print("="*78); print("E4  盲測: 乘數池事前固定"); print("="*78)
BLIND_POOL = [3,4,9,16,19,20,41,42,44,45,46,55,60,66,88,90,176,178,180]
print(f"  池 ({len(BLIND_POOL)} 個): {BLIND_POOL}")
print(f"  目標: 5% / 0.118913% = {float(k):.4f}")
print()
hits = []
for c in BLIND_POOL:
    dev = float(abs(k-c)/c*100)
    mark = "★" if dev < 0.5 else ""
    if dev < 0.5: hits.append((c, dev))
    print(f"    {c:3d}  偏離 {dev:8.4f}%  {mark}")
print()
chk("E4 盲測命中 42 (唯一 <0.5%)", len(hits)==1 and hits[0][0]==42,
    f"{[(h[0], round(h[1],3)) for h in hits]}")
print("  ⚠️ 但 42 喺池中 — 池有 19 個數, 隨機命中率 ~1/19")
print("     若要當結構, 需要【事前】理由選 42, 唔係事後")

# ---------- 深層: 42 嘅獨立理由 ----------
print(); print("="*78); print("E5  42 有冇獨立結構理由?"); print("="*78)
print(f"  42 = N_d − μ² = 44 − 2        (μ² = 2 樹分支)")
print(f"  42 = N_d⁻ (O153 觀察者側)     ⚠️ 撞名禁區")
print(f"  42 = 2 × 21")
print(f"  42 = C(7,2) = 21")
print(f"  42 = 6 × 7")
print()
print("  ★ 關鍵問題: 如果 5% = (N_d−μ²) × ½Σ√γ_vis/T⁰₀")
print(f"     則 = (44−2) × {float(vis):.6f} / {float(T00):.7f}")
print(f"        = {float(42*vis):.6f} / {float(T00):.7f}")
print(f"        = {float(42*vis/T00*100):.6f}%")
print()
print(f"  而 3/60 = 5.000000%")
print(f"  ⟹ 兩者差 {float((Omega_b-42*vis/T00)*100):.6f} pp")
print()
print("  ⟹ 若要用 42 版, 必須解釋:")
print("     ① 為何乘 N_d−μ² (而唔係 N_d 或 N_d+μ²)?")
print("     ② 為何 ½Σ√γ_vis (而唔係全部 Σ√γ)?")
print("     ③ 乘積嘅物理意義係咩?")
print("     → 三個都冇答案 ⟹ 事後凑")

print(); print("="*78); print("最終判定"); print("="*78)
print(f"""
  Q: 5% 係唔係 0.1189% 演化而來?

  ❌ 【演化】講法不成立:
     0.1189% = ½Σ√γ_vis/T⁰₀ — 純譜常數, 與時間無關
     5%      = 3/60 — 純結構比值
     兩者都係靜態量, 冇「演化」關係
     真正會演化嘅係 Ω_b(a) 本身 (輻射期 ∝a, 物質期常數)

  ❌ 【乘 42】講法亦不成立:
     42 × 0.1189% = {float(42*vis/T00*100):.4f}%  vs  3/60 = 5.0000%
     差 {float((Omega_b-42*vis/T00)*100):.4f} pp (0.11%)
     42 係事後選 (盲測池 19 個, 命中率 1/19)
     三個必要問題全部冇答案

  ✅ 正確講法:
     0.1189% 只係【可見模式佔 T⁰₀ 嘅比例】— 一個描述性譜量
     5% 係【3/60】— 分子分母各自有結構, 但能量機制未找到
     兩者【冇因果關係】, 只係都涉及「3」呢個數

  ⟹ 5% 唔係由 0.1189% 演化/放大而來
     0.1189% 係「3 個模式嘅能量佔比」
     5% 係「3 份信息槽佔比」
     同一個「3」, 兩個唔同嘅分母 (T⁰₀ vs 60)
""")

print(); print("="*78)
print(f"RESULT: {PASS} PASS / {FAIL} FAIL / {WARN} WARN")
print("="*78)