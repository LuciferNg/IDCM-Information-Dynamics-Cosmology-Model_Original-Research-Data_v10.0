# O1 — 邊長 26.09° 精確結構公式

**狀態**: 🟢 已閉合（三軸三式 RID 重算全成立：3-fold/2-fold = 短邊、5-fold = 長邊）

**主題**: 60 節點 A₅ 軌道（RID）最近鄰角距離 26.09° 嘅**零參數**結構公式。冷斑位置碼 → δ3 → 球面三角 120° 旋轉距離閉合。

**水位**: scripts = 23 NN + 19 審計器（01–10、12–25）｜ docs = 11 ｜ data = 17 檔（含 `l1/` 46 個雙跑輸出）
**分層驗證**: L1 23/23 雙跑 identical（NN 23 支全入跑集）｜ L2 73 keys + 8/8 identities ｜ L3 71/71 claims（11 份）｜ AUDIT 59/59（A1–A14b 全 PASS）｜ 漂移 0／斷鏈 0（`22` 自檢 5/5）見 `data/audit_results.json`

## 核心結果

```
三軸三式  θ(α) = arccos(cos²δ + sin²δ·cos α)
  3-fold/120°  δ3 = 15.108501360° → 26.091332455°  = 短邊 26.0913
  2-fold/180°  δ2 = 13.045660302° → 26.091320605°  = 2δ2
  5-fold/ 72°  δ5 = 22.650952532° → 26.166387426°  = 長邊 26.1664

a5_nodes.txt = RID（rhombicosidodecahedron）：60v / 120e / 62f / degree 4
自生旋轉群 orbit 傳遞 60/60 ｜ 與 O137 a5_nodes_unit.npy 逐點 8.5e−7°
圖論：60 = 20 個 3-cycle（短邊 26.0914）×3 = 12 個 5-cycle（長邊 26.1664）×5
```

## 文檔索引

| 檔 | 內容 |
|:---|:-----|
| [`problem_start.md`](problem_start.md) | 問題入口 + 閉合對照 |
| [`01_problem_record.md`](01_problem_record.md) | **活文檔**·推導時序索引 + 水位 + 更正節 |
| [`SESSION_START.md`](SESSION_START.md) | 起手式 + 前置資料 + 常見坑 + 更正 block |
| [`02_results.md`](02_results.md) | 邊長閉合結果（群論） |
| [`03_delta_closure.md`](03_delta_closure.md) | δ 自洽 |
| [`04_audit_full.md`](04_audit_full.md) | 全量審計記錄 |
| [`05_closeout.md`](05_closeout.md) | closeout + 殘留表 |
| [`06_open_problems.md`](06_open_problems.md) | Q1–Q5 · MR0–MR7 · §7c · **§8 入向更正冊** · §10 數值表 |
| [`07_r2_upstream_fix_spec.md`](07_r2_upstream_fix_spec.md) | MR7 上游修正規格（P4 已封存） |
| [`final_result.md`](final_result.md) | 結果摘要（純結果態、零歷史、四態） |

## 四件套

`problem_start.md`（入口）｜`01_problem_record.md`（活文檔）｜`SESSION_START.md`（快照）｜`README.md`（本檔）｜`final_result.md`（結果）

## 快速重現

```bash
cd open_problems_fresh/o1_edge_length
bash scripts/run_chain.sh --execute        # 23 支 NN 腳本全鏈
/usr/bin/python3 scripts/l2_independent_verify.py   # 獨立重算（mpmath dps=50）
/usr/bin/python3 scripts/l3_doc_crosscheck.py       # 文檔對賬
/usr/bin/python3 scripts/19_audit_verify.py         # 四層審計
/usr/bin/python3 scripts/22_chain_drift_audit.py    # 漂移／斷鏈
/usr/bin/python3 scripts/23_rid_correction_verify.py # RID 身份覆核
```

## 未推導（⚪️）

- （無）— 3-5 軸角 = **37.377322356°**；群角距離譜 = **37 值**（階2 15/15·階3 20/10·階5 24/12）已完成（`scripts/25`）

## 否證（🔴 不得重推）

- `(0,±1,±φ)` 作 5-fold 軸（MR1）
- `a5_nodes_true.txt`（truncated dodecahedron）作 IDCM 選圖（它亦係精確 A₅ orbit，|G|=60）
- 舊 O1（15.11°）座標系路線
