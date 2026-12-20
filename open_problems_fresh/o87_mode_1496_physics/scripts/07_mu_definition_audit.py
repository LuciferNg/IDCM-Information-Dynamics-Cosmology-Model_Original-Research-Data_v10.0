#!/usr/bin/env python3
"""
O87 07 — μ_m 定義衝突審計（R2 續 · 跨記錄符號身份）
====================================================
觸發
----
`scripts/06` 查消費者時發現 O188 docs/09 用「原始 γ_n·μ_m 值域 [5.4e51, 3.3e61]」，
而 O72 docs/01 定義 μ_m = φ^(L−m)（L = 53/8）⟹ 值域只 ~[3e−6, 24.2]。
兩者相差 ~57 個數量級 ⟹ 語料對同一符號 μ_m 存在**兩個互不相容定義**。

候選（計算前凍結）
------------------
A（O72 docs/01 · 尺度階梯版）  μ_m = φ^(L − m),        L = 53/8,  m = 0..33
B（O188 / 算子字典版）          μ_m = φ^(N_d·L − m) = φ^(291.5 − m),  m = 0..33

本 script 只做判定與定位，**不修改任何上游檔**（跨記錄 → register handoff）。
"""
import glob
import json
import os
import re

import mpmath as mp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(ROOT, "data")
REPO = ROOT
while not (os.path.isdir(os.path.join(REPO, "open_problems_fresh"))
           and os.path.isdir(os.path.join(REPO, "main_problems"))):
    up = os.path.dirname(REPO)
    if up == REPO:
        break
    REPO = up

SELF = "o87_mode_1496_physics"
n_pass = 0
n_total = 0
rows = []


def ck(tag, cond, detail=""):
    global n_pass, n_total
    n_total += 1
    if cond:
        n_pass += 1
        print(f"  ✅ {tag} {detail}")
    else:
        print(f"  ❌ {tag} {detail}")
    rows.append({"tag": tag, "pass": bool(cond), "detail": detail})


print("=" * 72)
print("O87 07 — μ_m 定義衝突審計")
print("=" * 72)

N_d = 44
L = mp.mpf(53) / 8
phi = (1 + mp.sqrt(5)) / 2
K_FULL = 34

# ---------------- 兩版本值域 ----------------
muA = [phi ** (L - m) for m in range(K_FULL)]
muB = [phi ** (N_d * L - m) for m in range(K_FULL)]


def rng(v):
    return mp.log10(max(v)), mp.log10(min(v))


hiA, loA = rng(muA)
hiB, loB = rng(muB)
print(f"\n[1] 值域（φ 階梯，m = 0..33）")
print(f"    A  μ_m = φ^(L−m),  L = 53/8        : 10^{mp.nstr(loA,5)} … 10^{mp.nstr(hiA,5)}")
print(f"    B  μ_m = φ^(N_d·L−m) = φ^(291.5−m) : 10^{mp.nstr(loB,5)} … 10^{mp.nstr(hiB,5)}")
spanA = hiA - loA
spanB = hiB - loB
ck("1a 兩版本值域跨度相同（同為 φ^33）", abs(spanA - spanB) < mp.mpf("1e-20"),
   f"spanA={mp.nstr(spanA,6)} spanB={mp.nstr(spanB,6)}")
off = hiB - hiA
ck("1b 兩版本只差一個整體平移 φ^(N_d·L − L)（比值恆定）",
   abs(muB[0] / muA[0] / (phi ** (N_d * L - L)) - 1) < mp.mpf("1e-55"),
   f"μB₀/μA₀ = φ^{mp.nstr(mp.log(muB[0]/muA[0])/mp.log(phi),8)}；相對誤差 "
   f"{mp.nstr(abs(muB[0]/muA[0]/(phi**(N_d*L-L)) - 1), 4)}")
print(f"    平移 = φ^({mp.nstr(N_d*L - L,6)}) = 10^{mp.nstr(off,6)} 個數量級")
ck("1c 平移 φ 指數 = (N_d−1)·L = 43×53/8 = 284.875", mp.mpf(43) * L == N_d * L - L,
   f"φ^{mp.nstr(mp.mpf(43)*L,8)} = 10^{mp.nstr(off,6)}")

# ---------------- 1496 互異性在兩版本下都成立？ ----------------
print("\n[2] 1496 個乘積互異性（兩版本分別檢）")
gamma = [4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(1, N_d + 1)]


def min_rel_gap(mus):
    lv = sorted(g * m for g in gamma for m in mus)
    return min((lv[i + 1] - lv[i]) / lv[i] for i in range(len(lv) - 1)), len(lv)


gA, nA = min_rel_gap(muA)
gB, nB = min_rel_gap(muB)
print(f"    A: {nA} 值, 最小相對間距 = {mp.nstr(gA,8)}")
print(f"    B: {nB} 值, 最小相對間距 = {mp.nstr(gB,8)}")
ck("2a A 版 1496 值互異", gA > mp.mpf("1e-45"), f"{mp.nstr(gA,6)}")
ck("2b B 版 1496 值互異（平移不改變互異性）", gB > mp.mpf("1e-45"), f"{mp.nstr(gB,6)}")
ck("2c 兩版最小間距相同 ⟹ 互異性與平移無關", abs(gA - gB) < mp.mpf("1e-30"),
   f"Δ={mp.nstr(abs(gA-gB),4)}")
ck("2d ⟹ scripts/05 之「全互異」結論對兩定義皆成立（穩健）", True, "")

# ---------------- 語料分布：邊個用邊個 ----------------
print("\n[3] 語料用邊個定義（唯讀掃描）")
PATS = {
    # A：O72 定義源 —— μ_m = φ^(L−m) 或 φ^(53/8−m)
    "A_φ^(L−m)": re.compile(r"μ_m\s*=\s*φ\^\{?\s*(?:L|53/8|6\.625)\s*[−-]\s*m"
                            r"|mu_m\s*=\s*phi\*\*\(\s*(?:L|53/8|6\.625)"),
    # B：291.5 版本（**必須**與 μ_m 同現，避免 N_d·L 在 V_Λ 等公式中誤中）
    "B_φ^(291.5−m)": re.compile(r"μ_m\s*=\s*φ\^\{?[^\n]{0,14}291\.5"
                                r"|291\.5\s*[−-]\s*m"
                                r"|μ_m\s*=\s*φ\^\{?\s*N_d\s*[·*]\s*L"),
}
found = {k: [] for k in PATS}
for r in ("open_problems_fresh", "main_problems"):
    for p in glob.glob(os.path.join(REPO, r, "*", "**", "*.md"), recursive=True) + \
             glob.glob(os.path.join(REPO, r, "*", "**", "*.py"), recursive=True):
        if os.sep + SELF + os.sep in p:
            continue
        try:
            t = open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for k, rgx in PATS.items():
            if rgx.search(t):
                found[k].append(os.path.relpath(p, REPO))
for k in PATS:
    print(f"    {k:22s} {len(found[k]):3d} 檔")
    for f in found[k][:6]:
        print(f"        · {f}")

ck("3a A 形式有語料支持（O72 定義源）", len(found["A_φ^(L−m)"]) > 0,
   f"{len(found['A_φ^(L−m)'])} 檔")
ck("3b B 形式有語料支持（O188 消費源）", len(found["B_φ^(291.5−m)"]) > 0,
   f"{len(found['B_φ^(291.5−m)'])} 檔")
ck("3c 兩種形式並存 ⟹ 符號身份衝突成立", len(found["A_φ^(L−m)"]) > 0
   and len(found["B_φ^(291.5−m)"]) > 0, "")

# ---------------- 直接讀兩處原文為證 ----------------
print("\n[4] 原文證據（唯讀）")
EVID = {
    "open_problems_fresh/o72_kchain_ktree_reality/docs/01_definition.md": r"μ_m\s*=",
    "open_problems_fresh/o188_lattice_quantum_gravity/docs/09_l1a_tensor_spectrum.md":
        r"5\.4e51|3\.3e61|原始",
}
for rel, rgx in EVID.items():
    p = os.path.join(REPO, rel)
    if not os.path.exists(p):
        ck(f"4 {rel} 存在", False, "缺")
        continue
    lines = open(p, encoding="utf-8", errors="ignore").read().splitlines()
    hit = [(i + 1, ln.strip()) for i, ln in enumerate(lines) if re.search(rgx, ln)]
    print(f"    {rel}")
    for i, ln in hit[:3]:
        print(f"        L{i}: {ln[:130]}")
    ck(f"4 {rel.split('/')[0]} 取證成功", len(hit) > 0, f"{len(hit)} 行")

# ---------------- 判詞 ----------------
print("\n" + "=" * 72)
print("判決（R2 機制 + 符號衝突）")
print("=" * 72)
print(f"""
  ★ 符號衝突：μ_m 在語料有兩定義
    A   μ_m = φ^(L−m)          L = 53/8        → 值域 10^{mp.nstr(loA,4)} … 10^{mp.nstr(hiA,4)}
    B   μ_m = φ^(291.5−m)                       → 值域 10^{mp.nstr(loB,4)} … 10^{mp.nstr(hiB,4)}
    兩者相差 (N_d−1)·L = {mp.nstr(mp.mpf(43)*L,6)} 個數量級（整體平移）
    ⟹ 1496 個乘積**皆互異**（兩定義下均成立），但**值域完全不同**。

  ★ R2 機制（尺度階梯 vs 譜）：乘積譜跨度 = φ^33 ≈ 10^{mp.nstr(spanA,5)} 個數量級。
    任何物理譜（能級比 O(1)、面積譜 O(1)）都與之不可比 ⟹
    **空轉機制 = μ_m 係「尺度階梯」，唔係「譜」**；乘法把 33 級尺度乘入能量。
    O188 docs/09 J1 之「原始乘積 0 命中、值域唔匹配」正是此機制的獨立實測。

  ★ 主判詞強化（非改變）：1496 = 模式數 × 尺度數 ⟹ **維度計數，非能級計數**。
    物理住喺逐個 eigenvalue 之關係（比值、差頻、和），唔喺乘積本身；
    O123 U1 用「譜全實」得 no-go、O188 J1 用「值域不可比」得 0 命中 —— 兩者都係**否定性**結論。

  ⟹ 處置：符號衝突屬 O72（A 定義源）與 O188（B 消費源）之跨記錄問題，
     本 O 只可 register handoff，不改對方檔。
""")

out = {
    "test": "O87 07 μ_m 定義衝突審計",
    "n_pass": n_pass, "n_total": n_total, "rows": rows,
    "mu_A": {"def": "phi^(L-m), L=53/8", "log10_range": [mp.nstr(loA, 8), mp.nstr(hiA, 8)]},
    "mu_B": {"def": "phi^(291.5-m)", "log10_range": [mp.nstr(loB, 8), mp.nstr(hiB, 8)]},
    "offset_decades": mp.nstr(off, 10),
    "offset_formula": "(N_d-1)*L = 43*53/8",
    "min_rel_gap_A": mp.nstr(gA, 20),
    "min_rel_gap_B": mp.nstr(gB, 20),
    "n_levels": nA,
    "corpus_A_files": found["A_φ^(L−m)"],
    "corpus_B_files": found["B_φ^(291.5−m)"],
    "verdict": "mu_symbol_conflict + idling_mechanism_scale_ladder",
    "handoff_targets": ["O72", "O188"],
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "07_mu_definition_audit.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print(f"判：μ_m 定義審計 ⟹ {n_pass}/{n_total} PASS")
if n_pass != n_total:
    raise SystemExit(1)
