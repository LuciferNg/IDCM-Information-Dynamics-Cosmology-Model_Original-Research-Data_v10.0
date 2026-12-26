# O5 — 問題起始狀態 (problem_start)

**狀態**: 🟢 已閉合（本檔為問題入口；活文檔時序索引見 `01_problem_record.md`）

**PID**: v10.0/O5 ｜ **建立**: 2026-08-16 ｜ **最後同步**: 2026-12-25

---

## 一、問題陳述（原始）

IDCM 預測 60 個 A₅ 節點係「拓撲縫合節點」— 應該全部有溫度異常（冷或熱）。
已驗證大冷斑 (209°,-57°) = 節點 0。但其他節點有冇對應已知冷斑目錄?

**O5 目標: 對比公開冷斑/熱斑目錄（WMAP, Planck, 文獻）vs 60 節點位置，計算命中率同顯著性**

### 起始時嘅已知事實

| 量 | 值 | 來源 |
|:---|:---|:-----|
| 60 節點 | a5_nodes.txt (ICRS) | 08_a5_group_nodes.py（P4 上游）|
| 大冷斑 | (209°,-57°) = 節點 0 | 官方確認 |
| SMICA 冷斑 | -134.2 μK | 22_smica_smoothed.py（P4 上游）|
| 節點 47（次冷）| -123.4 μK | 26_anchor_control.py（P4 上游）|
| 節點 57（對徑）| +8.2 μK | 同上 |

**起始缺口**: 其餘 59 節點同公開目錄有冇對應？命中率係咪高於隨機（60 節點 5° 覆蓋）？

---

## 二、閉合結果（對照起始缺口）

```
節點 0 (大冷斑) = 唯一跨尺度一致命中 (1.0°/3.0°/5.0°; 3.0° = -145.0 μK)
其餘 59/60 節點 = 冇對應目錄冷/熱斑（命中率 = 隨機水平）
```

| 量 | 值 | 判定 |
|:---|:---|:-----|
| 隨機覆蓋率 | 11.4%（60 × 5° 圓盤, MC 200k）| — |
| 文獻確認冷斑命中 | 1/2（大冷斑）| 🟢 |
| SMICA 自建目錄 | 15 冷 + 14 熱 → 1/15 冷 + 2/14 熱 | 🔴 隨機 |
| 全局 mean-nearest p | 0.042（大冷斑驅動）| 🟢 弱 |
| 減冷斑後 mean-nearest p | 0.072 | 🟡 唔顯著 |
| 節點 9 | 第二冷結構（三地圖 spread 2.6%; 26° 環 p=0.018; 10.0° 最冷 -90.3 μK）| 🟢 |
| 熱斑 F₆/F₇ | 距節點 8-9° | 🔴 唔喺節點 |
| 文獻「10+ 冷斑目錄」| 誤記；Cruz 2005 = astro-ph/0405341 只確認大冷斑 + Table 4 子斑 | 📝 |

**下游**: O27（node47 前景）· O28（gp10 mask）· O29（p=0.072 分解）· O52（潛伏冷斑）— 見 `O5_OPEN_ISSUES.md`
**上游**: O2 / P4（SMICA 地圖、熱斑方法、a5_nodes 節點表）

---

## 三、驗證與文檔（最新 2026-12-25）

- 驗證：`07_verify` 12/12 · `12_file_verify` 37/37 · `14_audit_independent` 108/108 · `01_fetch_catalogs` 重跑 md5 不變 · 02-13 重跑鏈全 exit=0
- 審計／裁定：`AUDIT_20260911.md` · `AUDIT_VERIFY_20261225.md` · `REGISTER_INBOUND_20261225.md` · `PATH_HYGIENE_HANDOFF_20261225.md`
- 結果全文：`final_result.md` · `NN_results.md` · `NODE9_ANALYSIS.md` · `FULL_RERUN_LOG.md` · `VERIFIER_RESULT.md`
- 推導文檔層（S1–S8）：`02_derivation_geometry_coverage.md` … `09_derivation_verification_chain.md`
- 輸入 provenance：`data/README_input.md`
- register：incoming 6、待承接 0（closed 2026-10-20）
