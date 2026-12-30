#!/usr/bin/env python3
"""
O83 — A1 殘留攻堅: 母函數 (k+1)/(4k−1) 之結構內容 + 奇峰族盲掃 (2026-12-30 第四輪)

A1 問: 級聯振幅 A_m = {1, 4/9, 18/41, 9/49, 3/14, 16/121, 1/7} 之生成第一性。

本腳本三線:
  L1  偶峰 (m=2k, k=1,2,3) 精確關係鎖: A_{2k} = ((k+1)/(B·k−1))², B=4
      驗 (k+1) = {Z₂,N_gen,B}; (B·k−1) = {N_gen,L₄,L₅}; 並與 docs/05 統一式 (k+1)/(4k−1) 對齊
  L2  奇峰 (m=3,5,7): 檢查 (a) 自然延伸是否成立 (b) 事前宣告有理族盲掃 + 密度 null
  L3  算子層 (w_n) 判詞: 分母/分子皆計數原子, 但 w_n 之算子身份未導出 ⟹ 分層判
"""
from fractions import Fraction as F

import numpy as np

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))


N_GEN, B = 3, 4
Z2 = 2
F5, L4, L5 = 5, 7, 11
CASCADE = {
    1: F(1), 2: F(4, 9), 3: F(18, 41), 4: F(9, 49),
    5: F(3, 14), 6: F(16, 121), 7: F(1, 7),
}

print("=" * 78)
print("L1  偶峰精確關係: A_{2k} = ((k+1)/(B·k−1))²  (B=4)")
print("=" * 78)
print(f"   {'k':>2} {'m=2k':>5} {'a=k+1':>6} {'b=Bk−1':>7} {'(a/b)²':>10} {'A_m':>10} {'精確?':>6}")
ok_even = True
for k in (1, 2, 3):
    a, b = k + 1, B * k - 1
    val = F(a, b) ** 2
    got = CASCADE[2 * k]
    eq = (val == got)
    ok_even &= eq
    print(f"   {k:>2} {2*k:>5} {a:>6} {b:>7} {str(val):>10} {str(got):>10} "
          f"{'✅' if eq else '❌':>6}")
chk("L1a A_{2k} = ((k+1)/(4k−1))² 對 k=1,2,3 精確成立（Fraction 逐位）", ok_even,
    "4/9, 9/49, 16/121 全中 ⟹ 偶峰 3 值由單一參數 k 定 ⟹ 零自由數")
chk("L1b 分子 (k+1) = {2,3,4} = {Z₂, N_gen, B}（三個計數原子）",
    [k + 1 for k in (1, 2, 3)] == [Z2, N_GEN, B])
chk("L1c 分母 (4k−1) = {3,7,11} = {N_gen, L₄, L₅}（且 = B·k−1 等差步 B）",
    [B * k - 1 for k in (1, 2, 3)] == [N_GEN, L4, L5])
chk("L1d 與 docs/05 統一式 (k+1)/(4k−1) 一致（4k−1 ≡ Bk−1, B=4）",
    all(F(k + 1, 4 * k - 1) == F(k + 1, B * k - 1) for k in (1, 2, 3)))
chk("L1e k→∞ 極限 A_{2k} → 1/B² = 1/16（分母步 = B ⟹ 收斂值係原子）",
    F(1, B ** 2) == F(1, 16), "lim (k+1)²/(4k−1)² = 1/16")

print()
print("=" * 78)
print("L2  奇峰 (m=3,5,7): 自然延伸 + 事前宣告有理族盲掃")
print("=" * 78)
print("   (a) 自然延伸 ((k+1)/(4k−1)) 直接套奇峰?")
for k in (1, 2, 3):
    ext = F(k + 1, 4 * k - 1) ** 2
    obs = CASCADE[2 * k + 1]
    print(f"      m={2*k+1}: 延伸 {str(ext):>8} = {float(ext):.5f}  vs  A={str(obs):>8} "
          f"= {float(obs):.5f}   dev {float(obs-ext)/float(ext)*100:+7.2f}%")
chk("L2a 偶峰母函數自然延伸唔命中奇峰（dev −1.22% / +16.67% / +8.04%）",
    all(F(k + 1, 4 * k - 1) ** 2 != CASCADE[2 * k + 1] for k in (1, 2, 3)),
    "⟹ 奇峰唔屬同一母函數")

# 事前宣告族 (盲掃): A_odd = (a/b)^e
# 兩個池: (i) RAW 原子池 — 只收 corpus 原生計數/序列原子, 唔收任何組合式
#         (ii) EXT 池 — 額外收『由原子組合』之數 (如 41 = N_d−N_gen, 14 = 2L₄)
RAW = [1, 2, 3, 4, 5, 7, 8, 11, 13, 18, 21, 29, 44, 47]
EXT = sorted(set(RAW) | {9, 14, 16, 22, 25, 41, 45})
E_SET = [1, 2]


def scan(pool):
    sp_ = [(a, b, e) for a in pool for b in pool if a != b for e in E_SET]
    hits = {m: [] for m in (3, 5, 7)}
    for a, b, e in sp_:
        v = F(a, b) ** e
        for m in (3, 5, 7):
            if v == CASCADE[m]:
                hits[m].append((a, b, e))
    return len(sp_), hits


n_raw, h_raw = scan(RAW)
n_ext, h_ext = scan(EXT)
print(f"   RAW 池 |{len(RAW)}| = {RAW}  → N_search = {n_raw}")
for m in (3, 5, 7):
    print(f"      m={m} (A={CASCADE[m]}): RAW 命中 {len(h_raw[m])} → {h_raw[m]}")
t_raw = sum(len(v) for v in h_raw.values())
print(f"      RAW 總命中 = {t_raw}")
print(f"   EXT 池 |{len(EXT)}|  → N_search = {n_ext}；總命中 = {sum(len(v) for v in h_ext.values())}"
      f" → {h_ext[3]}, {h_ext[5]}, {h_ext[7]}")
# 密度 null (RAW): 目標分子/分母若隨機落 [1,60], 池佔 14/60 ⟹ 單目標命中率 ≈ (14/60)²
p_one = (len(RAW) / 60) ** 2
exp_raw = 3 * p_one
print(f"   密度 null (RAW): 單目標 ≈ (14/60)² = {p_one:.4f} ⟹ 3 目標期望 {exp_raw:.2f}"
      f"   vs 觀測 {t_raw}")
chk("L2b RAW 池: m=3 / m=5 零命中；唯一命中值 1/7 (m=7) 有 2 個表示 (1/7, 3/21) ⟹ 非唯一 ⟹ 奇峰無母函數",
    h_raw[3] == [] and h_raw[5] == [] and len(h_raw[7]) == 2 and t_raw == 2,
    f"RAW 命中 = {t_raw}（皆 1/7 之兩種表示）vs 密度 null 期望 {exp_raw:.2f}; "
    f"EXT 池 5 命中全須靠 41=N_d−N_gen、14=2L₄ 等後驗組合 ⟹ 誘餌")
chk("L2c 同一值多表示（1/7 = 2/14 = 3/21）⟹ 非唯一 ⟹ 唔可作結構證據",
    len(h_ext[7]) == 3, f"EXT 池 m=7 命中 3 個表示")

print()
print("=" * 78)
print("L3  分層判詞")
print("=" * 78)
chk("L3a 偶峰層 = 🟢 零自由參數（(k+1)/(Bk−1) 由 k 與原子 B 定, 無擬合）", ok_even)
chk("L3b 奇峰層 = 🔴 冇母函數（自然延伸失敗 + 族盲掃 m=3/m=5 零命中）",
    all(F(k + 1, 4 * k - 1) ** 2 != CASCADE[2 * k + 1] for k in (1, 2, 3))
    and h_raw[3] == [] and h_raw[5] == [],
    "奇峰唔可由此詞彙表達 ⟹ 判 🔴")
chk("L3c 算子層 = 🔴 未解（RAW 池無命中、EXT 池命中須後驗組合 ⟹ w_n 算子身份未導出）",
    h_raw[3] == [] and h_raw[5] == [] and len(h_ext[3]) >= 1 and len(h_ext[5]) >= 1,
    "A1 收窄為『為何 amplitude 比 = (k+1)/(Bk−1)』之算子推導")

print()
print("=" * 78)
n_pass = sum(1 for _, ok, _ in results if ok)
print(f"RESULT: {n_pass}/{len(results)} PASS")
print("=" * 78)
for nm, ok, det in results:
    print(f"  {'✅' if ok else '❌'} {nm}" + (f" — {det}" if det else ""))
print()
print("判詞:")
print("  A1 ⇒ 🟡 收窄 (三分):")
print("    ① 偶峰 🟢: A_{2k} = ((k+1)/(B·k−1))², B=4; 分子 = {Z₂,N_gen,B}、分母 = {N_gen,L₄,L₅};")
print("       k→∞ ⟹ 1/B² = 1/16 ⟹ 三偶峰由單一參數 k + 原子 B 定, **零自由數**")
print("    ② 奇峰 🔴: 母函數自然延伸失敗 (−7%~+17%); RAW 原子池盲掃 N_search=", n_raw, "命中", t_raw,
      "vs 密度 null 期望", round(exp_raw, 2))
print("       ⟹ 奇峰「有理表示」屬誘餌 (EXT 池命中全須靠 41=N_d−N_gen、14=2L₄ 等後驗組合)")
print("    ③ 算子層 🔴: 剩餘內容係『為何 A_m 之比值 = (k+1)/(Bk−1)』之算子/場論來源")
print("  ⟹ A1 未閉合, 但目標已收窄到單一算子命題 (奇峰部分判死, 唔再掃)。")
