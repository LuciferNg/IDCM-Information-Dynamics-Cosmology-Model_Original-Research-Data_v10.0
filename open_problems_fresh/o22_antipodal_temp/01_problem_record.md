# O22: 對徑對溫度行為 — 30 對近對徑嘅相關性

> **來源**: O3 衍生 (o3_node_temperatures)
> **狀態**: ✅ 完成 (2026-08-20)
> **建立**: 2026-08-17

## 問題陳述

A₅ orbit 有 **30 對近對徑** (角距離 174.66°, 全部同色, 全部 hop 和=8)。但佢哋嘅**溫度行為未系統研究**:

- |ΔT| mean=56.0, median=38.6, max=178.7 μK
- T_i×T_j: 11 正 / 19 負
- 冷斑對 (#0↔#57): |ΔT|=142.4 μK

**對徑對係咪傾向反相關 (一冷一熱)? 定係無相關? 定係同色強制嘅正相關?**

## 已知數據

| 量 | 值 |
|:---|:---|
| 對數 | 30 |
| 角距離 | 全部 174.66° |
| 色 | 全部同色 |
| hop 和 | 全部 = 8 |
| \|ΔT\| mean | 56.0 μK |
| \|ΔT\| median | 38.6 μK |
| \|ΔT\| max | 178.7 μK (#23↔#40 或類似) |
| T_i×T_j 正/負 | 11 / 19 |

## 開放問題

1. **對徑對溫度相關性**: Spearman ρ(T_i, T_j) over 30 對? 對比隨機 30 對非對徑嘅相關性
2. **同色對徑對 vs 異色非對徑對**: 溫度行為有冇分別?
3. **對徑對嘅溫度和 vs 差**: T_i+T_j 分佈 (係咪接近 0 = 反相關)?
4. **大尺度模式測試**: 對徑對相關性反映 CMB 偶極/四極/大尺度模式?
5. **高緯度 4 節點嘅對徑對 (10↔25: 和=-1.3, 22↔32: 和=-27.8)**: 係咪特別「互補」?

## 方法

1. 用已有 node_temps.txt (唔使再平滑)
2. Spearman 相關 (30 對徑對 vs 隨機對照)
3. Bootstrap 對照: 隨機配對 30 對嘅 |ΔT| / 相關性
4. 按 hop 組合分層 (d0↔d8, d1↔d7, ...)
5. 高緯度/銀河盤分層

## 假說

- H1 (無相關): 對徑對溫度無系統關係 → A₅ 幾何只定位置, 唔定溫度
- H2 (反相關): 對徑點互補 (一冷一熱) → 大尺度模式 (偶極-like)
- H3 (同色正相關): 對徑同色對傾向同溫度符號

## 狀態

- [x] Spearman ρ (30 對徑對) — ρ=-0.3001, p=0.1071 🟢
- [x] 隨機對照 bootstrap — 10,000 次, ρ 喺 5.6 百分位 (邊際)
- [x] 按 hop 組合分層 — 全部負相關, 全部唔顯著
- [x] 高緯度/銀河盤分層 — 符號反轉 ⚠️

## 結論

**H1 (無相關) 接受** — 對徑對溫度無系統相關性。A₅ 幾何決定對徑配對, 但唔決定溫度配對。弱反相關趨勢 (ρ=-0.30) 邊際顯著, 反映可能有大尺度模式微弱信號, 但信噪比太低。詳見 `02_results.md`。

---

## 推導時序索引

> 記錄 O22 內部推導鏈嘅時序，禁止回溯污染。後續外部交叉驗證（O3-06）單獨標註，不視為 O22 推導步驟。

| 步驟 | 日期 | 內容 | 產出 | 狀態 |
|:---:|:---|:---|:---|:---:|
| 1 | 2026-08-17 | O22 建立，承接 O3 60 節點溫度 + 30 對徑對幾何 | `SESSION_START.md`, `01_problem_record.md` | ✅ |
| 2 | 2026-08-20 | Spearman ρ + 10,000 bootstrap 隨機對照 + hop/高緯分層 | `scripts/01_antipodal_correlation.py`, `data/results.json` | ✅ |
| 3 | 2026-08-20 | 三地圖交叉驗證（SMICA/NILC/Commander）→ 符號反轉係真實 CMB | `scripts/02_cross_map_verification.py`, `data/cross_map_results.json` | ✅ |
| 4 | 2026-08-20 | 獨立驗證 62/62 — 所有數字與重算一致 | `scripts/99_verify.py` | ✅ |
| 5 | 2026-08-20 | 結果報告完成，O22 閉合 | `02_results.md`, `final_result.md` | ✅ |
| 6* | 2026-09-11 | O3 後續交叉驗證（`o3_node_temperatures/06_antipodal_temp_check.md`）— 結論一致: 對徑對冇異常溫度差 🟡 | 外部文檔，非 O22 推導 | 🟡 參考 |
| 7 | 2026-12-26 | 文檔補齊輪（零推導改動、零數值改動）：補 `README.md`／`03_derivation.md`／`problem_start.md` + `logs/`；新增 `scripts/97_audit_verify.py`（A–F 六層，**54/54**，兩跑 byte-identical） | `README.md`, `03_derivation.md`, `problem_start.md`, `scripts/97_audit_verify.py`, `logs/` | ✅ |
| 8 | 2026-12-26 | register 同步：`state=open`（`state_source=inferred`, `backfilled=1`）→ `close --verdict closed`；待承接 0、`check` 對 O22 零命中 | register `v10.0/O22` = closed | ✅ |
| 9 | 2026-12-26 | 發現 3 處域外引用 O22 狀態 stale（非本主題檔，**只可 handoff，不擅自改**）：① `o6_antipode_check/final_result.md` L47 寫「O22 (狀態: open)」② `o3_node_temperatures/README.md` L82 寫「🟡」③ `o246_tan_sin_cos_tan_n_88/docs/03_open_scan_table.md` L110 寫「open」 | 已發 handoff → O6 / O3 / O246 | ✅ |
| 10 | 2026-12-26 | 上游新內容掃描：`o26_node57_region/03_antipodal_structure.md` L54/L85 載 k 值分層觀察（k=0 對徑對 r=+0.469 正相關 vs k=2 對 r=−0.415 負相關，n=4/6 太細）— O22 未做 k 分層，列為跨主題相關發現 | 記入殘留 AA4（歸屬 O26） | 🟡 |

**推導鏈**: O3 (60 節點溫度) → O22 (對徑對相關性) → 三地圖交叉驗證 → 閉合
**結論一致性**: O3-06 (09-11) 獨立確認 O22 結論 — 對徑對幾何強制但無溫度信號
