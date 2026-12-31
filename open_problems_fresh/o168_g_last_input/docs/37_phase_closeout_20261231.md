# docs/37 — 階段性 closeout（12-31 全鏈重跑）

日期: 2026-12-31
驅動: `scripts/run_chain.sh --execute`（全鏈，37 支 + L2/L3）

## 一、全鏈結果（真實輸出）

| 項 | 數 |
|:--|:--|
| scripts 01–37 產物 | 37 個 `.out`（logs/verify/） |
| 有 PASS 匯總者 | 36 支（30_blind_test_1749 用判決格式） |
| 檢查項總數 | **483** |
| PASS | 479 |
| FAIL | **4**（皆誠實否定：23_etaB 3 條、32 T2 1 條） |
| L2 | 11/11，FAIL 0 |
| L3 | **53/53**，FAIL 0 |

## 二、12-31 當日新增（本日四輪）
- docs/35 + 36/37（3049 搜查；撤回「無結構路徑」過度宣稱）
- docs/36（PSLQ/CF/e 逼近；P6 重述為「為何 2lnφ+ln(27/26) ≈ 1」）
- docs/29 §九（audit 閘 catch-up；L2 52 keys、L3 53 claims）
- 記錄 row 42–44、final_result 17–19

## 三、殘留（唯一）
- **P6 e 底**：🔴 未解。3049 身份未識別（非「無結構」）。
- 統一規律（單一 f）🔴；N 整數身份 = 近似。
- M₀ 標度屬 O38/m0-scale（register 已發還）。

## 四、狀態
- O168 `state=partial` / `verdict=partial`，保持開放。
- git 乾淨（本輪 commit 前後檢查）。

## 五、發現並修正：driver 雙寫 bug
- `run_chain.sh` 用 `> data/run_l2.log` 重定向，但 L2 自己又 `write_text` 同一檔
  ⟹ 兩者撞位 → log 尾出現 **2604 NUL 填充**（4563 bytes，git 判 binary）
- 修正：L2/L3 兩行改 `run "/dev/null"`（腳本自身 write_text 已寫回正典 log）
- 重跑：data/run_l2.log 1702 bytes / 0 NUL；run_l3.log 5081 / 0 NUL；檢查項 11 & 53 FAIL 0
