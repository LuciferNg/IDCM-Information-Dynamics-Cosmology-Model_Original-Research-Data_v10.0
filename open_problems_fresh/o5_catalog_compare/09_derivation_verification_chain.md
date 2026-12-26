# O5 推導 09 — S8: 驗證鏈與審計

> **來源腳本**: `scripts/07_verify.py` · `scripts/12_file_verify.py` · `scripts/14_audit_independent.py` · `scripts/15_derivation_doc_check.py`
> **性質**: 推導鏈 S8（全鏈驗證／審計）
> **下游**: `AUDIT_20260911.md` · `AUDIT_VERIFY_20261225.md` · `final_result.md`

## S8.1 驗證層級

| 層 | 腳本 | 範圍 | 結果 |
|:--|:--|:--|:--:|
| L1 雙重驗證 | `07_verify.py` | 節點／目錄／匹配核心值 | **12/12 PASS** |
| L2 檔案模擬 | `12_file_verify.py` | 文檔／數據檔案一致性 | **37/37 PASS** |
| L3 獨立審計 | `14_audit_independent.py` | A–K 組 108 checks（幾何、目錄、p 值、node9、框架、文檔引述）| **108/108 PASS ×2** |
| L4 推導文檔層 | `15_derivation_doc_check.py` | 8 份推導文檔 A–E（存在／needle／獨立重算／撤回語境／溯源）| 見 §S8.3 |

## S8.2 全鏈重跑（2026-12-25）

| 步驟 | 結果 |
|:--|:--|
| `01_fetch_catalogs.py` | exit=0；`literature_catalog.json` md5 **不變**（`b95b203a…`）|
| `03/04/05/06/08/09/10/11/13/02` | **10/10 exit=0**（03 1s · 04 1s · 05 45s · 06 406s · 08 9s · 09 5s · 10 2s · 11 232s · 13 2s · 02 159s）|
| `07_verify.py` | 12/12 PASS |
| `12_file_verify.py` | 37/37 PASS |
| `14_audit_independent.py` | 108/108 PASS（重跑前 + 重跑鏈後各一次）|

日誌：`data/audit_rerun_20261225.log` · `data/audit_independent_20261225.log` · `data/audit_independent_20261225_run2.log`。

## S8.3 推導文檔層核對（15 A–E）

| 檢查組 | 內容 | 判定 |
|:--|:--|:--:|
| A 存在 | 8 份推導文檔存在且 >800 chars | ✅ |
| B needle | 每份文件關鍵數值逐項命中 | ✅ |
| C 獨立重算 | 由節點檔／目錄／數據 JSON 從頭算（唔靠文件自證）| ✅ |
| D 撤回語境 | 舊錯值必須連「撤回／禁引／作廢」字樣 | ✅ |
| E 溯源 | 每份文檔提及支撐腳本且腳本存在 | ✅ |

## S8.4 一次性 register 動作支（永不入重跑清單）

- `register.py handoff --receipt`（4 條，2026-12-25 18:26）屬**一次性 register 動作**；
  只做 `ast.parse` 存在性檢查，唔納入數據重跑鏈（見 `idcm-register-discipline` §1b-ter）。
- `01_fetch_catalogs.py` 屬**外部取數支**（7 篇論文 PDF），重跑結果 md5 不變 ⟹ 可視為冪等；但仍標「網絡依賴」。

## S8.5 判詞

| 項 | 判定 | 依據 |
|:--|:--:|:--|
| 全鏈一致 | 🟢 | 10/10 exit=0；三次驗證全 PASS |
| 無漂移 | 🟢 | 14 audit 108/108（重跑前後各一）|
| 文檔層完備 | 🟢 | 15 A–E 全 PASS |
| O5 狀態 | 🟢 已閉合 | 2026-10-20 收案；register 待承接 0 |

> 本文全部數值由 `scripts/15_derivation_doc_check.py` 核對。