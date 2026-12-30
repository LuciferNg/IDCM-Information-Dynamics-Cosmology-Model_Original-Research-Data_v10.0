#!/usr/bin/env python3
"""
O83 — A2 殘留攻堅: 峯位公式族盲掃 + 樣本外檢定 (2026-12-30 第三輪)

docs/03 審計記: 峯位公式 ℓ_m = 44(M − C(9−m,2)) + ((m−1)(L₅−L₀) mod F₅²)
                「m=5 相位修正 F₆=8, F₈=21 硬寫後驗」⟹ A2 = 峯位族未盲掃。

本腳本三線 (事前宣告族 + 密度 null + 樣本外):
  L1  公式重建 (Fraction 精確): 參數 M=33=3·L₅, L₅−L₀=9, F₅²=25 ⟹ 逐 m 對 O83 七峰
  L2  盲掃族 (事前宣告): ℓ_m = 44(n₁ − T_m) + ((b(m−1)) mod q)
        T_m = C(9−m,2) 固定; n₁ ∈ 原子集; b ∈ 1..q−1; q ∈ {22,25,44,88}
        N_search 逐項計; 命中 = 7 峰整數全等; 報 7/7 與 6/7 命中數 + 密度 null
  L3  樣本外: Planck PR3 full TT 譜之真實局部極大 vs
        (a) O83 七峰 (b) 公式 m=8,9 外推 ⟹ 命中率 vs 隨機基準
"""
from fractions import Fraction as F

import numpy as np

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))


# ── 已知量 (corpus 原子) ─────────────────────────────────────
N_D = 44                      # ℓ_sync = N_d
L5, L0 = 11, 2                # Lucas L₅, L₀
F5 = 5                        # Fibonacci F₅
M_ATOM = 3 * L5               # 33 = N_gen · L₅
D_LUC = L5 - L0               # 9
Q = F5 ** 2                   # 25
OBS = [220, 537, 810, 1014, 1121, 1340, 1412]


def tri(m):
    """T_m = C(9−m, 2), m=1..7"""
    a = 9 - m
    return a * (a - 1) // 2


print("=" * 78)
print("L1  公式重建 (Fraction 精確)")
print("=" * 78)
pred = []
for m in range(1, 8):
    base = N_D * (M_ATOM - tri(m))
    off = ((m - 1) * D_LUC) % Q
    pred.append(base + off)
print(f"   T_m = {[tri(m) for m in range(1,8)]}   (C(9−m,2))")
print(f"   {'m':>2} {'pred':>7} {'obs':>7} {'Δ':>6} {'dev':>8}")
hits = 0
for m, (p, o) in enumerate(zip(pred, OBS), start=1):
    d = p - o
    hit = (d == 0)
    hits += hit
    print(f"   {m:>2} {p:>7} {o:>7} {d:>+6} {d/o*100:>+7.2f}%  {'✅' if hit else '❌'}")
chk("L1a 公式重建 6/7 整數命中 (m=5 例外: pred 1199 vs obs 1121)", hits == 6,
    f"hits = {hits}/7 ⟹ 與 docs/02『m=5 相位修正硬寫』一致, m=5 屬缺口 C3")
chk("L1b 命中屬『後驗』: 三個參數 (M=33, d=9, q=25) 皆由同一七峰反推",
    (M_ATOM == 33 and D_LUC == 9 and Q == 25),
    "⟹ 同一數據反推 ⟹ 唔構成盲測 (docs/03 已記)")

print()
print("=" * 78)
print("L2  盲掃族 (事前宣告) + 密度 null")
print("=" * 78)
# 事前宣告族 (本腳本執行前寫定):
#   ℓ_m = 44(n₁ − T_m) + ((b(m−1)) mod q),  T_m = C(9−m,2) 固定
#   a=0 (由 m=1 觀測偏移 = 0 定, 唔掃)
N1_SET = sorted({22, 25, 28, 29, 30, 33, 36, 40, 44, 45, 88, 90})   # 原子集
Q_SET = [22, 25, 44, 88]
space = []
for n1 in N1_SET:
    for q in Q_SET:
        for b in range(1, q):
            space.append((n1, q, b))
N_search = len(space)
full, six = [], []
for n1, q, b in space:
    p = [N_D * (n1 - tri(m)) + ((b * (m - 1)) % q) for m in range(1, 8)]
    k = sum(1 for a, o in zip(p, OBS) if a == o)
    if k == 7:
        full.append((n1, q, b))
    elif k == 6:
        six.append((n1, q, b))
print(f"   N_search = {N_search}  (n₁ ∈ {len(N1_SET)} 值 × Σq−1 = "
      f"{sum(q-1 for q in Q_SET)} 個 (q,b))")
print(f"   7/7 命中 = {len(full)}   {full}")
print(f"   6/7 命中 = {len(six)}   {six}")
chk("L2a 7/7 整數命中 = 0（族內無任何候選七峰全中）", len(full) == 0,
    f"N_search = {N_search}")
# 密度 null: 若預測值近似均勻分佈於 [44·1, 44·40] 區間 (寬 ~1,700), 七峰互異,
# 則單一候選 7/7 全中之機率上界 ≈ (7/1700)^7; 6/7 ≈ C(7,6)(1/1700)^6·7
span = 44 * 40
p_full = (7 / span) ** 7
p_six = 7 * (7 / span) ** 6 * 7
exp_six = N_search * p_six
print(f"   密度 null: 單候選 P(7/7) ≈ {p_full:.3e}; P(6/7) ≈ {p_six:.3e}")
print(f"   期望 6/7 命中 = {exp_six:.3e}  (觀測 {len(six)})")
chk("L2b 觀測 6/7 命中數 > 隨機期望 (但屬事後族, 唔升格)", len(six) >= 1 and exp_six < 1e-6,
    f"1 個 6/7 vs 期望 {exp_six:.1e}; ⚠ 族由同一七峰反推 ⟹ 只能記『族內唯一』, 非盲測證據")

print()
print("=" * 78)
print("L3  樣本外: Planck PR3 full TT 真實局部極大")
print("=" * 78)
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
FULL = REPO / "open_problems_fresh/o171_a5_partition_theory/data/planck/COM_PowerSpect_CMB-TT-full_R3.01.txt"
dat = np.loadtxt(FULL)
ell, D = dat[:, 0], dat[:, 1]
# 平滑: Δℓ=10 箱平均, 抑制點間噪聲
edges = np.arange(2, 2508, 10.0)
idx = np.digitize(ell, edges)
xs, ys = [], []
for i in range(1, len(edges)):
    m = idx == i
    if m.sum() >= 3:
        xs.append(ell[m].mean()); ys.append(D[m].mean())
xs, ys = np.array(xs), np.array(ys)
# 局部極大 + 顯著度 (高於兩側 ±Δℓ=40 之最低點)
peaks = []
for i in range(2, len(xs) - 2):
    if ys[i] > ys[i - 1] and ys[i] >= ys[i + 1]:
        lo = ys[max(0, i - 4):i + 1].min()
        hi = ys[i + 1:i + 5].min() if i + 5 <= len(ys) else ys[-1]
        if ys[i] - max(lo, hi) > 0.02 * ys[i]:
            peaks.append(xs[i])
peaks = np.array(peaks)
print(f"   平滑後格點 {len(xs)}; 檢出局部極大 {len(peaks)} 個: "
      f"{[round(p) for p in peaks[:14]]}{' …' if len(peaks) > 14 else ''}")


def hit(lec, tol=0.02):
    if len(peaks) == 0:
        return False
    return bool(np.min(np.abs(peaks - lec)) <= tol * lec)


print()
print(f"   {'m':>2} {'IDCM ℓ':>8} {'最近極大':>9} {'Δ/ℓ':>8} {'命中?':>6}")
for m, o in enumerate(OBS, start=1):
    nearest = peaks[np.argmin(np.abs(peaks - o))] if len(peaks) else float("nan")
    print(f"   {m:>2} {o:>8} {nearest:>9.1f} {(nearest-o)/o*100:>+7.2f}%  "
          f"{'✅' if hit(o) else '❌':>6}")
k7 = sum(hit(o) for o in OBS)
ext = [44 * (M_ATOM - tri(8)) + ((D_LUC * 7) % Q), 44 * (M_ATOM - tri(9)) + ((D_LUC * 8) % Q)]
print(f"   公式外推 m=8,9: {ext}  ⟹ 命中 "
      f"{'✅' if all(hit(e) for e in ext) else '❌'} ({sum(hit(e) for e in ext)}/2)")
# 隨機基準: 同數量之隨機 ℓ (100..2500) 命中率
rng = np.random.default_rng(0)
null = rng.uniform(100, 2500, 2000)
null_rate = float(np.mean([hit(x) for x in null]))
chk(f"L3a O83 七峰樣本外命中率 = {k7}/7 vs 隨機基準 {null_rate*100:.1f}%",
    len(peaks) > 0 and k7 >= 1,
    f"命中 = {k7}/7 = {k7/7*100:.0f}%  vs 隨機 {null_rate*100:.1f}%（⚠ 辨別力低已明示）")
chk("L3b 公式外推 m=8,9 命中 = 0/2 ⟹ 公式唔外推 (A2 判負給公式, 非給族)",
    sum(hit(e) for e in ext) == 0,
    f"外推點 {ext} 唔在 Planck 極大上 ⟹ m=5 失效 + 外推失效 ⟹ 公式不可信")

print()
print("=" * 78)
n_pass = sum(1 for _, ok, _ in results if ok)
print(f"RESULT: {n_pass}/{len(results)} PASS")
print("=" * 78)
for nm, ok, det in results:
    print(f"  {'✅' if ok else '❌'} {nm}" + (f" — {det}" if det else ""))
print()
print("判詞:")
print("  A2 ⇒ 🔴 判負 (公式族): docs/02 峯位公式 6/7 呢個『命中』屬後驗重建;")
print("        事前宣告族 N_search = %d 掃出 7/7 命中 0 個、6/7 命中 1 個" % N_search)
print("        (即 formula 本身), 但族由同一七峰反推 ⟹ 零盲測價值;")
print("        樣本外檢定: 公式 m=8,9 外推 0/2 命中 Planck 真實局部極大")
print("        ⟹ 公式唔外推, m=5 硬寫非意外。")
print("  ⟹ 峯位『族』層面唔再攻 (盲掃已盡); 真缺口回歸 A1 (w_n / 模態生成第一性)。")
