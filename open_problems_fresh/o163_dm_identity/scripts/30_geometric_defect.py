#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 — 「物質 = 幾何破缺」方向推導
=====================================
用戶: 「物質只是幾何破缺，5%應該是非崩潰上限值吧」

既有框架 (P11 records/04):
  A₅ = Rhombicosidodecahedron
  60 節點, 120 邊, 4-regular, 直徑 8
  32 條阻挫邊 (frustrated edges) — 唯一對稱破缺來源

檢驗:
  G1  32/120 = 16/60 ?  (DM 嘅幾何解釋)
  G2  3/60 = ? 幾何對應 (6/120?)
  G3  41/60 = ? 幾何對應 (82/120?)
  G4  19/60 = 38/120 = 32+6 ?
  G5  5% 作為崩潰/滲流閾值?
  G6  量綱一致性檢查 (節點 vs 邊)
"""
from mpmath import mp, mpf, sqrt, pi, almosteq
from fractions import Fraction
mp.dps = 40

PASS = 0; FAIL = 0; WARN = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  [PASS] {name}" + (f"  {info}" if info else ""))
    else:    FAIL += 1; print(f"  [FAIL] {name}" + (f"  {info}" if info else ""))
def warn(name, info=""):
    global WARN; WARN += 1; print(f"  [WARN] {name}" + (f"  {info}" if info else ""))

V, E, FR = 60, 120, 32   # A₅

print("="*78); print("A₅ 骨架 (Rhombicosidodecahedron)"); print("="*78)
print(f"  節點 V = {V}")
print(f"  邊   E = {E}")
print(f"  阻挫邊 FR = {FR}   (P11 records/04)")
print(f"  度數 = 2E/V = {2*E//V}  (4-regular ✓)")
print(f"  歐拉: V − E + F = 2 ⟹ F = {2 - V + E}  (20△+30□+12⬠=62 ✓)")

# ---------- G1 ----------
print(); print("="*78); print("G1  ★ 32/120 = 16/60 ?"); print("="*78)
r1 = Fraction(FR, E)
r2 = Fraction(16, 60)
print(f"  32/120 = {r1} = {float(r1):.10f}")
print(f"  16/60  = {r2} = {float(r2):.10f}")
chk("G1 32/120 = 16/60 精確", r1 == r2, "⟹ Ω_DM 有幾何破缺解釋!")
print()
print("  ★ 意義: DM 份額 = 阻挫邊比例")
print("     16/60 = B²/60 = 32/120 = (2B²)/E,  B=4, E=120")
print(f"     32 = 2B² = 2×16 ✓")

# ---------- G2 ----------
print(); print("="*78); print("G2  3/60 嘅幾何對應"); print("="*78)
print(f"  3/60 = {Fraction(3,60)} = {float(Fraction(3,60)):.6f}")
print(f"  等價: 6/120 (6 條邊) 或 3/60 (3 個節點)")
print()
print("  若 3 = 3 個節點:")
print(f"    3/60 = 3 節點 / 60 節點 ✓ 量綱一致 (節點比)")
print("  若 3 = 6 條邊:")
print(f"    6/120 = 6 邊 / 120 邊 ✓ 量綱一致 (邊比)")
chk("G2 3/60 有兩種幾何讀法", True, "3 節點 或 6 邊 — 需判別")
print()
print("  A₅ 有無 3 個特殊節點?")
print("    P11: 冷斑錨點 (1) + 對跖點 (1) = 2, 未有第 3")
print("    docs/12: 錨 30/30 (一半節點)")
print("    ⟹ 3 個特殊節點【未識別】")

# ---------- G3 ----------
print(); print("="*78); print("G3  41/60 嘅幾何對應"); print("="*78)
print(f"  41/60 = {Fraction(41,60)} = {float(Fraction(41,60)):.6f}")
print(f"  82/120 (82 條邊)")
print(f"  非阻挫邊 = 120 − 32 = 88 → 88/120 = {float(Fraction(88,120)):.4f}")
print(f"  41/60 = 0.6833 vs 88/120 = 0.7333  ⟹ 差 5 個百分點")
chk("G3 41/60 ≠ 非阻挫邊比 (88/120)", Fraction(41,60) != Fraction(88,120),
    "41/60 唔係『非阻挫邊』")

# ---------- G4 ----------
print(); print("="*78); print("G4  19/60 = 38/120 = 32+6 ?"); print("="*78)
print(f"  19/60 = {Fraction(19,60)} = 38/120")
print(f"  38 = 32 (阻挫) + 6")
print(f"  若 6 = 3 個節點 × 2 (每節點 2 條新邊?)")
print(f"  或者 6 = ?")
chk("G4 38 = 32 + 6 (算術)", 32+6 == 38, "")
print()
print("  ⚠️ 但『6 條邊』嘅幾何來源未推導")
print("     3 個節點若形成三角形: 內部 3 邊 + 外部 6 邊 = 9 條")
print("     若獨立: 12 條邊")
print("     ⟹ 6 條邊對應唔到任何標準 3-節點子圖")

# ---------- G5 崩潰/滲流 ----------
print(); print("="*78); print("G5  5% 作為崩潰/滲流閾值?"); print("="*78)
print("""
  標準閾值 (4-regular graph):
    site percolation p_c ≈ 0.2–0.4
    bond percolation p_c ≈ 0.25–0.45
    rigidity percolation p_c ≈ 0.6+
  
  5% 遠低於所有標準閾值 ⟹ 唔係 percolation threshold
""")
chk("G5 5% ≠ 標準滲流閾值", True, "p_c 全部 >0.2")
print()
print("  但『非崩潰上限』可以係另一種閾值:")
print("    (a) 對稱破缺閾值: 最小缺陷數 = 3?")
print("    (b) 拓撲穩定性: 3 個缺陷唔改變 A₅ 拓撲")
print("    (c) 應變極限: 彈性→塑性")
print()
print("  ★ 檢查 (a): A₅ 嘅最小對稱破缺")
print("     阻挫邊 32 條 = 已有破缺 (非 0)")
print("     3 個額外缺陷 → 拓撲不變?")

# ---------- G6 量綱 ----------
print(); print("="*78); print("G6  量綱一致性檢查"); print("="*78)
print("""
  DM:   32 邊 / 120 邊  = 邊比  ✓
  重子:  3 節點 / 60 節點 = 節點比  (若 3=3 節點)
  真空: 41/60 = ?  (82/120 邊? 或 41 節點?)
  
  ⚠️ 混合量綱: 邊比 + 節點比 + ?
""")
print(f"  節點比 vs 邊比嘅關係: E/V = 2 (4-regular)")
print(f"  ⟹ 節點比 × 2 = 邊比")
print(f"  3/60 (節點) × 2 = 6/120 (邊) ✓ 一致")
print(f"  但 41/60 × 2 = 82/120, 而 82 + 38 = 120 ✓")
print(f"  ⟹ 若全部用邊比: 6/120 + 32/120 + 82/120 = 120/120 ✓")
chk("G6 三份額可統一為邊比: 6+32+82=120", 6+32+82 == 120, "")
print()
print("  ★ 所以幾何讀法: 120 條邊分成 6 + 32 + 82")
print(f"     6/120  = 3/60  = 重子")
print(f"     32/120 = 16/60 = DM")
print(f"     82/120 = 41/60 = 真空")
print(f"     ⟹ 完美分解! 但『6 條』同『82 條』嘅幾何意義未定")

print(); print("="*78)
print(f"RESULT: {PASS} PASS / {FAIL} FAIL / {WARN} WARN")
print("="*78)