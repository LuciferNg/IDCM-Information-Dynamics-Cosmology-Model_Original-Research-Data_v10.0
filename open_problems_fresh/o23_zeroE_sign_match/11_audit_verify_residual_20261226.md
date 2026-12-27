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
| XM3 | H5（弱信號 = CMB 大尺度結構） | ✅ **O21 QA6 已結案**（WMAP 9yr ILC 非 Planck，5/5 PASS）；本輪方向**反轉**（旋轉虛無 p 更細） | 非本 O 域 |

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

---

## 十一、第三輪（SA5）審計 — 2026-12-26 晚

### 11.1 範圍

| 項 | 內容 |
|:--|:--|
| 新推導文檔 | `12_derivation_residual_sa5_neff.md`（C12） |
| 新腳本 | `scripts/12_sa5_neff_structural.py` |
| 新數據 | `data/12_sa5_neff_structural.json` |
| 原判 🟡 項 | **SA5**（n_eff 一般公式）→ ✅ 閉合 |
| 審計腳本改動 | `98_doc_audit.py`（+H 段 10 項）、`99_flat_audit.py`（F3a 解析範圍） |
| 受影響文檔 | `02_results` §9.9、`01_problem_record` 時序 20–22、四件套 |

### 11.2 SA5 判詞（凍結判據 → 結果）

```
S1 |R_theory,sample − R_meas| ≤ 0.05   → 0.007912  ✅（0.684697 vs 0.692610）
S2 max|w_ℓ|(ℓ≤3) ≈ 0（1e−2）          → 0.047898  🔴 未達（21× 抑制，不放寬）
S3 |n_eff,theory − n_eff,meas| ≤ 5    → 0.9844    ✅（87.1695 vs 86.1851）
```

★ **S2 之處理為本輪紀律重點**：判據未達即如實記 🔴，**未因 S1／S3 通過而放寬**。
`98_doc_audit` 之 H3 檢查強制要求 `verdict.S2 is False` ⟹ **不可把未達寫成通過**
（防止日後誤修文檔）。

### 11.3 兩個 n_eff 必須分清（`09`／`10` 之表述已校正）

| 統計量 | $R$ | $n_{\rm eff}$ | 宣稱者 |
|:--|--:|--:|:--|
| 線性 $X=p^\top T/n$ | 0.692610 | **86.1851** | 本輪公式（$12$） |
| 秩（Spearman $\rho$） | 0.750522 | **79.6917** | `09` §4、`10` §3 |

兩者**不可互換引用**。原述 79.6917 屬秩基準；公式只宣稱預測線性統計量（$|\Delta|=0.98$）。

### 11.4 決定性教訓 #2：腳本自身印牆鐘 ⟹ 假 FAIL

**現象**：`--rerun` 報 `09_qa2_joint_null.py` 非 byte-identical，且**兩側 byte 數完全相同**
（5368 vs 5368）。

**根因**：$09$ 於三處印 `耗時 {time.time()-t0:.1f}s` ⟹ `0.4s`→`0.5s` 為同長度不同內容。
**單進程、無並發** ⟹ **非同** 上一輪記錄之並發中間態。

★ **重要更正（反轉前判）**：上一輪（§六）將「byte 同而內容異」**全部**歸因於並發 ＋
緩衝次序。本輪證明該現象有**兩個獨立來源**：

| 來源 | 指紋 | 修法 |
|:--|:--|:--|
| ① 多進程並發同寫 log ＋ `capture_output` 次序 | byte 同、內容異，**可重現性取決於排程** | `stdout=PIPE, stderr=STDOUT`、單進程 |
| ② **腳本自身印非純計算量**（牆鐘／隨機種子／時間戳） | byte 同、內容異，**每次必現** | **不印入 stdout**；改記入 JSON |

**修法（嚴格局）**：`_elapsed` 只落 JSON，stdout 變純計算函數。

**驗證**：$09$ 兩跑 `byte-identical`（6097 == 6097），且與存檔 log 相同。
**關鍵值全不變**：`p_rot[rho]=0.032597`、FWER `0.091799/0.053695/0.150785`、
`ρ=0.240596`、`AUC=0.540541`。

★ **方法論教訓**：**任何餵給決定性證明的 log，其內容必須是計算的函數，不得含牆鐘／
主機狀態**。此後新腳本一律遵守。

### 11.5 閘口修正（皆非放寬）

| 閘 | 舊 | 新 | 理由 |
|:--|:--|:--|:--|
| `98_doc_audit` A1 | DOCS 不含 `12_` | 加入，token `0.007912/0.684697/0.692610/86.1851/1.001673/C12/0.933972` | 新推導文檔必納入溯源 |
| `98_doc_audit` H 段 | 無 | H1–H10（SA5 專核） | 防「未達寫成通過」 |
| `99_flat_audit` F3a | 只認 `scripts/` | 亦認 `scripts/_bak/` | 改名記錄**必須**提及已退役舊名（`99b/99c/99d`），而該等檔案實存於 `_bak/` ⟹ 只認 `scripts/` 會假 FAIL |

★ F3a 之修正**不降低斷鏈標準**：真斷鏈（兩處皆無）仍報 FAIL。

### 11.6 最終全鏈（第三輪，單進程）

```
15 支腳本           全 rc=0
99_verify_all       13/13  PASS
98_doc_audit        79/79  PASS（含新增 H1–H10）
99_flat_audit       29/29  PASS
99_final_crosscheck 44 ✅ / 0 ❌
--rerun             43/43  PASS（1 self-SKIP：99_flat_audit.py 自指）
```

### 11.7 殘留

| 項 | 狀態 |
|:--|:--|
| **SA5** | ✅ **閉合（C12）** |
| CK1／XM2 | ✅ 閉合 |
| **XM3** | ✅ **閉合**（O21 QA6 結案，2026-12-27T06:26 回執） |
| QA2／SA1／QA3／SA2／SA3／QA1／XM1 | 🟡 已量化／改判詞邊界（非缺陷） |
| SA4 | 🔴 已閉合（結構不可能） |

**本 O 內部可推項 = 0。** 殘留 🟡 皆為**外部依賴**（ACT DR6／SPT-3G 已發還 O21 為 QA6；
更大樣本需 120 點集而 SA4 已證不可達）。

---

## 十二、第四輪（XM3 閉合 ＋ 陳舊狀態閘修補）— 2026-12-27

### 12.1 入站回執

O21 於 `2026-12-27T06:26:09` 送 `handoff_receipt`（O21 → O23，**回執類 ⟹ 待承接 0**）：
以其 `QA6` **結案本 O 之 XM3** —— WMAP 9yr ILC v5（**非 Planck**，官方 SHA-256 逐位核）
4.17° 重驗 node 9，**5/5 PASS**（rank 3/60 逐位相同、r(60)=0.9860、|ΔT9|=7.019 μK=0.153σ₆₀）
⟹ Planck 共同系統誤差排除。詳 `02_results.md` §9.10。

### 12.2 本 O 獨立重算（唯讀，不寫 O21 任何檔案）

由 O21 `data/nonplanck_verify.json` 之 60 向量自行重算 5 判據 —— 全部復現
（rank 3/3、|Δz| 0.1940、r 0.985992、同號、0.1532），額外平滑 √(4.17²−1²)=4.048321° 一致。
**交叉核**：O21 `T60_Planck_uK` vs 上游 O3 `node_temps.txt` ⟹
**max|Δ| 0.000050 μK、RMS 0.000028 μK、r 1.00000000（60/60）**
⟹ O21 用精確節點座標，無 C6 之 2dp 捨入偏移。

### 12.3 影響範圍核

**無下游推導受影響** —— 本 O 全部核心判詞（Fisher p=0.3404、三重虛無 FWER 0.054–0.151、
功效 0.1075–0.5692、LOO 0/60）只用 Planck SMICA 4.17°；XM3 屬**方法邊界之解除**，
非結果變更。XM3 🟢「已發還」→ ✅ **閉合**。

### 12.4 ★ 自捕陳舊狀態漂移（閘口盲點）

`final_result.md` 依賴行在 SA5 閉合後**仍寫**「SA5（n_eff 一般式）🟡 開放」。
舊 `98_doc_audit` 只查行數（≤20）與 token 存在 ⟹ **捉唔到陳舊狀態**。真盲點。

**修補**：新增 I 段 6 項 —— I1 `final_result` **不得含「🟡 開放」**；
I2 SA5 已閉合；I3 XM3／QA6 結案；I4 `02_results` 含 0.9860／1.00000000；
I5 `problem_start` XM3 標 ✅；I6 記 5/5 PASS。

★ 教訓：**閘只查「有冇」捉唔到「過時」** —— 狀態類欄位需另設**否定式**檢查
（不得殘留舊狀態標記），單靠正面 token 存在性不足。

### 12.5 審計

```
98_doc_audit   85/85 PASS（79 ＋ 新增 I1–I6）
99_flat_audit  29/29 PASS
```

### 12.7 QA6 之獨立復現 ＋ beam 魯棒性（`scripts/13_qa6_beam_robustness.py`，本 O 自做）

本 O 以**獨立重寫**（唯讀讀 O21 原始 FITS，不寫 O21 任何檔案）復現 QA6：

- **逐位復現 8 個量**（T9_WMAP −114.011430、T9_Planck −106.992346、T0_WMAP −132.905344、
  rank 3、r(60) 0.985992、z −2.502465、|ΔT9|/σ₆₀ 0.153234、σ₆₀ 45.8064）⟹ 全 ✅
- ★ **v1 曾漏 `hp.remove_dipole`**（O21 `extract()` L85）⟹ T9 得 −108.738（差 5.27 μK）；
  補回後逐位一致 ⟹ 差異係**我漏步**，非 O21 之誤。此為**自捕**第 3 例。
- **O21 未做之 beam 敏感度**：beam_intrinsic ∈ [0.7°, 1.4°]（8 值）⟹ rank 恆 3、
  T9 spread 僅 0.1891 μK、|ΔT9|/σ₆₀ ≤ 0.1616、r(60) ≥ 0.985785 ⟹ **ROBUST**。
- **對照**：完全不補償 beam ⟹ rank 變 4、r 0.738 ⟹ 補償必要；但 beam 取值不影響結論。

數據 `data/13_qa6_beam_robustness.json`。

⟹ QA6 之 5/5 PASS 不依賴 WMAP 有效 beam 之精確假設。`98_doc_audit` J 段 10 項專核
（J1–J9 讀 json 斷言，J10 交差核文檔）。

### 12.8 目前總計（截至本輪）

```
腳本                 16 支，全 rc=0（含新增 13_qa6_beam_robustness.py）
99_verify_all        13/13   PASS
99_final_crosscheck  44/44   PASS
98_doc_audit         97/97   PASS（A–J 十段）
99_flat_audit        29/29   PASS
--rerun              43/43   PASS（1 self-SKIP）
```

★ 註：§11.6 之 `79/79`／`28/28`／`43/43` 為**第三輪快照**，保留不改（append-only）；
**當前值**以本節為準。

### 12.6 register gate 逃生（本輪）

本輪 commit 被 gate 擋：`HARD DRIFT 19 = [STATUS-DRIFT] 1 + [REF-MISSING] 16 +
[BLOCK-DRIFT] 2`（另有 NO-BLOCK 762／SEED-DISAGREE 62／INFO-DB-ONLY 1）。
逐條核：**全屬他記錄**（O78 STATUS-DRIFT 1；M4 REF-MISSING 16；O265／O266 BLOCK-DRIFT 2）；
`register.py check` 篩 O23 僅 1 命中，且該命中係 seed-state 長字串內文提及 `O23`，**非 drift**。
⟹ 本 O drift = 0，依前例以 `REGISTER_GATE_ALLOW_DRIFT=1` 逃生，理由記錄於此。