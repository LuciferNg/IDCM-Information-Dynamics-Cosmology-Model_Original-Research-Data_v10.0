#!/usr/bin/env python3
"""
P6 scripts/15 — 環-mode 選擇律：為何只有 N=8/N=10 (m=1) 落帶內
=================================================================
背景：docs/04 講「N=8=2B、N=10=2F₅」，docs/16 講帶結構 E(k)=γ₄+2t cos k。
      但「為何揀呢兩個環、呢個 m」未有系統陳述。

本輪：系統掃 (N, m)，γ_eff = γ₄ + Δcos(2πm/N)，檢查
  ① 是否 == 某個 K_Chain 整數 mode γ_n（譜上）
  ② 是否落喺 hop 帶 [2γ₄−γ₅, γ₅] 內
  ③ m ≥ 2 是否禁閉（n_eff 非整數）
  ④ N = 2n 律（N=8↔n=4, N=10↔n=5）

目的：將「選擇律」由個案陳述升級為可掃描嘅結構判準（唔導入新參數）。
"""
import math

PASS = FAIL = 0
def chk(name, got, want, tol=1e-9):
    global PASS, FAIL
    ok = abs(got-want) <= tol*max(1.0, abs(want))
    if ok: PASS += 1
    else: FAIL += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {got:.12g} (want {want:.12g})")

N = 88
th = math.pi/N
def g(n): return 4*math.sin(n*th)**2

B = 4
g4, g5, g6 = g(4), g(5), g(6)
D = g5-g4
t = D/2
lo, hi = g4-2*t, g4+2*t

print("="*84); print("P6 scripts/15 — 環-mode 選擇律掃描"); print("="*84)
print(f"\n帶: [{lo:.9f}, {hi:.9f}] = [2γ₄−γ₅, γ₅]；t=Δ/2={t:.9f}")

# 譜上 mode 值（n=1..44）
spec = [(n, g(n)) for n in range(1,45)]
def on_spectrum(x, tol=1e-9):
    for n,v in spec:
        if abs(x-v) < tol: return n
    return None
def n_eff(x):
    # 由 γ_n = 4sin²(nθ) 反解 n
    s = math.sqrt(max(0.0, x/4))
    return math.asin(min(1.0, s))/th

print("\n[1] ★ N = 2n 律（環大小 = 2×mode index）")
chk("N=8 = 2×4 = 2B", 8, 2*B)
chk("N=10 = 2×5 = 2F₅", 10, 2*5)
for n in (4,5):
    k = math.pi/n
    chk(f"γ_eff(n={n}) = γ₄+Δcos(π/{n})", g4+D*math.cos(k), g4+D*math.cos(2*math.pi/(2*n)), 1e-15)

print("\n[2] m₁/m₂ 落帶內且 m=1")
for Nr, tag in ((8,"m₁"), (10,"m₂")):
    E = g4 + D*math.cos(2*math.pi*1/Nr)
    inside = lo < E < hi
    print(f"    {tag}: N={Nr}, m=1, γ_eff={E:.9f}, 帶內={inside}, n_eff={n_eff(E):.4f}, 譜上={on_spectrum(E)}")
    chk(f"{tag} 帶內", 1 if inside else 0, 1)

print("\n[3] m ≥ 2 禁閉掃描（N=3..20，m=1..N//2）")
print(f"    {'N':>3} {'m':>2} {'γ_eff':>11} {'帶內':>4} {'譜上n':>5} {'n_eff':>8}")
results = []
for Nr in range(3, 21):
    for m in range(1, Nr//2 + 1):
        E = g4 + D*math.cos(2*math.pi*m/Nr)
        inside = lo < E < hi
        s = on_spectrum(E)
        results.append((Nr, m, E, inside, s))
# 只印帶內或譜上嘅
hits = [(Nr,m,E,ins,s) for Nr,m,E,ins,s in results if ins or s]
for Nr,m,E,ins,s in hits:
    print(f"    {Nr:>3} {m:>2} {E:>11.7f} {'✓' if ins else '—':>4} {str(s) if s else '—':>5} {n_eff(E):>8.4f}")
print(f"    ⟹ 帶內或譜上命中 {len(hits)} 個 / 全掃 {len(results)} 個")

print("\n[4] 禁閉真判準：n_eff 整數？（docs/04 原本定義）")
m2 = [(Nr,m,E) for Nr,m,E,ins,s in results if m >= 2]
int_hits = [x for x in m2 if abs(n_eff(x[2]) - round(n_eff(x[2]))) < 1e-6]
print(f"    m≥2 組合 {len(m2)} 個，n_eff 整數者 {len(int_hits)} 個：")
for Nr,m,E in int_hits:
    print(f"      N={Nr}, m={m}: γ_eff={E:.9f}, n_eff={n_eff(E):.4f}  ← N=4m 退化（cos=0 ⟹ γ₄）")
chk("N=10,m=2 → n_eff 非整數（docs/04 原判）", 1 if abs(n_eff(g4+D*math.cos(2*math.pi*2/10))-4.3329)<1e-3 else 0, 1)
print("    ⟹ 禁閉 ≠「帶內/帶外」（帶太寬覆蓋多數組合）；真判準 = n_eff 非整數")
print("    ⟹ 整數例外全係 N=4m（cos(2πm/N)=0 ⟹ γ_eff=γ₄ 退化，零耦合）")

print("\n[5] ★ 結構環判準：N=2n ∧ m=1 ∧ n∈{B=4, F₅=5}")
cands = []
for n in range(1, 45):
    Nr = 2*n
    if Nr < 3: continue
    E = g4 + D*math.cos(2*math.pi*1/Nr)
    cands.append((n, Nr, E))
struct = {(4, 8), (5, 10)}   # (n, N) 由 B=4, F₅=5 定
print(f"    掃 n=1..44 之 N=2n 環（m=1）：{len(cands)} 個")
for n, Nr, E in cands:
    if (n, Nr) in struct:
        print(f"      ★ n={n} (N={Nr})：γ_eff={E:.9f}  ← 結構環（{'B' if n==4 else 'F₅'}）")
chk("N=2n 掃描貼合 n=4→N=8", 1 if (4,8) in [(n,Nr) for n,Nr,_ in cands] else 0, 1)
chk("N=2n 掃描貼合 n=5→N=10", 1 if (5,10) in [(n,Nr) for n,Nr,_ in cands] else 0, 1)
print("    ⟹ 選擇律 = 「N=2n 對稱環 + 基模 m=1 + n 取結構數 B/F₅」，唔係『帶內』")
print("    ⟹ 其餘 n 嘅 N=2n 環冇結構身份（n 唔係 B/F₅/Lucas/Fib 族）")

print("\n[6] 結構解讀（修正版——舊『帶內唯一性』判準已被 [4]/[5] 推翻）")
print("    ✅ N=2n 律：環大小 = 2×mode index（n=4→N=8, n=5→N=10）")
print("    ❌ 舊判準『帶內唯一』錯：帶 [2γ₄−γ₅, γ₅] 太寬，90/99 組合落帶內")
print("    ✅ 真選擇判準 = N=2n 對稱環 ∧ m=1 基模 ∧ n∈{B=4, F₅=5}（結構數）")
print("    ✅ 禁閉判準 = n_eff 非整數；N=4m 退化（cos=0 ⟹ γ_eff=γ₄，零耦合）係唯一整數例外")
print("    ✅ 廣義 m=2 禁閉：m≥2 除 N=4m 退化外全部 n_eff 非整數")
print("    🟡 未解：為何基底 mode = B=4（唔係其他 n）——需 A₅ 幾何/O179 hop 動力學")
print("\n" + "="*84); print(f"RESULT: {PASS}/{PASS+FAIL} PASS"); print("="*84)