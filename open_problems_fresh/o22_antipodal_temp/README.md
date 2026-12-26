# O22 — 對徑對溫度行為 (30 對近對徑, A₅ 節點網絡)

## 狀態: 🟢 已閉合（H1 無相關 接受；弱反相關趨勢 🟡）

PID v10.0/O22 ｜ 建立 2026-08-17 ｜ 最後同步 2026-12-26

## 問題陳述

A₅ 60 節點網絡 (`Rhombicosidodecahedron`, V=60 / E=120, 4-regular) 存在 **30 對近對徑對**
（角距離全部 **174.66°** ≠ 180°，全部同色，全部 hop 和 = 8）。
問題：對徑對嘅溫度係咪傾向反相關（一冷一熱）、無相關、定係同色強制嘅正相關？

## 一頁摘要

**已閉合**：30 對近對徑嘅 Spearman **ρ = −0.3001（p = 0.1071）** ⟹ 無統計顯著相關，**H1 接受**。
A₅ 幾何強制對徑配對（多面體 antipodal involution，30 條 diameter）**但唔決定溫度配對** ——
幾何決定位置，唔決定溫度。T_i×T_j 符號 19 負 / 11 正（63.3%，bootstrap 50.4%，p=0.105）；
\|ΔT\| mean 55.99 μK（bootstrap 49.82，p=0.211）；T_sum mean −2.50 μK（近 0）。

**🟡 弱反相關趨勢**：所有 hop 分層皆負（d2↔d6 ρ=−0.43、d4↔d4 ρ=−0.37），觀察值落 bootstrap 5.6 百分位
（one-tailed p=0.056），邊際但未達 5%。

**⚠️ 高緯 vs 銀河盤符號反轉（三地圖確認真實）**：高緯（|b|≥20°，19 對）ρ=−0.2719 vs
銀河盤（|b|<20°，11 對）ρ=+0.2091。用 SMICA（needlet ILC）/ NILC（needlet independent）/
Commander（Bayesian Gibbs）三種獨立 foreground cleaning 重做，總ρ範圍 0.0160、高緯範圍 0.0053、
銀河盤範圍 0.0364 ⟹ **符號反轉係真實 CMB 大尺度特徵，非前景污染**；機制（偶極/四極殘餘投影）未導出。

**🔴 冷斑對徑非熱斑**：冷斑 #0 = −134.19 μK，對徑 #57 = **+8.21 μK**（弱暖），ΔT = −142.40 μK。
純偶極場會給 ρ=−1、T_sum≡0；觀察 ρ=−0.30、T_sum std=55.70 μK ⟹ 偶極分量最多解釋 ~30% 方差。

**硬邊界**：A₅ 幾何只給 30 對，分層後每層 n ≤ 19 ⟹ 任何分層結論都**不可能達 5σ**（幾何限制，非數據不足）。

## 判詞對照

| 項 | 判 | 文檔 |
|:--|:--|:--|
| 30 對對徑對幾何（174.66° / 同色 / hop 和=8） | 🟢 | `03_derivation.md` §3 步驟 1 |
| Spearman ρ=−0.3001, p=0.1071 ⟹ H1 接受 | 🟢 | `02_results.md` §2 |
| Bootstrap 10,000 次隨機對照 | 🟢 | `03_derivation.md` §3 步驟 3 |
| Hop 組合分層（全部負、全部唔顯著） | 🟡 | `02_results.md` §3 |
| 高緯/銀河盤符號反轉 | 🟡 真實但機制未導出 | `02_results.md` §4b |
| 三地圖交叉驗證（符號反轉非前景） | 🟢 | `02_results.md` §4b |
| 冷斑對徑 ≠ 熱斑 | 🔴 否證偶極模型 | `02_results.md` §6 |
| H3（同色正相關） | 🔴 拒絕 | `02_results.md` §假說判定 |

## 檔案索引（全路徑：`open_problems_fresh/o22_antipodal_temp/`）

**四件套＋索引**：`problem_start.md`、`SESSION_START.md`、`README.md`（本文）、`final_result.md`、
`01_problem_record.md`（append-only 時序＋推導時序索引）、`02_results.md`（結果摘要）、
`03_derivation.md`（推導過程）

**腳本（5 支）**：`scripts/01_antipodal_correlation.py`、`scripts/02_cross_map_verification.py`、
`scripts/97_audit_verify.py`（54/54，A–F 六層）、`scripts/98_doc_audit.py`（91/91）、`scripts/99_verify.py`（62/62）

**數據（2 份）**：`data/results.json`、`data/cross_map_results.json`

**上游數據（非本地）**：O3 `o3_node_temperatures/data/node_temps.txt`、
`cmb_cold_spot/data/a5_nodes.txt`、`o5_catalog_compare/data/smooth_cache/*_smooth4.17.fits`

**Log**：`logs/<script>.txt`（每支一份）

## 重跑指令

```bash
cd open_problems_fresh/o22_antipodal_temp
mkdir -p logs
for s in scripts/*.py; do /usr/bin/python3 "$s" > "logs/$(basename $s .py).txt" 2>&1; echo "$s rc=$?"; done
```

## 依賴

上游：**O3**（`o3_node_temperatures` — 60 節點溫度 + BFS/著色）／`cmb_cold_spot`（`a5_nodes.txt`）／
`o5_catalog_compare`（三地圖 4.17° smooth cache）／**O6**（`o6_antipode_check` — 對徑點初步 11/30 同號觀察）

下游：無（本 O 無下游依賴）

★ 本 README 唔作狀態權威；狀態以 `final_result.md` 與 register 為準。