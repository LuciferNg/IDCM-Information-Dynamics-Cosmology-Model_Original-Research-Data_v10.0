# O227 — 連接通道：對映表、無信號與糾纏熵（Mapping Channel / No-Signalling）

**狀態**: 🟡 部分閉合 ｜ R1 一輪：✅19／🟡1／🔴6 ｜ `B5c` 預註冊否證保留 FAIL ｜ `S4a-orig` 原形式保留 FAIL ｜ 3c 改判反事實 ｜ B6 ✅（O224 裁定）

**PID** v10.0/O227 ｜ **建立** 2026-09-30 ｜ **最後同步** 2026-12-28 ｜ 上游：O222 `docs/45` 憲章（唯讀）

---

## 一頁摘要

凍結協定（2I 左正則 120 態、±1 讀出 `K`、pair-local 因式表＋memo、資源窗 `all4`、預算 44 讀 = 1 tick）內：

- **① 對映表 13 格**：與上游 D6 逐格一致（9✅／1🟡／3🔴）；由 raw 軸數據自寫 2I＋K 重建（`K 0/7440 mismatch`）⟹ 獨立性建立（零訊息增益明文標示）
- **② B4 終局性**：λ = 初始態 s0 之顯式 LHV 全量重現（0/3844）⟹ Fine 適用；`R_indep = 1`、可及深度 1；**但**嚴格 Bell-LHV 值層依賴 92%，邊際恰 1/2 ⟹「值層依賴 ≠ 信號」；熵量空缺（無張量因子化、無 G-不變二分、Schmidt rank undefined）
- **③ B5 上限**：`cap = log₂60 = 5.906891 bits` —— `K[s] = K[−s]` ⟹ 60 行為類（類大小全 2）＋ sign-blind 定理 ⟹ 充要；`B5c` 原命題**否證**（`|N| = 10`，非中心；`K` 12 個相異行）
- **④ 序列／多方無信號**：每讀步邊際 60/120（99 步）、遠端設定無關 0 違反（真 per-λ 軌跡）、62³ 邊際 3844/3844 零信號、三重 joint 60/60；`S4b` max chained M = **22/15**（與 O224 n=3 同值）
- **⑤ 替代熵量**：帳本熵單調不減、飽和 5.882643 bits < log₂60 ⟹ 結構性 🔴；正面 = 時間箭頭／陳舊度泛函
- **⑥ 3c 預言（改判）**：O224 裁定 `[2I,2I] = 2I` ⟹ 無複相位層 ⟹ 凍結域內不可測；反事實（門 C）`log₂120 = 6.906891` 為計數恆等
- **⑦ P4c 平衡 = 定理**（反足配對消去，對任何參考 v 皆然）；可判別 null（隨機 ±1 表）= 4.31/62，z = 30.9σ
- **⑧ R2–R22 收口**：N 系列全關（N-i′／N-b／N-f／N-g／N-h／N-c／N-e）；**N-f 由 orbit 約化窮舉關**（0/16,560 延伸 ⟹ **k_min = 4**，12 讀）；殘留 = 無未決（`docs/13` 索引、`docs/23`）

## 檔案索引

**docs/**
`01_r1_contract.md`（合約，26 條預註冊謂詞，先於任何數字）· `02_r1_results.md`（R1 報告，185 行，由 JSON 生成）· `03_r1_sync_20261228.md`（入站處理／上游漂移／四件套補齊）· **`04_r2_stabiliser_structure.md`**（R2：`N` = 頂點穩定子預像、12 行）· **`05_r3_resolution_profile.md`**（R3：一 tick 59/60；附註更正）· **`06_r4_design_order.md`**（R4：N-e＋R3 更正）· **`07_r5_minimality.md`**（R5：3≤k≤5）· **`08_r6_minimal_lambda.md`**（R6：12 不足、需 60）· **`09_r7_split_parity.md`**（R7：N-g 關）· **`10_r8_normaliser.md`**（R8：N-h 關）· **`11_r9_b_control.md`**（R9：N-i 收窄）· **`12_r10_structure.md`**（R10：四否證）· **`13_rounds_index.md`**（R2–R22 索引，機械讀出）· **`14_r12_minpairs.md`**（R12：N-f 再收窄）· **`15_r13_repro.md`**（R13：重跑審計）· **`16_r14_F_column.md`**（R14：N-i′ 關）· **`17_r15_pbound.md`**（R15：N-b 關）· **`18_r17_depth3.md`**（R17：N-f 未決）· **`19_r18_fastsearch.md`**（R18）· **`20_r19_probe_relax.md`**（R19）· **`21_r20_hitting.md`**（R20）· **`22_r21_classes.md`**（R21）· **`23_r22_orbit_exhaust.md`**（R22：N-f 關） · **`24_r23_audit_verify.md`**（R23：全鏈 audit-verify）

**四件套**：`problem_start.md` · `SESSION_START.md` · `README.md`（本檔）· `final_result.md` ｜ 時序索引：`01_problem_record.md`

**scripts/**（28 支 .py；見 `scripts/README.md`）
`01_r1_gate.py`（C1–C8）· `02_r1_machine.py`（26 謂詞）· `03_r1_audit.py`（5 項審計）· `04_r1_report.py` ·
`05_r1_verify.py`（2026-12-28 文檔/數字漂移審計）· `05_r1_closedocs.py` / `06_r1_register.py` / `07_r1_diag.py`（存檔）·
**`08_r2_stabiliser.py`**（R2：右穩定子結構，7/7）· **`09_r3_resolution.py`**（R3：解析度側寫，4/4）· **`10_r4_design_order.py`**（R4：N-e 設計次序 15 讀達 60，4/4）· **`11_r5_minimality.py`**（R5：N-f 最小對數，4/4）· **`12_r6_minimal_lambda.py`**（R6：λ 最小性 60=|A₅|，6/6）· **`13_r7_split_parity.py`**（R7：分裂奇偶性，5/5）· **`14_r8_normaliser.py`**（R8：無分裂判準=正規化，4/4）· **`15_r9_b_control.py`**（R9：(2,8) 由 b 控制，4/4）· **`16_r10_structure.py`**（R10：F 判準四否證，6/6）· **`17_r12_minpairs.py`**（R12：4 對/12 讀達 60，5/5）· **`18_r13_repro.py`**（R13：可重現性審計，3/3）· **`19_r14_F_column.py`**（R14：F=欄類，4/4）· **`20_r15_pbound.py`**（R15：p 界，5/5）· **`21_r17_depth3.py`**（R17：depth-3 搜尋記錄，3/3）· **`22_r18_fastsearch.py`**（R18：快速評估器＋大量重啟，3/3）· **`23_r19_probe_relax.py`**（R19：放寬 probe 上限，3/3）· **`24_r20_hitting.py`**（R20：三重覆蓋化歸，3/3）· **`25_r21_classes.py`**（R21：欄結構分析，4/4）· **`26_r22_orbit_exhaust.py`**（R22：orbit 窮舉，4/4） · **`27_r23_audit_verify.py`**（R23：全鏈 audit-verify，9/9）

**data/**：`01_r1_freeze.json` · `02_r1_results.json` · `02_r1_Etensor.json` · `03_r1_audit.json` · `05_r1_verify.json`
**logs/**：`01_r1_gate.out`（10/10 PASS）· `02_r1.out`（24/26）· `03_r1_audit.out`（5/5）· `05_r1_verify.out` · `01_r1_gate.out` 亦記 disclosed re-pin
**MANIFEST.json**：全件 sha256 ＋ 11 上游 pin ＋ O222 唯讀證明（`touched_during_round = none`）＋ `post_audit_edits` ＋ `post_audit_edits` 之後本輪同步改動另記

**依賴**：O222（憲章 `docs/45` §5 分流；`docs/45` §7 為 2026-12-28 追補）→ O227；O227 之 3c → O224（已回執）；O220 H1 → O227（已答覆）
