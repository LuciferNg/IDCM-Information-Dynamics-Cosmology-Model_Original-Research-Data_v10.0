#!/usr/bin/env python3
"""
O216 scripts/06_direction_review.py — 推導方向檢討之計算核實（2026-11-13）
================================================================================
核實四項結構事實（全 v10 自足，零外部 O import、零後繼版本內容）：

 A. γ_n = 4 sin²(nπ/88), n=1..44 嚴格單調 ⟹ 譜簡併度全 1 ⟹ 冇 3 重簡併態
 B. 鏈層對稱群 = 平移 Z₈₈ × 反射 Z₂，全 abelian ⟹ 88 個 1 維 irrep
    ⟹ 冇 3 維不可約表示（維度論證，比「3 ∤ 88」更本質）
 C. Δn_color = {0,12,28} mod 3 = {0,0,1} → 只有 2 個 mod-3 類（3 色需 3 類）
 D. 3 ∤ 88（幾何 Z₃ 扇區不存在）；π₁(C_88) = ℤ 之 mod-3 winding 可定義，
    但 winding 係單一整數標籤，非 3 態多重集

用法：/usr/bin/python3 scripts/06_direction_review.py
"""
import sys
import mpmath as mp

mp.mp.dps = 40
PASS, FAIL = [], []


def ck(name, ok, detail=""):
    (PASS if ok else FAIL).append(name)
    print(f"  {'✅' if ok else '❌'} {name}" + (f"  ({detail})" if detail else ""))


def note(name, detail=""):
    print(f"  📝 {name}" + (f"  ({detail})" if detail else ""))


print("=" * 84)
print("A — K_chain 譜 γ_n = 4sin²(nπ/88), n=1..44：嚴格單調 ⟹ 簡併度 1")
print("=" * 84)
gam = [4 * mp.sin(mp.mpf(n) * mp.pi / 88) ** 2 for n in range(1, 45)]
mono = all(gam[i] < gam[i + 1] for i in range(len(gam) - 1))
ck("44 個 γ_n 嚴格遞增", mono, f"γ_1={mp.nstr(gam[0],8)}, γ_44={mp.nstr(gam[-1],8)}")
# 簡併度分佈（四捨五入到 30 位後計重數）
keys = [mp.nstr(g, 30) for g in gam]
from collections import Counter
cnt = Counter(keys)
maxdeg = max(cnt.values())
ck("最大簡併度 = 1（無任何三重態）", maxdeg == 1, f"max mult = {maxdeg}, distinct = {len(cnt)}/44")
ck("冇 3 重簡併（色 triplet 不能是譜簡併）", all(v < 3 for v in cnt.values()))

print()
print("=" * 84)
print("B — 鏈層對稱群 abelian ⟹ irrep 全 1 維（維度論證）")
print("=" * 84)
# 平移群 Z_88 階 88 = 2^3·11；反射 Z_2。直積 abelian。
N = 88
fac = []
m = N
d = 2
while d * d <= m:
    while m % d == 0:
        fac.append(d)
        m //= d
    d += 1
if m > 1:
    fac.append(m)
ck("88 = 2³·11（因數分解）", fac == [2, 2, 2, 11], str(fac))
ck("Z₈₈ 冇 Z₃ 子群（3 ∤ 88）", 88 % 3 != 0)
# abelian 群之 irrep 數 = |G|，全部 1 維（結構定理）
note("Z₈₈ 有 88 個 1 維 irrep（abelian 結構定理）", "|G|=88")
note("Z₂ 有 2 個 1 維 irrep（abelian）")
note("直積 Z₈₈×Z₂ 全 irrep 1 維 ⟹ 冇 3 維不可約表示", "abelian ⟹ all irreps dim 1")
note("⟹ 鏈層冇可承載 SU(3) triplet 的 3 維 sector", "dimension argument")

print()
print("=" * 84)
print("C — Δn_color = {0,12,28} mod 3 只有 2 類")
print("=" * 84)
dn = [0, 12, 28]
mods = [x % 3 for x in dn]
ck("Δn 三值 mod 3", len(dn) == 3, f"{dn} → {mods}")
ck("mod-3 類數 = 2（不足 3 色）", len(set(mods)) == 2, f"distinct mod classes = {sorted(set(mods))}")
ck("12 ≡ 0 (mod 3)、28 ≡ 1 (mod 3)、0 ≡ 0", mods == [0, 0, 1])

print()
print("=" * 84)
print("D — 拓撲 winding：π₁(C_88)=ℤ 但 winding 非 3 態標籤")
print("=" * 84)
note("C_88 無 3-cycle ⟹ 冇 Z₃ 幾何扇區", "cycle graph, girth 88")
note("π₁(C_88) = ℤ（winding number ∈ ℤ）", "mod-3 reduction 存在但係單一整數標籤")
note("winding 不能產生 3 個 distinct 色態", "單一 ℤ→ℤ₃ 標籤 ≠ 三重態多重集")

print()
print("=" * 84)
print("結論")
print("=" * 84)
print("""
  鏈層「3 態」來源三支全封死：
    (i)  對稱扇區 — Z₈₈×Z₂ abelian ⟹ 全 1 維 irrep ⟹ 冇 3 維不可約表示
    (ii) 譜簡併   — γ_n 嚴格單調（44/44 distinct）⟹ 簡併度 1 ⟹ 冇三重態
    (iii) index 差 — Δn={0,12,28} 密度 🔴、6 候選 fail、mod-3 只 2 類
  拓撲 winding 支：π₁=ℤ 存在，但 winding 係單一整數，非 3 態標籤。
  ⟹ 色荷必然來自 K_tree 分支因子 B=4（嵌入層 SU(4)→SU(3)×U(1)），
     非鏈層譜量 — 與 docs/03 no-go 一致，但「維度論證」版本更本質。
""")

print(f"PASS {len(PASS)} / FAIL {len(FAIL)}")
sys.exit(0 if not FAIL else 1)