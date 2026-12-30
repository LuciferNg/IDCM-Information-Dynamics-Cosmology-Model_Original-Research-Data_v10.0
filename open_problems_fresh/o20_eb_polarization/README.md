# O20 — E/B 極化峰位置結構推導

## 狀態: 🟡 partial（2026-12-30 第十一輪後）
EE 峰位 🟢（7/7 零殘差）｜**TE 成對 ±77：🔴 撤回（CR31＋CR34）**｜B lensing 🔴 closed-no-go（**RE12 🟢 O20 側完備**：觀測錨 A_lens = 0.947 ± 0.262、σ_δ ≳ 400 ℓ）｜EE 幅度 🔴 closed-no-go｜相位生成式 🔴 closed-no-go｜外部精度 🟡 一致但受限｜**O20 未閉殘留 = 0**（唯一對外依賴：O83 之透鏡核／B 半）

**canon 數字唯一來源**: `data/09_canonical_state.json`（**145/145**）。`data/polarization_*.json` 等為階段快照，語義見 `08_independent_verification_record.md` §四。

## 核心公式

```
ℓ_E(k) = 44 × (F₆ + L₄·(k−1)) + 22 + Δ_chiral(k)        k = 1..7   ← 恆等分解（Δ 由 ℓ_E 反算）
       = 44 × (8 + 7(k−1)) + 22 + Δ_chiral(k)
Δ_chiral = [21, 6, 1, 2, 4, 10, 16]     （Σ = 60；Σ_{1..6} = 44）

ℓ_TE = ℓ_E(k) ± 44·L₄/4 = ℓ_E(k) ± 77   ← **🔴 已撤回（2026-12-27，CR31 降級 ＋ CR34 no-go）**：
     ΛCDM 自身之 d(k) 係波浪（均值 74.59、σ 10.81），實測追蹤它（加權 χ² 改善 2.98×、r +0.868）⟹
     ±77 = ΛCDM d(k) 平均值之四捨五入，**非 IDCM 結構預言**；且 d(k) mod 44 均勻（Rayleigh p 0.229／0.630）⟹
     44-格量化表達唔到 ⟹ 見 `26_re20_lcdm_dk.md`、`27_re21_derive_dk_no_go.md`
     保留（近似層）：去配對化 lattice alignment δ̄ = **6.93** = 9.0% 格寬、14/14 半格、間距 −0.55%（`17_re15_lattice_alignment.md`）
n_int(k) = ⌊k·r⌋ + 2 = ⌈k·r⌉ + 1，r = ℓ_A/ℓ_sync = 6.8575   ← RE11/RE14（窗 r ∈ [48/7, 7) ⟺ ℓ_A ∈ [301.714, 308)；c = 2 = EE 聲學相位 0.372ℓ_A 之量化）
對內間距 = 44·L₄/2 = 154（實測均值 153.56，−0.29%）
手性：左翼 D>0 / 右翼 D<0（幅度可辨之 5 峰全部成立）
```

| k | n_int = 8+7(k−1) | φ(k)=22+Δ | ℓ_E(CAMB raw) | 殘差 | ℓ_E−77 | ℓ_E+77 |
|:-:|:--:|:--:|:--:|:--:|:--:|:--:|
| 1 | 8 | 43 | 395 | 0 | 318→310 | 472→468 |
| 2 | 15 | 28 | 688 | 0 | 611→596 | 765→749 |
| 3 | 22 | 23 | 991 | 0 | 914→**914** | 1068→1072 |
| 4 | 29 | 24 | 1300 | 0 | 1223→1220 | 1377→1370 |
| 5 | 36 | 26 | 1610 | 0 | 1533→1537 | 1687→1692 |
| 6 | 43 | 32 | 1924 | 0 | 1847→1849 | 2001→1996 |
| 7 | 50 | 38 | 2238 | 0 | 2161→**2169** | 2315→2319 |

⚠️ **誠實標記**：
- Δ_chiral 之 7 個「代數身份」經族掃密度檢定（N = 4955、對照 1..60）**零選擇力**（百分位 52–97%）；右翼幾何級數 B^{(k−3)/2} 於 k=6 **被否證**（預 8 實 10）⟹ 見 `11_phase_generating_nogo.md`。
- 舊「第 6 對間距 323」🔴 → **已解**：ℓ = 2169 弱極值（|D| = 0.031 μK²）被舊門檻濾走 ⟹ 見 `09_te_pair_closure.md`。
- 舊「B lensing 887 = 44×20+7」🔴 → **撤回**（除法算式同義反覆；BB 峰寬 FWHM ≈ 8.6×ℓ_sync）⟹ 見 `12_bb_lensing_nogo.md`。

## 文件索引

- 四件套：`problem_start.md` · `SESSION_START.md` · `README.md`（本檔）· `final_result.md`
- 時序索引：`01_problem_record.md`（append-only）· 完整記錄：`02_complete_record.md`
- 首輪推導文檔：`03_ee_peak_detection.md` · `04_ee_integer_ladder.md` · `05_phase_chiral_closure.md` · `06_te_pair_structure.md` · `07_b_lensing_residual.md` · `08_independent_verification_record.md`
- 殘留攻堅輪：`09_te_pair_closure.md` · `10_ee_amplitude_nogo.md` · `11_phase_generating_nogo.md` · `12_bb_lensing_nogo.md` · `13_external_precision.md`
- **第三輪（階梯起源）**：`14_ladder_origin.md`（RE11 ＋ RE9 ＋ CR8 符號更正）· `15_ladder_window.md`（RE14 生成式 ＋ ℓ_A 窗條件）· `16_re13_re9_closure.md`（RE13 sub-bin 精度 ＋ RE9 雙探測器）· `17_re15_lattice_alignment.md`（RE15 去配對化）· `18_re14_acoustic_phase.md`（RE14）· `19_re10_amplitude_envelope.md`（RE10 ＋ CR20）· `20_re9_drift_diagnosis.md`（RE9 漂移診斷）· `21_re16_acoustic_period.md`（RE16）· `22_re13_high_ell_act_dr6.md`（RE13 高 ℓ）· `23_re17_offset.md`（RE17/RE18 共享偏移）· `24_re18_discrimination.md`（RE18，判詞已由 `25` CR30 撤回）· `25_re19_te_structure.md`（RE19 ＋ CR30）· `26_re20_lcdm_dk.md`（RE20：ΛCDM d(k) ＋ CR31）· `27_re21_derive_dk_no_go.md`（RE21 no-go ＋ CR34）· `28_o83_handoff_adjudication.md`（O83 入站裁定）· `29_re12_bb_lensing_anchor.md`（RE12 BB 觀測錨）· `30_full_chain_audit_sweep.md`（全鏈對賬輪 2026-12-30）
- 審計／入站：`AUDIT_VERIFY_20261226.md` · `REGISTER_INBOUND_20261226.md`

## 腳本（`/usr/bin/python3`，`PYTHONDONTWRITEBYTECODE=1`）

- 首輪推導鏈：`scripts/01_polarization_peaks.py` → `02_raw_ee_analysis.py` → `03_ee_structural_formula.py` → `04_final_closure.py` → `05_b_lensing.py` → `06_phase_analysis.py` → `07_chiral_phase_closure.py`
- **殘留攻堅（本輪）**：`scripts/12_te_pair_structure.py`（RE1/RE2）· `13_ee_amplitude.py`（RE4）· `14_phase_generating_form.py`（RE7，族掃密度）· `15_bb_lensing_structure.py`（RE3）· `16_external_precision.py`（RE5）
- **第三輪**：`scripts/17_ladder_origin.py`（RE11 ＋ RE9）· `scripts/18_ladder_window.py`（RE14 窗條件）· `scripts/19_re13_re9_subbin.py`（RE13/RE9）· `scripts/20_re15_lattice_alignment.py`（RE15）· `scripts/21_re14_acoustic_phase.py`（RE14 相位）· `scripts/22_re10_amplitude_envelope.py`（RE10 幅度）· `scripts/23_re9_drift_diagnosis.py`（RE9 診斷）· `scripts/24_re16_acoustic_period.py`（RE16）· `scripts/25_re13_highell.py`、`scripts/26_re13_act_dr6_b20.py`（RE13）· `scripts/27_re17_offset.py`（RE17）· `scripts/28_re18_discrimination.py`（RE18）· `scripts/29_re19_te_structure.py`（RE19）· `scripts/30_re20_lcdm_dk.py`、`scripts/31_re20b_weighted.py`（RE20）· `scripts/32_re21_derive_dk.py`（RE21）· `scripts/33_o83_cross_check.py`（RE22）· `scripts/34_re12_bb_template_fit.py`（RE12）· `scripts/35_fourpiece_sweep.py`（全鏈一致性 sweep：四件套＋三向對賬＋撤回標記）
- canon：`scripts/09_canonical_state.py`（→ `data/09_canonical_state.json`，**145/145**）
- 驗證：`scripts/98_independent_verify.py`（**88/88**，含 CV6–CV41 獨立重推）· `scripts/99_master_verify.py`（**81/81 全綠**）
- 審計：`scripts/10_audit_verify.py`（**28/28**）· `scripts/11_chain_rerun.py`（36 支 ×2 跑，全鏈零漂移）
- 重跑全部（一鍵）：`cd <本目錄> && /usr/bin/python3 scripts/11_chain_rerun.py`（36 支 ×2 跑，含 98／99／10／35）

## 產物

`data/09_canonical_state.json`（canon）· `data/polarization_peaks.json` · `data/ee_structural_formula.json` · `data/polarization_final.json` · `data/phase_analysis.json` · `data/phase_chiral_closure.json` · `data/b_lensing_peaks.json` · `data/12_te_pair_structure.json` · `data/13_ee_amplitude.json` · `data/14_phase_generating_form.json` · `data/15_bb_lensing_structure.json` · `data/16_external_precision.json` · `data/17_ladder_origin.json` · `data/18_ladder_window.json` · `data/19_re13_re9_subbin.json` · `data/20_re15_lattice_alignment.json` · `data/21_re14_acoustic_phase.json` · `data/22_re10_amplitude_envelope.json` · `data/23_re9_drift_diagnosis.json` · `data/24_re16_acoustic_period.json` · `data/25_re13_highell.json` · `data/26_re13_act_dr6_b20.json` · `data/27_re17_offset.json` · `data/28_re18_discrimination.json` · `data/29_re19_te_structure.json` · `data/30_re20_lcdm_dk.json` · `data/31_re20b_weighted.json` · `data/32_re21_derive_dk.json` · `data/33_o83_cross_check.json` · `data/34_re12_bb_template_fit.json` · `data/35_fourpiece_sweep.json` · `data/master_verify_report.json` · `data/independent_verify_report.json` · `data/10_audit_verify.json` · `data/11_chain_rerun.json`
日誌：`logs/09_canonical_state.txt` · `logs/10_audit_verify.txt` · `logs/11_chain_rerun.txt` · `logs/11/`

## 依賴

上游 O9（TT 峰位公式、ℓ_sync = 44）→ O20
同儕 O83（correlator／透鏡核）：A3′ 對映確認、A3″ 已由 O20 裁定 (a) 並獲其升 🟢（`28_o83_handoff_adjudication.md`）；**B 半（透鏡核）屬 O83 域**，O20 已交付觀測錨（`29_re12_bb_lensing_anchor.md`）
下游：無已登記