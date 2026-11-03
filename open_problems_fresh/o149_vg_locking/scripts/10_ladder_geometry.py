#!/usr/bin/env python3
"""O149 script 10 — k-ladder 幾何結構與自由參數收斂
====================================================
目標: 把 k-ladder 由「3 個看似獨立嘅選擇 (sum, d, 終止)」收斂為單一參數。

推導鏈（全部用定理 1: beat(a,b)=4 sin(dπ/176) v_g(mean)）:

  分子 (44−k, 44−k+1):
    beat_num = 4 sin(π/176) v_g(44.5−k)
             = 4 sin(π/176) sin((2k−1)π/176)          [v_g(44.5−k)=sin((k−0.5)π/88)]

  分母 sum = 43−k = 分子低端 − 1  ⟹ 對稱中心 c=(43−k)/2, 間距 d=F_{k+6}
    beat_den = 4 sin(F_{k+6}π/176) v_g(c)
             = 4 sin(F_{k+6}π/176) sin((45+k)π/176)   [cos((43−k)π/176)=sin((45+k)π/176)]

  ⟹ g_k = sin(π/176)·sin((2k−1)π/176) / [ sin(F_{k+6}π/176) · cos((43−k)π/176) ]

  2k−1, (43−k) 由幾何必然; 唯一自由參數 = Fib 起點 m (d=F_{k+m}), 現值 m=6。
"""
import math, json, os
import mpmath as mp

mp.mp.dps = 60
PI = mp.pi

def w(n):  return 2*mp.sin(PI*n/88)
def vg(x): return mp.cos(PI*x/88)
def beat(a,b): return abs(w(a)-w(b))

def g_rule(k, m=6):
    """原規則數值 (sum=43−k, d=F_{k+m})"""
    F = [0,1,1,2,3,5,8,13,21,34,55,89,144]
    s, d = 43-k, F[k+m]
    if (s-d) % 2 or d <= 0: return None
    a = (s-d)//2
    if a < 1 or a+d > 44: return None
    return beat(44-k, 44-k+1)/beat(a, a+d), a, a+d, s, d

def g_closed(k, m=6):
    """精確閉式 (mpmath 60 digits)"""
    F = [0,1,1,2,3,5,8,13,21,34,55,89,144]
    return (mp.sin(PI/176) * mp.sin((2*k-1)*PI/176) /
            (mp.sin(F[k+m]*PI/176) * mp.cos((43-k)*PI/176)))

print("="*80)
print("1. 精確閉式 vs 原規則 (60 digits)")
print("="*80)
CLOSED = {}
for k in [2,3]:
    rule = g_rule(k)
    clo = g_closed(k)
    diff = abs(rule[0]-clo)
    CLOSED[k] = clo
    print(f"  k={k}: 規則={mp.nstr(rule[0],20)}")
    print(f"        閉式={mp.nstr(clo,20)}")
    print(f"        |Δ|={mp.nstr(diff,5)}  {'✅ 恆等' if diff < mp.mpf('1e-50') else '❌'}")
    print(f"        分母 pair=({rule[1]},{rule[2]}) sum={rule[3]} d={rule[4]}")

print()
print("="*80)
print("2. 結構分解")
print("="*80)
for k in [2,3]:
    s = 43-k
    F=[0,1,1,2,3,5,8,13,21,34,55,89,144]
    d = F[k+6]
    a = (s-d)//2
    print(f"  k={k}: 分子低端 44−k = {44-k}  ⟹ sum = {44-k}−1 = {s}  {'✅' if s==44-k-1 else '❌'}")
    print(f"        對稱中心 c = sum/2 = {s/2}   半徑 = d/2 = {d/2}")
    print(f"        pair = ({a},{a+d}) = (c−d/2, c+d/2) ✅" if 2*a+d==s else "        ❌")
    print(f"        分子 v_g 角度 = 44.5−k = {44.5-k} → sin((2k−1)π/176), 2k−1={2*k-1}")
    print(f"        分母 v_g = cos((43−k)π/176) = sin((45+k)π/176), 45+k={45+k}")

print()
print("="*80)
print("3. 終止條件: F_{k+6} vs (43−k) — 數論必然")
print("="*80)
F = [0,1,1,2,3,5,8,13,21,34,55,89,144]
for k in range(1,7):
    s = 43-k
    d = F[k+6]
    a = (s-d)/2
    valid = (s-d) % 2 == 0 and a >= 1
    print(f"  k={k}: F_{k+6}={d:3d}  vs  s={s:2d}  →  a={a:6.1f}  "
          f"{'✅ 合法' if valid else '❌ 終止'}"
          + ("  (雙對偶出譜)" if k==1 else ""))
print("  ⟹ Fib 增長快過線性 ⟹ 交叉點唯一 ⟹ 階梯級數係 44 嘅算術後果, 唔係可調參數")

print()
print("="*80)
print("4. Fib 偏移 m 嘅唯一性 (k=2,3 同時有合法整數解)")
print("="*80)
print("  m | k=2 a    | k=3 a    | 兩者合法? | g2        | g3        | 命中 1%?")
TARGETS = {2: mp.mpf('0.003508'), 3: mp.mpf('0.00369')}
valid_ms = []
for m in range(1, 11):
    row = []
    ok_both = True
    vals = {}
    for k in (2,3):
        s, d = 43-k, F[k+m] if k+m < len(F) else 10**9
        if d <= 0 or (s-d) % 2:
            ok_both = False; row.append(f"{'—':>8}"); continue
        a = (s-d)//2
        if a < 1 or a+d > 44:
            ok_both = False; row.append(f"{'—':>8}"); continue
        g = beat(44-k,44-k+1)/beat(a,a+d)
        vals[k] = g
        row.append(f"a={a:2d}")
    if ok_both and len(vals)==2:
        valid_ms.append(m)
        h2 = abs(vals[2]-TARGETS[2])/TARGETS[2] < mp.mpf('0.01')
        h3 = abs(vals[3]-TARGETS[3])/TARGETS[3] < mp.mpf('0.01')
        print(f"  {m} | {row[0]:>9} | {row[1]:>9} | ✅         | {mp.nstr(vals[2],9)} | {mp.nstr(vals[3],9)} | {'✅' if h2 and h3 else '❌'}")
    else:
        print(f"  {m} | {row[0] if len(row)>0 else '—':>9} | {row[1] if len(row)>1 else '—':>9} | ❌")
print(f"  → 合法 m = {valid_ms}; 命中目標只有 m=6 (script 08 已證規則族唯一命中)")

print()
print("="*80)
print("5. 自由參數收斂")
print("="*80)
print("""
  原表述 (docs §6.1):
    分子 = (44−k, 44−k+1)        [k 決定]
    sum  = 44−(k+1)              [看似獨立選擇]
    d    = F_{k+6}               [看似獨立選擇 + 偏移 6]
    終止 = d>sum                 [看似設計]

  結構化後:
    分子 = Nyquist 對偶階梯     [幾何必然: k 嘅 Z₂ 像]
    sum  = 分子低端 − 1         [幾何必然: 對稱中心 (43−k)/2]
    2k−1 = 分子 sin 角度        [幾何必然]
    d    = F_{k+m}, m=6         [唯一自由參數]
    終止 = F_{k+m} > 43−k       [Fib 超越線性 — 數論必然]

  ⟹ 由「3 個選擇」收斂為「1 個整數 m=6」。
  m=6 候選結構起源 (🟡 未證):
    (a) 2·N_gen = 2×3 = 6      [雙鏈 × 世代]
    (b) γ₆ mode index = 6      [O65 定理 3: γ₆ 5 角色統一]
""")

out = os.path.join(os.path.dirname(__file__), "..", "data", "10_ladder_geometry.json")
def fnum(x): return float(x)
res = {
 "closed_form": "g_k = sin((2k-1)π/176) / [ sin(F_{k+6}π/176) cos((43-k)π/176) ]",
 "values": {f"k{k}": fnum(CLOSED[k]) for k in CLOSED},
 "structure": {f"k{k}": {"sum": 43-k, "d": F[k+6], "a": (43-k-F[k+6])//2,
                          "center": (43-k)/2, "radius": F[k+6]/2} for k in (2,3)},
 "valid_m": valid_ms,
 "free_parameter": "m=6 (single integer)",
}
with open(out,"w") as f: json.dump(res,f,indent=2)
print(f"結果: {out}")