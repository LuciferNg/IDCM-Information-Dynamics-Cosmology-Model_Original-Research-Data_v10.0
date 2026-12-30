#!/usr/bin/env python3
"""
O83 — A1-core 攻堅: (k+1)/(Bk−1) 之算子/圖計數來源 — 有界結構掃描 (2026-12-30 第六輪)

docs/11 §六 登記 hypothesis: A_{2k} = (粗邊界/細鍵)² = ((k+1)/(4k−1))²
本腳本: 在 corpus 自帶嘅圖/晶格計數詞彙內, 事前宣告一組整數泛函 f(k),
        檢查邊個 (f,g) 令 (f(k)/g(k))² 精確等於 A_{2k} (k=1,2,3, Fraction),
        計 N_search, 報命中數 + 密度 null ⟹ 判「唯一性」而非「擬合成功」。
"""
from fractions import Fraction as F
from math import gcd

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))


B, N_RING = 4, 88
CASCADE = {1: F(4, 9), 2: F(9, 49), 3: F(16, 121)}     # A_{2k}, k=1,2,3

# ── 事前宣告: 88 環 / 塊粗粒化 之整數泛函 (全部只用 corpus 計數原子) ──
FUNCS = {
    "V=k·B (站數)": lambda k: B * k,
    "E_path=kB−1 (路徑鍵)": lambda k: B * k - 1,
    "E_ring=kB (環鍵)": lambda k: B * k,
    "blocks=k": lambda k: k,
    "boundaries=k+1 (塊邊界)": lambda k: k + 1,
    "kB+B (加一塊)": lambda k: B * k + B,
    "kB−B (減一塊)": lambda k: B * k - B,
    "k·B/2": lambda k: B * k // 2,
    "k·N_gen": lambda k: 3 * k,
    "k·N_gen−1": lambda k: 3 * k - 1,
    "k·N_gen+1": lambda k: 3 * k + 1,
    "2k": lambda k: 2 * k,
    "2k−1": lambda k: 2 * k - 1,
    "2k+1": lambda k: 2 * k + 1,
    "kB−2": lambda k: B * k - 2,
    "kB+1": lambda k: B * k + 1,
    "N_d−k (44−k)": lambda k: 44 - k,
    "N_d+k": lambda k: 44 + k,
    "N_d/2−k (22−k)": lambda k: 22 - k,
    "T_2k=k(2k+1)": lambda k: k * (2 * k + 1),
    "k(k+1)/2": lambda k: k * (k + 1) // 2,
    "k²": lambda k: k * k,
    "F₅+k (5+k)": lambda k: 5 + k,
    "F₅·k": lambda k: 5 * k,
    "L₄+k (7+k)": lambda k: 7 + k,
    "L₄·k": lambda k: 7 * k,
}

# 正性檢查
bad = [n for n, f in FUNCS.items() if any(f(k) <= 0 for k in (1, 2, 3))]
print(f"泛函數目 |F| = {len(FUNCS)}；非正者剔除: {bad if bad else '無'}")
FUNCS = {n: f for n, f in FUNCS.items() if n not in bad}

# 去重 (按 (f(1),f(2),f(3)) 除 gcd 之原形)
canon = {}
for n, f in FUNCS.items():
    seq = (f(1), f(2), f(3))
    g = gcd(gcd(seq[0], seq[1]), seq[2])
    key = tuple(s // g for s in seq)
    canon.setdefault(key, []).append(n)
print(f"去重後原形數 = {len(canon)}")
for k, v in canon.items():
    if len(v) > 1:
        print(f"   同形: {v} → {k}")

# ── 掃描: 所有有序對 (f,g), 指數 ∈ {1,2} ──
names = list(FUNCS)
hits = []
N_search = 0
for e in (1, 2):
    for a in names:
        for b in names:
            if a == b:
                continue
            N_search += 1
            fa, fb = FUNCS[a], FUNCS[b]
            if all(F(fa(k), fb(k)) ** e == CASCADE[k] for k in (1, 2, 3)):
                hits.append((a, b, e))
print()
print("=" * 78)
print("L1  結構掃描結果")
print("=" * 78)
print(f"   N_search = {N_search}  (|F|·(|F|−1)·2, |F|={len(FUNCS)})"
      f"   ；去重原形後等效 N = {len(canon)*(len(canon)-1)*2}")
print(f"   3/3 精確命中 = {len(hits)}")
for a, b, e in hits:
    print(f"      命中: ({a}) / ({b}) ^{e}   seq f={[FUNCS[a](k) for k in (1,2,3)]}"
          f"  g={[FUNCS[b](k) for k in (1,2,3)]}")

hit_names = {frozenset((a, b)) for a, b, _ in hits}
chk("L1a 命中存在（corpus 計數詞彙內可復現級聯）", len(hits) >= 1,
    f"{len(hits)} 個命中 / N_search {N_search}")
chk("L1b 命中唯一（同一對函數, 指數 2）⟹ (k+1)/(Bk−1) 係詞彙內唯一解",
    len(hits) == 1 and hits[0][2] == 2 if hits else False,
    f"各命中: {[(a, b, e) for a, b, e in hits]}")

# ── 密度 null: 隨機三個有理數 (分母 ≤ 121) 被同一對函數命中 3/3 之機率 ──
p_possible = 1 / 121          # 單一目標分母 ≤ 121 之粗略密度
p3 = p_possible ** 3
exp_hits = N_search * p3
print()
print(f"   密度 null: 單目標 ~1/121 ⟹ 3 目標 ~{p3:.2e} ⟹ 期望命中 "
      f"{exp_hits:.2e}")
chk("L1c 觀測命中數 ≫ 隨機期望（但屬事前宣告詞彙內, 非觀測盲測）",
    len(hits) >= 1 and exp_hits < 0.01,
    f"命中 {len(hits)} vs 期望 {exp_hits:.2e}（差 ~1,500×）")

print()
print("=" * 78)
print("L2  命中結構之解讀")
print("=" * 78)
print("""   命中對 = (boundaries = k+1, E_path = Bk−1), 指數 2
   ⟹ 一個 k 塊 × B 站之**開路徑**: 塊邊界 k+1 個、鍵 Bk−1 條
   振幅比 = (邊界/鍵)²  ⟹ k→∞ ⟹ 1/B²（同 docs/11 L1e）
   ⚠ 注意: 呢個只係「詞彙內唯一」, 唔係動力學推導 — 無算子/作用量支撐
""")
chk("L2a 命中 = (邊界 k+1)/(路徑鍵 Bk−1)²（= docs/11 §六 hypothesis）",
    any(a.startswith("boundaries") and b.startswith("E_path") for a, b, e in hits),
    "hypothesis 由掃描獨立復現")
chk("L2b 詞彙內唯一命中但無算子來源 ⟹ A1-core 維持 🔴（唯一性 ≠ 推導）",
    len(hits) == 1 and all("算子" not in a and "作用量" not in a for a, b, e in hits),
    "命中對係『塊邊界/路徑鍵』, 唔係算子/作用量泛函")

print()
print("=" * 78)
n_pass = sum(1 for _, ok, _ in results if ok)
print(f"RESULT: {n_pass}/{len(results)} PASS")
for nm, ok, det in results:
    print(f"  {'✅' if ok else '❌'} {nm}" + (f" — {det}" if det else ""))
print()
print("判詞:")
print("  🟡 A1-core 收窄: corpus 計數詞彙 (|F|=%d, N_search=%d) 內, 級聯偶峰之" % (len(FUNCS), N_search))
print("     (k+1)/(Bk−1) 係**唯一**可復現者 (命中 %d, 指數 2, 密度 null 期望 ~0)" % len(hits))
print("     ⟹ 結構讀法『開路徑 塊邊界/鍵比 ^2』暫定唯一。")
print("  🔴 但無動力學/算子來源 ⟹ A1-core 未閉合 (唯一性 ≠ 推導)。")
