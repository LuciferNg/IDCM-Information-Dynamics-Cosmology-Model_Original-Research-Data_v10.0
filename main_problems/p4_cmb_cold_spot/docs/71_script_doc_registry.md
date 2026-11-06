# 71 — 腳本／文檔／產物 三向對賬（2026-11-06）

**問題**：① 全鏈腳本是否都在 `scripts/`？② 推導過程與結果是否都寫入文檔？③
`01_problem_record.md`／`SESSION_START.md`／`README.md`／`final_result.md` 是否最新？

**工具**：`scripts/101_script_doc_registry.py` → `data/script_doc_registry.txt`（本檔全部數字可重算）

---

## 0. 三答（先講結論）

| 問 | 答 | 證據 |
|:--|:--|:--|
| ① 腳本落位 | ✅ **101 支全在 `scripts/`**；根目錄／`data/` 之 `.py` = **0** | §1 |
| ② 過程與結果入文檔 | ✅ **99/101 有文檔引用**；2 支例外已定性處理；57 份 docs 中 3 份缺腳本溯源，已補 | §2、§3 |
| ③ 四件套最新 | ✅ 四檔全部 **2026-11-06**、開放碼齊（SG1/LD1/CI1/ND1）；**捉到並修正 README「6 開放碼」陳述** | §4 |

---

## 1. 腳本落位（A）

```
scripts/ 內 .py            101
scripts/ 以外 .py            0   ✅
編號缺號                   83   （從未建立，亦無文檔引用 → 非斷鏈）
同號多版                   44/44b、74/74b（明示：原版失敗，b 版取代）
```

`44b` 為 `a5_nodes_rid.txt` 壞檔之修正版、`74b` 為 nside-64 快取版（`74` 全解析度超時被殺），
兩者皆在文檔明文標註，屬**合規雙版本**而非重複。

---

## 2. 腳本 → 文檔（B）

**99/101 有文檔引用**。兩支例外：

| 腳本 | 性質 | 處置 |
|:--|:--|:--|
| `48_send_corrections.py` | 一次性批次 handoff 工具（2026-11-05 已執行完）| 檔頭加 ⚠️ ONE-OFF banner，禁重跑（會重複發送）|
| `101_script_doc_registry.py` | 本對賬工具 | 由本檔（`docs/71`）引用 |

**文檔 → 腳本斷鏈：0**（跨 O 路徑如 `open_problems_fresh/o137/...` 已正確排除）。

---

## 3. 文檔缺腳本溯源（F）→ 已補

57 份 docs 中 3 份完全無腳本引用，逐一判定：

| 文檔 | 判定 | 處置 |
|:--|:--|:--|
| `docs/03_first_results.md`（2026-08-16 初版）| 🔴 **真缺陷**：聲稱 `RMS=ε⁵/8` 閉合 0.06%，但該式只在 14.5669° 平滑成立（真全天空差 3.69×）；且 §2 以 **dodecahedron** 為圖 | 加 🔴 降級 banner（四項逐條對照現況）＋腳本溯源 |
| `docs/19_smica_verification.md` | 已有二次更正 banner，但無腳本行 | append 腳本溯源（86／76／67）|
| `docs/22_complete_summary.md` | 同上 | append 腳本溯源（70/71/72/86/99）＋指向 `final_result` |

---

## 4. 四件套狀態（E）

| 檔 | 全文最新日期 | 行數 | 開放碼 | 判定 |
|:--|:--|--:|:--|:--|
| `README.md` | 2026-11-06 | 105（修正後 106）| SG1·LD1·CI1·ND1 | 🔴→✅ 原寫「6 個開放碼（含已關 OR1/EG1/ER1）」已改 |
| `final_result.md` | 2026-11-06 | 144 | SG1·LD1·CI1·ND1 | ✅ 狀態行已改（不再寫 2.51σ）|
| `SESSION_START.md` | 2026-11-06 | 156 | SG1·LD1·CI1·ND1 | ✅ append-only（byte 級前綴驗證）|
| `01_problem_record.md` | 2026-11-06 | 556 | SG1·LD1·CI1·ND1 | ✅ 建推導時序索引，附 §階段性收尾 |

**四檔開放碼完全一致，且與 register `v10.0/P4` 一致。**

---

## 5. 本輪修正清單（5 項）

| # | 位置 | 問題 | 修正 |
|:--|:--|:--|:--|
| 1 | `README.md` L14 | 聲稱 6 個開放碼，含已關之 OR1/EG1/ER1；漏 CI1 | 改為 4 碼 + 已關清單 |
| 2 | `docs/03_first_results.md` | `RMS=ε⁵/8` 無降級 banner；以 dodecahedron 為圖 | 加 banner（4 項對照）＋溯源 |
| 3 | `docs/50_snr_hard_limit.md` | 腳本列漏 `76_snr_accounting.py` | append 附註補列 |
| 4 | `docs/19`、`docs/22` | 無腳本溯源 | append 溯源行 |
| 5 | `scripts/48_send_corrections.py` | 一次性工具無標記，誤跑會重複發 handoff | 檔頭 ONE-OFF banner |

---

## 6. 產物索引（D）— 93 檔

```
data + figures 共 93：
  有生產腳本      91
  無生產腳本        2  →  closeout_l1_pre_amendment.txt（審計快照，docs/51 手存）
                          prereg_run_planck_smica_prior.txt（scripts/89 動態命名 f"prereg_run_{label}.txt"）
  來自作廢分支      5  →  aa2_multitest / aa2_null_delta / aa3_aa4_structure /
                          killer_test_pure_math / optimal_coloring_stats（保留作歷史）
  索引建立前逐一具名引用  50
  索引建立前只引數字不引檔名 43（其中 5 屬作廢分支）
```

**判定**：43 個未被文檔「按檔名」引用者，其**數字**已在對應 docs 被引用（只是未寫檔名）——
屬文件習慣問題，非斷鏈。下列索引補齊「產物 → 腳本」對應，令每個數字可回溯到生產者；
索引建立後 D 檢查恆為 0（自指），故本節數字以「索引建立前」為準。

> 2026-11-06 補：`scripts/76` 原只印 stdout，已加落檔 → `data/snr_accounting.txt`
> （`docs/50` 之 SNR 會計數字自此可回溯）。

| 產物 | 生產腳本 | 狀態 |
|:--|:--|:--|
| `a5_identity_audit.txt` | `32` | ✅ |
| `a5_nodes.txt` | `09`, `10`, `11`, `12`, `13`, `14`, `15`, `16`, `17`, `18`, `19`, `20`, `21`, `22`, `23`, `24`, `25`, `26`, `27`, `28`, `29`, `30`, `32`, `33`, `34`, `44`, `45`, `46`, `47`, `48`, `49`, `50`, `51`, `52`, `53`, `54`, `55`, `56`, `57`, `58`, `59`, `60`, `61`, `62`, `63`, `64`, `65`, `66`, `67`, `68`, `69`, `70`, `71`, `72`, `73`, `74`, `74b`, `75`, `76`, `77`, `78`, `79`, `80`, `82`, `84`, `85`, `86`, `87`, `88`, `89`, `92`, `93`, `94`, `95`, `96`, `99` | 🔴 分支作廢 |
| `a5_nodes_rid.txt` | `44`, `44b`, `77`, `78` | 🔴 分支作廢 |
| `a5_nodes_true.txt` | `33`, `34`, `35`, `36`, `37`, `38`, `39`, `40`, `41`, `45`, `77`, `78`, `84` | 🔴 分支作廢 |
| `a5_true_graph_analysis.txt` | `33` | 🔴 分支作廢 |
| `aa2_multitest.txt` | `39` | 🔴 分支作廢 |
| `aa2_null_delta.txt` | `40` | 🔴 分支作廢 |
| `aa3_aa4_structure.txt` | `37` | 🔴 分支作廢 |
| `anchor_control.txt` | `26` | ✅ |
| `anchored_coloring.txt` | `13`, `17`, `30` | ✅ |
| `audit_77.txt` | `77` | ✅ |
| `audit_97_l1.txt` | `97` | ✅ |
| `audit_97_l1_full.txt` | `97` | ✅ |
| `audit_97_l1_r3.txt` | `97` | ✅ |
| `audit_97_l3.txt` | `97` | ✅ |
| `audit_98_links.txt` | `98` | ✅ |
| `bimodal_gradient.txt` | `19` | ✅ |
| `bisector_test.txt` | `64` | ✅ |
| `c60_graph_analysis.txt` | `11` | ✅ |
| `chirality_mirror.txt` | `88`, `97` | ✅ |
| `closeout_l1.txt` | `77`, `81` | 🔴 分支作廢 |
| `closeout_l2.txt` | `77`, `82` | ✅ |
| `closeout_l3.txt` | `77`, `82` | ✅ |
| `cmb_anomaly_axis_test.txt` | `42` | ✅ |
| `coloring_free_stats.txt` | `70`, `82` | ✅ |
| `delta_fine.txt` | `50` | ✅ |
| `delta_scan.txt` | `49` | ✅ |
| `diagonal_joint.txt` | `63` | ✅ |
| `diagonal_ontology.txt` | `62` | ✅ |
| `eb_modes.txt` | `79` | ✅ |
| `edge_band_test.txt` | `71`, `82` | ✅ |
| `er2_highlat_sed.txt` | `92`, `97` | ✅ |
| `faces.txt` | `18`, `28`, `29`, `30` | ✅ |
| `four_map_crosscheck.txt` | `53` | ✅ |
| `four_stats_wall.txt` | `66` | ✅ |
| `frustration_edges.txt` | `12`, `17` | ✅ |
| `full_sky_voronoi.txt` | `54` | ✅ |
| `graph_identity.txt` | `14`, `16` | ✅ |
| `graph_laplacian_spectrum.txt` | `57` | ✅ |
| `grf_second_path.txt` | `86`, `97` | ✅ |
| `grf_vs_perm.txt` | `85`, `97` | ✅ |
| `high_ell_decomposition.txt` | `91` | ✅ |
| `joint_stats.txt` | `60` | ✅ |
| `killer_test_pure_math.txt` | `41` | 🔴 分支作廢 |
| `low_ell_bands.txt` | `51` | ✅ |
| `mask_tradeoff.txt` | `94`, `97` | ✅ |
| `midpoint_stats.txt` | `96` | ✅ |
| `nine_mode_quadrature.txt` | `52` | ✅ |
| `nodes_vs_edges.txt` | `95`, `97` | ✅ |
| `o182_eg1_verify.txt` | `97`, `99` | ✅ |
| `o7_multiscale_gradient.txt` | `77` | ✅ |
| `o7_seam_topological_bits.txt` | `77` | ✅ |
| `optimal_coloring_stats.txt` | `36` | 🔴 分支作廢 |
| `or1_orthogonal_stats.txt` | `93`, `97` | ✅ |
| `planck8_baseline.txt` | `43` | ✅ |
| `polarization_test.txt` | `56` | ✅ |
| `prereg_run_smica2.txt` | `98` | ✅ |
| `profile_audit.txt` | `75` | ✅ |
| `profiles_74b.txt` | `74`, `74b`, `77`, `98` | 🔴 分支作廢 |
| `raw_frequency_sed.txt` | `87`, `97` | ✅ |
| `refinement_grid.txt` | `65` | ✅ |
| `rhombicosa_3d_chirality.txt` | `29` | ✅ |
| `rid_direct.txt` | `44b`, `78` | 🔴 分支作廢 |
| `rid_face_adjacency.txt` | `67` | ✅ |
| `rid_final_null.txt` | `47` | ✅ |
| `rid_robustness.txt` | `46` | ✅ |
| `rid_smica_test.txt` | `45` | ✅ |
| `rid_vs_others.txt` | `44`, `78` | 🔴 分支作廢 |
| `root_dependence.txt` | `69`, `82` | ✅ |
| `script_doc_registry.txt` | `101` | ✅ |
| `sensitive_stats.txt` | `58` | ✅ |
| `sigma_paths.txt` | `59` | ✅ |
| `smica_bandpass.txt` | `21` | ✅ |
| `smica_continuous.txt` | `24` | ✅ |
| `smica_fibonacci.txt` | `23` | ✅ |
| `smica_permutation.txt` | `25`, `28` | ✅ |
| `smica_smoothed.txt` | `22`, `28` | ✅ |
| `smica_true_orbit_stats.txt` | `34` | 🔴 分支作廢 |
| `smica_verification.txt` | `20` | ✅ |
| `snr_accounting.txt` | `76` | ✅（2026-11-06 新增落檔）|
| `snr_boost.txt` | `73` | ✅ |
| `so_data_watch.txt` | `90` | ✅ |
| `three_coloring_free.txt` | `72` | ✅ |
| `three_stats_joint.txt` | `61` | ✅ |
| `truncated_dodeca_chirality.txt` | `35` | 🔴 分支作廢 |
| `wall_directionality.txt` | `68` | ✅ |
| `why_no_5sigma.txt` | `100`, `97` | ✅ |
| `why_rid_vs_trunc.txt` | `84` | ✅ |
| `wmap_crosscheck.txt` | `55` | ✅ |
| `p4_eb_panels.png` | `80` | ✅ |
| `p4_smica_network.png` | `80` | ✅ |

---

## 7. 可重現

```bash
/usr/bin/python3 scripts/101_script_doc_registry.py   # → data/script_doc_registry.txt
```

## 8. 邊界

本輪只寫 P4 目錄；未觸碰任何其他 O 之檔案。`docs/03` 為加 banner（置頂），原文一字未刪。


---

## 9. 第二輪對賬（2026-11-06 稍後）— 數字更新

本檔 §1–§6 之計數為第一輪（commit `1180c8a1`）快照。其後新增 `docs/72`、`docs/73`、
`scripts/102–104`，故：

| 量 | 第一輪 | **第二輪（現值）** |
|:--|:--:|:--:|
| scripts | 101 | **104** |
| docs | 57 | **60** |
| data + figures | 93 | **96** |
| scripts/ 以外 .py | 0 | **0** ✅ |
| 腳本孤兒 | 0 | **0** ✅（104/104） |
| 文檔斷鏈 | 0 | **0** ✅ |
| 無腳本溯源 docs | 0 | **0** ✅ |
| 缺號 | 83 | **83**（仍未建立，無引用） |

**第一輪判定全部維持**；本輪唯一修正 = 上述計數，以及
`scripts/101` 之「57 份 docs」硬編碼改為 `len(docs)`。
