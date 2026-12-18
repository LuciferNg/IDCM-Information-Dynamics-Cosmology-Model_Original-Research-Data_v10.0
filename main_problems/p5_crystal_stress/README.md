# P5 — crystal_stress（晶體應力：UHECR + 小紅點）

> ⚠️ **驗證修正附註 2026-11-12**（P12→P5 register handoff 2026-11-07 吸收 + 本 O re-audit `scripts/20`）:
> ① 混向 Fisher「2.66σ」**撤回**（post-hoc 選尾，無單一假設）→ empirical p=.0314（1.86σ）
> ② 能量加權 Fisher「3.99σ」**撤回**（χ²_w 用 df=12 錯配）→ empirical p=.0162（2.14σ）
> ③ Fisher4「3.43σ」naive 數值正確（重算 3.31σ）但**無半徑 LEE** → 族寬（4 目錄×12 半徑）p=.0178（**2.10σ**）
> ④ Fisher5「4.69σ」同缺 LEE → 同族 **2.10σ**；**DESI 3.0° 事前指定 p_exact=1.47e-5（4.18σ）= 最強獨立腿**
> ⑤ 數據鏈無漂移（obs 88/134/140 @4.5° 精確 = reverify）
> 詳：`docs/10_audit_verify_20261112.md` + `../p12_uhecrs/docs/08_script_chain_audit.md`。原文保留（記錄當時認知）。

## 狀態: 已閉合（核心 UHECR）/ 部分閉合（環境/微觀）/ 等數據

**IDCM v10.0「宇宙晶體」應力釋放問題**：宇宙 = 88-site 對偶鏈晶格
（K_chain ⊗ K_tree），晶格應力集中喺 60 個 A₅ 節點 + 32 條阻挫邊。
**應力釋放 = UHECR**（GZK = Nyquist 天花板 2.18%；Oh-My-God 上限 1.08%；
Auger 各向異性 3.99σ；星系團節點核心真空 3.43σ）；**應力積累 = 小紅點**（已分家 → P11）。

主體 UHECR 已閉合：`scripts/00_master_verification.py` **45/45 PASS**，
2026-09-27 全量重驗（scripts/10-16）。剩餘路線（2026-10-17 執行後）：
**① CMB 偏振宇稱違反 ✅已預註冊**（32 阻挫邊 edge-band mask 凍結, docs/09；等 CMB-S4/SO 數據）、
**② DESI 第 5 重 ✅ 已執行**
（CluMPR 2024 光度團, 非 DESI DR2 光譜——見 docs/08；**Fisher5=4.69σ, 2.0° z=7.72σ**）、
**⚠ 2026-11-12 audit**: 統計構造撤回 (2.66/3.99σ) + LEE → Fisher4/5 **2.10σ**; **DESI 3.0° 4.18σ 最強腿**（docs/10）、
**③ 盲測第一輪 ✅**
（4 事件方向全中但 N<20 未達否證門檻，功效表已修正）、**④ Euclid 🟡 DR1-F 已發佈 (11-12) 但只 4.61% 天空**
（E[nodes]=2.76 ⇒ 全節點不可測；等 DR1 Complete 2027-06 / DR4 — docs/11）。**P9′** 等 AugerPrime (2035)。

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 問題陳述 + 已確立結構 + 開放問題 + 攻堅路線 | 🟢 |
| `docs/04_master_summary.md` | 主體推導總結（45/45 全量重驗） | 🟢 |
| `docs/06_gemini_insight_analysis.md` | Gemini 洞察分析（洞察 4 已由 LRD 八輪閉合） | 🟡 |
| `docs/07_o169_correction_reverify.md` | O169 伸長律修正重驗（`E(ℓ)=ℓ+1.11911398`） | ✅ |
| `docs/08_routes_2_3_execution.md` | 路線 2+3 執行記錄（DESI 第 5 重 + 盲測 + 功效修正） | ✅ |
| `docs/09_routes_1_4_preregistration.md` | 路線 1+4 預註冊（edge-band mask / Euclid 規格） | ✅ |
| `docs/10_audit_verify_20261112.md` | audit-verify 報告（統計修正 + LEE + handoff 驗收） | ✅ |
| `docs/11_residual_20261114.md` | 殘留攻堅（Euclid DR1 路線 4 判定 + 雙重對稱 2.44σ） | ✅ |
| `SESSION_START.md` | 起手式 + 交接（下一 session 起點） | 🟢 |
| `final_result.md` | 結論摘要（RESULT_TEMPLATE 格式 + 重驗註記） | 🟢 |
| `scripts/00,01` | 歷史綜合驗證（不修改，保留） | 🟢 |
| `scripts/02,10-16` | O169 修正 + 全量重驗劇本（2026-09-27） | ✅ |
| `scripts/17,18` | 路線 2+3 執行劇本（DESI 第 5 重 / 盲測 + 功效修正, 2026-10-17） | ✅ |
| `scripts/19` | 路線 1 edge-band 預註冊（2026-10-17） | ✅ |
| `scripts/20,21` | 統計 re-audit + LEE（11-12）／全鏈 driver（11-12） | ✅ |
| `data/` | 4 星系團目錄 .npz + CluMPR 2024 fits + 8 份 reverify_*.json 輸出 | ✅ |

## 依賴

IDCM-v10.0（K_chain ⊗ K_tree）→ O140 FSR → **P5 crystal_stress**
→ P11 little_red_dots（LRD，2026-09-13 分家）→ P12 uhecrs（UHECR 詳細，2026-09-27 分拆）

## 來源

- 原 `open_problems_fresh/crystal_stress/`（2026-08-16 開題）；git mv → `main_problems/p5_crystal_stress/`；`records/` → `docs/`（2026-09-27）
- LRD 詳情：`main_problems/p11_little_red_dots/`；UHECR 詳情：`main_problems/p12_uhecrs/`

---

## ⚠️ 統計修正附註（2026-11-12，audit-verify）

> 本文件所引 2.66σ／3.99σ／3.43σ／Fisher4／Fisher5 之數值，按 P12 全鏈審計（2026-11-07）＋ P5 re-audit
> `scripts/20_reaudit_statistics.py`（`data/reaudit_statistics_20261112.json`）修正如下：

| 原引 | 狀態 | 正確值（本 O 重算） | P12 審計 |
|:--|:--|:--|:--|
| 「Fisher 2.66σ」混向合併 | 🔴 撤回 | empirical p=.0314（z=1.86σ, 8°） | .0308（1.87σ） |
| 「能量加權 Fisher 3.99σ」 | 🔴 撤回（df 錯配） | empirical p=.0162（z=2.14σ, 8°） | .0152（2.17σ） |
| 「Fisher4 3.43σ」 | 🟡 LEE 後降級 | naive 3.31σ；族寬 p=.0178（**2.10σ**） | 3.451σ；2.33σ |
| 「Fisher5 4.69σ」 | 🟡 LEE 後降級 | naive 5.04σ；同族 **2.10σ** | 5.153σ；2.33σ |
| DESI 3.0°（事前指定） | 🟢 最強獨立腿 | p_exact=1.47e-5（**4.18σ**） | 1.242e-5（4.22σ） |
| obs 88/134/140 @4.5° | 🟢 無漂移 | 精確一致 | 一致 |

- 統計構造原因：① 每 bin 按觀測方向選尾（p_hi/p_lo）→ 合併式無單一假設；② 加權 χ² 之和 null 非 χ²₁₂；
  ③ 各目錄 12 半徑取最顯著 → 未校正 look-elsewhere。全部 MC noise 內與 P12 審計獨立吻合。
- 受影響下游：P11（LRD「3.43σ / 雙重對稱」）— P12 已於 2026-11-07 handoff（register 有記錄），非本 O 處理。
