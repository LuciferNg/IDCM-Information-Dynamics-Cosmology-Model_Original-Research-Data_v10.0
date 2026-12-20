# P5 audit-verify 報告 — 2026-11-12

> **範圍**：`main_problems/p5_crystal_stress/` 全部 scripts / data / docs / 四件套。
> **水位起點**：P12 全鏈審計 handoff（register 2026-11-07）＋ P5 自身 2026-09-27 全量重驗、2026-10-17 路線 2+3 執行。
> （P12 審計原文：`../../p12_uhecrs/docs/08_script_chain_audit.md`）
> **方法**：全鏈重跑（md5 決定論核對）＋ data↔docs 數字核對 ＋ 引用斷鏈掃描 ＋ 入站 handoff 逐條實作驗收（`scripts/20`，獨立實作）＋ LEE 族寬校正。
> **紀律**：只改 P5 內檔案；P5 以外一律 register handoff（P11 已由 P12 於 11-07 自行 handoff）。

---

## 一、Step 1 — 腳本鏈完整性

| 項 | 結果 |
|:--|:--|
| 磁碟 `scripts/*.py` | **14 支**：00,01,02,10-21（含本輪新增 20 re-audit、21 driver） |
| 記錄所列集 ↔ 磁碟 | 差集空 ✅（01 §6 檔案清單已同步；本輪補 20/21） |
| 推導腳本散落 P5 以外 | 0（P12 之 31/30 屬 P12 自身審計，非 P5 鏈） |
| 歷史 dead-path | 00（`../cmb_cold_spot/data`）、01（`uhecrs/data`）— 重組後斷，明文保留不修 |
| driver 覆蓋 | 🔴 舊 `15_reverify_all` 只跑 02,10-14,16（17/18/19/20 零覆蓋）→ **新增 `scripts/21_run_chain.py`**（全覆蓋，單線程 BLAS，`--quick` 跳 17） |

## 二、Step 2 — 全鏈重驗（重跑 + md5 決定論）

| script | rc | 結果 | md5 vs 重跑前 |
|:--|:--:|:--|:--|
| 00_master_verification | 1 | 🔴 FileNotFoundError（`../cmb_cold_spot/data/a5_nodes.txt` — 舊佈局） | — |
| 01_doc_consistency_check | 1 | 🔴 FileNotFoundError（`uhecrs/data/...` — 舊佈局） | — |
| 02_o169_correction_reverify | 0 | ✅ 6/6 | byte-identical |
| 10_reverify_energy | 0 | ✅ 8/8 | byte-identical |
| 11_reverify_anisotropy | 0 | ✅ 全部一致（**數值復現**；統計構造無效見 §四） | byte-identical |
| 12_reverify_cluster_vacuum | 0 | ✅ 全部一致 | byte-identical |
| 13_reverify_lrd_spectral | 0 | ✅ 18/18 | byte-identical |
| 14_reverify_predictions | 1 | 🟡 7/9（FAIL 行 = 對比舊文檔 L65 功效表；已於 docs/08 修正、docs/04 底部註記） | byte-identical |
| 16_reverify_doc_consistency | 0 | ✅ 全部通過 | — |
| 18_blind_test_execute | 0 | ✅（P0/P1/P2 命中；N=4<20） | byte-identical |
| 19_edge_band_prereg | 0 | ✅（32 邊 mask 凍結） | byte-identical |
| 20_reaudit_statistics | 0 | ✅（本輪新增；§四） | — |
| 17_desi_dr2_vacuum | 0 | ✅ Phase A/B/C 完整重跑（2026-11-14 低負載）→ **json byte-identical**（md5 1a95ea…）；此前兩次嘗試因負載 timeout | byte-identical ✅ |

⇒ **可運行 10 支全部 rc=0（14 除外，屬已知文檔對比）**；全部輸出 json **byte-identical**（決定論）。

### 2.5 ★ 三層驗證（idcm-audit-verify §2.4 硬閘）

| 層 | 內容 | 結果 |
|:--|:--|:--|
| **L1**（原鏈） | 12 支重跑：02 6/6、10 8/8、13 18/18、16 ✅、18 ✅、19 ✅、20 ✅、11/12 全部一致、14 7/9（已知）、00/01 dead-path | **10/12 rc=0** |
| **L2**（獨立重推導） | `scripts/l2_independent_verify.py`：mpmath dps=40；INPUTS 全原始量（c,h,L_P,φ,參考值,整數）；DERIVE 12 個；IDENTITIES 4 條（φ^44=F44φ+F43 / 4φ=2+2√5 / 88/21=176/42 / L₄L₅−μ²=75） | **8/8 PASS**（I1 相對差 1.56e−40） |
| **L3**（文檔交叉核） | `scripts/l3_doc_crosscheck.py`：5 claims（E_GZK 4.891e19 / E_max 3.166e20 / 2.18% / 1.08% / 45/45）+ 逐檔命中率 + 4 條負控制 | **12/12 PASS** |
| **audit**（本報告） | 腳本集對稱、逆/反向綁定、路徑衛生、產物綁定、driver 覆蓋、斷鏈掃描、handoff 驗收 | 見 §一–§五 |

> 註：L2/L3 為本輪新建（P5 之前冇）。L2 首跑 I1 FAIL 係**容差錯**（絕對差 7.6e−21 對 1.9e9 量級 = 40dps 捨入），
> 改相對容差後 PASS —— 屬審計器自身校正，非文檔錯誤。

## 三、Step 3 — 數字漂移 / 斷鏈

### 3.1 引用斷鏈（6 條，已修 5、留 1 為描述性 glob）

| 位置 | 問題 | 處置 |
|:--|:--|:--|
| `01_problem_record.md:185` | `main_problems/p11_little_red_dots/records/01_problem_record.md`（root-relative 形式） | 修為 `../../p11_little_red_dots/records/01_problem_record.md` |
| `docs/08:59` | `DESI_clusters_2024_simple.fits` 漏 `_` | 修為 `_desi_clusters_2024_simple.fits`；N 更正 309,115→298,487（simple catalog 實際行數） |
| `docs/08:111` | `reverify_cluster_vacuum.json` 漏 `data/` | 修為 `data/reverify_cluster_vacuum.json` |
| `docs/09:19` | `p4_cmb_cold_spot/...` 漏 `../` | 修為 `../p4_cmb_cold_spot/data/frustration_edges.txt` |
| `01:218` / `docs/04:327` | `scripts/10-15_reverify_*.py` glob 描述 | 非路徑，保留 |

### 3.2 數字漂移（統計層，全部源於 P12 handoff）

受影響 8 份文檔（README / 01 / SESSION_START / final_result / docs 04·06·08·09）共 **60+ 處**
引用 2.66σ / 3.99σ / 3.43σ / Fisher4 / Fisher5。全部按 §5.1 append-only 落**檔頭修正塊 + 底部修正表**
（原文保留）。另 **01 §2.5 邊預言（±5°）加否證附註**（P12 docs/07）。

## 四、Step 4-5 — Register handoff（P12→P5, 2026-11-07）處理

### 4.1 Handoff 清單（register）

- **incoming 1**：`P12 → P5`（2026-11-07T14:17:14，ref `main_problems/p12_uhecrs/docs/08_script_chain_audit.md`）
- **outgoing 0**（本輪前）
- 其他 target_pid=P5 記錄：只有 2026-10-20 嘅 pid 大寫化 merge（非 handoff）

### 4.2 逐條實作驗收（`scripts/20_reaudit_statistics.py`，seed 20261112，N_MC=5000，獨立實作）

| handoff claim | P12 值 | P5 重算 | 判定 |
|:--|:--|:--|:--|
| H-a 混向 Fisher 更正 null | p=.0308（1.87σ） | p=.0314（**1.86σ**） | ✅ 證實 |
| H-b 加權 Fisher 更正 null | p=.0152（2.17σ） | p=.0162（**2.14σ**） | ✅ 證實 |
| H-c Fisher4 naive / LEE | 3.451σ / p=.0198（2.33σ） | 3.31σ / p=.0178（**2.10σ**） | ✅ 證實（MC 噪聲） |
| H-d Fisher5 naive / LEE | 5.153σ / 2.33σ | 5.04σ / **2.10σ** | ✅ 證實（MC 噪聲） |
| H-d' DESI 3.0° exact | p=1.242e-5（4.22σ） | p=1.466e-5（**4.18σ**） | ✅ 證實 |
| H-e 數據無漂移 | obs 88/134/140 @4.5° | **88/134/140 精確一致** | ✅ 證實 |
| 原配置復現 | 2.66σ / 3.99σ | 重算 p=.00361（2.69σ）／p=2.94e-5（4.02σ） | ✅ 復現 |

⇒ **P12 handoff 全條成立**（指控升為事實），本 O 內部已按此修正文檔；無需向 P12 提出異議。

### 4.3 交付 / 回送（register）

- **P5 → P12**：`handed_off`（吸納確認 + 5 條驗收結果 + 本檔路徑）— 見 §七。
- **P5 → P11 / 其他**：無新增。P11 之 3.43σ／雙重對稱引用已由 **P12 於 2026-11-07T14:18:30 handoff**（register 有記錄）；
  本 O 只在自己文檔註明「P11 非本 O 處理」。
- **O 系列**：無涉及 P5 統計之 incoming handoff（O7/O110/O121/O173 已於 P12 審計輪回覆）。

## 五、Step 6 — 傳播表（本 O 重算 vs 非本 O handoff）

| # | 引用（本 O） | 類 | 舊 → 新 | 下游移動 | 處置 |
|:-:|:--|:-:|:--|:--|:-:|
| 1 | README L8 各向異性 3.99σ / 真空 3.43σ | A | 撤回 / 2.10σ | 狀態句降級 | 🔄 附註 |
| 2 | 01 L10, L83, L98, L121, L133 | A/B | 2.66/3.99 → 1.86/2.14σ | §2.5 結論由 🟢 降 🟡 | 🔄 附註 |
| 3 | 01 L102-104, L122, L134, L136, L179 | A/B | 3.43/Fisher5 → 2.10σ；DESI 4.18σ | §2.6 降 🟡；最強腿改 DESI | 🔄 附註 |
| 4 | 01 L85 邊 ±5° 預言 | C | 未檢驗 → **否證** | §2.5 幾何腿死亡 | 🔄 附註（P12 docs/07） |
| 5 | 01 L123, L180 / SESSION_START L14 / docs/04 L83-84 雙重對稱 3.6σ | B | cluster 腿 LEE 2.10σ | **量化**：χ²=22.49(df=4)→14.32；**3.60σ → 2.49σ**（估算，LRD 腿未變） | 🔄 附註 + P11 由 P12 handoff |
| 6 | SESSION_START L12-13, L29-36, L94-111 | A | 同上 | 狀態行更新 | 🔄 附註 + 狀態 |
| 7 | final_result L15, L62-63 | A | 同上 | 驗證表裁決降級 | 🔄 附註 |
| 8 | docs/04 L27-35, L49, L75, L242, L300, L348-349, L369-371 | A | 同上 | master 總結降級 | 🔄 附註 |
| 9 | docs/06 L77-131 | A | 3.43σ → 2.10σ | Gemini 對照結論降級 | 🔄 附註 |
| 10 | docs/08 L93-117 / docs/09 L65 | A | Fisher5 4.69→LEE 2.10；2.0° 後驗 | 路線 2 結論改「DESI 4.18σ 最強腿」 | 🔄 附註 |
| 11 | P11 records/02（3.43σ / 3.5σ+） | — | 同源 | 非本 O | ➡️ 已由 P12 handoff（11-07） |

**本 O 重算 10 項｜非本 O handoff 0 新增（P11 已覆蓋）**。無 script 需改邏輯：全部統計變更由**新 script 20** 提供，
舊 script/data 原封不動（§4.6a 鐵律）。

## 六、Step 7 — 四件套同步（2026-11-12 狀態）

- `01_problem_record.md`：開放問題表（3.99σ→撤回、Fisher5→LEE 2.10σ/DESI 4.18σ、路線 1-4 狀態）、
  檔案清單（+docs 08/09/10、scripts 17-21）、推導時序索引新增 階段 E/F、§八 未閉合清單。
- `SESSION_START.md`：頂部狀態、路線 1-4、剩餘（全部外部等數據）。
- `README.md`：狀態段落 + 檔案表。
- `final_result.md`：結論摘要 + 驗證表 + 開放問題。
- 全 8 份文檔加 `驗證修正附註 2026-11-12` 檔頭塊 + 底部修正表。

## 七、Register 交付紀錄

- `P5 --handoff --target-pid P12`：note = 「2026-11-12 P5 audit-verify 吸收 P12 11-07 handoff：
  5 條全部實作證實（2.66σ/3.99σ 撤回 → 1.86/2.14σ；Fisher4/Fisher5 LEE 2.10σ；DESI 3.0° 4.18σ；
  obs 88/134/140 無漂移）；P5 8 份文檔已 append 附註；新 scripts/20 re-audit + 21 driver；詳 docs/10」。

## 八、Step 8 — 未閉合開放問題（本輪後）

| # | 問題 | 狀態 | 需要 |
|:-:|:--|:--|:--|
| 1 | 雙重對稱 3.6σ 之 cluster 腿 LEE 修正後組合值 | ✅ **已結算 2.44σ**（scripts/23：cluster .0178 + P11 LRD .051；原 3.60σ 復現） | 無需行動（P11 leg 已自行更正） |
| 2 | Auger 節點超額（80-100 EeV @8°，LEE p=.085） | 🟡 邊際 | AugerPrime N≥20 |
| 3 | 低能 46-80 EeV 避開節點（LEE p=.008，唯一過校正） | 🟡 需獨立確認 | Auger 低能樣本更新 |
| 4 | 盲測（P0-P2） | 🟡 N=4<20 | AugerPrime（N_for_5σ=53） |
| 5 | 路線 1 CMB 偏振（edge mask 凍結） | 🔴 等數據 | CMB-S4/SO |
| 6 | 路線 4 Euclid 60 節點 | 🟡 **DR1 已到但不足**（4.61% sky → E[nodes]=2.76；里程碑改 DR1 Complete/DR4；單節點 pilot 可行） | 等目錄載入（數週）/ DR1 Complete 2027-06 |
| 7 | P9′ 節點級源模型 | 🔴 | AugerPrime >5σ (2035) |
| 8 | scripts 00/01 dead-path | ⚫ 歷史（明文不修） | — |
| 9 | 14 之 7/9 | 🟡 已知（舊文檔對比；修正已落 docs/08） | 待舊文檔輪次 |
| 10 | 17 Phase B/C 重跑 | ✅ **已收尾（2026-11-14）**: 低負載完整重跑 Phase A/B/C，json byte-identical（md5 1a95ea…）；先前兩次 timeout 屬環境負載 | — |

---

## 附：本輪新檔

| 檔 | 內容 |
|:--|:--|
| `scripts/20_reaudit_statistics.py` | P12 handoff 驗收 + 原配置復現 + LEE（獨立實作） |
| `data/reaudit_statistics_20261112.json` | 上者輸出 |
| `scripts/21_run_chain.py` | 全鏈 driver（修 15 覆蓋 gap） |
| `data/run_chain_summary.json` | driver 匯總 |
| `docs/10_audit_verify_20261112.md` | 本報告 |

*P5 audit-verify · 2026-11-12 · IDCM v10.0*
