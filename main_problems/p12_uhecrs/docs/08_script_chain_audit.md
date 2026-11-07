# P12 全鏈審計報告（audit-verify）— 2026-11-07

> 範圍：`main_problems/p12_uhecrs/` 全部 scripts / data / docs（28 支歷史＋4 支審計新增）。
> 方法：script 重跑（hash 對比）＋ data↔docs 數字核對 ＋ 上游（P5 npz / reverify）交叉驗證
> ＋ register handoff 處理。**只改 P12 內檔案；P5 及以外一律 register handoff。**

---

## 一、腳本鏈完整性（step 1）

全部 28 支歷史 script 均在 `scripts/`（01–28）；本輪新增 29–31。**冇一支推導腳本散落喺 P12 以外**
（P5 的 12_reverify_cluster_vacuum.py 屬 P5 自身重驗，唔屬 P12 鏈）。

### 1.1 重跑結果

| 類別 | 支數 | 結果 |
|:--|:-:|:--|
| 可運行（相對路徑）01,02,05,06,08,15,18,19,20 | 9 | **9/9 EXIT 0**；6 個輸出 json **sha256 全部 = HEAD**（02/06/08/18/19/20）|
| 新鏈 22–27（本 session 早前） | 6 | 重跑 **hash 全一致**（決定論）|
| 死路徑（硬編碼 `/home/wsl/Projects/IDCM/IDCM-v10.0/`）03,04,07,09,10,11,12,13,14,16,17,21 | 12 | **不可直接重跑**；輸出 json 在案、數字可經替代路徑重算（見 1.2）|
| 審計工具 28/29/30/31 | 4 | 28 = 21/21 PASS；29 = 盤點；30/31 = 本輪新重算 |

### 1.2 死路徑 script 之替代重算路線

| 死路徑 script | 產物 | 替代路線（本輪已跑） | 結果 |
|:--|:--|:--|:--|
| 13/14/16/17（4 目錄真空） | psz1/psz2/mcxc/abell_vacuum_scan.json | **30**（P5 `_cat_*.npz` 離線重算） | obs 數完全相同（88/134/140 @4.5°）；p 差 = MC 噪聲 |
| 21（聯合檢驗） | anisotropy_joint_test.json | **31**（同數據同 null 重推） | 原統計可復現（見 §三 F1/F2）；構造修正見下 |
| 03/04/07（Auger 各向異性） | anisotropy_results / known_events / auger_formal | **24/25**（新 MC null，已 hash 驗證） | obs 41/109 @8° 一致 |
| 09（LSS 對齊） | lss_alignment_framework.json | 框架檔，無數值結論依賴 | — |
| 10/11/12（PSZ1 對齊/修正/astropy） | psz1_alignment*.json | 被 13 取代（真空掃描為最終結論） | 歷史中間產物，保留 |

---

## 二、Data provenance（data ↔ script ↔ doc）

| data 檔 | 生產 script | 文檔落點 |
|:--|:-:|:--|
| gzk_nyquist_results.json | 02 | docs/03 §2.2 |
| energy_cap_prediction.json | 06 | docs/03 §2.3 |
| anisotropy_results.json / known_events | 03 / 04 | docs/03 §4（歷史）|
| anisotropy_auger_formal.json | 07 | docs/03 §4.2 |
| anisotropy_joint_test.json | 21 | docs/03 §4.3（**已由 31 更正**）|
| polarization_parity(_v2).json | 08 / 18 | docs/03 路線 1 |
| lss_alignment_framework.json | 09 | docs/03 路線 2 |
| psz1_alignment*.json（3 份） | 10 / 11 / 12 | docs/03（中間產物）|
| psz1/psz2/mcxc/abell_vacuum_scan.json | 13/14/16/17 | **docs/05**；30 重算 |
| reverify_desi_inner_grid / exact_p.json | 22 / 23 | docs/06 |
| edge_auger_and_lowenergy / frustration_edge_verdict.json | 24 / 25 | docs/07 |
| lee_correction.json | 26 | docs/07 §4.5 |
| ra_exposure_null.json | 27 | docs/07 §4.6 |
| cluster_vacuum_reverify.json | **30** | 本檔 §三 F3；docs/05 附註 |
| joint_test_reverify.json | **31** | 本檔 §三 F1/F2；docs/03 附註 |
| p12_chain_inventory.json | 29 | 本檔 |
| augerprime_blind_prediction.json | 20 | 01_problem_record §四 |
| grb_dispersion.json | 19 | docs/03 路線 3 |

**孤兒**：`auger_catalogHybrid.csv`（Auger hybrid 事件表）**冇任何 script 讀取或生產** —— 屬早期下載未用輸入，
保留在 data/ 但唔參與任何結論（已記於此）。

---

## 三、審計發現（drift / 構造錯誤）

### F1 🔴 script 21「Fisher 2.66σ」構造無效（混向）

原式：每 bin 按觀測方向揀 `p_hi` 或 `p_lo`（post-hoc 選尾）再 Fisher 合併。六個 bin 中 **兩個係不足**
（46-60、60-80 → obs 0），其餘四個超額 → 合併式把相反方向嘅 p 一齊砌入 χ²，冇單一假設可言。
**判定：2.66σ 撤回**（docs/03 §4.3、01_problem_record、README、final_result 之引用全部加附註）。

### F2 🔴「能量加權 Fisher 3.99σ」統計量錯配（未調 df）

原式 `χ²_w = -2Σ wᵢ ln pᵢ` 但用 `chi2_sf(χ²_w, 2k)`（df=12）。加權和嘅 null 係加權 χ²₂ 之和，
唔係 χ²₁₂ → p 嚴重偏細。**更正（script 31）**：

| 統計量 | 原報 | 重現原式 | 正確 null |
|:--|:--:|:--:|:--:|
| 混向 Fisher | p=0.00395（2.66σ） | 0.0033 ✓ | empirical **0.0308**（z≈1.87） |
| 加權 Fisher | p=3.27e-5（3.99σ） | 2.51e-5 ✓ | empirical **0.0152**（z≈2.17） |
| 單向 excess Fisher（全部 p_hi） | — | — | empirical **0.017**（z≈2.12）|
| Stouffer（√N 加權，單向） | — | — | **0.730** |
| sign test（4/6 bins above） | 0.344 | 0.344 ✓ | — |

結論：**3.99σ 撤回**；同一批數據嘅誠實上界 ≈ **2.1–2.2σ（naive）**，而且 10° 窗更弱
（excess 0.086 / 加權 0.135）。與 script 26 family-max LEE（最強點校正後 p=0.085）一致
→ **節點超額訊號唔過 LEE**。低能避開（p=0.008，LEE 後仍顯著）維持，且係唯一過關訊號。

### F3 🔴→🟡 星系團真空 Fisher4 3.43σ 未做半徑掃描 LEE

docs/05 由「每目錄 12 個半徑（3.0–8.5° step 0.5）取最顯著」組合 Fisher4，從未校正 look-elsewhere
（原文局限已自認）。script 30（P5 npz 離線重算，N_MC=5000, seed 42）：

| 目錄 | n | best r | p（重算） | docs 記錄 |
|:--|:-:|:-:|:-:|:-:|
| PSZ1 | 1227 | 4.5° | 0.0076 | 0.0048 |
| PSZ2 | 1653 | 4.5° | 0.0590 | 0.0560 |
| MCXC | 1743 | 5.0° | 0.0346 | 0.0280 |
| Abell | 5250 | 8.0° | 0.0658 | 0.0627（6.5°）|

- obs counts **與 P5 reverify 完全一致**（88/134/140 @4.5°）→ **無數據漂移**；p 差 = MC 噪聲。
- Fisher4 (naive) = χ²=27.59, df=8 → **3.451σ**（docs 3.43 ✓）
- **family-wise LEE（4 目錄 × 12 半徑 max-statistic）：p_LEE = 0.0198 → z ≈ 2.33**
- 單目錄 LEE：PSZ1 0.037（唯一 <0.05）；PSZ2 0.204 / MCXC 0.134 / Abell 0.232
- Fisher5（+DESI exact@3.0°）= **5.160σ** naive（docs 5.153 ✓）；同一 cluster-radius family LEE → **p=0.0198（2.33σ）**
- **DESI 單獨**：3.0° 係 P5 事前指定報告點 → p_exact=1.242e-5 ≈ **4.22σ**（無半徑掃描懲罰）—— 真空主張嘅最強獨立腿

判決：星系團節點真空 **維持但降級**：DESI 4.22σ（事前指定）＋ 4 目錄 Fisher LEE 後 2.33σ；
`Fisher4=3.43σ`、`Fisher5=5.153σ` 之「無 LEE」讀法唔可再引用。

### F4 🟢 已否證／已硬化項（維持）

- 32 阻挫邊 ±5° 方向預言 → **否證**（docs/07；script 24/25 已修正幾何重跑）
- 節點帶超額 → LEE 後 p=0.085（唔顯著）
- 低能 46-80 EeV 避開 → p=0.0090 / LEE 0.0080（唯一過校正）
- RA 曝光 null → 三檢驗 p>0.95；empirical-RA 對照結論不變

### F5 ⚠️ 死路徑（12 支）

硬編碼 `/home/wsl/Projects/IDCM/IDCM-v10.0/...`（Sep-8 殘殼，無 p4 data）。依時序潔癖**唔改歷史 script**；
替代路線見 §1.2。新增 script 一律 `os.path.dirname(__file__)` 相對路徑。

### F6 ⚠️ 文檔覆蓋

script 28–31 未在 README 表列；docs/03 §4.3 未指向 31；docs/05 未指向 30 / LEE。本輪已補
（README + docs/03 附註 + docs/05 附註 + docs/07 附註）。

---

## 四、下游影響（step 6）

| 下游 | 引用 | 影響 | 處理 |
|:--|:--|:--|:--|
| P12 docs/03 §4.3 | 2.66σ / 3.99σ | 撤回 | 本目錄 append-only 附註 |
| P12 docs/05 | Fisher4 3.43σ | LEE 後 2.33σ | 本目錄 append-only 附註 |
| P12 docs/07 §5 | 提及 3.99σ「另一統計量」 | 需註明已撤回 | append 附註 |
| P12 四檔 | 3.43σ / 3.99σ / 2.66σ | 同上 | 附註 + 狀態行 |
| **P5 crystal_stress**（docs/04、final_result、SESSION_START、docs/06） | 2.66σ / 3.99σ / 3.43σ | 同源錯誤 | **register handoff（唔改 P5）** |
| **P11 little_red_dots**（records/02 LRD 記錄，兩處「3.43σ 🟢」+「雙重對稱 3.5σ+」） | 星系團真空 3.43σ | LEE 後 2.33σ | **register handoff（唔改 P11）** |
| O7 / O110 / O121 / O173 | 機制／數值輸入 | 無論文數字依賴 2.66/3.99/3.43 | register 回覆交付 |
| 其他 O（O83 等） | 無直接引用 | 無 | — |

---

## 五、Register handoff（step 4–5）

- incoming（4）：O7（阻挫邊重聯機制）、O110（全譜缺口）、O121（返池）、O173（應變能循環）
  → 本輪逐一回覆交付（P12 現狀 + 審計更正）。
- outgoing（1 舊）：P12 → O110 回交（2026-10-18，維持）。
- 新增：P12 → **P5**（統計構造更正 + LEE；附 docs/08 路徑）。

## 六、審計後仍未閉合（step 8）

見 `01_problem_record.md` §三 + §八；全部屬**等數據**或**已 handoff 待 P5 處理**：
AugerPrime 盲測（N=53）、CMB-S4/SO 偏振、Euclid DR1（2026-11-12）、E 高能段樣本（>166 EeV）、
O110 全譜、P5 統計更正落地。

---

*P12 audit-verify · 2026-11-07 · 產物：scripts/29–31、data/{p12_chain_inventory,cluster_vacuum_reverify,joint_test_reverify}.json*