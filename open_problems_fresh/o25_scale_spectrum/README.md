# O25 — 溫度尺度譜（CMB 節點信號隨平滑尺度 ＋ node9 大尺度冷結構）

## 狀態: 🟢 已閉合（零新常數；外部驗證 E1–E3 待數據）

**問題**: CMB 60 節點溫度信號隨平滑尺度（0.3°–30°）嘅完整行為？衰減有冇結構？node9 大尺度主導嘅物理來源？

**答案**: 冷熱差 = **雙指數衰減** `|ΔT(θ)| = 23.5·e^(−θ/0.667°) + 32.1·e^(−θ/8.32°) + 2.9 μK`（BIC −31.7，勝單指數 +42.9）；`τ₁ = 2/3 = 44/66 = K_chain/K_tree`（dev 0.15%）。主導權由冷斑（細尺度）轉移至 node9（大尺度，10° rank 1/60），後者經判別檢驗 ＋ 模式分解確認為 **l=3 octupole 大尺度冷相位帶**（冷區中心 197.74°, −20.26°, l=3 = −30.0 μK, z=−2.04σ）上嘅**透明晶格節點** — O21 透明度框架與大尺度 CMB 模式完全統一。

## 關鍵發現

1. 🟢 **雙指數**（非單指數／非冪律）：τ₁ = 2/3（44/66）；τ₂ = 2×4.17° = 8.34（dev 0.19%）
2. 🔴 **ΔE0 比例 V 形判否**（數值可重現：最小值 5.0° = 0.352，θ* = 6.13°；20° 回升 1.024）— 只存在於組件分離地圖，**raw HFI 100/143/217 GHz 方向相反**（下游 O52 VERDICT_C 判為前景處理假象）
3. 🟢 **主導權轉移**：#47（細尺度，前景）→ #0 冷斑（2°–5°）→ **#9 node9**（10°，rank 1/60，三地圖一致）
4. 🟢 **node9 區域**：10° z=−2.56σ ／ 15° −2.32σ ／ 20° −1.89σ；全天空 20° 盤 rank 15/300
5. 🟢 **冷區中心 ≠ node9**（距 18.89°）：真中心 (197.74°, −20.26°)，距冷斑 37.7°，最近 A₅ 節點 node33（7.30°, z=−0.74σ 無對齊）
6. 🟢 **l=3 octupole 主宰**：冷區中心 −30.0 μK（z=−2.04σ）；減 l≤6 後完全消失（−2.1 μK）
7. 🔴 **「熱環」判否 ISW**：徑向峰 41–52°（非節點間距 26°）；係 l=3 冷熱邊界，**唔係 supervoid 熱環**（判詞經 07/08 修正 05/06）
8. 🟢 **Eridanus supervoid 排除**：距冷區中心 29–42°
9. 🟢 **node9 = 透明節點（O21）坐落 l=3 冷相位帶**：細尺度高斯（z=−1.46σ）＋ 大尺度冷區，兩框架互補
10. 🟡 **誠實邊界**：node9 單點 bootstrap z=0.06σ 唔顯著；只有**區域平均**顯著

## 快速開始

```bash
python3 scripts/rebuild_cache_o3.py            # 前置基建：建 data/smooth_cache_o3（30 檔，~25 分鐘）
python3 scripts/01_scale_spectrum.py           # 主尺度譜（10 尺度 × 3 地圖）
python3 scripts/02_decay_and_structure.py      # 雙指數擬合 ＋ ΔE0 V 形 ＋ Welch
python3 scripts/05_node9_dominance.py          # node9 大尺度 ＋ 區域 z
python3 scripts/06_large_scale_extend.py       # 延伸 0.3°–20°
python3 scripts/10_discriminant_tests.py       # 4 判別測試（剖面／排名／環帶／獨立性）
python3 scripts/13_node9_synthesis.py          # 冷區中心搜尋 ＋ O1–O25 合併
python3 scripts/16_mode_decomposition.py       # l=1–10 模式分解（l=3 主宰）
python3 scripts/19_l3_axis_alignment.py        # l=3 軸 vs A₅ 對齊檢驗
python3 scripts/22_verify_final.py             # 最終 7/7

# 驗證／審計層
python3 scripts/04_verify.py                   # 167/167
python3 scripts/08_verify_supplement.py        # 69/69
python3 scripts/11_verify_discriminant.py      # 9/9
python3 scripts/17_verify_synthesis.py         # 10/10
python3 scripts/23_crosscheck.py               # 15/15（文檔 vs data）
python3 scripts/09_final_plots.py               # 繪圖：全譜（figs 05-06）
python3 scripts/12_discriminant_plots.py        # 繪圖：徑向剖面／熱環（figs 07-08）
python3 scripts/24_audit_verify.py             # A–F 六層全鏈審計
python3 scripts/25_number_drift_scan.py        # 數字溯源（doc token ↔ data）
```

詳細結果: [final_result.md](final_result.md) · [02_results.md](02_results.md) · [07_mode_structure.md](07_mode_structure.md) · [08_final_synthesis.md](08_final_synthesis.md) · 問題入口: [problem_start.md](problem_start.md) · 時序索引: [01_problem_record.md](01_problem_record.md) · 審計: [AUDIT_VERIFY_20261226.md](AUDIT_VERIFY_20261226.md) · 入站: [REGISTER_INBOUND_20261226.md](REGISTER_INBOUND_20261226.md)

## 檔案

| 檔案 | 描述 |
|:----|:-----|
| `01_problem_record.md` | 標準檔（含 **22 步推導時序索引**；append-only 歷史）|
| `SESSION_START.md` | 標準檔（含 2026-10-02 幽靈交接 ＋ 2026-12-26 處理狀況）|
| `final_result.md` | 標準檔（RESULT_TEMPLATE 格式）|
| `problem_start.md` | 問題入口（起始缺口 ↔ 閉合對照 ↔ 殘留）|
| `README.md` | 本檔 |
| `02–09_*.md` | 推導文檔：結果／延伸＋τ／文獻／判別／合併／模式結構／最終合成／全面驗證 |
| `AUDIT_VERIFY_20261226.md` | A–F 全鏈 audit-verify 報告 |
| `REGISTER_INBOUND_20261226.md` | register 入站／回執裁定 |
| `scripts/` | 26 支（01–23 推導鏈、24–25 審計層、`rebuild_cache_o3.py` 前置基建）|
| `data/` | 13 個分析 JSON ＋ `smooth_cache_o3/`（30 平滑檔）＋ `smooth_cache_large/`（15 檔）＋ `raw_maps/`（唯讀 symlink）|

---

## 2026-12-26 同步（污染剔除 ＋ 全鏈 audit-verify ＋ 路徑衛生）

- **污染剔除**：失敗 session `20260821_074120_83ecf337` / `20260821_075401_a62aa309`（403 額度不足中斷）之殘留掃描 — `02_plots.py`（失敗 session 產物）**已不存在**；`01_scale_spectrum.py` 內查無 symlink／`o5_catalog_compare` 邏輯（已被後續 session 重寫）⟹ **scripts 層污染 0**
- **缺件補齊**：`problem_start.md`、`README.md`、`logs/` 本輪新建；`AUDIT_VERIFY_20261226.md`、`REGISTER_INBOUND_20261226.md` 新建
- **路徑衛生**（2026-10-02 幽靈交接）：`/tmp/cache_o3` → `data/smooth_cache_o3/`；raw 讀取 → `data/raw_maps/`（相對 symlink）；共 7 支腳本同步改；`/tmp` 寫入點 **0**
- **審計數字**：見 `AUDIT_VERIFY_20261226.md`（現算，非抄舊值）
- **判詞**：不變（🟢 已閉合）；零推導改動、零數值改動 ⟹ 下游零重算

## 2026-12-26 全鏈審計結果

- **AUDIT RESULT 27/27 PASS**（`scripts/24_audit_verify.py`，rc=0）：A 檔件 7／B 重跑 2／C 首原理 8／D 判詞 5／E register 2／F 版式 3
- **數字溯源 untraceable = 0**（`scripts/25_number_drift_scan.py`）：426 token，354 可溯源，44 白名單（逐條附理由）
- **生產支 PASS 總和 277**（04:167＋08:69＋11:9＋17:10＋22:7＋23:15）— 與原輪一致 ⟹ 零漂移
- **修 4 個 producer 輸出 bug**（真斷鏈）：`10` T3_ring 寫死 None、`02` Welch 只 print、`02` 冷斑擬合無 producer、`06` 區域 z 只 print
- **修 1 處文檔數字漂移**：`08` l=3 冷極 b `65.4` → 實 `65.3457`（應 65.3），已附 🔧 更正註
- **下游判詞降級 1 項**：ΔE0 子命題（O52 VERDICT_C，raw 多頻譜方向相反）→ 🔴