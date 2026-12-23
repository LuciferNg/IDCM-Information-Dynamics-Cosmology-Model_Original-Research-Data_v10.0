# SESSION_START — O267

## 任務

LRD β 微觀動力學與紅化斜率機制

## 前置

見 `01_problem_record.md` §二。**所有前置數字必須由 v10.0 原檔重讀，不得引用 v11.0 任何內容（read-gate）。**

## 起手步驟

1. 讀 `01_problem_record.md` 全文 + 所屬 P/S 記錄。
2. 核對 §二 已確立事實之出處（grep 原檔，不靠記憶）。
3. 由 §五 攻擊路線 ① 開始；每步寫 script + data，禁手算填入。
4. 任一子問題完成即 append `01_problem_record.md` 時間軸 + register `progress`。
5. 全層完成後交 P 記錄做 closeout；本 O 不得自行宣告閉合。

## 子問題

- 圖算子譜
- 88/21 之精確重現
- JWST LRD 樣本外盲測

## 禁區

- 禁新增自由參數；禁以觀測形狀擬合生成元；禁跨版本引用。
- 未跑 script 的數字不得寫入任何記錄。

## Session 記錄（R1 — 2026-12-22，verdict = partial）

- 預註冊凍結：`docs/01_r1_prereg.md`（跑前）。
- `scripts/01_graph_operator_spectra.py` → **20/20 PASS**（ℚ(ζ₁₇₆) 精確；C₈₈/C₁₇₆/D-D/A₅ 四族算子）。
- `scripts/02_ratio_reproduction.py` → **5/5 PASS**（88/21 = Tr L(C₈₈)/(N_d−μ²) = Σ_odd/pairs；候選池 2/630；判別力不足旗）。
- `scripts/03_lrd_blind_test.py` → **4/4 PASS**（id%2 凍結分割；盲測半 4.597±0.761，σ(88/21)=+0.53）。
- 結果：`docs/02_r1_results.md`。判詞：S1 🟢｜S2 🟢 譜層／🔴 動力學層｜S3 🟢 盲測半支持（sample-split）
- 殘留（🔴 step operator 譜、為何除 21、A₅ 邊遍歷；🟡 判別力、CEERS/JADES）交 P20 closeout。
- register：O267 `progress --verdict partial`（note 124 字，已核未截斷）。

## Session 記錄（R2 — 2026-12-23，殘留攻堅）

- 預註冊：`docs/03_r2_prereg.md`（QA–QD）；post-hoc 修正 `docs/04_r2b_prereg_amend.md`（QE）。
- `scripts/04_duality_pairs_rungs.py` → 4/4；`05_step_operator_attempt.py` → 3/3；`08_a5_edge_traversal.py` → 5/5。
- `scripts/06_ceers_external_blind.py` → 3/3 字面但判無效（χ²/dof=112.6/4、污染）。
- `scripts/07_ceers_external_amend.py` → 3/4（QE2 FAIL：n=19、σ(88/21)=−3.55 不支持）。
- 結果：`docs/05_r2_results.md`。判詞：為何除 21 🟢；step operator 🔴 收窄；A₅ 邊遍歷 🟢 判負；真新樣本 🔴 負。
