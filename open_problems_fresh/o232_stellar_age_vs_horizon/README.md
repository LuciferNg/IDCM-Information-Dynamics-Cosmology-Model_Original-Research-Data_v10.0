# O232 — 恆星年齡下界 vs IDCM 因果視界（rendering window）

> **狀態**：🟢 已閉合 — state `closed`｜verdict `closed`（2026-10-05；2026-12-05 audit-verify 复核）
> **位置**：`open_problems_fresh/o232_stellar_age_vs_horizon/`
> **前置**：O51（age framework）、O213（t_true / arrow）、O73/O167（ω_ring/ω_cmb）、O76（redshift）
> **原設問題**：Banik+2026（arXiv:2607.00764）A_★ = 13.73 Gyr 之量測，係**排除 IDCM** 抑或**與 IDCM 相容**？
> **裁決**：兩者皆非——**正交／無約束力**（R1：τ 係光行距離非年齡天花板）＋**零正面預言**；ΛCDM t=0 預言 5/5 兌現 vs IDCM 0/1 可測形式受損（Q4 🟡）。詳見 `01_problem_record.md` §十六。

## 文件（docs/）

| # | 文件 | 內容 | 狀態 |
|:-:|:-----|:-----|:----:|
| 01 | `docs/01_paper_vs_idcm_divergence.md` | 論文 vs IDCM 分歧 D1–D6；密度前驗（凍結池 0 命中） | 🟢 |
| 02 | `docs/02_r1_rendering_depth_verdict.md` | R1：τ ≠ 年齡天花板；scripts/02–03；§8 附註更正（3/4） | 🟢 |
| 03 | `docs/03_r6_highz_ceiling_verdict.md` | R6：JADES **quiescent 44**（2,282 係 pool）；ρ=−0.336（p=0.024）、包絡非單調；舊「偏 ΛCDM」撤回 | 🟡 |
| 04 | `docs/04_r3_13p8_definition.md` | R3：「13.8」= 外部錨；44/43 偽影撤回 | 🟢 |
| 05 | `docs/05_r4_translation_layer.md` | R4：AGE↔DISTANCE 翻譯層（NO-MAP）與 5 規則 | 🟢 |
| 06 | `docs/06_milkyway_stellar_age_questions.md` | Q1–Q3：銀河非年輕星系；光譜推齡成熟；0/7 超齡 | 🟢 |
| 07 | `docs/07_no_bigbang_falsifiability.md` | Q4：無大爆炸受壓未否證；三子判據 | 🟡 |

## 腳本（scripts/）與產物

| # | 腳本 | 產物 data | 對應文檔 | 判據 |
|:-:|:-----|:----------|:---------|:-----|
| 01 | `scripts/01_idcm_age_ladder.py` | `data/01_idcm_age_ladder.json` | docs/01、04 | 13/13 PASS |
| 02 | `scripts/02_stellar_age_tail_test.py` | `data/02_stellar_age_tail.json` | docs/02 | 3/3 PASS |
| 03 | `scripts/03_ceiling_criterion.py` | `data/03_ceiling_criterion.json` | docs/02 | 3/4 PASS（1 誠實 FAIL） |
| 04 | `scripts/04_jades_age_ceiling.py` | `data/04_jades_age_ceiling.json` | docs/03 | pool 0/2,282（quiescent 0/44） |
| 05 | `scripts/05_r3_r4_definition_ladder.py` | `data/05_r3_r4_definition_ladder.json` | docs/04、05 | 6/6 PASS |
| 06 | `scripts/06_stellar_age_ceiling_candidates.py` | `data/06_stellar_age_candidates.json` | docs/06 | 0/7 穩健超齡 |
| 07 | `scripts/07_audit_verify.py` | `data/07_audit_verify.json` | 本 README、01 §十七 | 全鏈 audit |
| 08 | `scripts/08_r6_age_z_null.py` | `data/08_r6_age_z_null.json` | docs/03 §7、01 §二十一 | 7/7 PASS（age–z null） |
| 09 | `scripts/09_r6_mass_binned.py` | `data/09_r6_mass_binned.json` | docs/03 §9、01 §二十三 | 6/6 PASS（質量分箱） |
| 10 | `scripts/10_r6_selection_proxies.py` | `data/10_r6_selection_proxies.json` | docs/03 §10、01 §二十四 | 6/6 PASS（selection proxies） |
| 11 | `scripts/11_r6_sample_splits.py` | `data/11_r6_sample_splits.json` | docs/03 §11、01 §二十五 | 6/6 PASS（獨立切分） |
| 12 | `scripts/12_r6_uncover_crosssample.py` | `data/12_r6_uncover_crosssample.json` | docs/03 §12、01 §二十六 | 6/6 PASS（UNCOVER cross-sample） |
| 13 | `scripts/13_quiescent_redefinition.py` | `data/13_quiescent_redefinition.json` | docs/03 §13、01 §二十七 | 7/7 PASS（樣本更正） |
| 14 | `scripts/14_ceers_crosssample.py` | `data/14_ceers_crosssample.json` | docs/03 §14、01 §二十八 | 7/7 PASS（CEERS＋mag metadata） |
| 15 | `scripts/15_r6_highz_meta.py` | `data/15_r6_highz_meta.json` | docs/03 §15、01 §二十九 | 7/7 PASS（高 z meta） |

## 水位（2026-12-05 audit-verify）

- **L1 重跑**：scripts 01–15 全部 exit 0；stdout 對 `logs/01–15` **15/15 byte-identical**；JSON 兩跑冪等 **15/15**。
- **L2 獨立重算**：τ=R_world/c、τ=977.79222168/ω_ring、A_U 積分、13.8/τ、A★−τ/σ、t_age(10)/t_age(17)、JADES 原始檔 0/2,282＋包絡單調、Q3 0/7 — 全部與 data 相符。
- **L3 文檔**：docs 01–07 全覆蓋；`2/4` 全部帶更正指針（現行 3/4）；≥4dp 數字對 data/log 忠實捨入追溯；表格 pipe 完整。
- **L4 引用鏈**：scripts/docs/data/logs 引用全部存在。
- **四件套**：`01_problem_record.md`、`SESSION_START.md`、`README.md`、`final_result.md` 狀態一致。
- **MANIFEST**：`data/MANIFEST.json` 覆蓋全部檔案（SHA-256）。
- **Register**：O232 `state=closed`；incoming handoff = 0。

## 紀律

- 全鏈計算：`/usr/bin/python3` ＋ mpmath（dps ≥ 30）；浮點只用於觀測引用與最終顯示。
- 外部觀測值只引用、不重推；IDCM 結構量只引用既有 O（O51/O213/O73/O167/O76）。
- 本 O 以外檔案零寫入；跨 O 只經 `problem_register` handoff。
- **跨 O 交接（2026-12-05）**：新問題「星系團內星系年齡 vs IDCM 連續製造」不屬本 O → handoff 至 `little_red_dots`（p11＋O179 域）；本 O 零推導。見 `01_problem_record.md` §十八。
- 2026-12-05 本輪零 git 命令；全部改動在碟、未提交。
- **索引更正（2026-12-05）**：scripts/04、08 曾將 mwa50（第14欄）與 mwa16（第15欄）對調；正確包絡 **5.91→0.71 Gyr**、ρ=**−0.8045**；0/2,282 與 5 個 mwa84 尾不變。

- **⚠️ 樣本重定義（2026-12-05）**：2,282 係 UMAP candidate pool，唔係 quiescent；論文最終 quiescent = Table 1 **44 粒**。quiescent ρ=**−0.3363**（p=0.0238）、包絡非單調、0/44 超齡；**舊 R6「數據側偏 ΛCDM」撤回**，R6 維持 🟡（無決定性）。見 docs/03 §13、scripts/13。CEERS 第三 field N=22、ρ=−0.346（p=0.119）與 JADES 44 一致；UNCOVER 強負（−0.896）來自 0.5<z<3（N=130）；3<z<6 只 6 粒。高 z Fisher pooled ρ=−0.3394（p=0.0062，2.7σ）。見 docs/03 §15。
