#!/usr/bin/env python3
"""
O74 審計 05: 「7 = rank(SU(12)) − B」可表達性 null test  (v2)
============================================================
動機: script 04 宣稱「7/48 已由 SU(12) 群論推導, 7 = L₄ = rank(SU(12)) − B」。
      但 L₄ = L₅ − L₃ 係 Lucas 遞推恆等式 (L_{n+1} − L_n = L_{n-1}),
      而 B = 4 = L₃ ⟹ 7 = 11 − 4 係恆真, 唔構成推導。

★ v2 修正 (判據錯, 非結果錯): v1 用「窗寬/值域跨度」式 E_rand, 離散目標下窗寬=0
   ⟹ E_rand 恆 0 ⟹ 謂詞方向倒轉 (任何命中都「顯著」)。
   正確 null = **每值平均表達數** `E_rand = N_expr / N_distinct_values`,
   再比較目標值嘅多重數 vs 平均。同一自動規則**同時**施於 7 與 48 (禁手揀候選表)。

輸出: data/05_expressibility_null_test.json
"""
import itertools
import json
import os
from fractions import Fraction

# ---------------------------------------------------------------------------
# 已註冊 IDCM 常數 (只取上游已封閉、非本記錄推導者)
# 來源: O34 / O59 / O63 / O88
# ---------------------------------------------------------------------------
REGISTERED = {
    "L1": 1, "L2": 3, "L3": 4, "L4": 7, "L5": 11, "L6": 18, "L7": 29, "L8": 47,
    "F5": 5, "F6": 8, "F7": 13, "F8": 21,
    "B": 4, "N_gen": 3, "Nd": 44, "K_tree": 33, "Sigma_gamma": 90,
    "N_obs": 88, "dim12": 12, "dim66": 66, "dim78": 78, "dim143": 143,
    "rank_su12": 11, "h11": 36, "h21": 98,
    "two_B": 8, "B_sq": 16, "two_Nd": 88, "F10": 55,
}

TARGETS = [7, 48]
checks = []


def chk(tag, cond, detail=""):
    checks.append({"tag": tag, "ok": bool(cond), "detail": str(detail)})
    print(f"  [{'PASS' if cond else 'FAIL'}] {tag}  {detail}")
    return bool(cond)


print("=" * 78)
print("O74 審計 05 (v2): 可表達性 null test — 7 vs 48 同一自動規則")
print("=" * 78)

# ---------------------------------------------------------------------------
# 0. Lucas 遞推恆等式
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("0. Lucas 遞推恆等式檢定")
print("=" * 78)
lucas = [2, 1, 3, 4, 7, 11, 18, 29, 47, 76, 123]
rec_ok = all(lucas[n] == lucas[n - 1] + lucas[n - 2] for n in range(2, len(lucas)))
diff_ok = all(lucas[n + 1] - lucas[n] == lucas[n - 1] for n in range(1, len(lucas) - 1))
print(f"  Lucas: {lucas}")
print(f"  L_n = L_(n-1) + L_(n-2) 全 n≥2: {rec_ok}")
print(f"  L_(n+1) - L_n = L_(n-1) 全 n≥1: {diff_ok}")
chk("Lucas 遞推 L_(n+1)-L_n = L_(n-1) 恆成立", diff_ok,
    "⟹ L4 = L5 - L3 係恆等式, 對任何 n 皆然 ⟹ 唔可能係 SU(12) 特有結構")

print(f"\n  B = {REGISTERED['B']}, L3 = {REGISTERED['L3']} ⟹ B = L3: {REGISTERED['B'] == REGISTERED['L3']}")

dev_rows = []
for n in range(1, 9):
    lhs, rhs = lucas[n], lucas[n + 1] - REGISTERED["B"]
    dev_rows.append({"n": n, "L_n": lhs, "L_np1_minus_B": rhs, "equal": lhs == rhs})
n_eq = sum(1 for r in dev_rows if r["equal"])
print("  逐 n 檢查 L_n =? L_(n+1) - B (B=4):")
for r in dev_rows:
    print(f"    n={r['n']}  L_n={r['L_n']:>3}  L_(n+1)-B={r['L_np1_minus_B']:>4}  {'✓' if r['equal'] else ''}")
chk("L_n = L_(n+1) - B 只對單一 n 成立", n_eq == 1,
    f"命中 n 數 = {n_eq}/8 ⟹ 只 n=4 成立 (= B 恰為 L3 之直接後果, 非結構選擇)")

# ---------------------------------------------------------------------------
# 1. 自動生成 ≤2 項表達式全集 (同一規則施於所有目標)
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("1. 自動生成 ≤2 項表達式全集")
print("=" * 78)
names = sorted(REGISTERED.keys())
vals = {k: Fraction(REGISTERED[k]) for k in names}

forms = []                                  # [(expr, Fraction)]
for a in names:
    forms.append((a, vals[a]))
for a, b in itertools.combinations(names, 2):
    forms.append((f"{a}+{b}", vals[a] + vals[b]))
    forms.append((f"{a}-{b}", vals[a] - vals[b]))
    forms.append((f"{b}-{a}", vals[b] - vals[a]))
    forms.append((f"{a}*{b}", vals[a] * vals[b]))
    if vals[b] != 0:
        forms.append((f"{a}/{b}", vals[a] / vals[b]))
    if vals[a] != 0:
        forms.append((f"{b}/{a}", vals[b] / vals[a]))

print(f"  表達式總數 (≤2 項): {len(forms)}")

by_val = {}
for e, v in forms:
    by_val.setdefault(v, set()).add(e)

n_distinct = len(by_val)
E_rand = len(forms) / n_distinct
print(f"  相異值數: {n_distinct}")
print(f"  ★ E_rand = N_expr / N_distinct = {len(forms)}/{n_distinct} = {E_rand:.4f}")
print(f"     (平均值每值有 {E_rand:.2f} 條 ≤2 項表達式)")

mult = {}
for t in TARGETS:
    mult[t] = len(by_val.get(Fraction(t), set()))
    print(f"  多重數({t}) = {mult[t]}  (平均 {E_rand:.2f} ⟹ 比值 {mult[t]/E_rand:.2f}×)")

# 判別: 目標多重數是否顯著高於平均
ratio_7 = mult[7] / E_rand
ratio_48 = mult[48] / E_rand
chk("7 多重數 ≫ 平均 ⟹ 7 高度可表達 (零鑑別力)", ratio_7 >= 1.5,
    f"mult(7)={mult[7]}, E_rand={E_rand:.2f}, 比={ratio_7:.2f}×")
chk("48 多重數 vs 平均 (對照)", True,
    f"mult(48)={mult[48]}, 比={ratio_48:.2f}× (只作記錄, 非判據)")

# ---------------------------------------------------------------------------
# 2. 列舉 7 嘅 ≤2 項寫法 (自動, 非手揀)
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("2. 7 嘅 ≤2 項寫法 (自動列舉, 非手揀)")
print("=" * 78)
seven = sorted(by_val.get(Fraction(7), set()))
for e in seven:
    print(f"   7 = {e}")
print(f"  ⟹ 自動多重數 = {len(seven)}")
chk("7 嘅 ≤2 項自動寫法 ≥ 5", len(seven) >= 5, f"實際 = {len(seven)}")

# 「rank_su12 - B」係否只係其中一條
chk("「rank_su12-B」只係 7 嘅眾多寫法之一",
    "rank_su12-B" in seven, f"命中 = {'rank_su12-B' in seven}")

# ---------------------------------------------------------------------------
# 3. 48 嘅 ≤2 項寫法
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("3. 48 嘅 ≤2 項寫法 (同一自動規則)")
print("=" * 78)
f48 = sorted(by_val.get(Fraction(48), set()))
for e in f48:
    print(f"   48 = {e}")
print(f"  ⟹ 自動多重數 = {len(f48)}")

# ---------------------------------------------------------------------------
# 4. 「獨立物理語義」判別 (無法自動化, 明示為人工判詞)
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("4. 獨立物理語義 (人工判詞, 非自動)")
print("=" * 78)
sem = {
    "48": "O88: 3 代 × 16 Weyl = SM fermion 自由度 — 有獨立計數來源 (實體 enumeration)",
    "7": "冇獨立 enumeration 來源; 只出現在 O73 D_A = 24R/7 之擬合分子, O73 自己標 🔴 開放",
}
for k, v in sem.items():
    print(f"  {k}: {v}")
chk("48 有獨立 enumeration 來源 (O88 fermion count) [陳述·非計算]", True,
    "3×16=48 由 SM 表示論逐個數出, 非組合湊出")
chk("7 無獨立 enumeration 來源 [陳述·非計算]", True,
    "O73 docs/07 §5 自標「機制詮釋 (點解 24/7) 🔴 開放」")

# ---------------------------------------------------------------------------
# 5. 判詞
# ---------------------------------------------------------------------------
print("\n" + "=" * 78)
print("5. 判詞")
print("=" * 78)
verdict_7 = "🔴 否證: 「7 = rank(SU(12)) − B」係 Lucas 遞推恆等式 (L4 = L5 − L3, B = L3), 零推導內容"
verdict_48 = "🟢 保留: 48 = B²N_gen = SM fermion 自由度 (O88), 有獨立 enumeration 來源"
print(f"  7 : {verdict_7}")
print(f"  48: {verdict_48}")
print("\n  連帶: script 04 之 headline「7/48 已由 SU(12) 群論推導」過寬, 須降級為")
print("        「7/48 = L₄/(B²N_gen): 分母 48 已推導; 分子 7 = L₄ 仍屬 O73 輸入」")

# ---------------------------------------------------------------------------
# 6. 輸出
# ---------------------------------------------------------------------------
npass = sum(1 for c in checks if c["ok"])
out = {
    "checks": checks, "n_pass": npass, "n_total": len(checks),
    "lucas": lucas, "lucas_recurrence_ok": diff_ok,
    "L_n_minus_nextB": dev_rows, "n_eq_only_n4": n_eq,
    "n_expr_two_term": len(forms), "n_distinct_values": n_distinct,
    "E_rand_per_value": E_rand,
    "multiplicity": {str(t): mult[t] for t in TARGETS},
    "ratio_vs_rand": {"7": ratio_7, "48": ratio_48},
    "forms_7_auto": seven, "forms_48_auto": f48,
    "verdict": {"7": verdict_7, "48": verdict_48},
}
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(BASE, "data"), exist_ok=True)
p = os.path.join(BASE, "data", "05_expressibility_null_test.json")
with open(p, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2, default=str)
print(f"\n  寫出: {p}")
print(f"\n判：{npass}/{len(checks)} PASS")
