# O20-05 — 相位 φ(k) 之手性代數躍遷（後驗配對，非強制推導）

**狀態**: 🟢 數值閉合 7/7 零殘差 ｜ 🟡 結構強制性**未證**（逐點代數身份屬後驗）
**推導次序**: 第 6–7 步 ｜ **腳本**: `scripts/06_phase_analysis.py`、`scripts/07_chiral_phase_closure.py`
**現行水位**: `data/09_canonical_state.json`（DD 段，DD1–DD4 全 PASS）

---

## 一、問題

EE 峰位扣除 44·n_int 後之相位 φ(k) = ℓ_E(k) − 44·n_int(k) 有冇結構？能否由結構常數生成？

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:--|:--|
| PR1 | ℓ_E(k) 與 n_int(k) 已定（7 峰）| `04_ee_integer_ladder.md` 🟢 |
| PR2 | 半節點基線 = 44/2 = 22（K_Chain 44-site 正中央）| 定義式；`scripts/09` AA5 |
| PR3 | B = 4（K_Tree / MERA 分支因子）、F₈ = 21、F₅ = 5 | `scripts/09` AA3–AA4；IDCM 已閉合常数 |
| PR4 | 相位 mod 44 有意義（ℓ = 44·n_int + φ，φ ∈ [0,44)）| 本推導定義 |

## 三、推導步驟

1. **取相位**：φ(k) = ℓ_E(k) mod 44 ⟹ [43, 28, 23, 24, 26, 32, 38]。
2. **二次包絡測試**（scripts/06）：以 φ(k) = a·k² + b·k + c 擬合 ⟹ a=1.9286、b=−15.5714、c=54.2857；頂點 k₀ = 4.037、φ_min = 22.854、**RMS = 1.9535**。
   - 理想對稱模型 φ = 22 + c(k−3.5)² 之 RMS = **9.88** ⟹ 純對稱二次**不成立**。
   - 對稱差：φ(1)−φ(7)=+5、φ(2)−φ(6)=−4、φ(3)−φ(5)=−3 ⟹ **左翼高於右翼**（手性不對稱）。
3. **基準化**：φ_min ≈ 22.85 ≈ 22 = 44/2 ⟹ 以**半節點基線 22** 為基準，取相對量 Δ(k) = φ(k) − 22 ⟹ [21, 6, 1, 2, 4, 10, 16]。
4. **逐點代數身份配對**（scripts/07）：

   | k | φ(k) | Δ(k) | 代數身份 | 數值 |
   |:-:|:--:|:--:|:--|:--:|
   | 1 | 43 | +21 | **F₈** | 21 |
   | 2 | 28 | +6 | **22 − B²** | 22−16=6 |
   | 3 | 23 | +1 | **B⁰** | 1 |
   | 4 | 24 | +2 | **√B** | 2 |
   | 5 | 26 | +4 | **B** | 4 |
   | 6 | 32 | +10 | **2F₅** | 10 |
   | 7 | 38 | +16 | **B²** | 16 |

5. **完整公式**：
   ```
   ℓ_E(k) = 44·(F₆ + L₄(k−1)) + 22 + Δ_chiral(k)     k = 1..7
   ```

## 四、數值（現行 canon）

| k | 44·n_int | φ(k) | 22+Δ | ℓ_E(公式) | CAMB raw EE | 殘差 |
|:-:|:--:|:--:|:--:|:--:|:--:|:--:|
| 1 | 352 | 43 | 43 | **395** | 395 | 0 |
| 2 | 660 | 28 | 28 | **688** | 688 | 0 |
| 3 | 968 | 23 | 23 | **991** | 991 | 0 |
| 4 | 1276 | 24 | 24 | **1300** | 1300 | 0 |
| 5 | 1584 | 26 | 26 | **1610** | 1610 | 0 |
| 6 | 1892 | 32 | 32 | **1924** | 1924 | 0 |
| 7 | 2200 | 38 | 38 | **2238** | 2238 | 0 |

**7/7 零殘差。**

## 五、驗證

| 項目 | 途徑 | 結果 |
|:--|:--|:--|
| Δ 逐點身份 | `scripts/07`、`scripts/09` DD3.1–DD3.7 | 7/7 ✅ |
| 完整公式 vs CAMB | `scripts/09` EE1 | 逐位相同 ✅ |
| 二次包絡否證 | `scripts/06` RMS 1.95 vs 對稱模型 9.88 | 純二次 🔴 |
| 獨立重推 | `scripts/98` §B2–B5 | φ、Δ、ℓ_E 全部逐位相同 ✅ |
| 主驗證 | `scripts/99` T8–T14、T15–T21 | 14/14 ✅ |

## 六、判詞與殘留

- **判詞**：
  - 🟢 **數值**：φ(k) = 22 + Δ_chiral(k) 對 CAMB raw EE **7/7 零殘差**；完整式零自由參數（F₆、L₄、B、22=44/2 全部為既有結構常數）。
  - 🟡 **結構強制性未證（誠實標記後驗）**：Δ(k) 之 7 個代數身份係**先見 φ 序列、後配對**而得（逐點各挑一身份），**唔係**由單一生成式推出。可能之替代配對不止一組（例 k=6 之 10 亦可寫 22−3F₄、或 L₅−1；k=2 之 6 亦可寫 2F₄、或 22−B²）。故本項只可稱「**後驗吻合（post-hoc fit by algebraic identities）**」，**不可**稱「結構推導」或「預言」。
  - 左翼（k=1–2）與右翼（k=4–7）之候選物理詮釋（拓撲邊界鎖定 vs MERA 樹狀分支色散）屬**假設**，未經獨立檢驗。
- **升格條件（可證偽）**：若 Δ_chiral 為真結構，則 (a) 同族譜（TE/B 或更外層 ℓ）應出現**相同身份集**之遞移；(b) 更高精度 EE 譜（Planck PR4／SPT-3G 深場）應令 φ 值不變（現值由 CAMB raw 整數 ℓ 定，bin 化後應落 ±0.5）。任一不成立 ⟹ 降為純後驗經驗式。
- **更正記錄（append-only）**：
  - **CR1**（2026-12-26）`scripts/06` 曾以 `φ(k) = 44 − F_{k+2}` 為候選（k=1 命中、k≥2 偏 7–18）；該候選**不成立**，保留為歷史對照。`data/phase_analysis.json` 仍存該候選表（階段快照）。
- **殘留**：RE1／RE2 之外，新增 **RE7：Δ_chiral 之生成式（單一閉式）未得** — 現時為逐點身份集。

## 七、檔案索引

- `open_problems_fresh/o20_eb_polarization/scripts/06_phase_analysis.py`
- `open_problems_fresh/o20_eb_polarization/scripts/07_chiral_phase_closure.py`
- `open_problems_fresh/o20_eb_polarization/scripts/09_canonical_state.py`
- `open_problems_fresh/o20_eb_polarization/scripts/98_independent_verify.py`
- `open_problems_fresh/o20_eb_polarization/data/phase_analysis.json`（階段快照，含已否證候選）
- `open_problems_fresh/o20_eb_polarization/data/phase_chiral_closure.json`
- `open_problems_fresh/o20_eb_polarization/data/09_canonical_state.json`（canon）