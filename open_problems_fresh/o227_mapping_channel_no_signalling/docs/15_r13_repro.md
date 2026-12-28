# O227 R13 — 可重現性審計（R2–R12 全腳本重跑）

> 2026-12-28；凍結機器。腳本 `scripts/18_r13_repro.py`；`data/18_r13_repro.json`、`logs/18_r13_repro.out`（**3/3 PASS**）。

## 判決

| tag | 謂詞 | 實測 |
|:--|:--|:--|
| Q1 | 10 個腳本（08–17）重跑之 exit code | 全 **0** |
| Q2 | `data/*.json` ＋ `logs/*.out` 共 30 件之 sha256 重跑前後 | **全同**（changed = []、new = []）|
| Q3 | 每個 log 尾行 PASS 計數 vs 其 JSON 之 `n_pass/n_total` | 全對 |

## 結論

- **確定性**：R2–R12 全部 10 個腳本重跑輸出一字節不差 ⟹ 無隨機漂移、無時間依賴（刻意避免 `time.time()` 於判準路徑）。
- **一致性**：每輪 log 尾行與其 JSON 之 PASS 計數一致；JSON 與文檔數字此前已由 `05_r1_verify.py`（8/8）核對。
- 註：腳本 `18` 自身輸出（`data/18_r13_repro.json`、`logs/18_r13_repro.out`）排除於 Q2 比較之外（自指）。

## 殘留

- **N-f**（k=3 是否達 60）· **N-i′**（`F` 判準）· **N-b**（`p* = 1/√2`）。
