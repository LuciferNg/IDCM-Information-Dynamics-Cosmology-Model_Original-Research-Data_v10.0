# O227 scripts — 清單與出處

規則 `o227-r1-contract-v1`；全部以 `/usr/bin/python3` 執行；`sys.dont_write_bytecode = True`。
（2026-12-28 同步：scripts 已齊；`scripts/05_r1_verify.py` 為本輪新增之文檔／數字漂移審計。）

| 檔 | 作用 | 出處 |
|:--|:--|:--|
| `01_r1_gate.py` | 合約閘 C1–C8（先於機器） | R1 |
| `02_r1_machine.py` | R1 機器（26 條預註冊謂詞；import 凍結讀出語義） | R1 |
| `03_r1_audit.py` | R1 審計（由零自寫 2I＋K；唔 import 機器） | R1 |
| `04_r1_report.py` | 由 JSON 生成 `docs/02_r1_results.md` | R1 |
| `05_r1_verify.py` | 2026-12-28 同步：文檔數字、MANIFEST、狀態詞一致性審計 | 本輪 |
| `05_r1_closedocs.py` | R1 收尾文檔生成（SESSION_START 段、problem_record 索引、final_result、MANIFEST） | R1（重構存檔）|
| `06_r1_register.py` | R1 register 事件（26 子 pid note＋close＋handoff） | R1（存檔；**唔可重跑**）|
| `07_r1_diag.py` | R1 後診斷探針（S4a (b2)、S4b 三元 joint 子項） | R1（存檔）|
| `08_r2_stabiliser.py` | R2 右穩定子結構（7/7 PASS） | R2 |
| `09_r3_resolution.py` | R3 解析度側寫（4/4） | R3 |
| `10_r4_design_order.py` | R4 設計次序 15 讀達 60（4/4） | R4 |
| `11_r5_minimality.py` | R5 最少對數（4/4） | R5 |
| `12_r6_minimal_lambda.py` | R6 λ 最小性（6/6） | R6 |
| `13_r7_split_parity.py` | R7 分裂奇偶性（5/5） | R7 |
| `14_r8_normaliser.py` | R8 正規化判準（4/4） | R8 |
| `15_r9_b_control.py` | R9 (2,8) 由 b 控制（4/4） | R9 |
| `16_r10_structure.py` | R10 F 判準四否證（6/6） | R10 |
| `17_r12_minpairs.py` | R12 4 對 / 12 讀達 60（5/5） | R12 |
| `18_r13_repro.py` | R13 可重現性審計（3/3） | R13 |
| `19_r14_F_column.py` | R14 F = 含 face 之讀出欄類（4/4） | R14 |
| `20_r15_pbound.py` | R15 p 界 ∕ p* 定義恆等（5/5） | R15 |
| `21_r17_depth3.py` | R17 depth-3 搜尋記錄（3/3） | R17 |
| `22_r18_fastsearch.py` | R18 快速評估器 ＋ 大量重啟（3/3） | R18 |
| `23_r19_probe_relax.py` | R19 放寬 probe 模型上限（3/3） | R19 |
| `24_r20_hitting.py` | R20 三重覆蓋化歸（3/3） | R20 |
| `25_r21_classes.py` | R21 192 欄 = 16 類 × 12（4/4） | R21 |
| `26_r22_orbit_exhaust.py` | R22 orbit 約化窮舉 ⟹ N-f 關（4/4） | R22 |
| `27_r23_audit_verify.py` | R23 全鏈 audit-verify（AA1–AA9） | R23 |

**存檔說明**
- `06`／`07`：run-time 副本原在 `~/.hermes/cache/scratch`，已被 24h 規則清除；本檔為 2026-12-28 之存檔副本（2026-10-02 實際執行；`06` 事件清單已對 `register.jsonl` 核對）。
- `05_r1_closedocs.py`：**重構存檔**（run-time 副本已失；依 session 記錄重建，行為對應 R1 實際產出之文檔段）。
- **AG1 缺口**：pre-freeze 探針 1–3（Q1／Q2／Q3）原文及輸出不可救（同因清除）——見 `docs/03_r1_sync_20261228.md` §5。