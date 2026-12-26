# O5 — 冷斑 Catalogue 對比

## 狀態: 完成 (2026-08-17)

**問題**: 除咗大冷斑 (節點 0)，其他 59 個 A₅ 節點有冇對應公開冷斑/熱斑目錄？

**答案**: 只有節點 0 跨尺度一致命中。其他節點冇對應目錄冷斑/熱斑 (命中率同隨機冇分別)。

## 關鍵發現

1. 📝 文獻無「10+ 冷斑目錄」— Cruz 2005 (astro-ph/0405341) 只確認大冷斑
2. 🟢 節點 0 = 大冷斑，距離 0.00°，三尺度 (1.0°/3.0°/5.0°) 一致命中
3. 🔴 SMICA 自建目錄 15 冷 + 14 熱，只有 1 冷 + 2 熱命中 (隨機水平)
4. 🟡 全局 mean-nearest p=0.042 弱信號，主要由大冷斑驅動
5. 🔴 熱斑 F₆/F₇ 距離節點 8-9°，唔喺節點上

## 快速開始

```bash
# 完整 pipeline
python3 scripts/01_fetch_catalogs.py     # 文獻目錄
python3 scripts/02_smica_catalog.py      # SMICA 5.0° 目錄
python3 scripts/03_match_nodes.py        # 位置對比
python3 scripts/04_significance.py       # 顯著性
python3 scripts/05_scale_check.py        # 尺度匹配
python3 scripts/06_cross_scale_match.py  # 交叉尺度
python3 scripts/07_verify.py             # 雙重驗證
python3 scripts/08_node9_deepdive.py     # node9 多尺度
python3 scripts/09_node9_null.py         # node9 環空檢驗
python3 scripts/10_node9_hop.py          # node9 hop 統計
python3 scripts/11_node9_crossmap.py     # node9 三地圖
python3 scripts/12_file_verify.py        # FILE SIMULATION VERIFIER (37/37 ✅)
python3 scripts/13_open_issues.py        # 開放問題現狀核查
python3 scripts/14_audit_independent.py  # 獨立審計（108/108 ✅）
python3 scripts/15_derivation_doc_check.py  # 推導文檔層核對（83/83 ✅）
```

詳細結果: [NN_results.md](NN_results.md) · [NODE9_ANALYSIS.md](NODE9_ANALYSIS.md) · [FULL_RERUN_LOG.md](FULL_RERUN_LOG.md) · [VERIFIER_RESULT.md](VERIFIER_RESULT.md) · 問題記錄: [01_problem_record.md](01_problem_record.md)

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 標準檔 | — |
| `SESSION_START.md` | 標準檔 | — |
| `final_result.md` | 標準檔 | — |
| `scripts/` | 17 個腳本（01–15 + 2 master）| — |
| `02`–`09_derivation_*.md` | **推導文檔層 8 份**（S1–S8）| ✅ |

## 推導文檔層（2026-12-25 補齊）

| 步 | 文檔 | 內容 |
|:--|:--|:--|
| S1 | [02_derivation_geometry_coverage.md](02_derivation_geometry_coverage.md) | 節點幾何＋隨機覆蓋基線（11.4159%）|
| S2 | [03_derivation_catalog_construction.md](03_derivation_catalog_construction.md) | 文獻＋SMICA 目錄構造（35 spots）|
| S3 | [04_derivation_match_statistics.md](04_derivation_match_statistics.md) | 匹配／命中率（8/35）|
| S4 | [05_derivation_rotation_null.md](05_derivation_rotation_null.md) | 1000 旋轉 null（p=0.042/0.072）|
| S5 | [06_derivation_cross_scale.md](06_derivation_cross_scale.md) | 交叉尺度（node0 唯一）|
| S6 | [07_derivation_node9.md](07_derivation_node9.md) | node9 第二冷結構（p=0.018）|
| S7 | [08_derivation_null_results.md](08_derivation_null_results.md) | 負面結果／陷阱 |
| S8 | [09_derivation_verification_chain.md](09_derivation_verification_chain.md) | 驗證鏈 |

核對器：`scripts/15_derivation_doc_check.py` — **83/83 PASS**（A 存在／B needle／C 獨立重算／D 撤回語境／E 溯源＋零孤兒）

---

## 2026-12-25 同步（全鏈 audit-verify + register 處理）

- **驗證（2026-12-25 實跑）**：`01_fetch_catalogs` 重跑 md5 不變；`07_verify` **12/12**；`12_file_verify` **37/37**；`14_audit_independent` **108/108**（`data/audit_independent_20261225.log`）；重跑鏈 `data/audit_rerun_20261225.log`（02-13 全 exit=0）
- **上游 a5_nodes 審計裁定**：a5_nodes = RID 正典選圖（O137 chiral 60-orbit）；O5 零引用 δ3/軸/19.4682 ⟹ 零影響 → `REGISTER_INBOUND_20261225.md`
- **路徑衛生**：/tmp raw maps → repo `RAW_DIR`（p14 全域路由表）；02 `BASE_DIR` NameError 修復 → `PATH_HYGIENE_HANDOFF_20261225.md`
- **register**：incoming 6（4 handed_off + 2 handoff_receipt），待承接 **0**
- **審計／記錄新檔**：`AUDIT_20260911.md`（09-11 審計）· `AUDIT_VERIFY_20261225.md`（本輪）· `data/README_input.md`（輸入 provenance）
- **問題入口**：`problem_start.md`（2026-12-25 建立）
