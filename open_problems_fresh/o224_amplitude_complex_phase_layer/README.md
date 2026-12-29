# O224 — amplitude／複相位層之構造（Complex-Phase / Amplitude Layer）

**狀態**: 🟡 partial ｜ (a)🔴 相位層不可能 ｜ (b)🔴 二分張量層不可能 ｜ (c)🔴 多體界（n=3 有界；n=4 靜態界被超越但序貫界 8 未被超越 — SQ1 閉）｜ (d)✅ 值集量化 ｜ (e)✅ F1/F2 可操作化

**PID** v10.0/O224 ｜ **建立** 2026-09-30 ｜ **最後同步** 2026-12-28 ｜ 上游：O222 `docs/45` 憲章（唯讀）

---

## 一頁摘要

凍結協定（2I 左正則 120 態、±1 讀出 K、pair-local 因式表 + memo、資源窗 all4）內**零新物件零新參數**下：

- **(a) 🔴** 相位擴張不可能：`[2I,2I] = 2I`（完全群）、全實特徵標、忠實 2 維表 FS = −1（四元數型）
- **(b) 🔴** 二分張量層不可能：62 讀出兩兩交換（0/1891 非交換對）、交換代數 = 12 點古典商；核之單系統性係結構必然
- **(c) 🔴** n=3：全 62⁶ 精確 max \|Mermin₃\| = **22/15 < 2**；n=4：全 62⁸ 精確全域 **max M₄ = 512/120 = 64/15 = 4.2667 > 4**（靜態 LHV 界 480/120，超越 32/480 = 6.667%），五窗（含最嚴 anti_str）全域極值全 ±512/120 —— 惟該 correlator 為**序貫**（E4 含設定依賴更新 `s←s·h`）非 Bell scenario ⟹ **非非古典共享結構**（docs/08 §1）；新殘留 **SQ1** （SQ1：序貫界 = 8 = 代數最大 ⟹ 無違反；`docs/09`）
- **(d) ✅** 1/15 值集量化結構必然（60 Z₂ 軌道 ＋ 符號宇稱 ⟹ 3844 分子 ≡ 0 mod 8）
- **(e) ✅** F1/F2 判準已操作化（校準 5 物件精確分離）；深度 = 1；120 → 60 行為坍縮（log₂60 = 5.9069 bits）

## 檔案索引

**docs/**（15 份）
`01_phase_layer_verdict.md`（五判決）· `02_findings_and_deltas.md`（方法學 finding）· `03_escape_map.md`（逃生圖）·
`04_residuals.md`（第二輪）· `05_global_n.md`（第三輪 E4/E5）· `06_n4_global_closure.md`（第四＋五輪 n=4 全域閉合）·
`07_script_chain.md`（劇本鏈）· `08_handoff_adjudication_20261228.md`（2026-12-28 收尾：入站裁定＋審計）· `09_sq1_sequential_bound.md`（SQ1 序貫界）· `10_sq2_c2i_exact.md`（SQ2 C_2I）· `11_sq3_fixed_axis.md`（SQ3 固定軸）· `12_sq3_cpsat.md`（SQ3 CP-SAT）· `13_sq3_decision_query.md`（SQ3 判決查詢）· `14_sq3_gauge_reduction.md`（SQ3 gauge 化約 → K\*∈[71,80]）· `15_e5_correction_and_m5_attack.md`（E5 更正 ＋ n=5 攻擊 → max|M5| ∈ [640, 768]/120）

**四件套**：`problem_start.md` · `SESSION_START.md` · `README.md`（本檔）· `final_result.md` ｜ 時序索引：`01_problem_record.md`

**scripts/**（70 支 py/sh，全鏈自足；詳 `scripts/README.md`）
- 判定鏈（20）：`lib2i.py` · `00_contract` `01_relock` `02_phase` `03_tensor` `04_multiparty` `04b_window` `05_valueset`
  `06_escape` `07_audit`（A1–A16）`08_residuals` `09_global_n` `10_e5` `11_determinism` `12_n4_global` `13_party_window`
  `14_census_exact` `15_anti_convention` `16_windows_global` `17_windows_global_gpu` `18_windows_global_jit`
- driver（4）：`run_chain.sh`（dry-run 預設，49 條調用）· `run_r4_shards.sh` · `run_r4_closeout.sh` · `run_r5_ranges.sh`
- 探針（14）：`probe_quant` `probe_a4b` `probe_axisfamily` `probe_e4mask` `probe_relax` `probe_r7a_fix` `probe_v8_debug`
  `probe_anti_dbg` `probe_r4` `probe_r5` `bench_r5` `prof_r5` `probe_gpu` `probe_gpu2`
- 工具（4＋1）：`measure_engines.py` · `chain_audit.py` · `chain_audit_v1.py`（歸檔）· `19_doc_drift_audit.py`（文檔數字／引用審計）· `20_sq1_sequential_bound.py`（SQ1 序貫界）· `21_sq2_c2i_exact.py`（SQ2：C_2I GF(2) 精確）· `22_sq3_fixed_axis_search.py`（SQ3 固定軸組；＋歸檔 `_v1`）· `23_sq3_cpsat.py`（SQ3 CP-SAT 雙界）· `24_sq3_cpsat_decision.py`（SQ3 判決查詢）· `25_sq3_gauge_reduction.py`（SQ3 gauge 化約：599 變數系統）· `26_sq3_lp_bound.py`（SQ3 parity-polytope LP 鬆弛 → 1.5）· `27_sq3_sat_probe.py`（SQ3 Cadical SAT 探針）· `28_sq3_cms_probe.py`（SQ3 CryptoMiniSat 探針）· `29_sq3_obstruction_packing.py`（SQ3 obstruction packing 檢查）· `30_sq3_daemon.py`（SQ3 長期 daemon／checkpoint）· `31_sq3_z3_probe.py`（SQ3 z3 探針）· `32_e5_global_attack.py`（n=5 攻擊）· `33_e5_deep_search.py`（n=5 深搜 → 640/120）· `34_e5_search_round18.py`（k=5 池、長搜、3-flip）· `35_e5_block5_exact.py`（精確 5-塊極大化）· `36_e5_round20.py`（4-flip 精確、池 k=6）· `37_e5_outer_exact_inner.py`（外層 8 維＋精確內層）· `38_e5_outer_block23.py`（外層 2/3-塊精確）· `39_symmetry_tiebreak.py`（tie rule 破對稱）· `40_e5_round24.py`（vertex-outer 池、飽和計數、640 剖面）· `41_e5_round25.py`（外層 SA、飽和集搜索）· `42_e5_round26.py`（deficit 引理、d≤7 區域）· `43_e5_round27.py`（對齊飽和 A(x)、S48 碰撞統計）· `44_e5_round28.py`（碰撞假說否證、無碰撞上限）· `45_e5_block6_exact.py`（6-塊精確 62⁶）

**data/**：`00_contract.json` … `16_windows_global.json`、`20`–`45`（SQ1–SQ3／E5；72 份 json；含 `12_shard_KKof12`、`16_shard_KKof12`、`45_block6_shard0`–`5`、`smoke/`、`frozen/`〔O222 凍結輸入 4 檔〕）· `16_r5_manifest.sha256`（80 條雜湊）
**logs/**：`00_…`–`18_…`（各輪）· `17_check_g1.out` · `18_engine_measure.out` · `19_chain_audit.out` · `19_doc_drift_audit.out`
**scratch/**：`manifests/`（round manifests ＋ revA 分片，附 PROVENANCE）· `r5_part_*.npz`（8 個 checkpoint）

## 重跑指令

```bash
bash scripts/run_chain.sh                    # dry-run：印全鏈 49 條調用（零副作用）；--execute 才真跑
/usr/bin/python3 scripts/07_audit.py         # 審計 A1–A16（19/21 PASS；2 FAIL 皆環境儀器）
/usr/bin/python3 scripts/chain_audit.py      # 鏈條完整性 → VERDICT: CHAIN COMPLETE
/usr/bin/python3 scripts/19_doc_drift_audit.py  # 文檔數字／引用漂移 → C1–C5
sha256sum -c data/16_r5_manifest.sha256      # 不可變產物雜湊（全 OK）
```

## 依賴

上游：O222 `docs/45_no_go_boundary_charter.md`（唯讀）＋ `data/frozen/*`（O222 快照，4 檔）。
下游：無（O220／O227 兩封入站已 terminal 回執）。
