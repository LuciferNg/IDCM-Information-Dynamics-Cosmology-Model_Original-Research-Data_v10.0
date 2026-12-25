#!/usr/bin/env python3
"""
H10_retraction_append.py — 撤回 2026-11-05 真 orbit 審計 (append-only)
====================================================================
依據:
  - register handoff P4 ×3 (2026-11-05 02:06 / 10:24 / 22:30): 撤回 11-04 判斷
  - O3 回執 ×3 (12-05): 不採用 O4 11-05 通知數字
  - O137 回執 (11-06): P4 已撤回; O137 結論零影響
  - 本 O 獨立驗證 H09: a5_nodes 不變性 0.000097° ; a5_nodes_true 21.403570° (≠ A5 orbit)

本 script 只 append 更正註記, 唔改任何原文 (append-only)
冪等: 已存在 MARK 則跳過
"""
import os

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
MARK = '## ★★ 2026-12-26 撤回 2026-11-05 真 orbit 審計（append-only 第二層更正）'

BODY = """
---

## ★★ 2026-12-26 撤回 2026-11-05 真 orbit 審計（append-only 第二層更正）

> **本節撤回上方「2026-11-05 上游身份審計」全節之裁決。** 原文保留不動（append-only）。
> 依據：register handoff P4 ×3（2026-11-05 02:06 撤回 / 10:24 / 22:30）、O3 回執 ×3（12-05）、
> O137 回執（11-06）；本 O 獨立驗證 `H09_verify_p4_retraction.py`（未引用 P4 數字）。

### 一、獨立核實（H09）

| 點集 | A₅ 不變性偏差 | 判定 |
|:--|--:|:--|
| `a5_nodes.txt`（正典） | **0.000097°** | ✅ A₅ 精確 orbit |
| `a5_nodes_true.txt` | **21.403570°**（鏡像共軛群同值） | ❌ **不是任何 A₅ orbit** |

- 我測 0.000097° / 21.403570° 與 P4 稱 0.0001° / 21.4036° 吻合（獨立路徑：矩陣閉包建 60 元素 A₅ 群）
- `a5_nodes.txt`：degree 4、120 邊、NN 26.091319–26.091382°、spread 0.29%（= chiral 2.6722° 簽名）、與 O137 `a5_nodes_unit.npy` max **8.538e-7°**
- `a5_nodes_true.txt`：NN 19.4682° 單值僅 30 條（degree 1 at NN threshold）；其「90 邊」係 30@19.4682 + 60@26.0914 混合、非等邊

### 二、撤回清單（11-05 裁決全部作廢）

| 11-05 所寫之「死亡項」 | 撤回後之正確狀態 |
|:--|:--|
| λ₂ = φ⁻² 死（真 λ₂ = 0.1577643） | ❌ 撤回 — **λ₂ = φ⁻² = 0.381966011250 有效**（8.33e-16，正典 RID）|
| ω₂ = φ⁻¹ 死 | ❌ 撤回 — **ω₂ = φ⁻¹ = 0.618033988750 有效** |
| BFS [1,4,8,11,12,11,8,4,1] 死 | ❌ 撤回 — **原 profile 有效**（正典 degree 4）|
| 阻挫 32 → 24 | ❌ 撤回 — **阻挫 32 有效** |
| 26.09° 係第二近鄰 | ❌ 撤回 — **26.09° 係最近鄰**（spread 0.29%）|
| 冷斑 rank 1/60 → 3/60 | ❌ 撤回 — **rank 1/60 有效** |
| node0 z −3.134 → −2.763 | ❌ 撤回 — **−3.134 有效** |
| ΔE=0 壓制 0.526 → 0.809 | ❌ 撤回 — **0.526 (p=0.0174) 有效** |
| 精確 charpoly x·(x−5)¹¹·(x−3)¹⁰·… | ⚠️ **只對 `a5_nodes_true` 所誘導之圖有效**，非 IDCM 正典圖之譜（不可標為真圖譜）|

### 三、仍然有效（不受撤回影響）

1. **11-05 路徑修復** — `H01_path_fix.py`（48 處）+ `H07_path_fix_renew.py`（16 處）+ `BASE` 變數 5 支 = **64 處 / 29 支**，殘留 0。與 orbit 無關，繼續有效
2. **Runner v3/v3b + H08** — 35/35 PASS（v3 17 + v3b 4 + H08 14）。與 orbit 無關，繼續有效
3. **F₅ = 150 μK = 5ε⁵/8×T_cmb** — 本來就零 orbit 依賴，一直有效
4. **冷斑位置 (209°, −57°)** — 一直有效
5. **A₅ 特徵標 χ₃(5A)=φ、χ₃(5B)=1−φ、Σdim²=60** — 一直有效
6. **06_fatal_finding 之觀測否證（BIC 33.5 < 34.8、單點驅動、SMICA 特定）** — 用 `a5_nodes.txt`（正典）計，**不受影響，繼續有效**；但「三重否證（加上理論 λ₂≠φ⁻²）」一層撤回，回到**雙重否證**
7. `H04/H05` 之 λ₅=(5−√17)/2 等 — 只屬 `a5_nodes_true` 圖，**不可引用為正典結構**

### 四、教訓

- **上游 handoff 唔可以當已確認輸入**：11-04 兩條 handoff（O1 + P4）互相印證、數字自洽，本 O 仍應先做 §0.00 身份閘（A₅ 不變性）才重算。若當時做咗，21.4036° 會即時否決整個分支
- 判據成本極低：**A₅ 不變性 = 建 60 元素群 + 一次最近點距離掃描**（<1 秒）
- 已被撤回之推導不得再引用；本節取代 11-05 全節
"""

FILES = [
    f'{BASE}/o4_fib_motivation/01_problem_record.md',
    f'{BASE}/o4_fib_motivation/03_complete_record.md',
    f'{BASE}/o4_fib_motivation/04_open_issues.md',
    f'{BASE}/o4_fib_motivation/06_fatal_finding.md',
    f'{BASE}/o4_fib_motivation/README.md',
    f'{BASE}/o4_fib_motivation/final_result.md',
    f'{BASE}/o4_fib_motivation/SESSION_START.md',
    f'{BASE}/o4_renew/04_true_orbit_impact.md',
    f'{BASE}/o4_renew/05_audit_summary.md',
    f'{BASE}/o4_renew/final_result.md',
]


def main():
    print("=" * 72)
    print("H10: 撤回 2026-11-05 審計 (append-only)")
    print("=" * 72)
    for p in FILES:
        if not os.path.exists(p):
            print(f"  ⚠️ 缺檔: {p}")
            continue
        cur = open(p, encoding='utf-8').read()
        if MARK in cur:
            print(f"  -- {os.path.basename(p)}: 已有撤回註記, 跳過")
            continue
        with open(p, 'a', encoding='utf-8') as f:
            f.write(BODY)
        print(f"  ✅ {os.path.basename(p)}: 已 append 撤回註記")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())