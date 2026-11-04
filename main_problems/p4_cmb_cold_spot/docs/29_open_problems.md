# 29 — P4 未推完之開放問題（整理，2026-11-04）

> **2026-11-04 夜間更新**：AA1/AA3/AA4/AA6/AA7 已於本 O 內推完（見 `docs/30_rebuild_results.md`）；
> AA2 得**誠實負結果**（最優著色下 SMICA 仍無信號 p=0.3419, z=−0.77σ）；
> AA5 已 handoff → O38。以下原清單保留，狀態見 §D。

> 來源：`01_problem_record.md` §狀態追蹤、`SESSION_START.md`、`docs/27_true_orbit_audit.md`、
> `docs/26_rms_smoothing_audit.md`、register（只讀）。
> 內部殘留碼用雙字母＋數字（SOUL §7.9）。

## A. 🔴 本輪審計新產生（最高優先，全部屬 P4 本 O）

| # | 問題 | 為何未閉 | 可能路徑 |
|:-:|:--|:--|:--|
| AA1 | 真 orbit 圖（truncated dodecahedron）下之**冷熱符號機制** | 舊機制靠「32=20Δ+12⬠ 幾何阻挫飽和」，該圖已作廢。真圖 girth=3 ⟹ 2-著色**不可能**，需新機制 | ①檢查 A₅ 單群 → 無 Z₂ 同態（舊結論仍適用）；②符號源必須外於 A₅（背景向量投影／拓撲渦旋）；③新圖之 max-cut 結構（20 個三角形各強制 1 條同色 = 20 條下界） |
| AA2 | 真 orbit 下 SMICA **統計全無信號**（z=+1.14σ, p=0.7525） | 需判定：係①節點假說被否證，定②統計量選錯（阻挫邊 mean 對比非最優檢定） | ①改用 max-cut 最優化著色（非 BFS 貪心）；②用 |ΔT| 分佈 KS/能量距離；③錨點 35 出現 42.4 μK 需查其位置/温度 |
| AA3 | 真 orbit **兩群邊距** 19.468175°×30 / 26.091352°×60 之結構意義 | 舊 docs/23 用 δ=15.1085° 推 26.0914°（=arccos((3cos²δ−1)/2)）—— 未驗證 19.4682 之來源 | 檢查 19.4682 是否 2δ2（δ2 = 9.734088° = 節點到 2-fold 軸，scripts/35 已實測）→ 若成立則兩群皆結構常數 |
| AA4 | 真 orbit **無對徑節點**（>170° 空集） | 舊「節點 57 對徑、圖論必然」作廢 | 查 A₅ 無反演（−I ∉ A₅）之推論是否即為解釋；O26 依賴須重評 |
| AA5 | 振幅平滑角 **14.5669°** 結構來源 | ε⁵/8 只在此角成立，非任何註冊角 | 由 88-site / N_d / φ 級數生成；否則永久降為約定 |
| AA6 | 天圖（`smica_sky_map.png` / `coldspot_zoom.png`）**須以真 orbit 重繪** | 現圖用錯 60 點 | 直接改 27 script 輸入 a5_nodes_true.txt |
| AA7 | 3D **材質版**（scripts/30）須以 truncated dodecahedron 重做 | 30 用 rhombicosa 幾何 | 以 35 輸出 + face colors 重建 MTL/texture |

## B. 🟡 舊有殘項（狀態更新）

| # | 問題 | 舊狀態 | 新狀態 |
|:-:|:--|:--:|:--|
| AB1 | O2 熱斑 F₆/F₇ 等級 | 🟡 F₆✅ F₇候選 F₈🔴 | 🟡 不變（O2 已回覆零依賴 a5_nodes） |
| AB2 | O3 60 節點溫度統計 | 🟡 | 🟡 新數據：mean 2.21, std 52.46 μK（真 orbit） |
| AB3 | O4 Fibonacci 等級模型動機 | 🟡 | 🔴 圖結構改變，等級模型須重做 |
| AB4 | O5 cold spot catalogue 對比 | 🟢 已閉 | 🟡 節點全換，閉合須復核 |
| AB5 | O6 節點 57 對徑 | 🟢 已閉 | ⚫ 前提消失（真 orbit 無對徑） |
| AB6 | O7 阻挫分佈 16/16 | 🟢 已閉 | 🔴 真圖阻挫 **20（最優 max-cut）/ 24（BFS 貪心）**；分佈須重算 |
| AB7 | O8 尺度半徑 a/2π=4.1526° | 🟢 已閉 | 🟢 不變（獨立於 orbit） |
| AB8 | O1 15.11° 機制 | 🔴 已證偽（o184） | 🔴 不變；但上游軸缺陷另立 O1/MR7（已修） |

## C. 判定原則

1. AA1/AA2 係**真問題**，唔可以「重跑舊 script 26/26 PASS」當閉合（舊 script 驗舊 orbit）。
2. AA3 可即時判定（scripts/35 已算 δ_m = 9.734088° = 19.4682/2），只需寫入推導。
3. AA4 可由群論直接判定（A₅ ⊂ SO(3) 不含 −I）。
4. AA5 屬跨 O（O38/振幅），P4 只 register 殘項。
5. 其餘 AB* 全部要等 AA1/AA2 定案後才有意義。

## D. 2026-11-04 夜間推完狀態

| 項 | 最終狀態 | 依據 |
|:-:|:--|:--|
| AA1 | 🟢 **推完** — min frustration = 20 = 20Δ（奇面飽和律保留）；冷 30/熱 30 最優；錨定零代價；60 錨點 max-cut 全 = 70（vertex-transitive） | `scripts/36`, docs/30 §AA1 |
| AA2 | 🔴 **推完（誠實負）** — 最優著色下 p = 0.3419（0.41σ）、z = −0.77σ；方向已修正但遠未達顯著 ⟹ A₅ 節點位置假說無 SMICA 支持 | `scripts/36`, docs/30 §AA2 |
| AA3 | 🟢 **推完** — 19.468175° = 2δ2（4.3e−7）；26.091352° = arccos((3cos²δ3−1)/2)（2.2e−7）；等邊球面三角形內角 61.760665° | `scripts/37`, docs/30 §AA3 |
| AA4 | 🟢 **推完** — 群論 ∎（det(−I₃) = −1 ∉ SO(3)）；最大角距 166.963944°（30 對）；新恆等式 180°−max = 13.036056° = mirror residual | `scripts/37`, docs/30 §AA4 |
| AA5 | 📥 **handoff → O38**（平滑角結構來源屬振幅層） | register P4→O38 |
| AA6 | 🟢 **推完** — `data/smica_sky_map_true.png` | `scripts/38` |
| AA7 | 🟢 **推完** — `truncated_dodeca_color.*`、`truncated_dodeca_cmbtex.*` | `scripts/38` |

**尚餘真開放**（新 register `P4/true-orbit-downstream`）：
- δ2 / δ3 之 closed form（φ 表達）— **禁凑數**，需結構推導
- AA2 負結果之解讀：係①節點位置假說被否證，定②檢定量（mean |ΔT| 對比）非最優
- AB1–AB8 舊項全部待 AA2 定案後重評

## E. 2026-11-04 二次檢查（本節）

檢查 docs/29 §A–§D 與 register／docs/30 一致性，發現並修正：

| # | 問題 | 處置 |
|:-:|:--|:--|
| 1 | AB6 寫「真圖阻挫 24（錨定）」—— 與 AA1 結論 **20（最優）** 矛盾；24 實為 BFS 貪心值 | ✅ 已改「20（最優 max-cut）/ 24（BFS 貪心）」 |
| 2 | docs/16、17、18、19、20、21、23 內文仍以舊 orbit 結論行文（無降級標記） | ✅ 7 檔已於標題後加 append-only 降級標記 |
| 3 | AB5 O6（節點 57 對徑）前提消失，但 12 條 handoff 未含 O6（規格 §5 只列 12 個） | ✅ 補發 handoff → O6 |
| 4 | AB1 寫「O2 已回覆零依賴 a5_nodes」，但 register `v10.0/O2` 仍 **partial** | 🟡 已 handoff O2 更新；O2 自身狀態由其 session 決定，P4 不越權改 |
| 5 | `SESSION_START.md` 仍列 scripts 02–28、舊 SMICA 路徑與舊數字（-134.2 / RMS ε⁵/8） | ✅ 已更新（見下） |

**核對後仍成立之開放項（真開放，共 3 條）**：
1. δ2 / δ3 closed form（結構推導，禁 φ 凑數）
2. AA2 解讀：節點假說否證 vs 檢定量非最優（建議 KS／能量距離／max-cut 能量分佈）
3. AB3 O4 Fibonacci 等級模型（真圖 3-regular 後須重做）

## F. 2026-11-04 三條全部推完（見 `docs/31_final_verdicts.md`）

| 項 | 判定 | 關鍵數 |
|:-:|:--|:--|
| δ closed form | 🟢 **結構上不存在**（微擾 0→1°：δ3 15.1085→14.9598 連續變；圖同構類不變 ⟹ 唯一離散結構 = A₅ 群 + truncated dodecahedron；δ 係「觀測方向 × 固定幾何」輸出） | `scripts/40` |
| AA2 解讀 | 🟢 **判定：無觀測支持**（KS p=0.556、MWU p=0.229、Energy p=0.181；正確 null 打亂溫度 300 次：z=−1.61σ, p=0.947）| `scripts/39/40` |
| AB3 / O4 | 🟢 **判定：無等級結構**（BFS 直徑 10；層級 vs \|T\| ρ=−0.140, p=0.285） | `scripts/39` |

⚠️ **方法學修正**：max-cut 權重之 null 必須「打亂數值後重跑最優化」；用「隨機著色」作 null 得 100% percentile（假陽性），正確 null 得 5.3%。

**P4 本 O 開放問題 = 0**（AA5 已 handoff O38；其餘全判定）。尚餘屬**觀測限制**（CMB-S4 / 低 ℓ 帶通），非結構問題。