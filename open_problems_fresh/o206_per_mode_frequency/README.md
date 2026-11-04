# O206 — 逐模式頻率 (Per-Mode Frequency)

> **狀態**: 🟡 partial — Reopened + audit-verify r3 完成（2026-11-04）
> **verdict**: `partial` — f(n) 假說證偽；正確框架 `m = M₀·γ_n·C_f`（CSSG-v3 承接）
> **前置**: O51 → O159 → O169 → O180 → O203 → O136
> **下游**: CSSG-v3（質量閉合）｜O207（玻色塔盲測）｜O215（宇宙預算）｜O233（C_f 生成器）

## 一句結論

逐模式頻率 `ω_n = μ²·f(n)` 假說**已證偽**（秩診斷 Spearman=1.000）：缺口唔喺頻率層，
而喺映射層；`|Δm|^α`（RMS 0.5872）正交降級，簇結構 = A₅ 模式分配偽影。

## 驗證狀態

- L1：32 scripts / 189 checks（PASS 182 + 誠實 FAIL 7）
- L2：29/29（獨立重推導，mpmath dps=40；含 Σγ=2N+2 恆等 N=2..200）
- L3：30/30；測量機制 O206↔O212 🟢 診斷性閉合（docs/49）
- L3：28/28（6 份核心文檔 100%）｜ L3b：41 份文檔全覆蓋 / 1,066 數字 / ORPHAN 0 / 斷鏈 0
- data 決定性：28/28 sha256 一致
- 開放問題：`docs/48_open_problems_inventory.md`

## 目錄

- `01_problem_record.md` — 正本（問題、時序索引、審計節、水位）
- `final_result.md` — 活摘要
- `SESSION_START.md` — 第 1 輪不可變快照
- `docs/` — 47 份推導／判決文檔（docs/01 = 路徑指標）
- `scripts/` — 30 支推導＋2 支驗證＋`run_chain.sh` driver
- `data/` — 28 份 JSON + `MANIFEST.json` + 27 份正典 log

## 重跑

```bash
bash scripts/run_chain.sh            # dry-run（列出次序）
bash scripts/run_chain.sh --execute  # 真跑 L1 → L2 → L3
```

## 移交

| 項目 | 去向 |
|:--|:--|
| 質量框架閉合 | CSSG-v3 |
| 玻色塔 44 模式盲測 | O207 |
| 宇宙預算 3/60,16/60,41/60 | O215 |
| C_f 生成器 / 輕子槽 | O233 |
| Σm_ν 分級 | O57 / CSSG-v3 |

> 十至十五輪（docs/33–43、scripts/29–39）已於 2026-10-06 轉移 O233；本目錄不再包含。