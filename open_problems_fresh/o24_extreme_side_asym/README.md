# O24 — 極端節點匹配不對稱

**狀態**: 🟢 已閉合 ｜ **PID**: v10.0/O24 ｜ **建立**: 2026-08-17 ｜ **最後同步**: 2026-12-26

## 一頁摘要

冷端（最冷 10）冷色匹配 **8/10**（p=0.0547，邊緣不顯著）vs 熱端（最熱 10）熱色匹配 **6/10**（p=0.3770，純隨機）嘅不對稱 **無統計意義**（Fisher p=0.1698, OR=6.00）。冷端 8/10 係冷斑（節點 0, −134.19 μK, 冷色）selection artifact — 剔除後 **7/9**（p=0.0898），mean|T| 由 1.16x 跌至 **1.05x** 接近對稱。

**判詞**：H1（無不對稱）接受；H2（冷端真實）、H3（冷斑主導有殘餘）拒絕。

## 檔案索引

四件套 ＋ 時序索引：
- `open_problems_fresh/o24_extreme_side_asym/problem_start.md` — 問題入口
- `open_problems_fresh/o24_extreme_side_asym/SESSION_START.md` — 啟動 ＋ handoff 處理記錄
- `open_problems_fresh/o24_extreme_side_asym/README.md` — 本檔（檔案索引、重跑、依賴）
- `open_problems_fresh/o24_extreme_side_asym/final_result.md` — 結論摘要（極簡）
- `open_problems_fresh/o24_extreme_side_asym/02_results.md` — 完整推導報告（七段）
- `open_problems_fresh/o24_extreme_side_asym/01_problem_record.md` — append-only 時序索引

腳本：
- `open_problems_fresh/o24_extreme_side_asym/scripts/01_extreme_asymmetry.py` — 主分析（Binomial / 剔除節點0 / mean|T| / 100k MC / Fisher）
- `open_problems_fresh/o24_extreme_side_asym/scripts/02_verify.py` — 獨立驗證（9 項斷言 ＋ 手動 Binomial）
- `open_problems_fresh/o24_extreme_side_asym/scripts/03_audit_verify.py` — 全鏈審計（腳本↔文檔覆蓋、數字溯源、時序）

數據：
- `open_problems_fresh/o24_extreme_side_asym/data/o24_extreme_asymmetry_results.txt` — producer = `scripts/01`
- `open_problems_fresh/o24_extreme_side_asym/data/o24_audit_verify.json` — producer = `scripts/03`
- 唯讀輸入 `open_problems_fresh/o3_node_temperatures/data/node_temps.txt` — 60 節點溫度（O3 產物，非本目錄宣告）

## 重跑指令

```bash
cd open_problems_fresh/o24_extreme_side_asym
/usr/bin/python3 scripts/01_extreme_asymmetry.py   # 主分析 → data/o24_extreme_asymmetry_results.txt
/usr/bin/python3 scripts/02_verify.py              # 獨立驗證（全 ✅ 則 exit 0）
/usr/bin/python3 scripts/03_audit_verify.py        # 全鏈審計 → data/o24_audit_verify.json
```

**決定性**：Monte-Carlo 固定 `seed=20260821`（100,000 trials）⟹ `scripts/01` 兩跑 stdout 與 data 檔 byte-identical；`scripts/03` 兩跑 stdout 與 JSON 亦 byte-identical。

## 依賴

- **上游**: O3（60 節點 SMICA 溫度 ＋ BFS ＋ 著色）— 唯讀
- **同源姊妹**: O23（ΔE=0 符號匹配；著色 = BFS parity 結構解釋 §三）
- **冷斑閉合歸屬**: O5（目錄）/ O7（拓撲位元）/ O41（μK→能量）
- **下游**: 無（終端觀察型問題）

## 註

本 README 為檔案索引與重跑說明，**不作狀態權威**；狀態以 `final_result.md` ＋ register 為準。