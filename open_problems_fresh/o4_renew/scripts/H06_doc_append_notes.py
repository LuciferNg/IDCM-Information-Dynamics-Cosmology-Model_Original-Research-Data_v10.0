#!/usr/bin/env python3
"""
H06_doc_append_notes.py — O4 文檔 append-only 註記 (真 orbit 審計)
=================================================================
鐵律:
  - 只 append 新 section, 唔改任何原有內容 (原文不動)
  - 唔跨文檔以新推導污染舊記錄: 每個檔只寫該檔範圍內受影響之裁決
  - 已備份: audit_backup_20261105_003017/
冪等: 已存在標記則跳過
"""
import os

O4 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o4_fib_motivation'
MARK = '## ★ 2026-11-05 上游身份審計（append-only）'

HEAD = """
---

## ★ 2026-11-05 上游身份審計（append-only）

> 觸發: register handoff O1/edge-length (2026-11-04) + P4 (2026-11-04)。
> 獨立重算: `../o4_renew/scripts/H02` (六項) / `H04` (PSLQ) / `H05` (精確 charpoly)。
> 完整影響矩陣: `../o4_renew/04_true_orbit_impact.md`。**本節唔改動上方任何內容。**
"""

NOTES = {
'01_problem_record.md': HEAD + """
### 裁決摘要

`a5_nodes.txt` 非真 A₅ orbit（真檔 `a5_nodes_true.txt`，node0 角距 9.0e-6° ⟹ 冷斑位置不變）。

**🔴 死亡**（建基於非真 Rhombicosidodecahedron）：
- λ₂ = φ⁻² = 0.381966011250 → 真 λ₂ = **0.157764320676**（x⁴−10x³+31x²−30x+4 最小根）
- ω₂ = √λ₂ = φ⁻¹ = 0.618034 → **0.397195569809**
- BFS profile [1,4,8,11,12,11,8,4,1]（直徑 8）→ **[1,3,4,6,8,10,8,10,6,3,1]**（直徑 10）
- 阻挫 32 → **24**；degree 4 / 120 邊 → **degree 3 / 90 邊**
- 26.09° = 最近鄰 → 真 19.4682°×30 才是邊，26.09° 係**第二近鄰**
- 冷斑 |T| rank 1/60 → **3/60**；node0 z −3.134 → **−2.763**
- ΔE=0 壓制 ratio 2.331 (p=0.073) → **0.809 (p=0.394)** 壓制消失

**🟢 存活**：冷斑位置 (209°,−57°)；F₅ = 150 μK = 5ε⁵/8×T_cmb（純 ε = φ⁻¹/4 公式，零 orbit 依賴）；A₅ 特徵標 χ₃(5A)=φ、χ₃(5B)=1−φ、Σdim²=60；圖仍二分。

**★ 真圖譜仍含 φ**（新結構事實，唔喺 λ₂）：φ² = 3.6180339887 與 2−φ = 1.3819660113（x²−5x+5，各 mult 4）。
精確 charpoly：`x·(x−5)¹¹·(x−3)¹⁰·(x²−5x+2)⁵·(x²−5x+3)⁴·(x²−5x+5)⁴·(x⁴−10x³+31x²−30x+4)³`
""",

'03_complete_record.md': HEAD + """
### 受影響解答表

| 解答 | 原值 | 真 orbit | 裁決 |
|:--|:--|:--|:--:|
| 答案 2（點解按 BFS 距離） | λ₂ = φ⁻² (8e-16) → ω₂ = φ⁻¹ | λ₂ = 0.1577643（四次代數數） | 🔴 不轉移 |
| 答案 3（點解 3 級） | 3 BFS 級 = ε³ | 真圖 11 層（直徑 10） | 🔴 層結構消失 |
| 圖身份 | Rhombicosidodecahedron (60v/120e/deg4) | Truncated dodecahedron (60v/90e/deg3) | 🔴 |
| 阻挫 | 32 | 24 | 🔴 |
| 冷斑閉合 A = 5ε⁵/8×T_cmb | 150.00 μK = F₅ | 150.00 μK | 🟢 保留 |
| 冷斑觀測 | −134.2 μK, rank 1/60 | −134.19 μK, rank **3/60** | 🟡 位置保留/rank 變 |

⚠️ 答案 1（A₅ 群論內建 φ）**不受影響**：χ₃(5A)=φ 係特徵標理論，與 orbit 選取無關。
""",

'04_open_issues.md': HEAD + """
### 開放問題狀態變更（原 O4-1..O4-8 之上）

- **O4-1（λ₂ = φ⁻² 解析證明）性質改變** 🔴：唔再係「證明缺口」，而係**前提錯**。真 orbit λ₂ = 0.1577643 = x⁴−10x³+31x²−30x+4 最小根（四次代數數，PSLQ dps=120 及整係數 charpoly 雙重確認）。原「Λ₃=11/3 vs 0.382」之矛盾分析亦一併作廢。
- **O4-2（波方程主模）** 🔴：底層 λ₂ 變 ⟹ 三機制對比（波/Green/擴散）全部須以真 λ₂ 重做。
- **O4-3（d=1 層低估）** 🔴：d=1 鄰居集合由 4 個變 3 個（degree 3），0.5° 之 d1/d0 = 0.593 須重算。
- **O4-4（截斷點 d=2）** 🔴：真圖 11 層，原「3 級」框架無對應。
- **O4-7（隨機 4-regular 對照）** → 圖已非 4-regular，改為 **3-regular / truncated dodecahedron 對照**。
- **O4-8（A₅ ⊗ K_Chain 張量）** 🟡：不受 orbit 影響（屬框架層）。

### 新增開放問題

| # | 問題 | 狀態 |
|:-:|:--|:--|
| O4-9 | 真 λ₂ = 0.1577643（x⁴−10x³+31x²−30x+4）係唔係有 IDCM 算子身份？須**結構推導**，禁 φ 凑數或事後反解 | 🔴 開放 |
| O4-10 | 真圖譜含 φ² 與 2−φ（x²−5x+5，mult 4 各）— φ 角色由「λ₂ 主模」改為「中階模」，有無物理對應？ | 🔴 開放 |
| O4-11 | 真圖 λ_max = 5（整數, mult 11）、λ = 3（整數, mult 10）= F₅ / N_gen — 此二整數模之結構來源 | 🟡 |
| O4-12 | 冷斑 rank 1/60 → 3/60；z −3.134 → −2.763 — 觀測顯著性由 >3σ 降至 <3σ，O4 觀測主張須整體降級 | 🔴 |
| O4-13 | ΔE=0 壓制（0.526 / p=0.017）在真 orbit 下消失（0.809 / p=0.394）— 原 06/07 之「SMICA 特定」結論是否仍成立 | 🔴 |
""",

'06_fatal_finding.md': HEAD + """
### 三重否證（原雙重之上再加一層）

原記錄已否證「A(d) = F₅·φ^(−d) 距離衰減」之觀測側（BIC constant 33.5 < φ^-d 34.8、單點驅動、SMICA 特定）。
本次審計加第三層**理論側否證**：真 orbit 之下 λ₂ ≠ φ⁻²（0.1577643 vs 0.381966），故「每 hop 衰減 φ⁻¹」之數學基礎亦不成立。

⟹ 「φ 距離衰減」現為**觀測 + 理論雙向否證**，不得以任何形式重推（列入禁區）。
""",

'README.md': HEAD + """
### 狀態更新

O4 原「🟡 部分閉合（數學 ✅ / 觀測 ❌）」→ **🔴 數學側亦不成立**（λ₂=φ⁻² 只對非真 orbit 成立）。

仍然有效：F₅ = 150 μK = 5ε⁵/8×T_cmb；冷斑位置；A₅ 特徵標 φ 鏈。
詳細：`../o4_renew/04_true_orbit_impact.md`（逐項裁決表）。下游影響只經 register handoff（O3/O5/O7/O137/O223/O1）。
""",

'final_result.md': HEAD + """
### 結論修訂

**狀態**: 🟡 部分閉合 → **🔴 核心數學否定（數學側 λ₂=φ⁻² 不成立；觀測側距離衰減已否證）**

- 🔴 λ₂ = φ⁻²、ω₂ = φ⁻¹：只對非真 Rhombicosidodecahedron（a5_nodes.txt）成立；真 orbit 下 λ₂ = 0.1577643
- 🔴 BFS ladder [1,4,8,11,12,11,8,4,1]、「3 級」、阻挫 32、26.09°=最近鄰、rank 1/60、ΔE=0 壓制 0.526
- 🟢 存活：冷斑振幅 F₅ = 150 μK = 5ε⁵/8×T_cmb（純 ε 鏈）、冷斑位置、A₅ 特徵標 χ₃(5A)=φ
- ★ 真圖譜含 φ（φ², 2−φ；x²−5x+5），但唔喺 λ₂ — 新開放問題 O4-9..O4-13
""",

'SESSION_START.md': HEAD + """
### 前置資料修正（原「BFS 距離分佈: 1+4+8+11+12+11+8+4+1 (直徑8)」作廢）

真 orbit（truncated dodecahedron, degree 3）BFS profile = **[1,3,4,6,8,10,8,10,6,3,1]**（直徑 10）。

### ghost-tree 路徑問題：已處理（2026-11-05）

上方「全樹路徑衛生審計註記」所列 16 個 ghost-tree call site **已全部參數化**：
`../o4_renew/scripts/H01_path_fix.py` 改 20 支 scripts 共 **48 處**（`/tmp/*.fits` 17 處 + 舊鏡像路徑 31 處），殘留 0。
map 以 symlink 接入 `data/maps/`（指向 p14 planck_pr3），`a5_nodes.txt` → `data/a5_nodes.txt`。
新增 `scripts/run_all_v3_full21.sh`（覆蓋 01–21 全部 21 支；舊 v2 只覆蓋 01–14）。
""",
}

def main():
    print("=" * 72)
    print("H06: O4 文檔 append-only 註記")
    print("=" * 72)
    # O72 D4: 路徑必須解析到 o4_fib_motivation
    _rp = os.path.realpath(O4)
    if not _rp.endswith('o4_fib_motivation'):
        print(f"  ❌ 範圍錯誤 — 中止 (解析為 {_rp})")
        return 2
    print(f"  目標目錄: {_rp}  (append-only, MARK 冪等)")
    for fname, note in NOTES.items():
        p = os.path.join(O4, fname)
        if not os.path.exists(p):
            print(f"  ⚠️ 缺檔: {fname}")
            continue
        cur = open(p, encoding='utf-8').read()
        if MARK in cur:
            print(f"  -- {fname}: 已有註記, 跳過 (冪等)")
            continue
        with open(p, 'a', encoding='utf-8') as f:
            f.write(note if note.startswith('\n') else '\n' + note)
        print(f"  ✅ {fname}: 已 append ({len(note)} chars)")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())