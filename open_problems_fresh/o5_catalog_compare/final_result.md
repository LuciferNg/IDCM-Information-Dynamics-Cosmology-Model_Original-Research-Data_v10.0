# O5 — 冷斑 Catalogue 對比

## 狀態: 🟢 已閉合

## 結論
除大冷斑（節點 0）外，其餘 59 個 A₅ 節點冇對應任何公開冷斑/熱斑目錄 —
命中率同隨機冇分別；節點 9 經深挖確認係第二冷結構（三地圖一致）。

## 關鍵結果
- 隨機覆蓋率 = 11.4%（60 節點 × 5° 圓盤，MC 200k）
- 文獻確認冷斑命中 1/2；SMICA 自建目錄 15 冷 + 14 熱 → 1/15 冷 + 2/14 熱（隨機水平）
- 全局 mean-nearest p = 0.042（弱信號，由大冷斑驅動）；減冷斑後 p = 0.072
- 節點 0 = 大冷斑：三尺度（1.0°/3.0°/5.0°）組件級唯一一致命中；3.0° = -145.0 μK
- 節點 9 = 第二冷結構：三地圖 spread 2.6%，26° 環 p = 0.018，10.0° 全網最冷 (-90.3 μK)
- 文獻「10+ 冷斑目錄」係誤記 — Cruz 2005 (astro-ph/0405341) 只確認大冷斑 + Table 4 子斑

## 依賴
O2（SMICA 地圖/熱斑方法）→ O5 → O27（node47 前景）→ O28（gp10 mask）→ O29（p=0.072 分解）→ O52（潛伏冷斑）

## 備註
- 熱斑 F₆/F₇ 距離節點 8-9° — 唔喺節點上（誠實負面結果）
- 驗證：07_verify 12/12 ✅ · 12_file_verify 37/37 ✅ · 14_audit_independent 108/108 ✅（2026-09-11）
- 已知瑕疵（不影響結論）：03_match_nodes node 欄位為最遠節點索引（argmin-dots），距離正確

## 2026-12-25 audit-verify 更新
- 全鏈重驗：`07_verify` 12/12 · `12_file_verify` 37/37 · `14_audit_independent` 108/108 · `01_fetch_catalogs` 重跑 md5 不變 · 02-13 重跑鏈全 exit=0（`data/audit_rerun_20261225.log`、`data/audit_independent_20261225.log`）
- 上游審計（a5_nodes 身份）：a5_nodes = RID 正典選圖；O5 零引用 δ3/軸/19.4682 ⟹ 結論不受影響（`REGISTER_INBOUND_20261225.md`）
- 路徑衛生：raw maps 改讀 repo `RAW_DIR`（p14 路由表）；02 `BASE_DIR` 修復（`PATH_HYGIENE_HANDOFF_20261225.md`）
- register：incoming 6、待承接 0
- 詳見 `AUDIT_VERIFY_20261225.md`
- **推導文檔層**（2026-12-25 補齊）：S1–S8 → `02_derivation_geometry_coverage.md` … `09_derivation_verification_chain.md`；核對器 `scripts/15_derivation_doc_check.py` 83/83 PASS
