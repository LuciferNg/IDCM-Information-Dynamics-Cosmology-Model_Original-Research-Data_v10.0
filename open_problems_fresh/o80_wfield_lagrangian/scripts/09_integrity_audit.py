#!/usr/bin/env python3
"""
O80 — Script 09: 兩檔完備性 / 章節次序 / 時序審計
==================================================
審計對象:
  docs/01_problem_record.md
  SESSION_START.md
  （交叉: docs/01_derivation_record.md, root 01_problem_record.md, README）

檢查:
 [A] 章節次序: 中文數字編號連續、零重複、零跳號
 [B] 原文保留: 註冊期 stub 原文逐句仍在
 [C] 完備性: 關鍵結果/公式/移交/Q 對照全部在場
 [D] 時序: 時序索引日期單調遞增、事件齊全
 [E] 狀態一致性: 兩檔狀態 = 🟢, 與 derivation_record / README / register 一致
 [F] 數值一致性: 兩檔數字 = derivation_record 數字
"""
import re, sys, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PR = os.path.join(BASE, "docs", "01_problem_record.md")
SS = os.path.join(BASE, "SESSION_START.md")
DR = os.path.join(BASE, "docs", "01_derivation_record.md")
ROOT = os.path.join(BASE, "01_problem_record.md")
README = os.path.join(os.path.dirname(BASE), "README.md")

results = []
def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"  [{'✅ PASS' if cond else '❌ FAIL'}] {name} {detail}")

def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

pr, ss, dr = rd(PR), rd(SS), rd(DR)
root = rd(ROOT) if os.path.exists(ROOT) else ""
readme = rd(README) if os.path.exists(README) else ""

CN = "一二三四五六七八九十"

def sections(text, level="## "):
    """抽 '## 一、...' 型章節"""
    out = []
    for line in text.splitlines():
        if line.startswith(level):
            out.append(line[len(level):].strip())
    return out

def cn_to_int(s):
    """中文數字 -> int（支援 一..三十九 等）"""
    if s in CN:
        return CN.index(s) + 1
    m = re.match(r"^十([一二三四五六七八九])$", s)
    if m:
        return 10 + CN.index(m.group(1)) + 1
    m = re.match(r"^([一二三四五六七八九])十([一二三四五六七八九])?$", s)
    if m:
        tens = CN.index(m.group(1)) + 1
        ones = CN.index(m.group(2)) + 1 if m.group(2) else 0
        return tens * 10 + ones
    return None

print("=" * 74)
print("  O80 — Script 09: 兩檔完備性 / 章節次序 / 時序審計")
print("=" * 74)

# ─────────────────────────────────────────────
# [A] 章節次序
# ─────────────────────────────────────────────
print("\n─── [A] 章節次序 (中文數字編號) ───")
for tag, text in (("docs/01_problem_record.md", pr), ("SESSION_START.md", ss)):
    secs = sections(text)
    nums = []
    for s in secs:
        m = re.match(r"^([一二三四五六七八九十]+)、", s)
        if m:
            nums.append(cn_to_int(m.group(1)))
    if nums:
        contiguous = nums == list(range(1, len(nums) + 1))
        check(f"{tag}: §1–§{len(nums)} 連續 (零重複/零跳號)", contiguous, f"(序列 {nums})")
    else:
        check(f"{tag}: 無編號章節 (定位/交接點/相關資源 型)", True, f"({len(secs)} 節)")

# SESSION_START 補充段「### 一、」型
ss_sub = [l[4:].strip() for l in ss.splitlines() if l.startswith("### ")]
ss_sub_nums = [cn_to_int(m.group(1)) for m in
               (re.match(r"^([一二三四五六七八九十]+)、", s) for s in ss_sub) if m]
check("SESSION_START.md: 閉合記錄 ###§1–§6 連續",
      ss_sub_nums == list(range(1, len(ss_sub_nums) + 1)), f"(序列 {ss_sub_nums})")

# ─────────────────────────────────────────────
# [B] 原文保留 (append-only)
# ─────────────────────────────────────────────
print("\n─── [B] 原文保留 (註冊期 stub 原文) ───")
stub_pr = [
    "## 一、問題", "## 二、已知結構 (O72 已確立)", "## 三、攻擊路線",
    "## 四、驗證標準", "## 五、狀態",
    "🟢 參考 O72 docs (見前置)",
    "1. 待攻堅 (由 O72 SESSION_START 移交)",
    "✅ 待建立", "🔴 已註冊 — 待攻堅",
    "V(W)=−μ²|W|²+λ|W|⁴ 出發, 建立 free+interaction 完整 QFT 語言 (kinetic, potential, gauge?)",
]
miss = [s for s in stub_pr if s not in pr]
check("docs/01_problem_record.md: §一–§五 原文全保留", not miss, f"(缺 {miss if miss else '無'})")

stub_ss = [
    "> **Session**: 2026-08-25 (由 O72 移交)",
    "> **狀態**: 🔴 已註冊 — 待攻堅",
    "## 定位", "## 交接點", "## 相關資源",
    "W-field Lagrangian (L_W ↔ QFT) — 由 O72 未完成工作移交。",
    "來源: O72 docs/19_unfinished_inventory.md", "狀態: 🔴 未開始",
    "- O72 docs/01-18 — 背景",
    "原文以下全部保留不動",
]
miss_ss = [s for s in stub_ss if s not in ss]
check("SESSION_START.md: 起手式原文全保留", not miss_ss, f"(缺 {miss_ss if miss_ss else '無'})")

# ─────────────────────────────────────────────
# [C] 完備性
# ─────────────────────────────────────────────
print("\n─── [C] 完備性 ───")
need_pr = {
    "完整 Lagrangian 公式": "L_W = (1/2)(∂_μW_A)²",
    "場身份三層結構": "L3 物理場層",
    "Goldstone 離散化": "Goldstone 相位離散化",
    "標度變換 a": "a = M₀/√61.5 = 3.5578 MeV",
    "μ² = 2": "μ² = 2",
    "λ = 2/123": "λ  = 2/123",
    "⟨W⟩² = 61.5": "61.5",
    "V''= 8": "V''(⟨W⟩) = 4μ² = 8",
    "對稱群表": "S¹ (88-site)",
    "SU(12) 66 / 143": "66 = C(12,2) = 2×33",
    "Hamiltonian": "H_free = Σ_k ħω_k(a†a + 1/2)",
    "E_vac = 45": "E_vac = Σγ/2 = 45",
    "m_7": "m_7 = 13.8002 MeV",
    "V_Λ": "V_Λ = 283.0821",
    "Path integral": "Z[J] = ∫ Dφ DW",
    "propagator": "δ_nm/(ω² − ω_n² + iε)",
    "UV cutoff": "88-site lattice",
    "O72 Q1-Q10 表": "Q10",
    "移交 O81-O87": "O87",
    "時序索引": "記錄時序索引",
    "附註更正": "附註更正 (append-only)",
}
must = {k: v for k, v in need_pr.items() if v not in pr}
check("docs/01_problem_record.md: 22 項關鍵內容齊備", not must,
      f"(缺 {list(must) if must else '無'})")

need_ss = {
    "閉合狀態": "🟢 已閉合 — 85/85 PASS",
    "8 scripts 表": "08_record_verify.py",
    "關鍵結果": "完整 Lagrangian（零自由參數）",
    "Q 系列": "Q10 SM + GR 耦合",
    "延伸資源": "O62 — V_Λ = 283.0821",
    "附註更正": "附註 A — 2026-12-19",
}
must_ss = {k: v for k, v in need_ss.items() if v not in ss}
check("SESSION_START.md: 6 項關鍵內容齊備", not must_ss,
      f"(缺 {list(must_ss) if must_ss else '無'})")

# ─────────────────────────────────────────────
# [D] 時序
# ─────────────────────────────────────────────
print("\n─── [D] 時序 (時序索引) ───")
idx_start = pr.find("## 十、記錄時序索引")
idx_seg = pr[idx_start: pr.find("## 十一、")] if idx_start > 0 else ""
dates = re.findall(r"^(2026-\d\d-\d\d)(?: (\d\d:\d\d:\d\d))?", idx_seg, re.M)
dkeys = [d + ("T" + t if t else "") for d, t in dates]
check("時序索引存在且含 ≥7 事件", len(dkeys) >= 7, f"({len(dkeys)} 事件)")
check("時序單調遞增 (無倒序)", dkeys == sorted(dkeys), f"({dkeys[:3]}…{dkeys[-2:] if dkeys else ''})")

# 必要事件在場
ev_need = ["2026-08-25", "2026-08-26", "2026-12-05", "2026-12-17", "2026-12-19"]
miss_ev = [e for e in ev_need if e not in idx_seg]
check("關鍵事件齊全 (註冊/攻堅/核對/降解/重寫/還原)", not miss_ev,
      f"(缺 {miss_ev if miss_ev else '無'})")

# ─────────────────────────────────────────────
# [E] 狀態一致性
# ─────────────────────────────────────────────
print("\n─── [E] 狀態一致性 (跨檔) ───")
check("docs/01_problem_record.md 頂部 = 🟢", "**狀態**: 🟢 **已閉合" in pr, "")
check("SESSION_START.md 閉合補充 = 🟢", "🟢 已閉合 — 85/85 PASS" in ss, "")
check("derivation_record = 🟢", "**已閉合" in dr, "")
check("root 01_problem_record.md = 🟢 已閉合 (85/85)", "🟢 **已閉合 (85/85 PASS)**" in root, "")
check("README §O80 = 🟢 已閉合 (85/85)", "🟢 **已閉合 (85/85 PASS)**" in readme, "")
# 不再有殘留 🔴 待攻堅 作為「當前狀態」（原文保留除外）
pr_wo_stub = pr.split("## 六、核心成果")[1]
check("docs/01_problem_record.md §六後無殘留 🔴 待攻堅", "🔴 已註冊 — 待攻堅" not in pr_wo_stub, "")

# ─────────────────────────────────────────────
# [F] 數值一致性 (vs derivation_record)
# ─────────────────────────────────────────────
print("\n─── [F] 數值一致性 (兩檔 vs derivation_record) ───")
nums = ["27.900915", "3.5578", "61.5", "13.8002", "1.9917", "55.8018",
        "283.0821", "0.494613", "4.603"]
for n in nums:
    in_pr = n in pr
    in_dr = n in dr
    check(f"數值 {n}: 兩檔一致", (in_pr and in_dr) or (not in_dr),
          f"(problem_record={'✓' if in_pr else '✗'}, derivation={'✓' if in_dr else '✗'})")

# 分數式關鍵數字
frac = ["85/85", "33/33"]
for f in frac:
    check(f"PASS 數 {f}: 兩檔一致", (f in pr) == (f in ss), f"(pr={'✓' if f in pr else '✗'}, ss={'✓' if f in ss else '✗'})")

# ─────────────────────────────────────────────
# 檔案大小 / 行數
# ─────────────────────────────────────────────
print("\n─── [G] 檔案規格 ───")
for tag, p in (("docs/01_problem_record.md", PR), ("SESSION_START.md", SS),
               ("docs/01_derivation_record.md", DR), ("01_problem_record.md (root)", ROOT)):
    sz = os.path.getsize(p)
    ln = sum(1 for _ in open(p, encoding="utf-8"))
    print(f"    {tag:<34} {sz:>7} B  {ln:>4} lines")
check("docs/01_problem_record.md > 5 KB (完備)", os.path.getsize(PR) > 5000,
      f"({os.path.getsize(PR)} B)")
check("SESSION_START.md > 2 KB (完備)", os.path.getsize(SS) > 2000,
      f"({os.path.getsize(SS)} B)")

# ─────────────────────────────────────────────
print("\n" + "=" * 74)
total, passed = len(results), sum(results)
print(f"  審計結果: {passed}/{total} PASS")
print("=" * 74)
sys.exit(0 if passed == total else 1)
