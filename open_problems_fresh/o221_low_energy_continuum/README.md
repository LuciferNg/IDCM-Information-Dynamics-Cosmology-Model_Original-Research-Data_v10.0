# O221 — 連續化層：低能極限過渡 (Continuum / Low-Energy Limit: GR & QM 還原)

## 狀態: 🟡 部分閉合（partial / verdict partial）

**問題**: 建立 𝒯 = K_chain ⊗ K_tree 的低能／長波長極限程序 L，還原 (i) GR、(ii) QM，判別「物理 vs lattice artifact」。

**答案**（現行）: 單一極限程序 L（細化流 ∘ 共動重標定；唯一控制變量 x = πn/M = ka/2）已形式化；QM 骨架 ℓ-不變 ⟹ IDCM 係 QM 的有限維離散實現；GR 側：跡型譜作用量已否證（a₂=−Tr(L) 超局部、κ 非普適 24.7×），Regge 型導數泛函可由 𝒯 虧角資料零新參數組裝，4D 連續端 graviton DoF = 2；**殘餘⑤（相位取樣約定）已定位＋兩軸解耦＋統計真確（27.5σ），線性階 BORDERLINE ⟹ 未閉合**。

## 主要結果
1. 🟢 L：x = πn/M 唯一控制變量；ω_n = c k_n sin(x)/x（精確）；c = a_ℓ√J_ℓ = R_world·ω_ring 不動點
2. 🟢 QM 骨架 ℓ-不變（正則結構／路徑積分測度）；🟢 GR 側 Regge 型泛函零新參數 → graviton DoF = D(D−3)/2 = 2
3. 🟢 殘餘③ 歸因（TT drift = 作用量響應）；🟢 殘餘④ 閉合（固定 k 規範破壞消失）；🟢 gap1/gap2 閉合（rank=6、慣性 (1+,5−)）
4. 🟡 殘餘⑤：兩軸解耦（deficit 軸＝cell-形狀平均次序；振幅軸＝vert M-穩定）；R29 半整數猜想 REFUTED；R30 dual≡cube；R31 實證 null 27.5σ；R32 一階線性（EPS¹）；R32b V1/V2 窗口 FAIL ＋ V4 BORDERLINE ⟹ 未閉合
5. 🟡 L-Lor 子問題：自由格點破壞算符 dim≥5（盲窗收斂律）、1+1D Poincaré 代數已證；3+1D 未宣稱；🔴 簽名仍為輸入

## 文檔索引（docs/01–43）
01_limit_program.md · 02_gr_qm_reduction.md · 03_dimension_source.md · 04_observable_gate.md · 05_closeout_audit.md · 06_u3_three_directions.md · 07_u5_exchange.md · 08_u3_nonlocal_obstruction.md · 09_three_routes.md · 10_regge_route.md · 11_route1_regge_from_t.md · 12_route2_regge_4d.md · 13_mu_vs_graviton_dof.md · 14_gap1_momentum_dof.md · 15_gap2_tt_amplitude.md · 16_gap1_gauge_fixed.md · 17_residual3_tt_drift.md · 18_residual45_closure.md · 19_residual5_premise_and_shape.md · 20_residual5_confirmation.md · 21_boundary_layer_separation.md · 22_lorentz_emergence_subproblem.md · 23_lorentz_breaking_spectrum.md · 24_fsr_to_sr_design.md · 25_lorentz_irrep_convergence_round2.md · 26_fsr2sr_a1_a2_anchor.md · 27_quotient_blind_pre.md · 28_eta_displacement_charge.md · 29_eta_generator_refinement.md · 30_wave_packet_continuum.md · 31_quotient_blind2_pre.md · 32_eta_ladder_continuum.md · 33_poincare_algebra_ladder.md · 34_dual_cell_weights.md · 35_quadrature_ladder.md · 36_diagonal_k_dual.md · 37_mc_null_5sigma.md · 38_fold_language_blind_pre.md · 39_linearized_deficit.md · 40_linear_close_audit.md · 41_linear_window_scaling_pre.md · 42_candidate3_gate.md · 43_round35_open_o268_closeout.md

## 快速開始
```bash
python3 scripts/44_audit_verify.py   # 全鏈靜態審計（本輪）
python3 scripts/06_doc_crosscheck.py # 文檔交叉核對
python3 scripts/43_linear_close_audit.py  # R32b（host；重型模擬）
```

## 檔案
| 檔案 | 描述 |
|:--|:--|
| `problem_start.md` · `SESSION_START.md` · `final_result.md` · `README.md` | 四件套 |
| `01_problem_record.md` | append-only 時序索引（§二十八–§四十七）|
| `docs/01–43` | 推導／審計文檔（01–39 既有；40 = R32b；41 = R33；42 = R34 候選③ 閘；43 = R35 開 O268＋修復＋收尾）|
| `scripts/01–31, 33–46` | 44 支推導 ＋ `44_audit_verify.py`；**編號 32 缺號（從未建立）** |
| `data/01–31` | 31 個輸出（33 起 stdout-only，無 data 檔）|
| `logs/` | 40/42/43 及 T1 重跑 log（早期輪無存 log）|
| `AUDIT_VERIFY_20261228.md` | 本輪全鏈 audit-verify 報告 |

**註**：scripts 編號 **32 缺號**（從未建立；33 直接接 31）。`docs/` 01–43 連續。
**依賴**：O210 → O140 → O139 → O138 → O86 → O213 → O221（並列 O202/O212/O220）。
