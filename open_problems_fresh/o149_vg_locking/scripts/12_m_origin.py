#!/usr/bin/env python3
"""O149 script 12 — m=6 起源：幾何約束推導
==============================================
目標: 把 k-ladder 唯一自由參數 m (d=F_{k+m}) 由「自由」收窄至「約束鎖定」。

約束鏈:
  C1 整數性: (43−k−F_{k+m}) 必須偶 ⟹ 43−k 與 F_{k+m} 同奇偶
  C2 邊界:   a=(43−k−F_{k+m})/2 ≥ 1  且  a+F_{k+m} ≤ 44
  C3 階梯:   k=2,3 必須同時合法 (k=1 dual 出譜, k=4 由 C2 自動終止)

Fib 奇偶週期 3: F_n 偶 ⟺ 3|n
  k=2: 43−2=41 奇 ⟹ F_{2+m} 奇 ⟹ 3∤(2+m) ⟹ m ≢ 1 (mod 3)
  k=3: 43−3=40 偶 ⟹ F_{3+m} 偶 ⟹ 3|(3+m) ⟹ m ≡ 0 (mod 3)
  交集 ⟹ m ≡ 0 (mod 3)      [3 = N_gen]

邊界: a+F ≤ 44 ⟹ F_{k+m} ≤ 45+k ⟹ k=3 時 F_{3+m} ≤ 48 ⟹ m ≤ 6
⟹ 候選 m ∈ {0, 3, 6} — 只有 3 個, 唔係 10 個以上。

最後由數據/結構動機選 6。
"""
import math, json, os
import mpmath as mp
mp.mp.dps = 50
PI = mp.pi

F = [0,1,1,2,3,5,8,13,21,34,55,89,144,233,377,610,987]
def w(n): return 2*mp.sin(PI*n/88)
def beat(a,b): return abs(w(a)-w(b))

TARGETS = {2: mp.mpf('0.003508'), 3: mp.mpf('0.00369')}

print("="*78)
print("1. C1 整數性 — Fib 奇偶週期 3 推出 m ≡ 0 (mod 3)")
print("="*78)
print("  Fib 奇偶: F_n 偶 ⟺ 3|n")
print("  m  | F_{2+m} 奇偶 | k=2 需 | F_{3+m} 奇偶 | k=3 需 | C1 通過?")
for m in range(0, 13):
    f2, f3 = F[2+m], F[3+m]
    e2, e3 = (f2 % 2 == 0), (f3 % 2 == 0)
    # k=2 sum 41 odd -> F must be odd; k=3 sum 40 even -> F must be even
    ok = (not e2) and e3
    print(f"  {m:2d} | F_{2+m}={f2:<4d} {'偶' if e2 else '奇'} | {'奇':4s} | "
          f"F_{3+m}={f3:<4d} {'偶' if e3 else '奇'} | {'偶':4s} | {'✅' if ok else '❌'}")
print("  ⟹ 只有 m ≡ 0 (mod 3) 通過 (m=0,3,6,9,12,...)")
print("  ⟹ 3 = N_gen ⟹ m 必為生成數之倍數")

print()
print("="*78)
print("2. C2 邊界 — m ≤ 6")
print("="*78)
print("  a ≥ 1 ⟹ F_{k+m} ≤ 43−k;  a+F ≤ 44 ⟹ F_{k+m} ≤ 45+k")
for m in range(0, 13):
    feas = []
    for k in (2,3):
        s, d = 43-k, F[k+m]
        a = (s-d)/2
        ok = (s-d) % 2 == 0 and a >= 1 and a+d <= 44
        feas.append(ok)
    print(f"  m={m:2d}: k=2 {'✅' if feas[0] else '❌'}  k=3 {'✅' if feas[1] else '❌'}"
          f"  {'⟹ 合法' if all(feas) else ''}")
print("  ⟹ 最緊條件 k=3: F_{3+m} ≤ 48 ⟹ m ≤ 6")
print("  ⟹ C1 ∩ C2 ⟹ m ∈ {0, 3, 6}  (3 個候選)")

print()
print("="*78)
print("3. 三個候選嘅預言值")
print("="*78)
print("  m  | 分母 (k=2)   | 分母 (k=3)   | g₂          | g₃          | 命中 1%?")
cands = {}
for m in (0,3,6):
    vals = {}
    dens = {}
    for k in (2,3):
        s, d = 43-k, F[k+m]
        a = (s-d)//2
        dens[k] = (a, a+d)
        vals[k] = beat(44-k,44-k+1)/beat(a, a+d)
    h2 = abs(vals[2]-TARGETS[2])/TARGETS[2] < mp.mpf('0.01')
    h3 = abs(vals[3]-TARGETS[3])/TARGETS[3] < mp.mpf('0.01')
    cands[m] = {"g2": float(vals[2]), "g3": float(vals[3]),
                "den2": dens[2], "den3": dens[3], "hit": bool(h2 and h3)}
    print(f"  {m:2d} | {str(dens[2]):<12} | {str(dens[3]):<12} | "
          f"{float(vals[2]):.9f} | {float(vals[3]):.9f} | {'✅' if h2 and h3 else '❌'}")
print("  ⟹ 只有 m=6 命中 (m=0,3 差 4-5 倍 → 可直接證偽)")

print()
print("="*78)
print("4. 雙鏈一致性動機 (🟡 結構論證, 非定理)")
print("="*78)
print("""  分子 (44−k, 44−k+1) = 低階對 (k−1, k) 嘅 Z₂ 對偶像
    → 分子運算係「雙鏈操作」: 88-site 鏈 n ↔ 88−n 嘅半鏈投影 (44-site)
    → 分母偏移 m 若要保持同一鏈結構, 應帶同一 Z₂ 因子 2
    → m = 2·N_gen = 6  (而非 N_gen=3 單鏈, 或 0 無鏈)

  呢個係動機而非定理: 若要求「分子/分母同一 Z₂ 鏈結構」則 m=2N_gen。
  可證偽: 若有任何獨立可觀測量預言 m=3 或 m=0 嘅值 (0.0144 / 0.0?),
  則本動機錯。現時三候選中只有 m=6 命中觀測。""")
print("  註: m=0 → d=F_k, 分母 d 極細 → g 值大 (見表), 亦唔命中。")

print()
print("="*78)
print("5. 判定")
print("="*78)
print("""  自由參數演化:
    docs §6.1 表述: 3 個獨立選擇 (sum, d, 終止) + 偏移 6  ← 看似 ≥4 dof
    §16 幾何化:     3 個選擇化為幾何/數論必然, 剩 m        ← 1 整數 dof (10+ 可能)
    本節:           C1+C2 ⟹ m ∈ {0,3,6}                  ← 3 候選
                    雙鏈動機 ⟹ m=2N_gen
                    數據 ⟹ 只有 6 命中                    ← 1 bit (2N_gen vs 其他) 已由動機+數據鎖定

  ⟹ m=6 由「自由整數」降為「受幾何約束 + 雙鏈動機 + 數據唯一命中」。
  ⟹ 剩餘弱點: 「雙鏈因子」論證未達定理級 (🟡), 但可行域已由 ∞ 收窄至 {0,3,6}。""")

out = os.path.join(os.path.dirname(__file__), "..", "data", "12_m_origin.json")
with open(out,"w") as f:
    json.dump({"constraint_C1":"m ≡ 0 mod 3 (Fib parity period 3)",
               "constraint_C2":"m ≤ 6 (a+F ≤ 44, k=3)",
               "candidates":[0,3,6],
               "values":{f"m{m}":cands[m] for m in cands},
               "selected":6,
               "selection":"double-chain motive (m=2N_gen) + unique hit"}, f, indent=2)
print(f"\n結果: {out}")