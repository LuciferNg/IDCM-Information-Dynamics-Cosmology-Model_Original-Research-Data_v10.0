# O23 審計報告 — 2026-12-26（全鏈 audit-verify）

> 範圍：本 O 全部 9 支腳本 ＋ 10 份文檔 ＋ 3 份數據
> 觸發：用戶 7 項清單（格式補齊／腳本齊備／audit-verify／數字漂移／handoff／四件套／殘留）
> 環境：禁 git session（全部改動在碟未提交，待用戶一次過 commit）

---

## 一、審計四支與結果

| 支 | 職責 | 結果 |
|:--|:--|:--|
| `scripts/99_verify_all.py` | 首原理獨立重算（13 項） | **13/13 PASS** |
| `scripts/99_final_crosscheck.py` | 文檔↔計算逐項交叉核 | **41/41 PASS** |
| `scripts/98_doc_audit.py` | 文檔數字溯源審計（A–E 五段） | **37/37 PASS** |
| `scripts/99_flat_audit.py`（結構層） | 推導文檔層 F1–F7 | **25/25 PASS** |
| `scripts/99_flat_audit.py --rerun` | 上列 ＋ 全鏈重跑決定性（8 支比對，自指 1 支 SKIP） | **33/33 PASS** |

**全鏈重跑**：9 支腳本全 `rc=0`；`--rerun` 模式下 8 支重跑 vs 存檔 log **byte-identical**
（`01`／`02`／`03`／`97`／`98_doc_audit`／`98_verify_nilc_diff`／`99_final_crosscheck`／`99_verify_all`）。
自指支 `99_flat_audit` 按其設計排除（見 §四）。

Log 位置：`logs/99_flat_audit.txt`（結構層 25/25）、`logs/99_flat_audit_rerun.txt`（33/33）。

---

## 二、數據零漂移證據（誠實版）

### `data/cross_map_sign_analysis.json` — **byte-identical**

```
遷移前 (results/)  0c2d87b1803d608870a199b44f7e40f7616abee0316dfa5b186180c04edf4fcb
遷移後 (data/)     0c2d87b1803d608870a199b44f7e40f7616abee0316dfa5b186180c04edf4fcb  ✅ 相同
```
全鏈重跑後仍為同一 hash ⟹ 路徑遷移＋重跑**零影響**。

### `data/zeroE_sign_analysis.json` — **hash 已變，但零數值漂移**

```
遷移前 (results/)  fc35f8af6fa7cabde1536fc10f2d5958ad2e04fd8be1800deee20e8a8fb359b0
遷移後 (data/)     fad38ba604150ef2818ffe7c13821c83471edad6958a61df0cd89cc2852504e2  ⚠️ 已變
```

**原因（非漂移）**：本輪為 C1／C2 之可審性而**擴展 schema**，新增 8 個鍵
（`fisher_p_two_sided`、`fisher_p_one_sided_greater`、`logistic_beta_absT`、
`logistic_ci_absT`、`high_lat_nodes`、`high_lat_zeroE_count`、`high_lat_binom_p`、
`high_lat_definition`）。舊鍵**全部保留**。

**零數值漂移逐位核**（舊 13 鍵）：

| 鍵 | 遷移前值 | 遷移後值 | 相同? |
|:--|:--|:--|:--:|
| `fisher_p` | 0.3404219881195024 | 0.3404219881195024 | ✅ |
| `fisher_odds_ratio` | 2.142857142857143 | 2.142857142857143 | ✅ |
| `bootstrap_p_ge75` | 0.23575 | 0.23575 | ✅ |
| `hypergeometric_p_ge9` | 0.235796299930412 | 0.235796299930412 | ✅ |
| `logistic_beta_zeroE` | 0.9279573207253567 | 0.9279573207253567 | ✅ |
| `logistic_ci_zeroE` | [−0.5059514010832092, 34.740974220718385] | 同 | ✅ |
| `zeroE_match` / `zeroE_total` | 9 / 12 | 9 / 12 | ✅ |
| `nonE_match` / `nonE_total` | 28 / 48 | 28 / 48 | ✅ |
| `high_lat_match` / `high_lat_total` | 3 / 4 | 3 / 4 | ✅ |
| `significant` | false | false | ✅ |

⟹ **13/13 舊鍵值逐位相同；變動純屬 schema 擴展**（skill 明文 recipe：doc 溯源需要時
「喺 producer JSON 加字串欄」而唔改 doc 數值）。

### `data/02_extended_questions.json` — 本輪新增

`ccf5e764492a0b0eb298efea31ec02a5b672c1b3afdc61e7a353e21c9130a071`（Q1–Q7 首次落 JSON）。

---

## 三、本輪發現並修正之 5 項（C1–C5）

| 碼 | 項 | 性質 | 判詞變動 |
|:--|:--|:--|:--|
| **C1** | 高緯度 4 節點集誤植 `{0,4,7,31}` → 正典 `{10,22,25,32}` | **真缺陷**（集合與標籤「\|b\|>60」及「ΔE=0」皆不符） | 零（皆「唔顯著」；但 ΔE=0 數 0→4、理由更正、獨立性判詞更正） |
| **C2** | Fisher p 0.3404 標籤寫「one-sided」實為 **two-sided** | **真缺陷**（標籤誤植；數值對） | 零（0.34 / 0.236 皆 >0.05） |
| **C3** | `02_extended_questions.py` bootstrap 無 seed ⟹ 兩跑不同 | **真缺陷**（非決定性） | 零（三個歷次 CI 皆跨零） |
| **C4** | 「coloring = BFS parity」被寫成本 O「關鍵發現」，實為**上游 O3 §5**（2026-08-17） | **歸屬缺陷** | 零（歸屬更正） |
| **C5** | `results/` 目錄命名與其他 O（`data/`）不一致 | 格式 | 零（JSON byte-identical） |

### C1 詳情（最重要）

**正典來源**：O3 `03_red_flag_galactic_plane.md` §建議修正 3
「改用高緯度 4 節點 **(32, 25, 10, 22)** 做零點證據」= **ΔE=0 ∩ |b| ≥ 20°**。

| 節點 | b (°) | 色 | T (μK) | 匹配 |
|:--:|--:|:--:|--:|:--:|
| 10 | +60.42 | 熱 | −11.680 | ❌ |
| 22 | −30.00 | 冷 | −23.632 | ✅ |
| 25 | −62.66 | 熱 | +10.353 | ✅ |
| 32 | +34.16 | 冷 | −4.135 | ✅ |

- 匹配 3/4 = 75.0%（舊值同數，**節點身份不同** —— 巧合）
- **ΔE=0 數 = 4/4**（舊寫 0）
- binom p (one-sided) = 0.3125 ⟹ 唔顯著
- **獨立性**：4 節點全屬 ΔE=0 組 ⟹ **非獨立檢驗**，係主判據 (9/12) 之子樣本

**必須區分（防混淆）**：O3 `03_red_flag` §3 報「高緯 4 節點 mean\|T\| = 12.45 vs 33.21，
Welch p=0.0074」係 **\|T\| 幅度** 檢定；本 O 步驟 7 係 **符號匹配** 檢定。
同一節點集、不同統計量，**互不蘊含、不可互相引用支持**。

### C4 詳情（歸屬）

O3 已於 2026-08-17 確立 parity（`02_results.md` §5 標題「解釋: 著色 = 圖論 BFS parity,
唔係溫度預測器!」；`final_result.md` line 9）。O23 只作 60/60 獨立重算。
⟹ 本 O **不宣稱**該結構身份為新發現；全部匹配率檢定之物理地位隨之界定為
「圖論標籤與溫度之巧合程度」，**唔係** IDCM 溫度預言能力。

---

## 四、審計自身之已知限制（誠實邊界）

1. **`99_flat_audit.py` 決定性自指**：`--rerun` 模式排除自身（其產物含自身結果，
   自指 stale 會令它永遠報自己 FAIL）。此為設計上之必然，非缺陷。
2. **`99_flat_audit.py` 首跑 log 自撞**：F3d「每支腳本有對應 log」在首跑時必紅
   （該支自身 log 未寫）。跑第二次即綠 —— 屬判據口徑，非文檔缺陷，**未放寬判據**。
3. **跨圖共同系統誤差**：三地圖（SMICA/NILC/Commander）在 4.17° 平滑下 r>0.995，
   同屬 Planck 2018 四圖，**無法**用此法排除共同前景清理系統誤差（見 XM1）。
4. **樣本量結構硬邊界**：detect 75% vs 58% 需 ~248 節點，A₅ 只給 60（ΔE=0 恰 12）
   ⟹ 本 O 核心問題在該效應量下**永久不可檢定**（SA1）。此為結構限制，非數據不足。

---

## 五、殘留台帳（承接 `problem_start.md` §四）

| 碼 | 項 | 狀態 | 歸屬 |
|:--|:--|:--|:--|
| SA1 | 樣本量結構硬邊界（需 ~248 節點） | 🔴 永久不可檢定 | 結構限制（A₅ 固定 60 節點） |
| SA2 | Logistic β₂ CI 上界 34.7 | 🟡 同 SA1，不獨立 | — |
| SA3 | \|T\| 分層桶 2–3 方向反轉（n ≤ 4） | 🟡 同 SA1，不獨立 | — |
| QA1 | 整體 61.7% 之 9.2 pt 優勢無解釋 | 🟡 弱信號·統計不足 | 已判死可檢性（SA1） |
| QA2 | Q3 (ρ=0.241) 與 Q5 (t=−1.913) 之 p≈0.06 未做聯合 permutation null | 🟡 **本 O 可解（未做）** | 本 O 後續 |
| QA3 | 功效上限 92%（受 12 個 ΔE=0 限制） | 🔴 結構硬邊界 | 同 SA1 |
| CK1 | 「剔除 node 0 後匹配率回落多少」未量測 | 🟡 **本 O 可解（未做）** | 本 O 後續 |
| CK2 | `color` 極性命名理由 | 🟢 O3 已暗示（node 0 落偶層） | O3 |
| XM1 | 三圖同源 Planck ⟹ 共同系統誤差不可排除 | 🟡 方法邊界（**O21 已獨立同意**，互證①） | 所有 CMB 節點分析共性 |
| XM2 | node 48（b=52.71°）近零符號不穩 | 🟢 已溯源，非結構 | 本文檔 §三 |
| XM3 | H5（弱信號 = CMB 大尺度結構）未獨立驗證 | ✅ **已結案 → O21 QA6 完成**（2026-12-27T06:26 回執，WMAP 5/5 PASS） | O21 域（本 O 零動作；已獨立重算復現） |

**可推項（本 O 內部，未做）**：QA2、CK1 —— 兩項皆低成本，列為下輪首選。
**已發還項**：XM3 → O21 於 2026-12-26 明示承接為其 `QA6`（推進路徑：ACT DR6／SPT-3G
90–150 GHz → 4.17° 平滑 → node 9）。本 O 對該項**零動作**。
**判死項（非開放）**：SA1／SA2／SA3／QA3 —— 同一結構硬邊界之四個面向。

---

## 六、handoff 狀態

| 類型 | 條數 | 依據 |
|:--|:--:|:--|
| register 入站（`target_pid == O23`） | **0** | ledger 結構欄位精確篩（非 substring） |
| register 出向 handoff | **0** | 本 O 從未發 handoff |
| 幽靈交接（文檔直 append） | **0** | mtime ＋ 塊簽名 ＋ ledger 三件並報（見 `SESSION_START.md` §Handoff 處理記錄） |

**register 同步**：本輪由 `state=open / state_source=inferred` 同步為
`state=closed / verdict=closed`，ref = `open_problems_fresh/o23_zeroE_sign_match/final_result.md`。

---

## 七、四件套同步狀態

| 文件 | 狀態 |
|:--|:--|
| `problem_start.md` | ✅ 本輪新建（依 o19 格式：狀態行＋問題陳述＋閉合對照＋驗證文檔＋殘留） |
| `SESSION_START.md` | ✅ 本輪擴充：現況節 ＋ Handoff 處理記錄（含三件正向證據） |
| `README.md` | ✅ 本輪新建（一頁摘要＋判詞對照＋檔案索引＋重跑指令＋依賴） |
| `final_result.md` | ✅ 本輪更新（19 行 ≤ 20 行上限；canon 數值全精度；上游歸屬標明） |
| `01_problem_record.md` | ✅ append-only 時序索引（13 條）＋ 推導文檔索引表 ＋ 更正記錄 C1–C5 |

---

## 八、檔案清單（現算，2026-12-26）

**文檔（11）**：`01_problem_record.md`、`02_results.md`、
`03_derivation_statistical_significance.md`、`04_derivation_extended_questions.md`、
`05_derivation_cross_map_verification.md`、`06_derivation_coloring_structure.md`、
`07_audit_verify_20261226.md`（本文）、`README.md`、`SESSION_START.md`、
`final_result.md`、`problem_start.md`

**腳本（9）**：`01_zeroE_sign_analysis.py`、`02_extended_questions.py`、
`03_cross_map_push_all.py`、`97_verify_extraction.py`、`98_doc_audit.py`、
`98_verify_nilc_diff.py`、`99_final_crosscheck.py`、`99_flat_audit.py`、`99_verify_all.py`

**數據（3）**：`data/zeroE_sign_analysis.json`、`data/02_extended_questions.json`、
`data/cross_map_sign_analysis.json`

**Log（9）**：`logs/<script>.txt`

**備份**：`docs_bak_20261226_164806/`（四件套原文）、`scripts/_bak/`（7 支腳本原文）

---

## 九、重跑指令

```bash
cd open_problems_fresh/o23_zeroE_sign_match
for s in scripts/[0-9]*.py; do /usr/bin/python3 "$s" > "logs/$(basename $s .py).txt" 2>&1; echo "$s rc=$?"; done
/usr/bin/python3 scripts/99_flat_audit.py --rerun
```

**預期**：9 支全 `rc=0`；`99_verify_all` 13/13；`99_final_crosscheck` 41/41；
`98_doc_audit` 37/37；`99_flat_audit` 25/25。

---

*本輪零 git 命令。全部改動在碟未提交，待調律者一次過 commit。*