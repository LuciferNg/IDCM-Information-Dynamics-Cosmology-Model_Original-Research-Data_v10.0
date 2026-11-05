# P4 — cmb_cold_spot 新 Session 啟動文件

> 開新 session 時：載入下列 skills，複製「啟動 prompt」作第一條訊息。

## 所需 Skills（載入順序）

1. **`idcm-cmb-analysis`**（核心）— 真數據驗證流程、錨點對照、SMICA/NILC/Commander 交叉驗證
2. **`planck-cmb-map-analysis`**（核心）— Planck 單位（K_CMB）、pixel ordering、MaskedArray 陷阱
3. **`idcm-audit-verify`**（審計時）— 上游輸入身份閘、四件套、全鏈審計
4. `polyhedral-graph-analysis`（需要時）— RID 面遍歷、阻挫飽和
5. `userskills-idcm-v10.0-research-navigation`（需要時）— 專案結構路由

## 前置資料（session 內需知）

```
專案: /home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/

scripts/  02-78
  ├─ 02-28   初版（部分基於舊/錯 orbit — 見 docs/27）
  ├─ 32-41   2026-11-04「真 orbit」審計（a5_nodes_true = truncated dodecahedron）⚠️ 換錯圖
  ├─ 42-43   觀測定位 / Planck 8 異常基線
  ├─ 44-53   RID 身份確認（44b 96 點壞檔 → 由 78 修復）+ 四地圖
  ├─ 54-61   全圖 Voronoi / WMAP / 偏振 / σ 掃描 / 聯合
  ├─ 64-68   角平分線 / 內生細化 / 面鄰接 / 域壁方向
  ├─ 69-72   根依賴審計 + 著色無關統計量（現行 2.51σ）
  ├─ 73-76   SNR 強化（全負）+ SNR 會計
  └─ 77-78   全鏈審計 + RID 正典重建

data/     正典 a5_nodes.txt (RID + chiral 2.6722°)
          a5_nodes_rid.txt (標準 RID 無偏轉, scripts/78)
          a5_nodes_true.txt (truncated dodecahedron — 換錯圖產物, 只作歷史)
          cache_*_n64.npy (剖面用; 不可用於顯著度)
          external/wmap_ilc_9yr_v5.fits

docs/     現行: 34, 35, 46, 48, 49, 50, 51
          已廢: 31, 32, 42(banner), 43(banner), 45(banner)
```

## ★ 關鍵事實（勿再錯）

```
a5_nodes.txt = Rhombicosidodecahedron（RID）
  60v / 120e / 62f (20Δ+30□+12⬠) / degree 4 / χ=2 / 最近鄰 26.091319° 單值
  = RH 偏離鏡面 2.6722° 之 chiral 60-orbit（O137）
  五邊形對角/邊弦長比 = 1.618034 = φ 精確

a5_nodes_true.txt = truncated dodecahedron（60v/90e/degree 3）
  ⚠️ 這是 2026-11-04 換錯圖之產物，非 IDCM 選圖，不得作正典

現行結果: S2+S3 = 2.51σ（Bonferroni 0.673，不顯著）
  S1/S5 已撤回（依賴 BFS 著色，30 個等價解）

SMICA map: main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits (2.0 GB)
  四管線同目錄: commander.fits / sevem.fits / nilc.fits
冷斑: (l,b) = (209°, −57°)，R8 = 4.17° FWHM
常數: φ=(1+√5)/2, ε=φ⁻¹/4, σ = FWHM/(2√(2ln2))
```

## 啟動 Prompt（複製作第一條訊息）

```
開 cmb_cold_spot 專案: main_problems/p4_cmb_cold_spot

先讀 final_result.md + docs/51_audit_20261105.md，確認現行狀態（2.51σ、S1/S5 已撤回）。

鐵律:
1. 統計量必須對「圖的自同構」不變 —— BFS 著色有 30 個等價解，任何依賴著色的統計量
   都會有 30 選 1 偏誤（這是 3.69σ 撤回之根因）。
2. 正典節點 = data/a5_nodes.txt（RID，degree 4）；a5_nodes_true.txt 是換錯圖產物。
3. 多重比較必須校正；已撤回數字不得引用。
4. nside 64 快取只可用於剖面形狀，不可用於顯著度。

任務: 見 final_result.md「⚪️ 未推導 / 待外部」— 主要等 SO DR1 / LiteBIRD。
可推的: O182 88-格協調、與 S2/S3 正交的 φ 統計量。

載入 skills: idcm-cmb-analysis, planck-cmb-map-analysis, idcm-audit-verify
執行: /usr/bin/python3（python3 係 miniforge，缺 numpy）; PYTHONDONTWRITEBYTECODE=1

誠實: 負結果照記（🟢/🟡/🔴/⚪️），唔好假裝閉合
```
---

## ★ 階段性收尾 (2026-11-05 11:22) — verdict 維持 partial，保留開放

**四數**：`L1 9/9`（正典鏈 67/69/70/71/72/76/77/78/79 兩跑 byte-identical）
· `L2 29/29`（dps=50 獨立重算）· `L3 31/31` · `audit 10/10`（負控制 4/4）

**現行結論**：真圖 = RID（V60/E120/F62，degree 4，NN 26.091319° 單值，≡ O137 節點 max 8.54e−7°）；
五邊形對角/邊 = φ = 1.618034（球面精確）；觀測 S2 +2.02σ / S3 +2.03σ / S7 +2.20σ vs √2 對照 −0.11σ；
聯合 S2+S3 = **2.51σ，Bonferroni(56) = 0.673（不顯著）**；E 模態 0.34σ（本質小 111×，無法檢驗）、
B 模態 0.68σ（乾淨 ⟹ 非系統誤差）。

**保留開放（6 碼，全部帶觸發器）**：
`SG1` 5σ 🔴 機制證死｜`OR1` 正交 φ 統計量 🟡｜`EG1` O182 88-格 🟡｜
`ER1` 邊長兩筒比 1.00288 ⚪️｜`LD1` 透鏡勢 🔴 三渠道 404｜`ND1` 下一代數據 ⚪️

**邊界**：只寫本 O；跨 O 只經 register handoff（本輪 4 條已回執）；
v11 M17 未動；真圖身份／唯一性屬 O137 / O217。

**接手入口**：`docs/53_stage_closeout.md`（六小節）· `docs/49`（現行數字）· `docs/50`（5σ 天花板）
· `docs/52`（非溫度通道）· `data/closeout_l{1,2,3}.txt`（四數原始輸出）

**已知檢查器陷阱**：`x²+x−1=0` 之正根 = φ⁻¹ = 0.618，**非** φ = 1.618（φ 屬 x²−x−1=0）。
