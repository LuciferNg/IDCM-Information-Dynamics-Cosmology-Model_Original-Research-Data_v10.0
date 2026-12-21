# O72 — 跨系列寫入硬化：發還清單（register dispatch）

> **狀態**: 🟢 發還完成（本 O 不執行修復；修復由各相應主題 session 承接）
> **日期**: 2026-12-17
> **來源指示**（調律者）：先把問題用 register 各自發還至相應主題處理，不在本 session 處理。
> **觸發**：O72 於 2026-12-17 13:50:36 誤跑 `data/oneoff/20_batch_create_series.py`，
> 以 `"w"` 覆寫 o76–o87 共 24 檔；事故後要求全域排查同類腳本。

---

## 一、處置規則（調律者 2026-12-17 定）

```
① 會跨資料夾寫入 + 一次性執行 + 與推導完全無關
     ⟹ 調出 scripts/ 資料夾 ＋ 改為零寫入能力

② 會跨資料夾寫入 + 腳本仍與推導/記錄維護相關
     ⟹ 保留功能，只修寫入能力（dry-run 預設 ＋ 前置備份 ＋ 目標白名單）

③ 只涉自家範圍
     ⟹ 各主題按自身需要處理，目的係「不會每次執行都無限制改寫檔案」
```

**共同最低標準**：任何脚本執行前不得無限制改寫未預期檔案；跨系列寫入必須顯式旗標＋備份。

---

## 二、掃描方法與範圍

```
範圍：IDCM-Original 全部 13 個 root（v1–v11 ＋ problem_register ＋ tools）
檔案：8,007 支 .py（排除 .git / __pycache__ / node_modules / .venv）
方法：ast 靜態分析（零執行）——解析寫入呼叫第一參數、賦值鏈、For 迴圈 iterable 之字面系列名
假陽性剔除（逐支人核）：
  · str.replace 被誤判成 os.replace（已修偵測器，m31/30 等）
  · 寫自己 data/ 但檔內引用他系列名作資料來源（o182/02、02b、m17/23）
  · 寫自己 dir 但字串內出現他系列名作替換來源（o137/03、o59/fix_ghost_paths）
  · 檔名以 o#/p# 開頭之資料檔（o9_final.json、p2_z85_*.json）被當成系列目錄
未發現：subprocess / os.system 內 sed -i / tee / mv 跨系列改檔（命中 0）
```

---

## 三、① 類：跨資料夾 ＋ 一次性 ＋ 與推導無關 ⟹ 調出 ＋ 零寫入

### D1｜`open_problems_fresh/scripts/batch_create_o95_o98.py` → **O95 / O96 / O97 / O98**

```
現況：4,850 B，位於共用 scripts/（無 guard、無備份、無 dry-run）
行為：以 "w" 寫入 4 個系列的 docs/01_problem_record.md ＋ SESSION_START.md
      路徑由 BASE = …/open_problems_fresh ＋ f"o{num}_{slug}" 動態構造
判定：與 O72 事故腳本同一模板；O95–O98 已建立完成 ⟹ 重跑只會退回 placeholder
建議：照 O72 已驗證版本處理 —— 零寫入呼叫 ＋ 封鎖層 ＋ --inventory 唯讀
      並移離共用 scripts/ 至 _oneoff/（共用 scripts 目錄本身係結構性風險）
參考實作：o72_kchain_ktree_reality/data/oneoff/20_batch_create_series.py
```

### D2｜`open_problems_fresh/o207_boson_mass_tower/scripts/{14,15,16,18}_*.py` → **O207**

```
檔案：14_remediate_duplicate_appends.py  L42 open(path,'w')
      15_remediate_dedup_v2.py           L42 open(path,'w')  ← 目標由備份檔名 glob 動態推導
      16_remediate_final.py              L28 open(path,'w')
      18_final_dedup.py                  L25 open(p,'w')
目標：他系列 SESSION_START.md —— o82_mass_generation / o85_su12_breaking /
      o86_sm_gr_coupling / o137_cy3_topological_resonance / o204_wfield_constitution
性質：上次「重複 append 事故」之修復工具，功能正當但有破壞力，且 15 之目標由檔名反推
判定：屬 ② 類（仍與記錄維護相關）而非 ① 類 ⟹ 不應停寫，應改為安全寫入
建議：無 --apply 只印「將改哪個系列、哪個檔、幾行、刪幾塊」；--apply 時先寫
      <檔>.bak.<YYYYmmddTHHMMSS> 再覆寫；加 owner 白名單（僅上述 5 個系列）；
      移去 o207_boson_mass_tower/data/oneoff/
```

---

## 四、② 類：跨資料夾 ＋ 仍與記錄維護相關 ⟹ 只修寫入能力

### D3｜`open_problems_fresh/o4_renew/scripts/H01_path_fix.py` → **O4**

```
關鍵：SCRIPTS = ../.. /o4_fib_motivation/scripts   ← 指向【另一個系列】嘅 scripts
行為：glob 該目錄全部 *.py，逐檔 open(f,'w') 改寫路徑
現有保護：每檔先 shutil.copy2(f, f+'.pre-pathfix')（唯一有備份者）
判定：跨系列批量改寫原始碼 —— 風險等級與 D2 同級，但已有備份 ⟹ 差距只在「無 dry-run、無範圍確認」
建議：加 --apply 預設 dry-run；print 受影響檔數；備份保留期限說明
```

### D4｜`open_problems_fresh/o4_renew/scripts/H06_doc_append_notes.py` → **O4**

```
行為：對 o4_fib_motivation 內 docs 逐檔 open(p,'a') 追加 O169 類註記
保護：'a' 模式 ＋ MARK 冪等檢查（已存在即跳過）⟹ 只增不覆
判定：本質安全；唯一風險係硬碼 O4 路徑日後漂移 ⟹ 加「路徑必須解析到 o4_fib_motivation」檢查
```

---

## 五、③ 類：自家範圍（只改自己，但每次執行改寫多檔）

### D5｜`open_problems_fresh/o169_da_spectral_first_principles/scripts/11_session_start_slim.py` → **O169**

```
範圍：os.walk(REPO)，REPO = 整個 open_problems_fresh ⟹ 可改寫【全 repo】所有
      含 "O169 修正交回" 之 SESSION_START.md
保護：APPLY = "--apply" in sys.argv ⟹ 預設 dry-run（已符合安全預設）
殘餘風險：一旦 --apply，一次改寫全 repo 多個系列；無前置備份
建議：--apply 時逐檔寫 .bak.<ts>；並印出將改寫之系列清單要求確認
```

### D6｜`open_problems_fresh/o3_node_temperatures/scripts/23_fix_paths_persistent.py` → **O3**

```
範圍：os.listdir(HERE) 自家 scripts 逐檔 open(p,'w') 改寫舊路徑字串
保護：無 dry-run、無備份
建議：加 dry-run 預設 ＋ .pre-pathfix 備份（同 H01 慣例）
```

### D7｜`open_problems_fresh/o59_z3_12_subspace/scripts/fix_ghost_paths.py` → **O59**

```
範圍：SCRIPTS = O_DIR/"scripts"，glob 自家 *.py 逐檔 write_text 改 ghost 路徑
保護：無備份
建議：加備份；確認 NEW_BASE 由 __file__ 推導而非硬碼
```

### D8｜其他自家批量寫入（低風險，供各主題自核）

```
o3/scripts/20_audit_independent.py       L532  寫自己驗證產物（迴圈內）
o137/scripts/run_l1_all.py + audit_chain_checks.py + l1_summarize.py   own logs
o228/scripts/24_closeout_audit.py        L526  own manifest
o2/scripts/16_audit_verify.py            L134  own audit json
o1/scripts/19_audit_verify.py            L138  own audit json
判定：只寫自家 data/ 或 logs/，不會外溢 ⟹ 各主題按需要自行決定是否加 dry-run
```

### D9｜其他跨系列工具（已核為良性，記錄備查）

```
o137/scripts/03_true_kappa_resonance.py — data_dir.replace() 後寫【自己】dir，字串含 o53 僅為替換來源
o59/fix_ghost_paths.py — 寫自己 scripts，p15 僅為替換字串
```

---

## 六、v11 項目（版本隔離閘拒收，本 O 不能 handoff）

```
register 版本閘：v10.0/O72 → v11.0/M## 一律 REJECT ⟹ 只能留本文件記錄，
由 v11 session 自行掃（方法可複用本輪 ast 掃描器）。

m32_r14_dim40_provenance/scripts/normalise_canonical.py  L41/L53 open(path,"w")
    → glob 自家 data/*.json ＋ logs/*.log 逐檔改寫（浮點正規化 ⟹ 會改數字表示，須極小心）
m12_cy3_flavour_operator/scripts/47_allchain_audit.py
m1_mass_file_schema/scripts/audit_chain.py L93/L107
m3_omega_ratio_lock/scripts/18_audit_verify.py L68
m4_mass_spectral_readout/scripts/49_citation_registry_check.py L147
m51_yukawa_anomalous_dimension_irfp/scripts/94_fix_stem_alignment.py L51
m14_uds_assignment/scripts/23_audit_verify.py L173（另有 2 個 _backup 副本）
判定：多數寫自家 data/logs；M32 之 normalise_canonical 最需注意（改寫資料檔本身）
```

---

## 七、本 O 自身已完成（對照）

```
o72/data/oneoff/20_batch_create_series.py  →  已永久停寫（2026-12-17）
  ① 零寫入呼叫  ② import 時封鎖 builtins.open/io.open/os.*/shutil.*/pathlib.Path.* 寫入路徑
  ③ 任何 argv 不可解鎖  ④ --inventory 唯讀
  實證：761 檔 sha256 前後一致；封鎖層 11/11 攻擊全攔
```

---

## 八、發還對照表

| 項 | 檔案 | 接收 pid | 類 |
|:--|:--|:--|:--|
| D1 | `open_problems_fresh/scripts/batch_create_o95_o98.py` | O95 / O96 / O97 / O98 | ① |
| D2 | `o207_boson_mass_tower/scripts/14,15,16,18` | O207 | ② |
| D3 | `o4_renew/scripts/H01_path_fix.py` | O4 | ② |
| D4 | `o4_renew/scripts/H06_doc_append_notes.py` | O4 | ② |
| D5 | `o169_da_spectral_first_principles/scripts/11_session_start_slim.py` | O169 | ③ |
| D6 | `o3_node_temperatures/scripts/23_fix_paths_persistent.py` | O3 | ③ |
| D7 | `o59_z3_12_subspace/scripts/fix_ghost_paths.py` | O59 | ③ |
| D8 | 其他自家批量寫入（6 支） | 各系列 | ③ |
| — | v11 六支（含 M32 normalise） | 版本閘拒收 | 記錄備查 |

---

## 九、本 O 未做的事（界線）

```
· 未修改任何上述腳本（全部在 O72 範圍外）
· 未刪除任何檔案
· 未執行任何 git 命令
· 未對 v11 發 handoff（版本隔離閘）
· 修復責任在各接收 pid 之 session；本文件只提供證據與建議處置
```

---

## 遷移註記（2026-12-21, AUDIT）

以下一次性跨記錄工具已移出 `scripts/`（避免每次執行污染他人四件套），並加雙旗標硬閘：
無 `--apply --i-know-this-writes-other-records` 時 **exit 1、零寫入**。

- `scripts/batch_create_o95_o98.py`
  → `data/oneoff/batch_create_o95_o98.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o207_boson_mass_tower/scripts/12_cross_o_handover.py`
  → `o207_boson_mass_tower/data/oneoff/12_cross_o_handover.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o207_boson_mass_tower/scripts/14_remediate_duplicate_appends.py`
  → `o207_boson_mass_tower/data/oneoff/14_remediate_duplicate_appends.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o207_boson_mass_tower/scripts/15_remediate_dedup_v2.py`
  → `o207_boson_mass_tower/data/oneoff/15_remediate_dedup_v2.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o207_boson_mass_tower/scripts/16_remediate_final.py`
  → `o207_boson_mass_tower/data/oneoff/16_remediate_final.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o207_boson_mass_tower/scripts/18_final_dedup.py`
  → `o207_boson_mass_tower/data/oneoff/18_final_dedup.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o169_da_spectral_first_principles/scripts/11_session_start_slim.py`
  → `o169_da_spectral_first_principles/data/oneoff/11_session_start_slim.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）

> 移出原因與完整清單見 `problem_register` 2026-12-21 事件；本節只記錄路徑變更。
