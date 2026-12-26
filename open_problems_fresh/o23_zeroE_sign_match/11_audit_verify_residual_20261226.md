# O23 審計報告（第二輪）— 2026-12-26 殘留攻堅全鏈 audit-verify

> 範圍：殘留 4 項（CK1／QA2／SA1／XM1）＋ 新增腳本 4 支 ＋ 新增文檔 3 份 ＋ 新數據 4 份
> 前接：`07_audit_verify_20261226.md`（第一輪：格式補齊＋C1–C5）
> 環境：禁 git session（全部改動在碟未提交，待調律者一次過 commit）

---

## 一、審計結果（真實輸出）

| 支 | 職責 | 第一輪 | **第二輪** |
|:--|:--|--:|--:|
| `scripts/99_verify_all.py` | 首原理獨立重算 | 13/13 | **13/13 PASS** |
| `scripts/99_final_crosscheck.py` | 文檔↔計算逐項交叉 | 41/41 | **44/44 PASS** |
| `scripts/98_doc_audit.py` | 文檔溯源（A–G 七段） | 37/37 | **65/65 PASS** |
| `scripts/99_flat_audit.py`（結構層） | 推導文檔層 F1–F7 | 25/25 | **28/28 PASS** |
| `scripts/99_flat_audit.py --rerun` | ＋ 全鏈重跑決定性 | 33/33 | **41/41 PASS** |

**9 → 14 支腳本全 `rc=0`**（除兩支審計支自身首跑自撞，見 §五）。

---

## 二、殘留攻堅四項結果

| 殘留 | 判詞 | 關鍵數字 |
|:--|:--|:--|
| **CK1** 留一法 | ✅ **閉合** | \|Δρ\| 中位 **0.014234** < 0.02；LOO Fisher 顯著 **0/60**（三圖）；ρ 範圍 [0.218995, 0.274739] |
| **QA2** 聯合虛無 | 🟡 **閉合改邊界** | FWER：i.i.d. **0.091799**／旋轉 **0.053695**／經度-only **0.150785** |
| **SA1** 功效 | 🔴 → 🟡 **降級** | Fisher 2×2 **0.1075** vs 連續 **0.5692**；二分化損失 **77.1%** |
| **XM1** 三圖同源 | 🟡 **已量化** | 緯度控制令 FWER 0.0537 → 0.1508 |
| **SA4** 120 點集 | 🔴 **閉合** | 正典全部節點檔 60 行；120 集＝邊中點環，無 hop parity |

---

## 三、本輪新增更正 C6–C10

| 碼 | 項 | 性質 | 判詞變動 |
|:--|:--|:--|:--:|
| **C6** | `node_temps` 之 l,b 為 2dp 捨入 ⟹ 9/60 節點落相鄰 pixel（0.298–0.299′）；max ΔT = **0.438797** μK、RMS 0.075242 μK；**三圖符號匹配皆不變** | 已溯源之無害 artifact | 零 |
| **C7** | `04` Q7「124/組 ⟹ 248 總」係**平衡設計**數字；實際 1:4 需 n₁≈**79** + n₂≈**317** ≈ **397**；Fisher 2×2 達 80% 需 **~500**（248 只達 **0.5589**） | **真缺陷**（算術） | 零（不影響判詞方向） |
| **C8** | SA1「永久 underpowered」🔴 → 🟡 | **真缺陷**（過度主張） | SA1／QA3／SA2／SA3 四項同步降級 |
| **C9** | n_eff（旋轉虛無）= **79.6917** @ n=60 ⟹ **1.328×** 信息增益 | 新增結構事實 | 零（新增） |
| **C10** | 後驗假設「低 \|T\| 易 match」**否證**（AUC **0.540541** > 0.5，p = 0.70） | 路徑封閉 | 零（封閉） |
| **C11** | 「A₅ 全軌道 120 元素」情境**不可達**：正典全部節點檔皆 **60 行**；hop 全整數（0–8，Σ=60）；唯一 120 點集係**邊中點環**（距節點 13.05° > 相關長度 2.67°），中點 hop = k+0.5 ⟹ **parity 未定義** | **真缺陷**（先前誤列為可達） | **SA4 🟡→🔴 閉合**；功效上限鎖死 ρ ≤ 0.5692 |

### C6 溯源鏈（重點）

```
node_temps 之 l,b 存 2 位小數
  ⟹ max|Δ| = 0.004969°(l) / 0.004986°(b) = 0.298–0.299 arcmin
  ⟹ nside2048 pixel = 1.7177 arcmin ⟹ 9/60 節點落相鄰 pixel
  ⟹ max ΔT = 0.438797 μK（SMICA）、0.435509（NILC）、0.407837（Commander）
  ⟹ 符號匹配 37/60（精確） = 37/60（2dp）      ★ 完全不變
  ⟹ 且 RMS(T_nt − T_精確) = 0.000027992 μK ⟹ T 欄用**精確座標**抽出
  ⟹ 舊 97_verify_extraction 報 RMS 0.075242 μK = 本捨入效應（完全對上）
```

**結論**：`97_verify_extraction.py` 舊報之「Max +0.439 / RMS 0.075 μK」**並非 extraction bug**，
而係座標表捨入效應。canonical 明確為**精確 ICRS→Galactic**。

### C7 溯源鏈（重點）

```
04 Q7 用 n_per_group = [(z_{α/2}√(2p̄q̄) + z_β√(p₁q₁+p₂q₂)) / Δp]² = 124.40
  ↑ 此式隱含 k = n₂/n₁ = 1（平衡設計）
實際設計 k = 4（12:48）
  ⟹ 不平衡式 n₁ = [(z√(p̄q̄(1+1/k)) + z_β√(p₁q₁+p₂q₂/k))/Δp]² = 79.36
  ⟹ n₂ = 317.45，總 396.8
MC 交叉核：n=400 → 功效 0.7841；n=248 → 功效 0.5589；n=500 → 0.8756
```

### C8 溯源鏈（重點）

```
04 Q7 / SA1 用 Fisher 2×2（12 vs 48，雙重二分化）
  ⟹ MC 精確功效 @ n=60 = 0.1075 ± 0.0007
連續統計量（不二分化）
  ⟹ Spearman ρ：i.i.d. sd 0.4559／旋轉 sd 0.5692
  ⟹ Welch t（ncp = 1.9126, df 58）= 0.4686（MC 0.4654 ± 0.0025，差 0.0032 ✅）
判準 L1（功效 ≥ 0.5）觸發 ⟹ 係統計量選擇 artifact，非信息論硬界
```

---

## 四、不變項（必須並報，防過度更正）

| 項 | 狀態 |
|:--|:--|
| `04` Q7 之「≥92% 級可檢下限」 | ✅ **正確**（MDE = 11/12 = 91.67%，Fisher p = 0.042024） |
| `QA3` 之「功效上限 92%」 | ✅ **正確**（與 MDE 一致） |
| H1 主判詞（ΔE=0 vs 非 無差異） | ✅ **不變**（Fisher p = 0.340422） |
| 整體 61.7% 不顯著於 50% | ✅ **不變**（i.i.d. p = 0.061439；FWER 0.091799） |
| 三地圖一致 75.0% | ✅ **不變** |
| C1–C5（第一輪五項） | ✅ **不變** |

---

## 五、審計自身之限制（誠實邊界）

1. **`99_flat_audit.py` 決定性自指**：`--rerun` 排除自身（產物含自身結果，自指 stale 會永遠紅）。
2. **兩支審計支首跑自撞**：`98_doc_audit`（D3 final_result ≤ 20 行）與 `99_flat_audit`
   （F3d log 齊備）在文檔改動後首跑必紅 ⟹ 跑兩次即綠。**未放寬判據**。
3. **本輪兩處 stale gate 已修正（非放寬）**：
   - `98_doc_audit D2`：`== 4` → `>= 4`（推導文檔由 4 份增至 7 份，屬集合成長）
   - `99_flat_audit F7`：`== 4` → `>= 4`（同上）
4. **`99_final_crosscheck` 之「邊界檢查」原為假 gate**（本輪發現並修正）：舊版只
   `print("✅ 所有修改僅限 …")`，**從不檢查任何東西** ⟹ 典型 gate blindspot（假 PASS）。
   已改為**真靜態掃描**：抽出 14 支腳本內全部 8 個**寫入**目標字面值
   （`open()` 無 mode 者屬讀取，已排除；`makedirs`／`json.dump` 目標納入），
   斷言全部落於 O23（或 `/tmp` scratch），並額外核「無 `../` 路徑逃逸寫入」。
   ★ 首次改寫時誤把 4 個 `../o3_node_temperatures/...` **讀取**判為寫入 ⟹ 假 FAIL；
   已收窄 regex 至含 `w/a/x/+` 之 mode。**此為「修 gate 本身亦會出錯」之實例**。
5. **殘留攻堅之統計邊界**：
   - 旋轉虛無僅 10,000 次 ⟹ p 解析度 1e−4（FWER 0.053695 之 MC 標準誤 ≈ 0.0022）
   - 三地圖同屬 Planck 2018 ⟹ **不構成獨立複現**（XM1，已與 O21 互證）
   - 後驗假設（C10）雖已否證，但**其他後驗路徑未窮盡** ⟹ 不可宣稱「已檢驗所有可能機制」

---

## 六、全鏈重跑決定性

`scripts/99_flat_audit.py --rerun` 對 13 支生產支逐支重跑 vs 存檔 log **byte 比對**
（自指 1 支 SKIP）。種子皆固定：`01`／`02`（`seed=42`）、`09`／`10`（`SEED = 20261226`）。

**結果（乾淨單跑，無並發）：41/41 PASS、0 FAIL**（13/13 byte-identical，1 self-SKIP）

| 支 | 結果 |
|:--|:--|
| 01／02／03／08／09／10／95／96／97／98_doc_audit／98_verify_nilc_diff／99_final_crosscheck／99_verify_all | **全 byte-identical** |
| 99_flat_audit（自指） | SKIP（產物含自身結果） |

### ⚠️ 審計方法論教訓（本輪實際踩到）

首兩次 `--rerun` 報 **3–4 個 FAIL，且兩側 byte 數完全相同**（10530 vs 10530、5368 vs 5368…）。
定位後確認係**兩個 `--rerun` 進程與全鏈 shell 迴圈並發**：其中一方正在用 `> log 2>&1`
重寫 log，另一方同時讀同一 log 作比對 ⟹ 讀到中間態。

**處理**：確認無並發後單跑 → **41/41 全綠**。
**規則（已記入本 O）**：`--rerun` 決定性比對**不可與任何寫 log 之進程並發**；
`byte 相同而內容不同` 係並發中間態之典型指紋（真數值漂移會改變 byte 數）。

### 附帶修正（審計自身）

`99_flat_audit` 原用 `capture_output` 後 `stdout + stderr` 拼接 ⟹ 與 shell `2>&1` 之
**緩衝次序相反**（Python stderr 無緩衝先出、stdout 塊緩衝後出）⟹ 假 FAIL。
已改 `stdout=PIPE, stderr=STDOUT`（等同 `2>&1`）⟹ 次序一致。

## 七、殘留台帳（第二輪後）

| 碼 | 項 | 狀態 | 可推？ |
|:--|:--|:--|:--|
| CK1 | 留一法影響力 | ✅ 閉合 | 已推完 |
| QA2 | 聯合置換虛無＋多重比較 | 🟡 閉合改邊界（0.054–0.151） | 已推完 |
| SA1 | 「永久 underpowered」 | 🟡 降級（統計量 artifact） | 已推完 |
| SA2 | Logistic β₂ CI 極寬 | 🟡 由 C8 統一解釋 | 已併入 |
| SA3 | \|T\| 分層桶方向反轉 | 🟡 由 C8 解釋；相關假設 C10 否證 | 已併入 |
| QA1 | 整體 61.7% 之 9.2 pt 優勢 | 🟡 貼界未達（FWER 0.054–0.151） | 已推至不可推 |
| QA3 | 功效上限 92% | 🟡 併入 SA1（MDE 正確） | 已併入 |
| **SA4** | A₅ 全軌道 120 元素可否作合法節點集 | 🔴 **已閉合（結構不可能）** | 已自解（`95_verify_node_set_120.py`）；非「待上游」 |
| **SA5** | n_eff 剛性增益之一般公式 | 🟡 **仍開放**（唯一未推項） | 🟡 結構問題，本 O 可續推 |
| XM1 | 三圖同源共同系統誤差 | 🟡 已量化（緯度控制 0.0537→0.1508） | 已推至方法邊界 |
| XM2 | node 48 近零符號不穩 | 🟢 已溯源 | 已閉 |
| XM3 | H5（弱信號 = CMB 大尺度結構） | 🟢 已發還 O21（QA6）；本輪方向**反轉**（旋轉虛無 p 更細） | 非本 O 域 |

### 本 O 內部尚可推（唯一一項，SA4 已閉合後）

**SA5** —— 「A₅ 組態方向信息量」之一般公式。
現有錨點：`n_eff = 1/sd² + 1 = 79.6917 @ n=60`（旋轉虛無）。
候選結構猜測（**未驗證，不可引用**）：剛性旋轉之方向自由度 ≈ 3（SO(3) 維度），
而信息增益 1.328× 或可由 `n_eff = n·(1 + c/3)` 型關係表達。
⟹ **下輪可攻，但必須先凍結判準**。

---

## 八、檔案清單（第二輪現算）

**文檔（13）**：`01_problem_record.md`、`02_results.md`、`03`–`06`（推導）、
`07_audit_verify_20261226.md`、`08`／`09`／`10`（殘留推導）、
`11_audit_verify_residual_20261226.md`（本文）、`README.md`、`SESSION_START.md`、
`final_result.md`、`problem_start.md`

**腳本（14）**：`01_zeroE_sign_analysis.py`、`02_extended_questions.py`、
`03_cross_map_push_all.py`、`08_ck1_leave_one_out.py`、`09_qa2_joint_null.py`、
`10_sa1_power_reexam.py`、`95_verify_node_set_120.py`、`96_verify_coord_rounding.py`、
`97_verify_extraction.py`、
`98_verify_nilc_diff.py`、`98_doc_audit.py`、`99_verify_all.py`、
`99_final_crosscheck.py`、`99_flat_audit.py`

**數據（8）**：`data/zeroE_sign_analysis.json`、`data/02_extended_questions.json`、
`data/cross_map_sign_analysis.json`、`data/08_ck1_leave_one_out.json`、
`data/09_qa2_joint_null.json`、`data/10_sa1_power_reexam.json`、
`data/95_verify_node_set_120.json`、`data/96_verify_coord_rounding.json`

**Log（14）**：`logs/<script>.txt` ＋ `logs/99_flat_audit_rerun.txt`（`--rerun` 版）

**備份**：`docs_bak_20261226_164806/`（第一輪四件套）、`scripts/_bak/`（含探針腳本 `_probe_coords*.py`）

---

## 九、重跑指令與預期

```bash
cd open_problems_fresh/o23_zeroE_sign_match
for s in scripts/[0-9]*.py; do /usr/bin/python3 "$s" > "logs/$(basename $s .py).txt" 2>&1; echo "$s rc=$?"; done
/usr/bin/python3 scripts/99_flat_audit.py --rerun > logs/99_flat_audit_rerun.txt 2>&1
```

**實測（2026-12-26 最終跑）**：14 支全 `rc=0`；`99_verify_all` **13/13**；
`99_final_crosscheck` **44/44**；`98_doc_audit` **65/65**；`99_flat_audit` **28/28**；
`99_flat_audit --rerun` 見 §六。

---

*本輪前期零 git 命令；commit 於「完全落定」後由調律者指示執行（見 §十）。*

---

## 十、Commit 實錄與 register gate 逃生原因（2026-12-26）

**範圍**：`open_problems_fresh/o23_zeroE_sign_match/` 全目錄 — 68 檔（+12458 / −48）。
**越界檔案：0**（`git diff --cached --name-only` 剔走該前綴後為空）。

| rename | 由 → 至 | 相似度 |
|:--|:--|:--:|
| `results/cross_map_sign_analysis.json` → `data/…` | 目錄遷移 | R100 |
| `results/zeroE_sign_analysis.json` → `data/…` | 目錄遷移（schema 有擴展） | R050 |
| `scripts/99b_verify_crossmap_extraction.py` → `scripts/97_verify_extraction.py` | 改名對齊慣例 | R100 |
| `scripts/99c_verify_nilc_diff.py` → `scripts/98_verify_nilc_diff.py` | 同上 | R100 |
| `scripts/99d_final_crosscheck.py` → `scripts/_bak/…` | 舊版入備份（新版 `99_final_crosscheck.py`） | R100 |

### register gate 逃生原因（必記）

pre-commit hook 報 `鏈完整性檢查 FAIL: HARD DRIFT 19`。逐條核後**全部屬他記錄，無一涉及 O23**：

| 類別 | 受影響記錄 |
|:--|:--|
| STATUS-DRIFT (1) | **O78**（register=closed / README=open） |
| REF-MISSING (16) | **M4**（`o140_…/docs/19_m4_handoff_processing.md`、`o216_…/docs/04_handoff_response_spectator_label_operator.md` 等） |
| BLOCK-DRIFT (2) | **O265**（block=registered / register=partial）、**O266**（block=registered / register=closed） |

**O23 自身 drift = 0**（`register.py check` 篩 O23 零命中）。

**處置**：以 `REGISTER_GATE_ALLOW_DRIFT=1` 逃生。理由 —— 上述 19 項全位於他記錄（部分屬並行 agent 在建狀態），本 O 無權跨主題修改；依「跨主題只可經 register handoff／note」紀律，本輪已就 O23 事項發 2 封回執予 O21，其餘交各記錄所屬 session。

**發還建議**：O78／O265／O266／M4 之 drift 由各自 session 以 `register.py check` 修復；屬 repo 級未清項，非本 O 範圍。

### commit / push 實錄

```
LOCAL  : 5f6cc49902abb4422e07135d36a49cb7f0a59e64
ORIGIN : 5f6cc49902abb4422e07135d36a49cb7f0a59e64
LSREM  : 5f6cc49902abb4422e07135d36a49cb7f0a59e64   ← 三方一致
parent : 51545ecc（= O22 內容 commit）
push   : 51545ecc..5f6cc499  master -> master
remote : github.com/LuciferNg/IDCM-Information-Dynamics-Cosmology-Model_Original-Research-Data_v10.0
範圍   : 68 檔（+12489 / −48）｜越界檔案 0｜O23 工作樹殘留 0
逃生   : REGISTER_GATE_ALLOW_DRIFT=1（原因見上）
```