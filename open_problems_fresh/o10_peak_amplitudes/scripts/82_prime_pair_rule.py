#!/usr/bin/env python3
"""
O10 82: 「N = 質數對和」規則之唯一性鑑定（R6 殘留攻堅）  2026-12-26
=====================================================================
05_prime_peaks_closure.md §1.5 記「峰位整數 N 同 質數對和」：N₁=5=2+3、N₂=12=5+7、
N₃=18=7+11、N₇=32=13+19（注意：該表**跳過** ℓ=1121 之 N=25）。

本支機核：5 個真峰之 N（由 ℓ 重算）是否唯一分解為兩質數之和？若唔唯一 ⟹
  ① 「質數對和」唔係預測規則（Goldbach 保證偶 N 有分解）
  ② m=11,13 之位置唔可由本 O 決定 ⟹ R6 判「不可判」

跑法：cd open_problems_fresh/o10_peak_amplitudes && /usr/bin/python3 scripts/82_prime_pair_rule.py
"""
import os, math, json, itertools

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DD = os.path.join(HERE, "data")

CH = []
def chk(name, ok, detail=""):
    CH.append({"name": name, "ok": bool(ok), "detail": detail})
    print(f"  {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))
    return bool(ok)

def is_prime(n):
    if n < 2:
        return False
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            return False
    return True

PRIMES = [p for p in range(2, 200) if is_prime(p)]

def decomps(N):
    """所有 p ≤ q 質數對，p+q = N"""
    out = []
    for p in PRIMES:
        q = N - p
        if q < p:
            break
        if q in PRIMES:
            out.append((p, q))
    return out

# 5 真峰（Planck binned）。N 之定義依相位規則 ℓ = 44N + s，s ∈ {±1, ±21, ±23}（mod 44 之 ±1, ±21）
# 註：s 之代表元唔唯一（例 815 = 44×18 + 23 = 44×19 − 21）⟹ N 亦有兩個可能 ⟹ 逐一列出。
PEAKS = [(1, 221), (2, 527), (3, 815), (5, 1121), (7, 1409)]
S_CANDS = [1, -1, 21, -21, 23, -23]

print("=" * 78)
print("A. N 之所有可能值（ℓ = 44N + s，s ∈ {±1, ±21, ±23}）＋ 質數對分解")
print("=" * 78)
rows = []
for m, l in PEAKS:
    variants = []
    for s in S_CANDS:
        if (l - s) % 44 == 0:
            N = (l - s) // 44
            variants.append({"N": N, "s": s, "decomps": [list(d) for d in decomps(N)]})
    rows.append({"m": m, "ell": l, "variants": variants})
    txt = " ｜ ".join(f"N={v['N']} (s={v['s']:+d}) → {len(v['decomps'])} 分解 {v['decomps']}"
                      for v in variants)
    print(f"  m={m} ℓ={l:>5}: {txt}")

prim_N = [(r["m"], r["ell"], v) for r in rows for v in r["variants"]]
n_none = sum(1 for _, _, v in prim_N if len(v["decomps"]) == 0)
n_multi = sum(1 for _, _, v in prim_N if len(v["decomps"]) >= 2)
print(f"\n  全部 (峰 × N 候選) {len(prim_N)} 個：冇分解 {n_none}、多重分解 {n_multi}")

chk("A1 所有 N 候選全部可寫成兩質數之和（Goldbach 型，零反例）", n_none == 0,
    f"N 候選集 = {sorted({v['N'] for _,_,v in prim_N})}")
chk("A2 ★ 至少一 N 有多於一個質數對分解 ⟹ 「質數對和」唔唯一", n_multi >= 2,
    "；".join(f"N={v['N']}({v['decomps']})" for _, _, v in prim_N if len(v["decomps"]) >= 2))

# B. 05 文檔表所引之 4 個 N，逐個核其「文檔宣稱分解」是否為唯一
print()
print("=" * 78)
print("B. 05_prime_peaks_closure §1.5 之四個宣稱 vs 全部分解")
print("=" * 78)
CLAIM = {5: (2, 3), 12: (5, 7), 18: (7, 11), 32: (13, 19)}
bad = []
for N, pair in CLAIM.items():
    ds = decomps(N)
    ok = pair in ds
    uniq = (len(ds) == 1)
    if not uniq:
        bad.append((N, ds))
    print(f"  N={N}: 文檔宣稱 {pair} {'✓存在' if ok else '✗錯'} ；全部分解 {ds} ⟹ {'唯一' if uniq else '★不唯一'}")
chk("B1 文檔宣稱之四個分解全部存在", all(tuple(p) in decomps(N) for N, p in CLAIM.items()))
chk("B2 四個之中有唔唯一者（可任揀一個湊圖案）", len(bad) >= 1, str(bad))

# C. 文檔跳過之峰（N=25）—— 該峰存在但未入表
print()
print("=" * 78)
print("C. 文檔表跳過之峰（m=5, ℓ=1121, N=25）")
print("=" * 78)
d25 = decomps(25)
print(f"  N=25 分解: {d25}  ⟹ {'唯一（唯一可能係 2+23，兩質數相距遠）' if len(d25)==1 else '不唯一'}")
chk("C1 05 §1.5 表確實跳過 m=5（N=25）", "N=25" not in open(
    os.path.join(HERE, "05_prime_peaks_closure.md"), encoding="utf-8").read(),
    "文檔僅列 N₁=5、N₂=12、N₃=18、N₇=32")
chk("C2 N=25 之唯一分解 = 2+23（非連續質數、非孿生）", d25 == [(2, 23)], str(d25))

# D. Goldbach 平凡性：偶 N 範圍內分解數統計（顯示「有分解」零信息量）
print()
print("=" * 78)
print("D. 「有質數對分解」係否平凡（偶 N ∈ [4, 64] 逐個數分解數）")
print("=" * 78)
stats = {N: len(decomps(N)) for N in range(4, 65)}
even_min = min(stats[N] for N in range(4, 65, 2))
print(f"  偶 N ∈ [4,64]: 分解數最少 = {even_min}（≥1 ⟹ Goldbach 區間內全部有分解）")
print(f"  奇 N 例子: N=25 → {stats[25]}，N=5 → {stats[5]}（奇 N 有分解 ⟺ N−2 為質數）")
chk("D1 偶 N 全部有 ≥1 個質數對分解 ⟹ 「N 係質數對和」對偶 N 零信息量", even_min >= 1,
    f"min 分解數 = {even_min}")
print()
print("  真峰之 N：5(奇) · 12 · 18 · 25(奇) · 32 → 3 個偶（Goldbach 自動成立）＋ 2 個奇（N−2 = 3、23 皆質數）")
print("  ⟹ 五峰之「質數對和」全部係自動成立，唔構成可證偽規則")

# 判定
verdict = ("「N = 質數對和」非預測規則（偶 N 由 Goldbach 自動成立；奇 N 只需 N−2 質數；"
           "且 N=18、32 各有 2 個分解）⟹ m=11,13 之峰位唔可由本 O 決定 ⟹ R6 判不可判")
print()
print("=" * 78)
print("判定：" + verdict)
print("=" * 78)

npass = sum(1 for c in CH if c["ok"])
print(f"\n總結: {npass}/{len(CH)} PASS")
for c in CH:
    if not c["ok"]:
        print(f"  ❌ {c['name']} — {c['detail']}")

OUT = {"date": "2026-12-26", "rows": rows, "claims": {str(k): list(v) for k, v in CLAIM.items()},
       "goldbach_even_min": even_min, "verdict": verdict,
       "checks": CH, "n_pass": npass, "n_total": len(CH)}
os.makedirs(DD, exist_ok=True)
with open(os.path.join(DD, "82_prime_pair_rule.json"), "w") as f:
    json.dump(OUT, f, indent=2, ensure_ascii=False)
print("已儲存: data/82_prime_pair_rule.json")
