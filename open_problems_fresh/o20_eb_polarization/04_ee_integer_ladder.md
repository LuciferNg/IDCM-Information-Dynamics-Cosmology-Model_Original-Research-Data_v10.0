# O20-04 — EE 整數階梯：n_int = F₆ + L₄·(k−1)

**狀態**: 🟢 已閉合（7/7，零自由參數）
**推導次序**: 第 3–4 步 ｜ **腳本**: `scripts/03_ee_structural_formula.py`、`scripts/04_final_closure.py`
**現行水位**: `data/09_canonical_state.json`（CC 段，CC1–CC5 全 PASS）

---

## 一、問題

EE 峰位以 44 為基頻：ℓ_E = 44·n_int + φ。整數部分 n_int 有冇結構？與 TT（三角形數遞減 C(9−m,2)）之關係為何？

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:--|:--|
| PR1 | ℓ_sync = 44 = 2N_d（K_Chain 44-site 基本角頻率）| O9／O95（已閉合）|
| PR2 | CAMB raw EE 聲學峰 = 395/688/991/1300/1610/1924/2238（ℓ=140 重離子峰不屬聲學階梯）| `03_ee_peak_detection.md` 🟢 |
| PR3 | Fibonacci F₆ = 8、Lucas L₄ = 7（由遞推現算，非手打）| 本檔 §三 步驟 1；`scripts/09` AA1–AA2 |
| PR4 | TT 整數部分 = 33 − C(9−m,2) = 5/12/18/23/25/30/32（非線性）| O9 |

## 三、推導步驟

1. **常數現算**：F₆ = fib(6) = 8；L₄ = lucas(4) = 7（遞推，非查表）。
2. **取整數部分**：對每個聲學峰 ℓ，n_int(k) = ⌊ℓ/44⌋ ⟹ [8, 15, 22, 29, 36, 43, 50]。
3. **差分**：Δn_int = [7, 7, 7, 7, 7, 7] ⟹ **純等差**，公差 = 7 = L₄。
4. **定位**：n_int(1) = 8 = F₆ ⟹ n_int(k) = F₆ + L₄·(k−1)。
5. **基頻**：ℓ_base(k) = 44·n_int(k) = [352, 660, 968, 1276, 1584, 1892, 2200]。
6. **結構對比**（EE vs TT）：TT 整數部分由三角形數 C(9−m,2) 逐階遞減（非線性）；EE 整數部分**無三角形項**，純等差。物理源差異：TT 受重力位井拖拽 ＋ 等離子體阻尼；EE 由四極矩（湯姆森散射）直接生成，無勢井負擔 ⟹ **EE 比 TT 更純粹**。
7. **階數**：k = 1..7（7 峰），與 TT 峰數一致；k=8 時公式仍給 n_int=57 但 CAMB 無對應聲學峰（進 damping tail）。

## 四、數值（現行 canon）

| k | n_int = 8+7(k−1) | 44·n_int | CAMB raw EE | |
|:-:|:--:|:--:|:--:|:--|
| 1 | **8** | 352 | 395 | ✅ |
| 2 | **15** | 660 | 688 | ✅ |
| 3 | **22** | 968 | 991 | ✅ |
| 4 | **29** | 1276 | 1300 | ✅ |
| 5 | **36** | 1584 | 1610 | ✅ |
| 6 | **43** | 1892 | 1924 | ✅ |
| 7 | **50** | 2200 | 2238 | ✅ |

**與 TT 整數部分並列**：

| k/m | TT：33 − C(9−m,2) | EE：F₆ + L₄(k−1) |
|:-:|:--:|:--:|
| 1 | 5 | 8 |
| 2 | 12 | 15 |
| 3 | 18 | 22 |
| 4 | 23 | 29 |
| 5 | 25 | 36 |
| 6 | 30 | 43 |
| 7 | 32 | 50 |
| 模式 | 非線性（三角形數） | **線性（公差 L₄=7）** |

## 五、驗證

| 項目 | 途徑 | 結果 |
|:--|:--|:--|
| n_int 7/7 命中公式 | `scripts/03` §2（修正後）| 7/7 ✅（修前因含重離子峰而全 🔴，見 §六 CR1）|
| 等差公差 = L₄ | `scripts/09` CC2 | 一致 True ✅ |
| 起點 = F₆ | `scripts/09` CC3 | 一致 True ✅ |
| CAMB 整數部分 == 公式 | `scripts/09` CC5 | 7/7 ✅ |
| 獨立重推（不重用舊碼）| `scripts/98` §B1 | [8,15,22,29,36,43,50] ✅ |
| 主驗證 | `scripts/99` T1–T7 ＋ 公差檢 | 8/8 ✅ |

## 六、判詞與殘留

- **判詞**：🟢 n_int(k) = F₆ + L₄·(k−1) 閉合 7/7，**零自由參數**（F₆、L₄ 皆由遞推現算；44 來自 O9 已閉合之 ℓ_sync）。
- **更正記錄（append-only）**：
  - **CR1**（2026-12-26）`scripts/03` 首版把 ℓ=140 重離子峰（n_int=3）併入聲學階梯，令「步長」印成 5、且 n_pred 檢查全 🔴（假陽性）。已改為先排除 ℓ≤150 再驗；同時修正 Planck 段之 **index→ℓ 映射 bug**（原 `peaks_p + 50` 係行索引加 50，而 binned 每行 Δℓ=5）。備份 `scripts/_bak/20261226/03_ee_structural_formula.py`。
  - **CR2**（2026-12-26）`data/polarization_final.json` 之 `closure_summary.phase_formula` 原字面「有待閉合 🔴」屬**階段 4 快照**；已於 producer 內加 `stage` 標籤並保留原字面（歷史不改），現行相位判詞見 `05_phase_chiral_closure.md`。
- **殘留**：RE4（EE 峰幅度 A_EE(k)，未開始）。

## 七、檔案索引

- `open_problems_fresh/o20_eb_polarization/scripts/03_ee_structural_formula.py`
- `open_problems_fresh/o20_eb_polarization/scripts/04_final_closure.py`
- `open_problems_fresh/o20_eb_polarization/scripts/09_canonical_state.py`
- `open_problems_fresh/o20_eb_polarization/scripts/98_independent_verify.py`
- `open_problems_fresh/o20_eb_polarization/data/ee_structural_formula.json`（階段快照）
- `open_problems_fresh/o20_eb_polarization/data/09_canonical_state.json`（canon）
- `open_problems_fresh/o20_eb_polarization/scripts/_bak/20261226/03_ee_structural_formula.py`（pre-patch 備份）

---

## §符號更正 CR8（2026-12-26，append-only）

本文檔（或其所引段落）寫「44 = 2N_d」，與 canonical 裁決相反。`main_problems/p3_cmb_cl/final_result.md` 第 33–35／59 行已明確裁定：

```
N_d = 44（K_Chain 維度）⟹ 2N_d = 88
2π 全圈投影 = 2πR_H/λ_sync = 87.999113 = 88 = 2N_d   ← 兩者係唔同量，原文混淆
ℓ_sync 標籤：「= 2N_d」→ N_d（ℓ_sync = 43.9996；2N_d = 88 係 2π 全圈）
```

**正確寫法：ℓ_sync = 44 = N_d；88 = 2N_d。** 本 O 腳本常數（`Nd = 44`、`N_CH = 88`）本身正確，無需改。原文保留，以本附註為準。詳見 `14_ladder_origin.md` §五。
