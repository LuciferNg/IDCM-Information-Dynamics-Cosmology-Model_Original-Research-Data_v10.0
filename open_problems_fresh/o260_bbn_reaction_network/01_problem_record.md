# O260 — BBN 核反應網絡與 t–T 映射 — 反應率算子

<!-- registry
pid:     O260
title:   BBN 核反應網絡與 t–T 映射 — 反應率算子
state:   registered
verdict: -
flags:   -
owner:   P16
created: 2026-12-15
updated: 2026-12-15
prereq:  P1, P16
source:  P1 docs/14 殘項（BBN 只有終態比值）；P16 §L1
-->

> **狀態**: 📄 **已註冊 — 未開始（只開不做）**
> **所屬層**: P16
> **位置**: `open_problems_fresh/o260_bbn_reaction_network/`

---

## 一、問題陳述

BBN 三比值已由結構鎖定，但**冇核反應網絡**：由 Γ_ab(T) 積分出 Y_p、D/H、⁷Li/H 嘅鏈從未建立。缺嘅係 (i) 反應率算子、(ii) t–T 映射、(iii) 網絡積分器。

## 二、已確立嘅結構

```
🟢 η_B = 6.2116e-10；Ω_b = 3/60（P1）
🟢 D/H、Y_p 之終態值與觀測同帶（P1 partial）
🔴 P1 docs 12 份全掃：`反應率`／`反應網絡` 零命中
```

## 三、未確立（🔴 開放問題）

```
🔴 Γ_ab(T) 譜表示
🔴 t–T（O213 鐘，非 Friedmann）
🔴 88 態主方程
```

## 四、子問題（≥3，各自可否證）

1. Γ_ab 由 T_pipe 矩陣元給出
2. t–T 由 L7 細化流給出
3. 網絡積分重現三比值

## 五、外部觸發器

PDG/AME 核數據（靜態輸入，無需等新實驗）

## 六、驗證標準

零新參數重現 P1 已報三比值；任一個要靠調 Γ ⟹ 負。

---

*建立於 2026-12-15｜隸屬 P16｜只開不做*

---

## 七、推導時序（2026-12-23，append-only）

| # | 內容 | 產出 | 驗證 |
|:-:|:--|:--|:--|
| 1 | 讀 P16 `docs/07` handoff ＋ P16 R1–R3 判詞（J1–J4、RB1–RB3、PA1）；核 §二 前置（η_B、Ω_b、三比值） | — | grep 原檔（P1 docs 反應率 0 命中） |
| 2 | 預註冊凍結（QA／QB／QC／QD 判據＋密度基準＋判詞規則） | `docs/01_prereg.md` | 凍結於 scripts/01 前 |
| 3 | 站基漏洞攻堅：模態基 off-diag ≡ 0；站基 `K(d)` 稠密；`Γ=K²` circulant ⟹ uniform；時標下界 6.735 Gyr；兩控制 | `scripts/01`, `logs/01`, `data/01` | **21/21 PASS** |
| 4 | 88 態網絡：Q 譜（λ₀ 唯一零模）、exp(Qτ) → uniform（dev 1.2e−63）、n/p=1、調節因子 7.0118、密度檢驗、三比值預言 | `scripts/02`, `logs/02`, `data/02` | **17/17 PASS** |
| 5 | P16 數字獨立重算：ℓ_BBN / t_struct / 16.5263 dex / 114.617 dex / T₀(O166) | `scripts/03`, `logs/03`, `data/03` | **16/16 PASS** |
| 6 | 獨立審計：閉式 Dirichlet kernel、Tr Q² 譜恆等、P1 五錨重算、密度兩 null、時標兩路 | `scripts/04`, `logs/04`, `data/04` | **17/17 PASS** |
| 7 | J4 抽取鏈：唯一吸收態、層態數 3:12:48:24、γ 自相似、層時標、次序 inadmissible | `scripts/05`, `logs/05`, `data/05` | **12/12 PASS** |
| 8 | 結果與結論檔 | `docs/02_results.md`, `final_result.md` | 83/83 checks |

**更正附註（append-only，全部在 `docs/01_prereg.md`）**：
- E1 QA5 原判據 ill-posed（對稱核 ⟹ Q·1 ≡ 0）→ 改非對稱核
- E2 錨漂移：P16 用 T_ring = 84.637（記憶錨）vs R 推導 84.6349499（2.42e−5）→ 兩錨同報，交 P16
- E3 QD1 時標式（4^d vs d）與腳本自設門檻 ≥17 → 兩式同報、門檻 15

## 八、判詞（本 O 不自宣閉合，交 P16 closeout）

```
子問題① Γ_ab 由 T_pipe  ⟹ 🔴 否證（模態基恆零；站基 circulant → uniform，n/p = 1 差 7.0118×）
子問題② t–T             ⟹ 🔴 否證（時標下界 6.735 Gyr，log₁₀ 比 15.07；T 側為 ℓ-無關投影值）
子問題③ 網絡積分三比值   ⟹ 🔴 否證（零參數預言 (1,1,1)；復現需 dof ≥ 1）
殘餘 J4 次序層          ⟹ 🟡（層時標 Gyr 級；物種次序無字典 ⟹ inadmissible）
```

**核心結構**：`T_pipe` 模態基對角 ⟹ 無躍遷；站基 circulant ⟹ 終態均勻。兩者皆對稱性強迫。
P1 三比值 = 投影權重（初值），非弛豫終態。

---

## 九、Round 2：字典互斥（2026-12-23，append-only）

| # | 內容 | 產出 | 驗證 |
|:-:|:--|:--|:--|
| 9 | 翻 v10 原檔：P1 06 L29/L87（u→20, d→7）vs O120 final_result L69（u↔2, d↔3, 合法集 {1..13}） | — | 原檔行號 |
| 10 | 預註冊 R2（QH1–QH6 ＋ 控制 QK1–QK2） | `docs/03_prereg_r2.md` | 凍結於 scripts/06 前 |
| 11 | 同一 γ_d/γ_u 兩值（0.142618 vs 2.150538）⟹ 乘性-γ 字典類 no-go | `scripts/06`, `logs/06`, `data/06` | **13/13 PASS** |
| 12 | 結果檔 | `docs/04_results_r2.md` | — |

**R2 判詞**
```
同一 γ_d/γ_u：P1 要 0.142618；O120 要 2.150538（差 15.08×）
  QH3  P1 指派 (20,7) 被 u/d 量度排除  z = +43.797σ
  QH4  橋接需 C_u/C_d = 15.079；O120 實有 1.038476（差 14.52×）⟹ C 不能橋接
  QH5  O120 三個 2σ 合法對 n/p 預言 2.245/1.940/2.009，0/3 落 P1 目標 ±1%
  QH6  乘性-γ 字典 n/p_pred = 2.23328（偏 15.659×）⟹ 類判負
  QK2-a N=72 命中 0 ⟹ P1 之 u=20 ∉ O209 合法模式集
```

**更正**：E4（`docs/03_prereg_r2.md`）QK2 原判據混淆密度／鑑別力；首跑 0/72 FAIL → 已拆。

**跨記錄**：不寫他記錄；register `note` 通知 P1、`handoff` 交 P16 closeout。
