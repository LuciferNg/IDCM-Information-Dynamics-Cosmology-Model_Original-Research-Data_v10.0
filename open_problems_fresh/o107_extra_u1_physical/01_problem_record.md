# O107 — 6 extra U(1) 物理意義

<!-- registry
pid:     O107
title:   6 extra U(1) 物理意義
state:   closed
verdict: falsified
flags:   -
owner:   O107
created: 2026-09-08
updated: 2026-12-05
prereq:  O85, O90, O96
source:  O96 剩餘開放問題 #3
-->

> **狀態**: ⬛ **falsified（2026-12-05）** — 「6 extra U(1)」建於已死 tensor 鏈；正解 **7 = L₄**
> **詳細推導鏈**: `docs/01_problem_record.md`（歷史）＋ `docs/11_o85_handoff_supersession.md`（判詞）
> **機核**: `scripts/11_rank_theorem_verify.py` **32/32 PASS**

---

## 一、問題陳述

SU(12) → SM 破缺後，Cartan 對角方向中「唔屬於 SM 張量嵌入」嘅 U(1) 有幾個？佢哋嘅物理身份係咩？

**原答案（2026-08-29）**：6 個，正交於 SU(4)×SU(3) tensor embedding，屬「純水平對稱性」。
**現判（2026-12-05）**：🔴 **falsified** —— 數目應為 **7 = L₄**，且身份屬 O85 新鏈範圍。

## 二、已確立嘅結構（🟢 仍存活）

| # | 結構 | 值 | 出處 | 驗證 |
|:-:|:--|:--|:--|:--|
| 1 | `rank(su(12))` | 11 | Levi 子群定理 | 窮舉全 528 個 SU(12) 整數分割，rank ≡ 11（`Fraction` 精確） |
| 2 | 11 Cartan generators 正交（Gell-Mann 基） | 11×11 正交 | `scripts/01` | ✅ |
| 3 | `132 = dim(SU(12)) − rank = 143 − 11`（非 Cartan 生成元數） | 132 | `scripts/04` | ✅ 不依賴破缺鏈 |
| 4 | `132 = N_d × (B−1) = 44 × 3` | 132 | `docs/10` | ✅ 純算術 |
| 5 | `528 = 4 × 132 = B × total_roots` | 528 | `docs/10` | ✅ 純算術 |
| 6 | `88 = N_d × log₂B = 44 × 2` | 88 | `scripts/04` | ✅ |
| 7 | 44×乘數族 {1,2,3,4,6,12} 冇缺口 | — | `docs/10` | ✅（但 `6 = 2×N_gen` 作為「U(1) 數目」之讀法已死） |
| 8 | adjoint 143 VEV 破缺之唯一可行首步 | `S(U(3)×U(2)×U(1)^7)` | `scripts/11` K4 | ✅ rank 11、dim 19、破 124 |
| 9 | 破缺 U(1) 數 | **7 = L₄** | `scripts/11` K5/K6 | ✅ 11 − 4 = 7 |

## 三、未確立 / 已否證（🔴）

| # | 項 | 判定 | 說明 |
|:-:|:--|:--:|:--|
| 1 | 「6 個 extra U(1)」 | 🔴 **falsified** | `6 = 11 − 5` 算術正確但 5 = rank(tensor) 不可達 |
| 2 | tensor 嵌入 12 = (4,3) 作為首步 | 🔴 **不可能** | `143 = (15,1)+(1,8)+(15,8)` 無 (1,1) 單態；且 rank 5 ≠ 11 |
| 3 | 「純水平對稱性」物理身份 | 🔴 **作廢** | 該身份係「正交於 tensor subspace」之後果；張量嵌入本身不成立 |
| 4 | `Z' ~ M_GUT = 6.22e16 GeV`、`θ_ZZ' < 5.96e−21` | 🔴 **作廢** | 依賴 `M_GUT/M_PS/M_R` 硬編碼標度；O85 新鏈已刪 |
| 5 | `264 = 6 × N_d → V_Λ = 283.0821` | 🔴 **受污染** | 6 已死 ⟹ 264 失去結構來源。**屬 O90 範圍** |
| 6 | O107-03 因果層級整表 | 🔴 **作廢** | 以 tensor 鏈為根；內部 18/18 PASS ≠ 結構真 |
| 7 | O107-04 之 264／528 腿 | 🟡 **受污染** | 132 腿（`143−11`）存活 |

## 四、攻擊路線

**本 O 已結案，不再攻堅。** 後續路線全部移交：

| 路線 | 歸屬 | 內容 |
|:--|:--|:--|
| 7 個 U(1) 之物理身份 | **O85** | `docs/09` 階梯 = 環譜 λ_m（零硬編碼）；`docs/12` y_i = {0,±1/3,±2/3,±1}，Σ=0 |
| 264 → V_Λ 重建 | **O90** | 6 已死，264 需新來源 |
| 5 關卡現象學鏈重推 | **O114** | 全鏈建於「6 extra U(1)」 |
| 528 = 2×264 之 264 腿 | **O151** | 132 腿／528=4×132 不受影響 |

## 五、驗證標準

| # | 測試 | 結果 |
|:-:|:--|:--:|
| 1 | Levi 保秩定理（窮舉 528 個分割） | ✅ 32/32 之一 |
| 2 | tensor 嵌入 rank 5 ≠ 11 | ✅ |
| 3 | tensor 嵌入下 143 無 (1,1) | ✅ |
| 4 | parabolic 嵌入維度／rank／singlet 數 | ✅ |
| 5 | 破缺數 = 11 − 4 = 7 = L₄ | ✅ |
| 6 | O107 原值 6 之地位判定 | ✅ falsified |
| — | `scripts/11_rank_theorem_verify.py` 合計 | **32/32 PASS** |
| — | `scripts/02_verify.py`（O107 內部件） | **51/51 PASS** |
| — | `scripts/99_doc_audit.py`（文檔第一性原理重算） | **55/55 PASS** |

## 六、推導時序索引

> 禁回溯污染：只 append 新行，唔改舊行。詳表見 `docs/01_problem_record.md`（T1–T10）。

| # | 階段 | 日期 | script | docs | 內容 |
|:-:|:--|:--|:--|:--|:--|
| T1–T10 | 原推導 | 2026-08-27 → 2026-09-08 | 01/02/03/04/10/99 | docs/01, 02, 10 | 見 `docs/01` §推導時序索引 |
| **T11** | **更正** | **2026-12-05** | `11_rank_theorem_verify.py` | `docs/11` | ★O85 handoff 判決：Levi 保秩定理 → tensor 首步死 → **6 → 7 = L₄**；32/32 PASS |
| **T12** | **審計** | **2026-12-05** | `02_verify.py`（改） | — | 跨 O 引用由 PASS/FAIL 改 INFO（外部 O 由他人擁有）→ 51/51 PASS |

## 七、殘餘台帳（本 O 內部零殘留；以下全部屬其他 O，禁在本 O 內推）

| 碼 | 殘餘 | 級 | 位置 | 觸發器 | 升級？ |
|:--:|:--|:--:|:--|:--|:--:|
| `QX1` | 7 個 U(1) 之物理身份（y_i 指派 / λ_m 階梯） | 🔴 | 本檔 §三、`docs/11` §八 | O85 docs/09, docs/12 | ✗ 屬 O85 |
| `QX2` | 題目語義重述（「extra U(1)」→「broken U(1)」） | 🟡 | 同上 | 無（文檔工作） | ✗ 留 |
| `QX3` | V_Λ 鏈重建（264 失去來源後） | 🔴 | `docs/11` §六 | 264 新來源出現時 | ✗ 屬 O90 |
| `QX4` | 新鏈版因果層級表（取代 O107-03/04） | 🟡 | `docs/11` §四 | O85 鏈完成後 | ✗ 屬 O85 |

**判定理由**：四項皆無本 O 獨立 script chain、無本 O 獨立驗證負擔，開新 pid 只造成碎片化。
已全部以 register `handoff` 交付（O85／O90），本 O 不再承接。

## 八、相關文件

```
o107_extra_u1_physical/
├── README.md                          ← 對外導引
├── 01_problem_record.md               ← 本檔（推導鏈索引）
├── SESSION_START.md                   ← 起手式（含 registry 塊）
├── final_result.md                    ← 下載者 AI 摘要
├── docs/
│   ├── 01_problem_record.md           ← 歷史推導鏈（T1-T10，已標死部分）
│   ├── 02_closure_report.md           ← 歷史閉合報告（已 falsified）
│   ├── 10_check_528_2x264.md          ← 528 = 2×264（132 腿存活）
│   └── 11_o85_handoff_supersession.md ← ★判詞全文（逐條裁定）
├── scripts/
│   ├── 01_extra_u1_physical_analysis.py   ✅（歷史，前提已死）
│   ├── 02_verify.py                       ✅ 51/51
│   ├── 03_causal_hierarchy.py             ✅ 18/18（前提已死）
│   ├── 04_causal_hierarchy_extension.py   ✅ 14/14（132 腿存活）
│   ├── 10_check_528_2x264.py              ✅ 26/26
│   ├── 11_rank_theorem_verify.py          ✅ 32/32 ★
│   └── 99_doc_audit.py                    ✅ 55/55
└── data/  (5 → 6 個 JSON，見 scripts 對應)
```

---

*2026-12-05 — O107 falsified（6 → 7）；O85 handoff 已判決；32/32 PASS 獨立重驗*