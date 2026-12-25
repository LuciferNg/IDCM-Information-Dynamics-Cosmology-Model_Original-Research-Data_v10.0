#!/usr/bin/env python3
"""
H12_orientation_clarification_append.py — 第三層更正 (append-only)
================================================================
依據 O1/edge-length 回執 (2026-12-25T20:03)：「a5_nodes_true 亦係精確 A5 orbit
(|G|=60, 傳遞 60/60), 只係非選圖」。

本 O 獨立驗證 H11 (orientation-free 對稱群測試):
  a5_nodes.txt      |G_X| = 60  (0°×1, 72°×12, 120°×20, 144°×12, 180°×15)
  a5_nodes_true.txt |G_X| = 60  (同上分佈)  ⟹ 兩者皆為精確 A5 orbit（不同 orientation）

⟹ 修正 H09/H10 措辭: 「a5_nodes_true 不是任何 A5 orbit」= 過度聲稱 (H09 只測同 orientation 群 G,
   偏差 21.403570° 係「唔同 orientation」之差, 非「非 orbit」)。
   正確: a5_nodes_true 係「另一 orientation 之 A5 orbit」, 但唔係 IDCM 選圖 (選圖 = a5_nodes/RID)。
核心結論不變: 正典 = a5_nodes (RID, degree 4, 120 邊); 11-05 審計裁決撤回仍然成立。
"""
import os

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
MARK = '## ★★★ 2026-12-26 第三層更正：a5_nodes_true 係 A₅ orbit（H11 orientation-free）'

BODY = """
---

## ★★★ 2026-12-26 第三層更正：a5_nodes_true 係 A₅ orbit（H11 orientation-free）

> 依據 O1/edge-length 回執（2026-12-25T20:03）。**本節只更正 H09/H10 之措辭，核心結論不變。**
> 獨立驗證：`H11_orbit_identity_orientation_free.py`（求 X 自身 SO(3) 旋轉對稱群 G_X）。

| 點集 | \\|G_X\\| | 旋轉角逐數分佈 | 判定 |
|:--|--:|:--|:--|
| `a5_nodes.txt` | **60** | 0°×1, 72°×12, 120°×20, 144°×12, 180°×15 | ✅ A₅ orbit（正典 RID）|
| `a5_nodes_true.txt` | **60** | 同上（完全一致）| ✅ **A₅ orbit（另一 orientation）** |

**更正**：
- H09 之 21.403570° = 對「a5_nodes 所屬同一 orientation 群 G」之不變性偏差 ⟹ 只證明「唔係同一個 A₅ orientation 嘅 orbit」，
  **唔係**「不是任何 A₅ orbit」。H10 及各文檔內「❌ 不是任何 A₅ orbit」一律讀作「❌ 唔係正典 orientation」。
- `a5_nodes_true` 係 P4 以冷斑方向作 seed 之**另一 A₅ orbit**（自對稱群同為 60 階 A₅），但**非 IDCM 選圖**。

**不變之核心裁決**（撤回 11-05 審計）：
- 正典 = `a5_nodes.txt` = RID（degree 4 / 120 邊 / NN 26.0913–26.1664° / spread 0.29%）；P4 11-05 02:06 撤回成立
- `a5_nodes_true` 非 IDCM 選圖 ⟹ 11-05 依佢之 λ₂=0.1577643 等數字仍只對該圖有效
- λ₂ = φ⁻² = 0.381966011250（8.33e-16）等原結論**全部復活有效**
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
    print("H12: 第三層更正 (a5_nodes_true = A5 orbit, 另一 orientation)")
    print("=" * 72)
    n = 0
    for p in FILES:
        if not os.path.exists(p):
            print(f"  ⚠️ 缺檔: {p}")
            continue
        cur = open(p, encoding='utf-8').read()
        if MARK in cur:
            print(f"  -- {os.path.basename(p)}: 已有註記, 跳過")
            continue
        with open(p, 'a', encoding='utf-8') as f:
            f.write(BODY)
        n += 1
        print(f"  ✅ {os.path.basename(p)}")
    print(f"\n共 {n} 檔已 append")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())