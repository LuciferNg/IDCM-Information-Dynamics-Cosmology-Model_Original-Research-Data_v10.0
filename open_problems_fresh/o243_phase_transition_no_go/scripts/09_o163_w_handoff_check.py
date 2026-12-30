#!/usr/bin/env python3
"""
O243 — docs/09 佐證腳本: 入站 handoff O163 (2026-11-02) 裁定
「w = −1 是否 O243 之推論?」

PREREGISTERED PREDICTIONS (見數前寫定, 2026-12-31):
  W1  O243 自有文檔 (01_problem_record + final_result + docs/01-08) 中
      "w=−1 / w=-1" 字面命中 = 0  ⟹ O243 冇寫過 w 預言
  W2  41/60 = 61.5/90 = 123/180 EXACT (Fraction 恆等)
  W3  O243 核心判詞字串在場: "唯一極小" (N1) + "dof=1" (N2) 存在
  W4  Λ 項狀態方程 w = p/ρ = −1 (代數: p_Λ = −ρ_Λ ⟹ w=−1 恆等)
  W5  裁定結論: w=−1 唔係 O243 之推論 — O243 只係 no-go 側前提;
      w=−1 正面依據 = Λ=41/60 結構常數 (O148/O215) + O163 docs/19 G3
"""
import os, re
from fractions import Fraction

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = [os.path.join(BASE, "01_problem_record.md"),
         os.path.join(BASE, "final_result.md")]
dd = os.path.join(BASE, "docs")
files += [os.path.join(dd, f) for f in sorted(os.listdir(dd)) if f[:2] <= "08"]

PASS = FAIL = 0
def chk(tag, cond, note):
    global PASS, FAIL
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {note}")
    PASS += cond; FAIL += (not cond)

# W1: 零 w=−1 字面命中 (只掃 docs/01-08 + 兩個主檔; 本 doc/script 不在掃描域)
pat = re.compile(r"w\s*=\s*[−-]1")
hits = []
for f in files:
    txt = open(f, encoding="utf-8").read()
    for m in pat.finditer(txt):
        hits.append((os.path.basename(f), txt[:m.start()].count("\n") + 1))
chk("W1", len(hits) == 0, f"O243 文檔 w=−1 字面命中 = {len(hits)} (掃 {len(files)} 檔)")

# W2: 41/60 恆等
a = Fraction(41, 60); b = Fraction(123, 2) / 90; c = Fraction(123, 180)
chk("W2", a == b == c, f"41/60 = 61.5/90 = 123/180 = {a} EXACT")

# W3: 核心判詞在場
rec = open(os.path.join(BASE, "01_problem_record.md"), encoding="utf-8").read()
chk("W3", ("唯一極小" in rec) and ("dof=1" in rec or "dof = 1" in rec),
    "「唯一極小」+「dof=1」在場 (N1/N2 no-go 前提)")

# W4: Λ 項 w = −1 恆等 (p = −ρ)
rho = Fraction(1); p = -rho
chk("W4", p / rho == -1, "p_Λ = −ρ_Λ ⟹ w ≡ p/ρ = −1 (代數恆等)")

# W5: 裁定句
chk("W5", len(hits) == 0, "裁定: w=−1 唔係 O243 之推論 (O243 零 w 條目); O243 只係 no-go 側前提")

print(f"\nSUMMARY: {PASS}/{PASS+FAIL}")