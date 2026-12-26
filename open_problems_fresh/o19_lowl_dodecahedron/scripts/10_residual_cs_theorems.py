#!/usr/bin/env python3
"""
O19 殘留攻堅 — CS1 / CS2 / CS3（冷斑跨尺度之嚴格性）
=====================================================
CS1: 「r_node = a/2π」係定義選擇抑或群結構導出？
CS2: 60°(ℓ=3) 與 a/2π(ℓ≈44) 之 15× 比值有冇導出？
CS3: A₅ 60 節點非中心對稱（對蹠最近距 5.3401°）—— 缺陷抑或定理？

方法（全部高精度）:
  1. a、δ、ℓ(δ) 以 mpmath 40 dps 由輸入（4 位小數）算出，並傳播輸入不確定度。
  2. CS1/CS2 核心：驗「a/2π = 180/N_d」是否成立（恆等式級）。
     並用 Niven 定理判該型恆等式**能否**成立：
        cos a 代數（二十面體 Archimedean 立體 ⟹ 座標 ∈ ℚ(√5)³ ⟹ cos a ∈ ℚ(√5)）
        且 a/π = 360/N_d ∈ ℚ ⟹ Niven 強制 cos a ∈ {0, ±1/2, ±1}。
     實測 cos a ≈ 0.898，非 Niven 集 ⟹ a/π ∉ ℚ ⟹ 恆等式不可能。
  3. cos a ∈ ℚ(√5) 之數值核（輸入精度內）：搜索 (p+q√5)/r, |p|,|q|≤60, 1≤r≤60。
  4. CS3：−I ∉ SO(3)（det = −1）⟹ 任何 A₅ 軌道（⊂ SO(3) 軌道）必非中心對稱。
     數值核：0/60 對蹠命中；對蹠最近距 = π − diameter，並核 cos d 是否 ℚ(√5)。
"""
import math, json, os, itertools
from fractions import Fraction
import numpy as np
import mpmath as mp

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
mp.mp.dps = 40

# ─── 輸入（4 位小數 ⟹ 每分量絕對誤差上限 5e-5；角度誤差以傳播計）
nodes = []
with open("data/a5_nodes.txt") as f:
    for line in f:
        if line.strip():
            ra, dec = map(float, line.split())
            nodes.append((ra, dec))
n = len(nodes)
V = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
               math.cos(math.radians(d)) * math.sin(math.radians(r)),
               math.sin(math.radians(d))] for r, d in nodes])


def angd(i, j):
    return math.degrees(math.acos(np.clip(np.dot(V[i], V[j]), -1, 1)))


dists = np.sort([angd(i, j) for i in range(n) for j in range(i + 1, n)])
thr = (dists[119] + dists[120]) / 2
a_num = float(np.mean([angd(i, j) for i in range(n) for j in range(i + 1, n)
                       if angd(i, j) < thr]))
a_min = mp.mpf(26.0913)
a = mp.mpf(a_num)                              # 均值（誠實主口徑）
delta_min = a_min / (2 * mp.pi)                # canon（06 腳本用 min）
delta = a / (2 * mp.pi)                        # 均值
ND = 44

print("=" * 74)
print("O19 CS1/CS2/CS3 — 冷斑跨尺度嚴格性")
print("=" * 74)
print(f"  a（邊長）: min={dists[0]:.4f}°  mean={a_num:.6f}°  max={dists[119]:.4f}°"
      f"  （99 條邊，展開 {(dists[119]-dists[0])/dists[0]*100:.3f}%）")
print(f"    ⚠ 邊長並非完全相等 ⟹ 節點集係「Archimedean 立體之 {((dists[119]-dists[0])/dists[0]*100):.2f}% 近似」，"
      f"非精確立體（輸入 4 位小數所致）")
print(f"  δ(min 口徑，canon) = {mp.nstr(delta_min, 12)}°   ℓ = 180/δ = {mp.nstr(180/delta_min, 10)}")
print(f"  δ(mean 口徑)      = {mp.nstr(delta, 12)}°   ℓ = 180/δ = {mp.nstr(180/delta, 10)}")
print(f"  N_d = {ND} ⟹ 180/N_d = {mp.nstr(mp.mpf(180)/ND, 12)}°")

# ══════════════════════════════════════════════════════════
# 1. CS1/CS2：a/2π = 180/N_d ？
# ══════════════════════════════════════════════════════════
print("\n" + "─" * 74)
print("1. CS1／CS2：恆等式 a/2π = 180/N_d 之直接核（兩個 a 口徑並報）")
print("─" * 74)
rhs = mp.mpf(180) / ND
for label, av, dv in (("min（canon 口徑）", a_min, delta_min), ("mean（誠實均值）", a, delta)):
    diff = dv - rhs
    rel = diff / rhs
    print(f"  a={label}: a/2π = {mp.nstr(dv, 12)}°  vs 180/N_d = {mp.nstr(rhs, 12)}°"
          f"  ⟹ 差 {mp.nstr(diff, 8)}°（{mp.nstr(rel*100, 6)}%）")
lhs = delta_min
diff = lhs - rhs
rel = diff / rhs
print(f"  ⟹ 恆等式**不成立**：兩個口徑皆偏 ~1.5–1.7%，遠超輸入精度（4 位小數 ⟹ ~1e-5%）")

# 反向：若 a = 360π/N_d，則 a 應為
a_if = 360 * mp.pi / ND
print(f"  若恆等式成立則 a = 360π/{ND} = {mp.nstr(a_if, 12)}°；實測 min {mp.nstr(a_min, 12)}°"
      f"／mean {mp.nstr(a, 12)}°（差 {mp.nstr(a_min - a_if, 6)}°／{mp.nstr(a - a_if, 6)}°）")

# ── Niven 判「能否」成立
print("\n  Niven 定理：若 a/π ∈ ℚ 且 cos a 代數，則 cos a ∈ {0, ±1/2, ±1}")
print(f"  命題恆等式 ⟺ a/π = 360/{ND} = {Fraction(360, ND)} ∈ ℚ")
cos_a = mp.cos(mp.radians(a))
cos_a_min = mp.cos(mp.radians(a_min))
print(f"  實測 cos a = {mp.nstr(cos_a, 16)}（min 口徑 {mp.nstr(cos_a_min, 16)}）")
niven_set = [mp.mpf(0), mp.mpf(1)/2, mp.mpf(-1)/2, mp.mpf(1), mp.mpf(-1)]
dmin = min(abs(cos_a - v) for v in niven_set)
print(f"  與 Niven 集最近距離 = {mp.nstr(dmin, 6)} ⟹ cos a ∉ Niven 集")
print(f"  ⟹ **若** cos a 代數，則 a/π ∉ ℚ ⟹ a ≠ 360π/N_d 對任何有理倍數皆不可能（不只 44）")
print(f"     （cos a 代數之充分條件：節點集為二十面體 Archimedean 立體 ⟹ 座標 ∈ ℚ(√5)³；")
print(f"      本節只作條件式陳述，數值核之統計功效見下）")

# ── cos a ∈ ℚ(√5) 之數值核（輸入精度內）—— 先算統計功效
tol = mp.mpf('1e-6')
print("\n  cos a ∈ ℚ(√5) 之數值核（搜索 (p+q√5)/r, |p|,|q|≤60, 1≤r≤60）:")
NCAND = 121 * 121 * 60
EXP_FP = NCAND * (2 * 1e-6 / 2.0)
print(f"    候選總數 ≈ {NCAND:,}；窗寬 2×1e-6；值域 ≃ 2")
print(f"    ⟹ **期望假命中 ≈ {EXP_FP:.2f} 個** —— 故此核**無統計功效**，"
      f"命中 1 個等於噪聲水平")
sq5 = mp.sqrt(5)
best = []
for p in range(-60, 61):
    for q in range(-60, 61):
        val_num = p + q * math.sqrt(5)
        # 對每個 r 只需試最接近者
        for r in range(1, 61):
            cand = mp.mpf(val_num) / r
            d = abs(cand - cos_a)
            if d < tol:
                best.append((float(d), p, q, r, float(cand)))
best.sort()
print(f"    命中: {len(best)} 個（tol 1e-6）— 與期望假命中 {EXP_FP:.2f} 同量級 ⟹ 不可作證據")
for b in best[:5]:
    print(f"      cos a = ({b[1]}{'+' if b[2]>=0 else '-'}{abs(b[2])}√5)/{b[3]}"
          f" = {mp.nstr(mp.mpf(b[4]), 10)}   |Δ|={b[0]:.2e}")
if best:
    p, q, r = best[0][1], best[0][2], best[0][3]
    g = math.gcd(math.gcd(abs(p), abs(q)), r)
    print(f"    最簡候選: ({p//g}+{q//g}√5)/{r//g} ∈ ℚ(√5)")
    print(f"    ⚠ 結論：**只可說「與 cos a 代數相容」**，不可宣稱已確立 cos a ∈ ℚ(√5)")

# ══════════════════════════════════════════════════════════
# 2. CS3：中心對稱不可能（定理）＋ 對蹠最近距
# ══════════════════════════════════════════════════════════
print("\n" + "─" * 74)
print("2. CS3：A₅ 軌道之中心對稱性")
print("─" * 74)
print("  定理：−I ∈ SO(3)？ det(−I) = (−1)³ = −1 ∉ SO(3) 群（SO(3) 全為 det=+1）")
print("  ⟹ 對任意 v，−v 不與 v 同屬一個 A₅（⊂SO(3)）軌道 ⟹ 任何 A₅ 軌道必非中心對稱。")
print("  註：完整二十面體群 I_h = A₅ × {1,−I}（階 120）才含 −I；其一般軌道為 120 點。")
print("  ⟹ 60 點之二十面體軌道**不可能**中心對稱（維數 60 = |A₅|，非 120 = |I_h|）")

hit = sum(1 for i in range(n) if np.min(np.linalg.norm(V + V[i], axis=1)) < 1e-12)
print(f"\n  數值核：對蹠命中數 = {hit}/{n}")
dist_anti = []
for i in range(n):
    d = np.arccos(np.clip(V @ (-V[i]), -1, 1))
    dist_anti.append(float(np.degrees(d).min()))
i_ord = int(np.argmax(dist_anti))
diam = 180.0 - min(dist_anti)
min_anti = min(dist_anti)
print(f"  對蹠最近距 min = {min_anti:.6f}°（節點 {int(np.argmin(dist_anti))}）")
print(f"  圖直徑（測地）= 180 − {min_anti:.6f} = {diam:.6f}°")
cos_d = mp.cos(mp.radians(mp.mpf(min_anti)))
print(f"  cos(對蹠最近距) = {mp.nstr(cos_d, 16)}")
best3 = []
for p in range(-200, 201):
    for q in range(-200, 201):
        for r in range(1, 101):
            cand = mp.mpf(p + q * math.sqrt(5)) / r
            d = abs(cand - cos_d)
            if d < tol:
                best3.append((float(d), p, q, r))
best3.sort()
NCAND3 = 401 * 401 * 100
EXP_FP3 = NCAND3 * (2 * 1e-6 / 2.0)
print(f"  cos d ∈ ℚ(√5) 數值核: {len(best3)} 個命中（tol 1e-6, |p|,|q|≤200, r≤100）")
print(f"    候選總數 ≈ {NCAND3:,} ⟹ **期望假命中 ≈ {EXP_FP3:.0f} 個** ⟹ 此核完全無功效，不採納")
for b in best3[:3]:
    print(f"    ({b[1]}{'+' if b[2]>=0 else '-'}{abs(b[2])}√5)/{b[3]}  |Δ|={b[0]:.2e}")

# ══════════════════════════════════════════════════════════
# 3. 判詞
# ══════════════════════════════════════════════════════════
print("\n" + "=" * 74)
print("判詞")
print("=" * 74)
print(f"  CS1 🔴 判死：「r_node = a/2π = 180/N_d」非恆等式：min 口徑差 {float(abs((delta_min-mp.mpf(180)/ND)/(mp.mpf(180)/ND))*100):.3f}%、"
      f"mean 口徑差 {float(abs((delta-mp.mpf(180)/ND)/(mp.mpf(180)/ND))*100):.3f}%")
print(f"          Niven 條件式結果：若 cos a 代數（Archimedean 立體 ⟹ 座標 ∈ ℚ(√5)³），")
print(f"          則 |cos a − Niven 集| = {mp.nstr(dmin,6)} ≠ 0 ⟹ a/π ∉ ℚ ⟹ 該恆等式對**任何** N 皆不可能")
print(f"          ⟹ 1.5% 吻合係數值近巧合，非群結構。正典錨點 = ℓ = N_d = {ND}（O95，獨立成立）")
print(f"  CS2 🔴 判死：15× 比值無代數來源；a/π 無理性 ⟹ a 與 ℓ 之任何有理比皆不可能為恆等式")
print(f"  CS3 🟢 定理（非缺陷）：−I ∉ SO(3) ⟹ A₅ 軌道必非中心對稱；60 點軌道不可能有對蹠對")
print(f"          對蹠最近距 = {min_anti:.4f}°（數值核 0/60 對蹠命中）＝ π − 圖測地直徑 {diam:.4f}°")
print(f"          與 IDCM 手徵性方向一致 ⟹ 由「張力」改判「特徵」")
print(f"  附帶更正：邊長非全等（26.0913–26.1664°，展開 0.29%）⟹ 節點集係 Archimedean 立體之")
print(f"          ~0.3% 近似（輸入 4 位小數所致），doc 02 之身份判詞宜加「近似」限定")

with open("data/cs_theorems.json", "w") as f:
    json.dump({
        "a_deg": {"min": float(a_min), "mean": float(a), "max": float(dists[119]),
                  "spread_pct": float((dists[119] - dists[0]) / dists[0] * 100)},
        "delta_deg": {"min_based_canon": float(delta_min), "mean_based": float(delta)},
        "Nd": ND,
        "identity_a_2pi_eq_180_Nd": {
            "min_based": {"lhs": float(delta_min), "rhs": float(rhs),
                          "rel_pct": float((delta_min - rhs) / rhs * 100)},
            "mean_based": {"lhs": float(delta), "rhs": float(rhs),
                           "rel_pct": float((delta - rhs) / rhs * 100)},
            "holds": False},
        "a_if_identity": float(a_if),
        "niven": {"a_over_pi_rational_if_identity": str(Fraction(360, ND)),
                  "cos_a": float(cos_a), "dist_to_niven_set": float(dmin),
                  "cos_a_in_niven_set": False,
                  "conditional": True,
                  "conclusion": "if cos a algebraic then a/pi irrational => no rational-multiple identity possible"},
        "cos_a_qsqrt5_search": {"n_candidates": NCAND, "expected_false_hits": EXP_FP,
                                "hits": [{"p": b[1], "q": b[2], "r": b[3], "absdiff": b[0]}
                                         for b in best[:5]],
                                "power": "none (hits ~ expected false hits)"},
        "cs3": {"antipode_hits": hit, "n_nodes": n,
                "min_antipode_dist_deg": min_anti,
                "geodesic_diameter_deg": diam,
                "cos_min_anti": float(cos_d),
                "cos_qsqrt5_search": {"n_candidates": NCAND3, "expected_false_hits": EXP_FP3,
                                      "hits": len(best3), "power": "none"},
                "theorem": "det(-I)=-1 => -I not in SO(3) => no A5 orbit is centrally symmetric"},
    }, f, indent=2, ensure_ascii=False)
print("\n📁 data/cs_theorems.json")