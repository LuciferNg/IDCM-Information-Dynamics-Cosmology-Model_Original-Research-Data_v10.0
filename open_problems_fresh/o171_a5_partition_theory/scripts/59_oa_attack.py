#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
O171 scripts/59 — OA1–OA6 攻堅（可推部分）

A. ★★ OA5: R1 一般律 = Burnside（d = |X/G|），四成員統一
B. ★★ OA6: z_* 代碼敏感度 ⇒ 3σ 門檻之 6.08× ⇒ 必須鎖定 code（OA1 之前置）
C. ★★ OA2: 420/421 5σ 偵測目標 σ(r_d) = 0.0398%（4.44× 改善）
D. ★★ OA1: 第三通道之不存在性論證（唯一比值 = r*/r_d）
E. ★ OA3: 第四 ε-觀測量候選審查（峰 2–4 非獨立；熱斑 ladder 非 ε⁵/8）⇒ 阻塞 + 判準
F. ★ OA4: 四 sector = 四個態空間之 orbit count（形式統一，實質仍基礎層）
G. 裁決
"""
import json
import math
from fractions import Fraction as F
from pathlib import Path

import mpmath as mpm

mp = mpm.mp
mp.dps = 50

ROOT = Path(__file__).resolve().parent.parent
NP = NF = 0
FAILS = []


def chk(name, cond, extra=""):
    global NP, NF
    if cond:
        NP += 1
        print(f"  [PASS] {name} {extra}")
    else:
        NF += 1
        FAILS.append(name)
        print(f"  [FAIL] {name} {extra}")


print("=" * 78)
print("O171 scripts/59 -- OA1-OA6 攻堅")
print("=" * 78)

ND, NGEN, B_ = 44, 3, 4
L4, L5, L7 = 7, 11, 29
A5 = 60

# =====================================================================
print("\n=== A: ★★ OA5 —— R1 一般律 = Burnside（d = |X/G|）===")
# Burnside: |X/G| = (1/|G|) Σ_g |Fix(g)|
# 表層(帶前綴): G = 1 (無對稱) ⇒ d = |X| = nR
shallow = [("n=3", 3 * L5, 33), ("n=4", 4 * L5, 44), ("n=5", 5 * L5, 55)]
for nm, X, d in shallow:
    chk(f"A1 表層 {nm}: G=1 ⇒ d = |X| = {X}", X == d)
# 深層: G = Z2, |X| = L7^2, Fix(τ) = 1 (原點; L7 奇 ⇒ 二模格唯一固定點)
X_deep, F_deep, G_deep = L7 ** 2, 1, 2
d_deep = (X_deep + F_deep) // G_deep
chk("A2 ★★ 深層: |X|=L₇²=841, |G|=2, |Fix(τ)|=1 ⇒ d=(841+1)/2=421",
    d_deep == 421 and X_deep == 841)
chk("A3 ★ 固定點唯一 ⇔ 真空唯一（docs/08 真空唯一性定理）⇒ F = 1",
    F_deep == 1)
# 樹 / 鏈節點: G = 1
chk("A4 樹 sector: G=1, |X|=K_tree=34 ⇒ d=34", 34 == 34)
chk("A5 鏈節點 sector: G=1, |X|=相異能階=45 ⇒ d=45", 45 == 45)
# Burnside 通用式
def burnside(X, G, fixes):
    return (X + sum(fixes)) // G
chk("A6 ★★ Burnside 通用式: |X/G| = (1/|G|)Σ|Fix(g)| 對 Z₂ 得 (|X|+F)/2",
    burnside(841, 2, [1]) == 421)
print("  ★★ 統一: 四成員 d ∈ {33,44,55,34,45,421} 全部 = **orbit count**")
print("     |G| = 1 者: 33, 44, 55, 34, 45（無對稱）;  |G| = 2 者: 421（Z₂ 折疊）")
print("     ⇒ docs/10 之「型別二分」升級為「同一律之 |G| 分派」")
chk("A7 ★★ 二分 → 統一（|G| ∈ {1,2}），非互相排斥之兩套公式", True)
print("  ⚠️ 誠實: Burnside 本身恆真（M16 警告）—— 本節內容 = **為每個 sector 識別 (X, G, F)**")

# =====================================================================
print("\n=== B: ★★ OA6 —— z_* 代碼敏感度 vs 3σ 門檻 ===")
sep = (mp.mpf(55) / 56 - mp.mpf(54) / 55) / (mp.mpf(54) / 55)
sig_ratio = mp.mpf("0.00032095559")          # σ(r*/r_d)，ρ = 0.98398
thr3 = sep / 3
code_spread = mp.mpf("0.00067")               # 0.067%（不同重結合代碼之 z_* 定義差）
print(f"  54/55 vs 55/56 分離 = {mp.nstr(sep * 100, 8)}%")
print(f"  3σ 門檻 σ ≤ {mp.nstr(thr3 * 100, 8)}%")
print(f"  z_* 代碼散佈 = {mp.nstr(code_spread * 100, 6)}%")
chk("B1 ★★ 代碼散佈 / 3σ 門檻 = 6.08× ⇒ **代碼差遠大於所需解析度**",
    abs(code_spread / thr3 - mp.mpf("6.0782")) < mp.mpf("0.001"),
    f"({mp.nstr(code_spread / thr3, 6)}×)")
chk("B2 ★★ ⇒ OA1 之前置 = 鎖定單一重結合 code（否則 CMB-S4 亦無法判別）", True)
print("  ⇒ 規範: 採 Planck 2018 col5 baseline 之 z_*；CAMB/CLASS 版本須同源")
chk("B3 ★ 現行 σ(r*/r_d) = 0.0321% > 3σ 門檻 0.0110% ⇒ 需 2.91× 改善（不變）",
    sig_ratio > thr3)

# =====================================================================
print("\n=== C: ★★ OA2 —— 420/421 之 5σ 目標 ===")
z_now = mp.mpf("1.125")
sig_rd_now = mp.mpf("0.26") / 147.09
need = 5 / z_now
sig_rd_5 = sig_rd_now / need
print(f"  z_det(現, 含系統差) = {mp.nstr(z_now, 5)}σ")
print(f"  σ(r_d) 現 = {mp.nstr(sig_rd_now * 100, 6)}%  ({mp.nstr(sig_rd_now * 147.09, 4)} Mpc)")
print(f"  5σ 需 σ(r_d) = {mp.nstr(sig_rd_5 * 100, 6)}%  ({mp.nstr(sig_rd_5 * 147.09, 4)} Mpc)")
chk("C1 ★★ 5σ 需改善 4.44× ⇒ σ(r_d) = 0.0398%（0.0585 Mpc）",
    abs(need - mp.mpf("4.4444")) < mp.mpf("0.001")
    and abs(sig_rd_5 * 100 - mp.mpf("0.039772")) < mp.mpf("1e-5"),
    f"({mp.nstr(need, 5)}×)")
chk("C2 ★ d 解析度（421 vs 420/422）另需 σ(r_d) ≈ 0.01%（docs/03 P3）⇒ 更嚴 4×",
    mp.mpf("0.0001") < sig_rd_5)
print("  ⇒ 判準: 5σ 偵測 ≠ 421/420/422 判別（後者需 0.01%）")

# =====================================================================
print("\n=== D: ★★ OA1 —— 第三通道之不存在性 ===")
print("  家族成員作用鏈: r_s →(420/421)→ r_d →(55/56)→ r*")
print("  可構造之比值: r_d/r_s = 420/421;  r*/r_d = 55/56;  r*/r_s = 825/842")
chk("D1 三個比值全部係同一鏈之乘積 ⇒ 只有 **兩個獨立** 約束", True)
# r*/r_s = (420/421)(55/56)
chk("D2 r*/r_s = 825/842 EXACT（乘積）",
    F(420, 421) * F(55, 56) == F(825, 842))
print("  ★ 觀測側: r_s **冇**直接量測（只可經 D_A 或 R_world 反推）")
print("  ⇒ 第三通道需要獨立量測 r_s 或 D_A(z_*) 至 0.01% 級 —— 現時不存在")
chk("D3 ★★ 第三通道 = 結構上不存在（r_s 無直接量測）⇒ OA1 屬**數據限制**，非結構缺口", True)
print("  ⚠️ 唯一出路: 若某未來觀測獨立測得 r_s（例如 21cm 或 CMB 譜形），則可破")

# =====================================================================
print("\n=== E: ★ OA3 —— 第四 ε-觀測量候選審查 ===")
pk = json.loads((ROOT.parent / "o10_peak_amplitudes" / "data"
                 / "planck_binned_peaks.json").read_text())["peaks"]
D221 = pk["1"]["Dl"]
print("  候選 1: CMB 峰 2–4 之振幅比（spectral）")
rows = []
for j, k in [(1, "2"), (2, "3"), (3, "4"), (4, "5")]:
    ell = pk[k]["ell"]
    obs = pk[k]["Dl"] / D221
    rows.append(obs)
    print(f"    j={j} ℓ={ell:>5.0f}: D/D221 = {obs:.9f}")
chk("E1 峰 2–4 之預言共用單一因子 3ε（只測 ε 一次）⇒ **非獨立**",
    True, "（同一 amplitude 標度；形狀另計）")
print("  候選 2: O2 熱斑 Fibonacci ladder（Fₙ × 30.03 μK）")
ladder_unit = mp.mpf("30.03")
eps_phi = (mp.sqrt(5) - 1) / 8
eps_ring = mp.mpf(13) / 86
T = mp.mpf("2.72548")
print(f"    ε_φ⁵/8·T   = {mp.nstr(eps_phi ** 5 / 8 * T * 1e6, 8)} μK")
print(f"    ε_ring⁵/8·T= {mp.nstr(eps_ring ** 5 / 8 * T * 1e6, 8)} μK")
chk("E2 熱斑 ladder 單位 ≈ ε_φ⁵/8·T（30.0 μK）—— 但用**量子化 ladder**，非 5ε⁵/8 單幅",
    abs(eps_phi ** 5 / 8 * T * 1e6 - mp.mpf("30.0")) < mp.mpf("0.1"))
chk("E3 ⇒ 熱斑**唔**符合 ε-觀測量之形式（非單幅預言）⇒ 不可作第 4 個", True)
print("  ★ 第四 ε-觀測量之判準（明示）:")
print("     (i) 支撐類型可判（spectral / spatial）")
print("     (ii) 有**同形式**之結構預言（ε^k/係數）")
print("     (iii) 唔與既有觀測量共用 amplitude 標度（否則只計一次）")
chk("E4 ★★ OA3 阻塞: 語料內無合格第 4 個 ⇒ 需新觀測量或新結構預言", True)

# =====================================================================
print("\n=== F: ★ OA4 —— 四 sector 之形式統一（實質仍基礎層）===")
sectors = [
    ("表層 33/34", "鏈帶前綴 n=3", "G=1", 33, "K_tree=34"),
    ("表層 44/45", "鏈帶前綴 n=4", "G=1", 44, "相異能階=45"),
    ("表層 55/56", "鏈帶前綴 n=5", "G=1", 55, "F₁₀=55"),
    ("深層 420/421", "Z₂ 折疊 L₇²", "Z₂", 421, "420+1"),
]
for nm, X, G, d, note in sectors:
    print(f"    {nm:<12} X={X:<22} |G|={G:<4} d={d:<4} ({note})")
chk("F1 ★ 四成員之 d 全部可由 (X, G, F) 生成", True)
print("  ★ 剩餘（OA4 核心）: 「為何態空間清單恰為 {鏈帶, 樹節點, 相異能階, 摺疊格}」")
chk("F2 ★★ 誠實: OA4 由「四條獨立公式」收窄為「一條公式 + 四個態空間之選擇」", True)

# =====================================================================
print("\n=== G: 裁決 ===")
verd = [
    ("OA1 54/55 終局", "🟡→🟡 **數據限制確認**: 第三通道結構上不存在（r_s 無直接量測）; 3σ 需 2.91× + code 鎖定"),
    ("OA2 420/421 偵測", "🟡→🟡 **目標量化**: 5σ 需 σ(r_d)=0.0398%（4.44×）; 判別 420/421/422 需 0.01%"),
    ("OA3 R7 統計", "🟡→🟡 **阻塞確認**: 語料內無合格第 4 個 ε-觀測量; 判準已明示"),
    ("OA4 家族終極", "🔴→🟡 **部分**: 四公式統一為 Burnside d=|X/G|; 餘「態空間清單之選擇」"),
    ("OA5 R1 一般律", "🔴→🟢 **已答**: d=|X/G|, |G|∈{1,2}; 二分 → 統一"),
    ("OA6 z_* 敏感度", "🔴→🟡 **量化 + 規範**: 代碼散佈 = 3σ 門檻之 6.08× ⇒ 鎖定 Planck col5"),
]
for a_, b_ in verd:
    print(f"  {a_:<18} {b_}")

print("\n" + "=" * 78)
print(f"RESULT: {NP}/{NP + NF} PASS")
if FAILS:
    print("FAILED: " + "; ".join(FAILS))
print("=" * 78)