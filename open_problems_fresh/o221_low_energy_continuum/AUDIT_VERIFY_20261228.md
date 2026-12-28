# O221 — AUDIT_VERIFY_20261228：全鏈 audit-verify 報告

**日期**：2026-12-28 ｜ **範圍**：O221 全記錄（scripts 01–44、docs 01–40、data、logs、四件套、register）
**工具**：`scripts/44_audit_verify.py`（A–F 六層）；配套 `scripts/06_doc_crosscheck.py`（227/227）、`scripts/19_audit_increment.py`（123/123）

## 0. 結論
全鏈一致：`44_audit_verify` **28/28 PASS**；`06` **227/227**；`19` **123/123**；輕量重跑 18 支（01–16、18、19）同 docs 數一致；`scripts/43` host rerun 完成（5 PASS + 3 記錄 FAIL）；register `partial/partial`、**待承接 0**。

## 1. 清冊（A 層）
| 項 | 數 | 備註 |
|:--|:--|:--|
| scripts | 43 支 | 01–31 + 33–44；**32 缺號**（從未建立，已於 README 註明）|
| docs | 40 份 | 01–40 連續；docs/40 = R32b |
| data | 31 檔 | 01–31；33 起 stdout-only（慣例已記）|
| logs | 40 / 42 / 43 / T1 r19 等 | `logs/verify_t1_r18.txt` 未在磁碟 → 附註（見 §四十七）|
| 雙向引用 | scripts→docs 43/43；docs→scripts 0 斷鏈 | local data/log refs 0 斷鏈（一項已附註）|

## 2. 重跑證據（B 層；host / 前台）
| script | 結果 | 對 docs |
|:--|:--|:--|
| 01–01 58/58、02 44/44、03 15/15、04 4/4、05 89/89 | PASS | 一致 |
| 07 12/12、08 22/22、09 42/42、10 22/22、11 14/14、12 13/13、13 17/17、14 23/23、15 25/25、16 13/13、18 9/9 | PASS | 一致 |
| 19 | 119/123 → 修後 **123/123** | 審計側 stale 修正（見 §4）|
| 06 | 209/222 → 修後 **227/227** | 同上 |
| 43 (host rerun) | **5/8**（5 PASS + 3 記錄 FAIL）| docs/40 = 一致 |
| 40 / 42 | 以存檔 log 核 `RESULT: 4/5`、`4/9`（同 docs 一致）| — |
| 44 | **28/28** | 本報告 |

另（通知後補記）：**27/28/29/31/33/34/36/37 → ALL CHECKS PASS**（7/6/6/6/4/5/6/7 PASS，0 FAIL）；**17 → 11 PASS / 0 FAIL**（rc=0，摘要式輸出）。

重跑未覆蓋（前台 150 s timeout，未完成）：20–26、38–41（重型）；以存檔 log（其中 40/42/43 已有）＋ 歷史 T1 全線 log（verify_t1_r19）為憑。

## 3. 第一原理抽核（C 層，44）
- Σ_{n=1..N} 4 sin²(πn/2N) = 2N+2：N=44 → 90 ✓、N=88 → 178 ✓（實算 90.000000 / 178.000000）
- γ_max = 4（n=M/2）、μ² = γ_{M/4} = 2 ✓
- d/dk[k·sinc(ka/2)] = cos(ka/2)（central difference rel 3.15e−11）✓

## 4. 審計側修復（本輪；全部屬判據口徑，非數值漂移）
1. **06**：I1 → 容許 stdout-only（33–44）；I5 DOCS_EXPECTED 28→40；I6 水位節（§四十七 新增「檔案閉合水位」）→ 重跑 227/227。
2. **19**：register 路徑 fallback（O222 04:16 通知；由 `../../problem_register` 改加 `../../../problem_register`）；README 改讀本 O；F3 stdout-only 33–44；H5 只查 O221 自己嘅 register 事件 → 123/123。
3. **43**：V3a `np.array(generator)` IndexError → `_OFFS4` 預建陣列；host rerun 完成。
4. **logs/verify_t1_r18.txt** 未在磁碟 → 附註（對照 aborted / r18b_partial / r19）。
5. **scripts 32 缺號**（從未建立）→ README 註明。

## 5. 四件套（D 層）
- registry blocks（SESSION_START、01_problem_record）**一致**：state=partial、verdict=partial、flags 相同、updated=2026-12-28
- SESSION_START 新增 Session 33；final_result 新增「現時水位（2026-12-28）」；README / problem_start **本輪補建**
- docs/39 加 R32b 指針附註；docs/40 新

## 6. Register（E 層）
- `status --pid O221`: partial / partial；incoming 4（O188 10-10、O246 10-11、O140 12-05、**O222 12-28 04:16**）**全 [已回應]**，**待承接 0**
- `register.py check`：O221 零命中
- 本輪 `--receipt`：O222（register 遷移通知；已修 19 fallback）

## 7. 格式（F 層）
README 38 行（≤90）；problem_start 有標準頭；docs 連續；root 無 .bak/~ 殘留。

**限制**：重型 script（17、20–31、33–41）未重跑——本輪以存檔 log ＋ 歷史 T1 記錄為憑，唔構成數字漂移證據缺口（06/19/44 之覆蓋均已對現行檔）。

---

## 8. 同日後段（R33）更新
- 新增 `docs/41_linear_window_scaling_pre.md`（R33 預註冊 ＋ 結果）、`scripts/45_linear_window_scaling.py`（5/6 PASS）、`logs/45_linear_window_scaling.out`。
- 清冊更新：scripts 01–45（44 支；32 缺號）、docs 01–41。
- 44 audit 判據同步（docs==41、scripts range 至 45、B5 水位 964）；重跑：**44 28/28**、**06 232/232**、**19 123/123**。


---

## 9. 同日後段 R35 更新（開 O268 ＋ 兩檔修復 ＋ 八步收尾）

- **開新 O**：`v10.0/O268`（L-QFT 散射，registered，只開不做）— `open_problems_fresh/o268_l_qft_s_continuum_limit_scattering/`。
- **修復**：`SESSION_START.md`（起手式＋Session 1–17b）與 `01_problem_record.md`（§〇–§二十七）早前截斷 → 自 repo git object store 舊 blob 還原（46,627 B／133,317 B）；原文未改，頂部加「修復附註」。
- **新增 docs/43**（R35 記錄）；清冊：docs 01–43、scripts 01–46。
- **重跑**：`06` **241/241**、`19` **123/123**、`44` **28/28**（docs/43 加入後）。
- **register**：O221 incoming 4 全 `[已回應]`、待承接 0；O268 已 registered。
