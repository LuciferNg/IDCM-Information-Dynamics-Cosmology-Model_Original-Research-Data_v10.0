# O79 — Post-diction vs Blind Prediction

> **創建日期**: 2026-08-25
> **狀態**: 🟡 **部分閉合** — 預言性分類已閉合；A1 待上游 O11 重算（register: `partial/partial`）
> **來源**: O72 H9 移交
> **前置**: 全部 O1-O73 閉合
> **位置**: `open_problems_fresh/o79_postdiction_vs_prediction/`

---

## 一、問題陳述

所有 IDCM 閉合係 post-diction 定 blind prediction？需要逐條判定每個閉合係「閉合前已有書面預言」抑或「閉合後貼標籤」，
並審計 O73 七個可證偽預言 (P1–P7) 之真實預言性。

判別框架（四類 + 一類）：

```
🟢 A 類  TRUE blind prediction：閉合前已有書面預言 + 獨立觀測已確認
🟡 B 類  真預言等數據：閉合前已有書面預言 + 未確認
🟠 C 類  post-diction → 已轉為可證偽預言
🔴 D 類  純 post-diction（未轉可證偽）
🔵 E 類  預言已撤銷（方向錯／判準作廢）
```

## 二、【歷史 · 已作廢 · 禁引用】2026-08-25 原判（現行判詞見 §五）

> 🔴 本節為 2026-08-25 當時判詞，**已作廢**。上游 O169/O76/O73/O71/O11 其後更正令下列數字全部失效。
> **禁以本節數字作任何引用或判詞依據**；現行判詞一律見 §五。原文保留僅為 append-only 溯源。

- 21 項目分類: 4 TRUE blind 已驗證 + 7 真預言等數據 + 8 post→可證偽 + 2 純 post
- 11/21 (52%) 事前書面預言, 90% 可證偽
- O73 7 預言全部閉合前寫低 (P4/P6/P7 已驗證)
- ⚠️ O72 docs/06 time dilation 預言錯誤 → O76 修正 (Δt∝(1+z))

> ⚠️ 上述為 2026-08-25 當時判詞。**2026-12-17 上游漂移重算後之現行判詞見 §五。**

## 三、推導時序索引

> ⚠️ 只可 append 新行，禁回溯污染舊行。時間取自 register 事件 ts 與文檔內容日期（mtime 經 repo 遷移已失效）。

| # | 日期 | 事件 | 產物 |
|:-:|:-----|:-----|:-----|
| 1 | 2026-08-25 | 由 O72 H9 (docs/19 A4) 移交開題 | `SESSION_START.md` |
| 2 | 2026-08-25 | 21 項目逐條分類 + O73 P1-P7 審計 + 內部矛盾註冊 | `docs/01_closure_record.md` |
| 3 | 2026-08-25 | 預言性審計支 (33 gates) + time dilation 矛盾支 (13 gates) | `scripts/01`, `scripts/02` |
| 4 | 2026-08-25 | Session 最終驗證支 | `scripts/03` |
| 5 | 2026-08-27 | register backfill 登記 (state=closed, verdict=closed) | `problem_register` |
| 6 | 2026-12-17 | 收尾審計：路徑遷移修正 (ghost→正典)、mtime 時序改內容日期、O73 docs/03→13 改名 | `scripts/01`, `scripts/03` |
| 7 | 2026-12-17 | ★ 上游漂移審計 + Mendeleev 雙律重算 → §十三 更正 + 5 條殘留台帳 | `scripts/04`, `docs/01_closure_record.md` §十三 |
| 8 | 2026-12-17 | 四件套同步 (本檔 + SESSION_START + final_result + README)；`docs/01_problem_record.md` 標作廢併入本檔 | 四件套 |
| 9 | 2026-12-17 | 數字溯源支 + 下游派送記錄建立 (4+ 位小數孤兒 0；共用索引 stale 附可貼替換文字) | `scripts/05`, `data/05`, `data/06` |
| 10 | 2026-12-17 | register 判詞 closed→partial (A1 待上游重算)；派 handoff O79→O11、O79→O76 | `problem_register` |
| 11 | 2026-12-17 | 四件套污染+更新審計 → 揪 4 缺陷全修 (狀態行不一致 / KT5 漏引 / 舊分類缺護欄 / final_result 版本對照違模板)；補 pre-patch 備份 7 條 | `scripts/06`, `data/07`, `~/.hermes/backups` |
| 12 | 2026-12-19 | E: 2026-12-05 備份 (唯讀) 逐檔比對：零檔案缺漏、三份 md 逐行包含性 100%；E: `SESSION_START.md` sha256 證實 cache 追回版 byte-exact | 本節 + `SESSION_START.md` |

## 四、驗證（可重跑）

```bash
cd open_problems_fresh/o79_postdiction_vs_prediction
/usr/bin/python3 scripts/01_prediction_audit.py        # 33/33 PASS
/usr/bin/python3 scripts/02_time_dilation_conflict.py  # 13/13 PASS
/usr/bin/python3 scripts/03_session_verify.py          # 68/68 PASS
/usr/bin/python3 scripts/04_upstream_drift_check.py    # 40/40 PASS  ← 上游漂移 + 雙律重算
/usr/bin/python3 scripts/05_number_provenance.py       # 溯源支 (不計入水位)
/usr/bin/python3 scripts/06_four_piece_audit.py        # 四件套污染+更新審計 (不計入水位)
```

現行四數：**01 33/33 ｜ 02 13/13 ｜ 03 68/68 ｜ 04 40/40 = 154/154**（⑤⑥ 審計支另計）

## 五、⚠️ 現行判詞（2026-12-17 上游漂移重算後）

上游 O169 (09-15) 證偽舊伸長律 `E = 1+2φ⁻¹ℓ`（DESI DR2 D_M×6 排除 4.88σ），連帶令本 O 多條判詞失效。
以 O169 新律 `E = ℓ + 1.11911398` 獨立重算 Mendeleev 測試：

```
χ²(5 星系, 排 NGC 4258)：舊律 5.001 (1.000/dof) → 新律 21.779 (4.356/dof)
χ²(6 星系)：              舊律 265.594        → 新律 709.304
```

| 項 | 原判 (08-25) | 現判 (12-17) | 依據 |
|:---|:-------------|:-------------|:-----|
| A1 D_app 6 星系 χ²=1.00 | 🟢 TRUE blind | 🟡 **待重算**（新律 4.36/dof） | O169；本 O `scripts/04` §A |
| B1 Maser H₀ 收斂 72.6 | 🟡 真預言 | 🟡 改判距離層預言（實證受 §A 污染） | O11/O73 09-15 |
| B2 NGC 4258 v_pec +130 | 🟡 待量度 | 🟡 **定義衝突**（M25 得 262 km/s） | O73 docs/11 P2 |
| B3 ngVLA 分辨 H₀ | 🟡 等數據 | 🟡 表述須改距離層 | O73 09-23 |
| B4 θ* = 7π/2112 | 🟡 收窄測試 | 🟢 **升級已驗證**（四實驗 <0.5σ；原 4.76σ 係 decimal 錯位） | O73/O167 09-17 |
| B5 Σm_ν 0.0973 生死測試 | 🟡 生死待判 | 🟡 值保留 (0.0973116±3%)；**殺傷機制撤銷**（循環論證） | O71 10-11 / 10-24 |
| B6 D_L/D_A=(1+z)^{0.857} | 🟡 真預言 | 🔵 **撤銷**（方向錯；正確 α=0 即 (1+z)^1） | O76 docs/02 §8 #9 |
| B7 time dilation (1+z) | 🟡 真預言 | 🟢 維持 | O76 docs/02 §8 #8 |
| C2 CMB 投影 67.41 | 🟠 可證偽 | 🟢 維持（重構後 67.4071，dev +0.023%） | O73 P7 09-23 |
| C7 H₀ 兩簇張力 | 🟠 可證偽 | 🟡 維持方向，措辭隨 P7 重構 | O73 P7 |
| C8 Nyquist 0.9990 πR | 🟠 可證偽 | 🟡 **降級**（0.9632 πR，非獨立檢驗） | O76 docs/02 §5 |

```
分類重算: A 4→3 ｜ B 7→5 ｜ C 8→7 ｜ D 2 ｜ E 0→1 (B6) ｜ 待重算 1 (A1)
事前書面預言 (A+B) = 8/21 (38%)   ← 原報 52%
可證偽 (A+B+C)     = 15/21 (71%)  ← 原報 90%
21 項編號集合不變；只改判詞，原文一字不動。
```

## 六、開放問題台帳

| # | 殘餘 | 級 | 歸屬 | 觸發器 |
|:-:|:-----|:--:|:-----|:-------|
| KT1 | A1 新律 χ²(5)/dof=4.36 之 MC null + MCP 協方差完備化 | 🔴 | O11 | O11 重算落地（`data/04` 已備基準值） |
| KT2 | B2 NGC 4258 v_pec 262 vs 130 定義裁決 | 🟡 | O11 / O73 | 兩 O 定義統一 |
| KT3 | B5 Σm 之非 ΛCDM 判據 | 🟡 | O71 | KATRIN 靈敏度 < 0.3 eV |
| KT4 | C8 Nyquist 3.68% 張力 | 🟡 | O169 | O169 πR 飽和張力閉合 |
| KT5 | 預言性評級隨上游浮動 —— 上游改判即重跑 `scripts/04` | 🟡 | 本 O（方法債） | 上游 O11/O71/O73/O76 任一條改判 |

> 升級判據：五項皆無獨立 script chain (≥3 支)、非多子問題、無獨立外部觸發器 ⟹ 全部留本台帳，不開新 pid。
> 已派 handoff：O79 → O11（Mendeleev 用已證偽律）、O79 → O76（docs/01 未註記）。詳 `docs/01_closure_record.md` §十三 §D。

## 七、相關文件

```
- docs/01_closure_record.md   ★ 主審計 (21 項目分類 + O73 審計 + §十三 上游漂移更正)
- docs/01_problem_record.md   ⚠️ 本檔作廢 (原註冊模板, 已併入本檔)
- final_result.md             ★ 下載者先讀 (當前結果態)
- README.md                   目錄導引 + 文檔入口
- SESSION_START.md            起手式
- scripts/01-04               四支驗證鏈 (130 gates)
- data/01-04.json             產物
```

```
- O72 (docs/06 P1-P8, docs/12 H9, docs/19 A4) — 來源移交 + 已加 O79 修正標記
- O73 (docs/11 P1-P7) — 7 預言原文 + 其後 4 輪上游更正
- O11 / O71 / O76 — 預言本體所屬 O
- O169 — 舊伸長律證偽 (本輪 §十三 之根本上游)
- O167 (docs/02) — O73 P5 誤差 10× 修正來源
```
