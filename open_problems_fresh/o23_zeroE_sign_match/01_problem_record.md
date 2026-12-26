# O23: ΔE=0 節點符號匹配率偏高 — 75% vs 58%

> **來源**: O3 衍生 (o3_node_temperatures)
> **狀態**: ✅ **完全閉合** — 無統計顯著差異 + 所有延伸問題已推完
> **建立**: 2026-08-17

## 問題陳述

ΔE=0 節點 (12 個, k=2, 零能量寫入位元) 嘅「冷色/熱色」符號匹配率係 **75%** (9/12), 非 ΔE=0 節點 (48 個) 係 **58%** (28/48)。

**呢個差異 (75% vs 58%) 有冇統計意義?**

## 已知數據

| 量 | 值 |
|:---|:---|
| ΔE=0 匹配率 | 9/12 = **75%** |
| 非 ΔE=0 匹配率 | 28/48 = **58%** |
| 整體匹配率 | 37/60 = 61.7% |

## 注意 (混淆因素)

1. **ΔE=0 節點溫度接近零** (mean|T|=19.05 vs 36.18) — 小值容易 flip 符號, 匹配率高可能係「符號唔重要」嘅假象
2. 但 75% > 58% 方向係「ΔE=0 更匹配」— 如果反過來先係問題
3. 12 個樣本太少, Fisher exact test 可能冇力

## 開放問題

1. Fisher exact test: 75% vs 58% 嘅 p 值?
2. 排列檢驗: 隨機抽 12 個節點, 匹配率 ≥75% 嘅概率?
3. 溫度和匹配率嘅關係: 符號匹配率隨 |T| 點變化? (大值節點匹配率高係正常)
4. 高緯度 4 節點: 3/4 匹配 (75%) — 單獨檢驗

## 方法

1. Fisher exact 2×2: (ΔE=0, 非) × (匹配, 不匹配)
2. Bootstrap: 從 60 節點隨機抽 12 個, 計匹配率分佈
3. |T| 分層: 按絕對溫度分桶, 計各桶匹配率
4. 控制 |T| 後, ΔE=0 係咪仍然匹配率高? (logistic regression 或分層)

## 假說

- H1 (無差異): 75% vs 58% 係噪聲 (p>0.05)
- H2 (真實差異): ΔE=0 節點確實更符合「冷色=冷, 熱色=熱」
- H3 (|T| 混淆): 匹配率高純粹因為 ΔE=0 溫度細, flip 容易

## 狀態

- [x] Fisher exact → p=0.34 ❌
- [x] Bootstrap → P(≥75%)=0.24 ❌
- [x] |T| 分層 → ΔE=0 集中在低 |T| bin, 但控制後無顯著效應
- [x] 高緯度 4 ΔE=0 → 3/4 (75%), 4/4 皆屬 ΔE=0 子集, binom p=0.3125 **(⚠️C1)**
- [x] Logistic regression → β₂=0.93 [-0.51, 34.7] ❌
- [x] Cross-map (NILC/Commander) → 三地圖一致, 非 artifact
- [x] Sign matching overall → 最高 63.3% p=0.052, 唔顯著
- [x] Spearman ρ → ρ~0.24 p~0.06, 一致但唔顯著
- [x] Coloring 物理意義 → **BFS parity = bipartite 2-coloring**（上游 O3 §5 已閉合，本 O 只重算 **(⚠️C4)**）✅

## 結果

見 `02_results.md` (最終報告) 和 `scripts/`。

---

## 推導時序索引

> 本索引記錄 O23 由建立至閉合嘅實際推導時序，供歷史追溯。所有數值經獨立驗證 (scripts/99_verify_all.py, 13/13 通過)。

| # | 日期 | 步驟 | 文件/腳本 | 關鍵結果 |
|:--|:--|:--|:--|:--|
| 1 | 2026-08-17 | O23 建立 (O3 衍生) | `SESSION_START.md`, `01_problem_record.md` | 問題定義: 75% vs 58% 有冇統計意義 |
| 2 | 2026-08-20 | Fisher exact + Bootstrap + Hypergeometric | `scripts/01_zeroE_sign_analysis.py` | p=0.34, P(≥75%)=0.24 → 唔顯著 |
| 3 | 2026-08-20 | \|T\| 分層 + Logistic regression | `scripts/01_zeroE_sign_analysis.py` | β₂=0.93 [-0.51, 34.7] → 無效應 |
| 4 | 2026-08-20 | 高緯度 4 ΔE=0 節點 | `scripts/01_zeroE_sign_analysis.py` | 3/4 = 75%, 4/4 屬 ΔE=0 子集, binom p=0.3125 **(⚠️見文末更正 C1)** |
| 5 | 2026-08-20 | 延伸問題 Q1-Q7 | `scripts/02_extended_questions.py` | 整體 61.7% p=0.09, ρ=0.24 p=0.06, 全部唔顯著 |
| 6 | 2026-08-20 | Cross-map 驗證 (SMICA/NILC/Commander) | `scripts/03_cross_map_push_all.py` | r>0.995, sign 一致 >98% → 非 artifact |
| 7 | 2026-08-20 | Coloring 結構重算（歸屬 O3） | `scripts/03_cross_map_push_all.py` | BFS parity 60/60 符合；**上游 O3 §5 已閉合，非本 O 發現 (⚠️見 C4)** |
| 8 | 2026-08-20 | Power analysis | `scripts/02_extended_questions.py` | detect 75% vs 58% 需 ~248 節點 |
| 9 | 2026-08-20 | 獨立驗證 (13 項檢查) | `scripts/99_verify_all.py` | **13/13 全部通過** |
| 10 | 2026-08-20 | Cross-map 提取 + NILC 差異驗證 | `scripts/97_verify_extraction.py`, `scripts/98_verify_nilc_diff.py` | r=1.0000; node 48 近零 flip 係唯一差異 |
| 11 | 2026-08-20 | 文檔更新 + final_result.md | `01_problem_record.md`, `02_results.md`, `final_result.md` | O23 完全閉合 |
| 12 | 2026-12-26 | **遷移至 IDCM-Original repo + 格式補齊** | 見 §推導文檔索引 | 補 README/problem_start/推導文檔 03–06/07 審計；`results/`→`data/`；5 項更正 (C1–C5) |
| 13 | 2026-12-26 | 高緯 4 節點集修正 + Fisher 標籤 + seed | `scripts/01`, `scripts/02` | 全部重跑 13/13 + 41/41 PASS，判詞零變動 |

### 推導鏈

```
O3 (節點溫度) ──► O23 (ΔE=0 符號匹配率)
                    │
                    ├─► Fisher exact → p=0.34 (H1 接受)
                    ├─► Bootstrap → P=0.24
                    ├─► |T| 分層 → ΔE=0 集中低 |T|, 控制後無效應
                    ├─► Cross-map → 三地圖一致, 非 artifact
                    └─► BFS parity → coloring 係圖論性質, 唔係 temperature prediction
                         │
                         └─► 弱信號 (ρ~0.24, p~0.06) = CMB 大尺度微弱 spatial correlation (🟡 推測)
```

### 文檔完整性聲明

- 本索引為 **時序回溯記錄**, 不包含任何新推導 — 所有條目均對應已存在於 scripts/ 嘅實際計算
- 所有數值已喺新位置 (`IDCM-Original/IDCM-v10.0--It-From-Beat`) 重新執行驗證, 結果一致
- 除修復 scripts/ 內 3 個腳本嘅 BASE 路徑常數外, 冇修改任何推導邏輯

---

## 推導文檔索引（doc ↔ script ↔ 判詞）

> 文檔編號按**推導次序**；`scripts/NN` 按**寫作時序**，兩者刻意不綁死，故須此表。

| 文檔 | 推導內容 | 主腳本 | Log | 判詞 |
|:--|:--|:--|:--|:--|
| `03_derivation_statistical_significance.md` | ΔE=0 vs 非 ΔE=0 之 Fisher/bootstrap/分層/logistic/高緯 4 | `scripts/01_zeroE_sign_analysis.py` | `logs/01_zeroE_sign_analysis.txt` | 🟢 H1 接受（無差異） |
| `04_derivation_extended_questions.md` | Q1–Q7 整體率/冷熱分佈/功效 | `scripts/02_extended_questions.py` | `logs/02_extended_questions.txt` | 🟡 弱信號·🔴 永久 underpowered |
| `05_derivation_cross_map_verification.md` | 三地圖匹配率 + 提取核 + node 48 溯源 | `scripts/03_cross_map_push_all.py`、`97`、`98` | `logs/03`、`logs/97`、`logs/98` | 🟢 非 artifact |
| `06_derivation_coloring_structure.md` | BFS parity 身份 + 歸屬邊界 | `scripts/03_cross_map_push_all.py` §7 | `logs/03_cross_map_push_all.txt` | 🟢 屬 O3，本 O 只重算 |
| `07_audit_verify_20261226.md` | 本輪全鏈審計 | `scripts/98_doc_audit.py`、`99_verify_all.py`、`99_final_crosscheck.py`、`99_flat_audit.py` | `logs/98_doc_audit.txt` 等 | 見該文檔 |

**非推導文檔**：`problem_start.md`（問題入口）、`SESSION_START.md`（交接＋handoff 記錄）、
`README.md`（索引＋重跑指令）、`final_result.md`（結論摘要）、`01_problem_record.md`（本文，append-only 時序）、
`02_results.md`（結果摘要＋驗證確認）。

---

## 更正記錄（append-only，2026-12-26）

> 完整條文見 `02_results.md` §八 C1–C5。此處只列索引與對本索引表之影響。

| 碼 | 項 | 影響本檔 | 判詞變動 |
|:--|:--|:--|:--|
| C1 | 高緯度 4 節點集誤植 `{0,4,7,31}` → 正典 `{10,22,25,32}`（O3 `03_red_flag` §3） | 狀態行＋時序 row 4 | 零（皆「唔顯著」；ΔE=0 數 0→4，理由更正） |
| C2 | Fisher p 0.3404 係 two-sided 非 one-sided（one-sided = 0.2358） | 時序 row 2 | 零 |
| C3 | `02_extended_questions.py` bootstrap 無 seed → 已補 seed=42 | 時序 row 5 | 零（Q4 CI 端點變、皆跨零） |
| C4 | 「Coloring = BFS parity」屬上游 O3 §5（2026-08-17），非本 O 發現 | 時序 row 7＋狀態行 | 零（歸屬更正） |
| C5 | `results/` → `data/`（與其他 O 一致） | 時序 row 10 | 零（JSON byte-identical） |

### 遷移後之結構變動（2026-12-26）

- `results/` → `data/`（3 份 JSON；既有 2 份 sha256 前後相同）
- 腳本改名：`99b_verify_crossmap_extraction.py` → `97_verify_extraction.py`；
  `99c_verify_nilc_diff.py` → `98_verify_nilc_diff.py`；`99d_final_crosscheck.py` → `99_final_crosscheck.py`
- 新增腳本：`98_doc_audit.py`、`99_flat_audit.py`
- 新增 `logs/`（每支腳本一份 log）
- 新增文檔：`problem_start.md`、`README.md`、`03`–`06` 推導文檔、`07_audit_verify_20261226.md`

---

## 推導時序索引（續，2026-12-26 第二輪：殘留攻堅）

| # | 日期 | 事件 | 產物 |
|:--:|:--|:--|:--|
| 14 | 2026-12-26 | **殘留 CK1 開攻**：全 60 次留一法（三圖） | `scripts/08_ck1_leave_one_out.py`、`logs/08_…txt`、`data/08_…json` |
| 15 | 2026-12-26 | **座標捨入溯源（C6）**：發現 `node_temps` 之 l,b 為 2dp ⟹ 9/60 節點落相鄰 pixel | `scripts/96_verify_coord_rounding.py`、`data/96_…json` |
| 16 | 2026-12-26 | **殘留 QA2**：三重置換虛無（i.i.d.／旋轉 SO(3)／經度-only）＋ max-z FWER | `scripts/09_qa2_joint_null.py`、`data/09_…json` |
| 17 | 2026-12-26 | **殘留 SA1 自我否證**：Fisher 2×2 功效 0.1075 vs 連續 0.5692 ⟹ 🔴→🟡 | `scripts/10_sa1_power_reexam.py`、`data/10_…json` |
| 18 | 2026-12-26 | 後驗假設（低 \|T\| 易 match）以置換虛無**否證**（AUC 0.540541，方向反） | `09` §6 |
| 19 | 2026-12-26 | 推導文檔 08／09／10 落盤；C6–C10 五項更正 | `08_…ck1.md`、`09_…qa2_null.md`、`10_…sa1_power.md` |

### 殘留攻堅判詞（掛載 `02_results.md` §九）

| 殘留 | 舊狀 | 新狀 | 依據 |
|:--|:--:|:--:|:--|
| CK1 留一法 | 🟡 未做 | ✅ **閉合** | \|Δρ\| 中位 0.0142 < 0.02；LOO Fisher 顯著 **0/60** |
| QA2 聯合虛無 | 🟡 未做 | 🟡 **閉合改邊界** | FWER：iid 0.091799／rot 0.053695／lon 0.150785（全 > 0.05） |
| SA1 功效 | 🔴 永久 underpowered | 🟡 **降級** | 連續統計量功效 0.5692 ≥ 0.5（判準 L1） |
| QA3 | 🔴 結構硬邊界 | 🟡 併入 SA1 | 同 C8 |
| SA2／SA3 | 🟡 同 SA1 | 🟡 由 C8 統一解釋 | — |
| XM1 三圖同源 | 🟡 方法邊界 | 🟡 **已量化** | 緯度控制令 FWER 0.0537 → 0.1508 |
| C6 座標捨入 | （新發現） | ✅ 溯源無害 | 三圖符號匹配皆不變 |
| C7／C8／C9／C10 | （新更正） | ✅ 落盤 | 見 `02_results.md` §9.6 |
| SA4 A₅ 全軌道 120 | （新開） | 🟡 開放 | ρ 功效可升至 0.747–0.857 |
| SA5 n_eff 一般式 | （新開） | 🟡 開放 | 結構問題 |

### 推導文檔索引（續）

| 文檔 | 內容 | 主腳本 | 判詞 |
|:--|:--|:--|:--|
| `08_derivation_residual_ck1.md` | 留一法影響力（CK1）＋ 累進刪除（後驗） | `08_ck1_leave_one_out.py` | ✅ 非單點 artifact |
| `09_derivation_residual_qa2_null.md` | 三重置換虛無 ＋ max-z FWER ＋ 跨圖 ＋ 後驗否證 | `09_qa2_joint_null.py` | 🟡 邊界 0.054–0.151 |
| `10_derivation_residual_sa1_power.md` | 功效再核 ＋ 二分化代價 ＋ n_eff | `10_sa1_power_reexam.py` | 🔴→🟡（撤回「永久」） |
| `11_audit_verify_residual_20261226.md` | 殘留攻堅之全鏈審計 | 四支審計腳本 | 全綠 |

---

## 推導時序索引（續，2026-12-26 第三輪：SA5）

| # | 日期 | 事件 | 產物 |
|:--:|:--|:--|:--|
| 20 | 2026-12-26 | **SA5 開攻**：着色向量多極權重 $w_\ell=p^\top P_\ell p/n$ ＋ 旋轉族方差之球諧分解 | `scripts/12_sa5_neff_structural.py`、`logs/12_…txt`、`data/12_…json` |
| 21 | 2026-12-26 | 自捕兩錯：Legendre 遞迴索引對調（$w_\ell$ 爆至 1e80）；歸一化基準錯配（全天空 vs 60 點樣本） | 腳本內 assert ＋ 兩種 $R$ 分印 |
| 22 | 2026-12-26 | SA5 ✅ 閉合（C12）：S1 $|ΔR|=0.007912$、S3 $|Δn_{\rm eff}|=0.9844$；S2 未達如實記 | `12_derivation_residual_sa5_neff.md` |

### 第三輪判詞

| 項 | 舊 | 新 |
|:--|:--:|:--:|
| **SA5** n_eff 一般公式 | 🟡 開放（量度事實 79.6917） | ✅ **閉合（C12）**：結構公式 ＋ 線性 86.1851／秩 79.6917 |

**本 O 內部可推項現為 0。**
