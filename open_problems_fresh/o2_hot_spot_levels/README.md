# O2 — 熱斑等級驗證（Fibonacci Hot Spot Levels）

## 狀態: 部分閉合（2026-11-06）

問題：IDCM 之 Fibonacci 標度 `Fₙ = Fib(n) × 30.03 μK` 是否能在 Planck CMB 圖上找到對應之
熱/冷斑等級？本 O 檢驗三類主張：**位置族**（F₅/F₆/F₇ 之天空位置）、**節點族**（A₅ 骨架 60 節點之
冷熱分割統計量 `S_V`）、**振幅族**（頂點振幅與 `Fₙ` 之配對）。

已確立結構（零觀測輸入）：A₅ orbit `|G| = 60`、角度譜 72°×12 / 120°×20 / 144°×12 / 180°×15、
120 邊 degree 4（`88 = 2N_d` 唯一解）、BFS 60 根 → 30 個相異飽和著色、骨架間距
26.091° / 13.046° / 15.108°。永久 no-go：`C_ℓ` 對 SO(3) 不變 ⟹ 任何純譜預言零方向資訊。

攻堅結果：**四族全部未通過全域 null** —— 位置族歸零（譜預言無方向資訊）、節點族
`p_joint = 0.360`、手性對照 `p_chi = 0.255`、振幅階梯 `p_ladder = 0.64`。
殘餘之單尺度 `F₅` 亦已判死：結構值 `p₅ = 1/300 = 0.0033`（`docs/25`）但在獨立儀器 WMAP 9yr ILC 下 `d₅ = 1.4105%`、`p₅ = 0.1567` ⟹ **不重現**（`docs/27`、`scripts/35`）⟹ 只可視為 Planck 儀器特定。

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 問題陳述、逐輪推導與審計記錄（§A–§W） | 部分閉合 |
| `SESSION_START.md` | 起手式與現況段（append-only） | 部分閉合 |
| `final_result.md` | 最終結果與四族判定 | 部分閉合 |
| `NN_results.md` | 首輪結果（2026-08-16，歷史） | 部分閉合 |
| `literature_comparison.md` | 文獻對比（Hou et al. 2009） | 部分閉合 |
| `independent_audit_20260909.md` | 獨立核對審計（2026-09-09） | 部分閉合 |
| `docs/06_f7_foreground_diagnosis.md` | F₇ 前景診斷（節點數字未同步，刻意不動） | 部分閉合 |
| `docs/07_grf_sigma_ceiling.md` | 宇宙方差 null 與 σ 天花板 | 全部閉合 |
| `docs/08_readout_extension_negative.md` | 讀數擴展 60 → 212（負結果） | 全部閉合 |
| `docs/09_phase_derivation_nogo.md` | 面心／邊中點之相 no-go | 全部閉合 |
| `docs/10_prereg_h5_wall_node.md` | H5′ 預註冊規格（凍結） | 全部閉合 |
| `docs/11_prereg_h5_result.md` | H5′ 結果：不成立 | 撤回 |
| `docs/12_ell_route.md` | ℓ 升級路線（look-elsewhere 封死） | 全部閉合 |
| `docs/13_frame_lookelsewhere.md` | frame look-elsewhere（21,600 配置） | 全部閉合 |
| `docs/14_open_problems.md` | 開放問題清單（整理檔） | 開放 |
| `docs/15_prereg_frame_joint.md` | 預註冊：frame × GRF 聯合 null | 全部閉合 |
| `docs/16_frame_robustness.md` | 尺度 × 手性穩健性（探索性） | 全部閉合 |
| `docs/17_prereg_joint_null_result.md` | 聯合 null 結果：p = 0.360 | 全部閉合 |
| `docs/18_prereg_ladder_null.md` | 預註冊：振幅階梯全域 null（＋§七 AMENDMENT v2） | 全部閉合 |
| `docs/19_prereg_ladder_result.md` | 階梯結果：p = 0.64 | 全部閉合 |
| `docs/20_prereg_chirality_null.md` | 預註冊：手性跨宇宙 null | 全部閉合 |
| `docs/21_prereg_chirality_result.md` | 手性結果：p = 0.255 | 全部閉合 |
| `docs/22_prereg_single_scale.md` | 預註冊：單尺度巧合（＋§七 AMENDMENT v2） | 全部閉合 |
| `docs/23_prereg_single_scale_result.md` | 單尺度 v1 結果與目標值審核 | 開放 |
| `docs/24_script_doc_registry.md` | 腳本／產物／文檔三向對賬（自動生成） | 全部閉合 |
| `docs/25_prereg_single_scale_struct_result.md` | 結構值單尺度結果 p = 0.0033 ＋ 三圖穩健性 | 部分閉合 |
| `docs/26_face_planarity_check.md` | 核 O137 回執：四邊面非平面（扭曲軌道）＋ 下游影響 | 全部閉合 |
| `docs/27_wmap_independent_test.md` | A2-08 外部儀器重測：WMAP ⟹ 單尺度巧合不重現 | 全部閉合 |
| `docs/28_true_orbit_group_check.md` | 核 O1 (3)：a5_nodes_true |G| = 60（容差 artifact 指認）| 全部閉合 |
| `docs/29_max3_location_vs_skeleton.md` | M(3.0°) 極大點位置 vs A₅ 骨架：不特殊（A2-09 可算部分）| 全部閉合 |
| `scripts/01`–`37`（含 `09b`/`09c`/`l2`/`l3`） | 推導與審計腳本（41 支，全在本目錄） | 部分閉合 |
| `data/` | 產物（42 個 txt/json；`maps/` 為 Planck 三圖 ＋ WMAP ILC，`l1/` 為雙跑 log） | 部分閉合 |

## 依賴

上游：P4（`a5_nodes` / `anchored_coloring`，A₅ 正典點集與著色）、O171（30/30 分割與定向裁定）、
O137（CY₃ 手性偏轉 2.6722°）、O7（相滑語義，未回）、P3 / O10（ℓ-空間預言）。
本 O 對外 handoff：`docs/14 §F.6`（A2-08 三圖獨立性、A2-09 位置預言機制、A2-10 O7 相滑）。

## 註冊

pid `O2` — 開放（部分閉合；四族全數未通過全域 null）。
register 事件見 `problem_register/register.jsonl`（handoff：O171 / O137 / P4 / O1；note：逐輪摘要）。
最近一輪（2026-12-25 第十一輪）：入向 O7 裁決（相滑語義 = 場符號反相 ⟹ **A2-10 閉合**）＋ O1 收訖（接受更正）＋ 舊式 handoff 盤點（唯一未送達者 = docs/14 C-06 ⟹ **已補發 P3 ＋ O10**，2026-12-25）；判詞 0 項改變（`§X`）。