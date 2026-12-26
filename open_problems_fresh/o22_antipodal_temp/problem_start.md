# O22 — 問題起始狀態 (problem_start)

**狀態**: 🟢 已閉合（H1 無相關 接受；弱反相關趨勢 🟡）

**PID**: v10.0/O22 ｜ **建立**: 2026-08-17 ｜ **最後同步**: 2026-12-26 ｜ **前身**: O3-2（O3 衍生問題）

---

## 一、問題陳述（原始）

分析 A₅ 60 節點網絡中 30 對近對徑對（角距離 174.66°，全部同色，全部 hop 和 = 8）嘅溫度相關性。
（起始 prompt：`SESSION_START.md`「任務」— 對徑對係傾向反相關？無相關？定係同色強制嘅正相關？）

### 起始時嘅已知事實

| 量 | 值 | 來源 |
|:---|:---|:-----|
| 對徑對數 | 30 對 | O3 `scripts/17_antipodal_pairs.py` |
| 角距離 | 全部 174.66° | 同上（A₅ 群無反演，≠180°）|
| 著色 | 全部同色 | O3（`color = 1 − hop%2`）|
| hop 和 | 全部 = 8 | O3（BFS 直徑端點）|
| \|ΔT\| mean | 56.0 μK | O3 / O6 初步 |
| \|ΔT\| median | 38.6 μK | 同上 |
| \|ΔT\| max | 178.7 μK | 同上 |
| T_i×T_j 正/負 | 11 正 / 19 負 | 同上 |
| 冷斑對 (#0↔#57) | \|ΔT\| = 142.4 μK | O6 `03_derivation.md` §3 步驟 5 |
| 高緯 4 節點對 | #10↔#25 和=−1.3；#22↔#32 和=−27.8 | O3 `06_antipodal_temp_check.md` |

**起始缺口**：
1. 對徑對 Spearman ρ 從未計算（只有 11/30 同號率初步觀察）
2. 從未做 bootstrap 隨機對照
3. 從未做 hop 組合分層
4. 從未做高緯／銀河盤分層
5. 從未做三地圖（SMICA/NILC/Commander）交叉驗證
6. 從未有推導過程文檔

---

## 二、閉合結果（對照起始缺口）

```
30 對近對徑: ρ_Spearman = −0.300111, p = 0.107109
Bootstrap (10,000, seed=42): ρ = −0.01136 ± 0.18378, 觀察值 @ 5.6 百分位 (one-tailed p=0.056)
⟹ H1 (無相關) 接受；A₅ 幾何決定位置, 唔決定溫度配對
```

| 量 | 值 | 判定 |
|:---|:---|:-----|
| 對徑對幾何（30 對 / 174.66° / 同色 / hop 和=8） | 全部驗證 | 🟢 幾何強制（`Rhombicosidodecahedron` antipodal involution）|
| **Spearman ρ** | **−0.300111**（p=0.107109）| 🟢 H1 接受（無顯著相關）|
| Pearson r | −0.2611（p=0.1635）| 🟡 同方向 |
| Bootstrap ρ mean ± std | −0.01136 ± 0.18378 | 🟢 |
| Bootstrap ρ 95% CI | [−0.37131, +0.34890] | 🟢 |
| p(ρ_boot ≤ ρ_obs) | 0.0560 | 🟡 邊際（未達 5%）|
| \|ΔT\| mean | 55.9872 μK（boot 49.82，p=0.211）| 🟢 無異常 |
| \|ΔT\| median | 38.6240 μK | 🟢 |
| \|ΔT\| max | 178.6643 μK（#9↔#54）| 🟢 |
| T_i×T_j 負/正 | 19 / 11（63.33%；boot 50.42%，p=0.1046）| 🟡 弱反相關傾向 |
| T_sum mean | −2.4990 μK（近 0）| 🟢 |
| T_sum std | 55.7020 μK（boot 62.4929）| 🟢 |
| 高緯 ρ（19 對）| −0.271930 | 🟡 |
| 銀河盤 ρ（11 對）| +0.209091 | 🟡 符號反轉 |
| 三地圖一致性（總/高緯/銀河盤範圍）| 0.016018 / 0.005263 / 0.036364 | 🟢 符號反轉非前景污染 |
| #10↔#25 T_sum | −1.3262 μK | 🟡 近乎完美反相關（單對）|
| #22↔#32 T_sum | −27.7664 μK | 🔴 同向（無一致模式）|
| 冷斑 #0 / 對徑 #57 | −134.1893 / +8.2073 μK | 🔴 對徑非熱斑（否證偶極）|
| H3（同色正相關）| 方向相反（ρ 負）| 🔴 拒絕 |

**上游**: O3（`o3_node_temperatures` — 60 節點溫度 + BFS/著色；後續 `06_antipodal_temp_check.md` 2026-09-11 獨立交叉驗證，結論一致）· O6（`o6_antipode_check` — 對徑點初步觀察，11/30 同號）· `cmb_cold_spot`（`a5_nodes.txt`）· `o5_catalog_compare`（三地圖 smooth cache）
**下游**: 無（本 O 無下游依賴）

---

## 三、驗證與文檔（最新 2026-12-26）

- 驗證：`scripts/99_verify.py`（**獨立驗證 62/62** — 幾何 + 統計 + bootstrap + 三地圖 + 端點）·
  `scripts/98_doc_audit.py`（**文檔數字審計 91/91，零錯誤** — 逐份文檔 token 對回重算）·
  `scripts/97_audit_verify.py`（**A–F 六層全鏈審計 54/54**，兩跑 stdout byte-identical）
- 主分析：`scripts/01_antipodal_correlation.py`（幾何 + Spearman + bootstrap + 分層）·
  `scripts/02_cross_map_verification.py`（SMICA/NILC/Commander 三地圖交叉驗證）
- 推導文檔：`03_derivation.md`（八步推導：幾何 → Spearman → bootstrap → hop 分層 → 高緯/銀河盤 → 三地圖 → 高緯 4 節點 → 冷斑+偶極）
- 結果全文：`02_results.md` · `final_result.md`（極簡模板）
- 時序索引：`01_problem_record.md` §推導時序索引（6 步，含外部交叉驗證標註）
- 四件套：`problem_start.md`（本檔）· `SESSION_START.md` · `README.md` · `final_result.md`（＋ `01_problem_record.md` append-only 時序）
- register：見 `SESSION_START.md` §Handoff 處理記錄

---

## 四、殘留現況（2026-12-26 文檔補齊輪後）

| # | 項 | 判定 | 歸屬 |
|:-:|:--|:--|:--|
| AA1 | 高緯 vs 銀河盤符號反轉嘅物理機制（偶極/四極殘餘投影？） | 🟡 已證真實（三地圖），機制未導出 | 本 O 後續／大尺度模式主題 |
| AA2 | 弱反相關趨勢（ρ=−0.30，bootstrap 5.6 百分位） | 🟡 邊際，需更高 SNR | 待 Planck/ACT 更精細前景清理 |
| AA3 | 30 對樣本量限制（分層後每層 n ≤ 19） | 🔴 統計功效不足 — **幾何硬邊界** | 結構限制（A₅ 只有 30 對），無法增加 |