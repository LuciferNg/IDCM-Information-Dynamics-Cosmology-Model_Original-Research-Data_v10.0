# O117 — DH/r_d 視線投影 (Line-of-Sight)

## 狀態: 🟢 已閉合（診斷性）— 2026-09-26 ｜ 最後同步 2026-12-31

**問題**：DH/r_d 視線方向 χ²=151.1/5 為何失敗、如何修正？
**答案**：v10.0 誤用 ΛCDM 關係 `D_H = dD_A/dz`；IDCM 中 DM 與 DH 係**獨立投影**。
唯一存活 = ★ `D_H ≠ dD_A/dz`（結構診斷）。全部數值內容作廢；現行徑向律由
**O170 arch 核** `M(ℓ)=sec(π·n_c/88)`（`χ²(D_H)=3.4712/6`）提供。

## 快速開始（重跑；cwd = 本目錄）

```bash
python3 scripts/12_closure_adjudication.py       # 4/4 PASS（閉合裁決）
python3 scripts/15_audit_verify.py               # audit-verify（A–F）
python3 scripts/16_o169_handoff_adjudication.py  # 9/9 PASS（O169 handoff）
```

## 檔案索引

| 類 | 檔案 |
|:--|:--|
| 四件套 | `problem_start.md` · `SESSION_START.md` · `final_result.md` · `README.md`（本檔） |
| 記錄 | `docs/01_problem_record.md`（時序索引 T0–T14）· `RESULT.md` |
| 推導文檔 | `docs/02_first_principles_closure.md` · `docs/03_desi_table6_error_correction.md` · `docs/04_radial_kernel_supersession.md` · `docs/05_closure_verdict.md` · `docs/06_o246_handoff_audit.md` · `docs/07_post_veto_leads.md` · `docs/08_o169_handoff_adjudication_20261231.md` · `docs/09_audit_verify_20261231.md` |
| 腳本 01–04 | `scripts/01_dh_verification.py` · `scripts/02_dh_group_delay.py` · `scripts/03_cdh_structural.py` · `scripts/04_anisotropy.py` |
| 腳本 05–09 | `scripts/05_first_principles_cdm.py` · `scripts/06_first_principles_complete.py` · `scripts/07_first_principles_final.py` · `scripts/08_T5_exact.py` · `scripts/09_first_principles_closure.py`（歷史；內容已作廢） |
| 腳本 10–14 | `scripts/10_desi_table6_recompute.py` · `scripts/11_radial_kernel_supersession.py` · `scripts/12_closure_adjudication.py` · `scripts/13_o246_handoff_audit.py` · `scripts/14_post_veto_leads.py` |
| 腳本 15–16 | `scripts/15_audit_verify.py` · `scripts/16_o169_handoff_adjudication.py` |
| 數據 | `data/01_dh_verification.json` · `data/02_dh_group_delay.json` · `data/03_cdh_structural.json` · `data/04_anisotropy.json` · `data/07_first_principles_final.json` · `data/08_T5_exact.json` · `data/09_first_principles_closure.json` · `data/10_desi_table6_recompute.json` · `data/11_radial_kernel_supersession.json` · `data/12_closure_adjudication.json` · `data/13_o246_handoff_audit.json` · `data/14_post_veto_leads.json` · `data/16_o169_handoff_adjudication.json` |
| 審計產物 | `data/15_audit_verify.json` |

## 依賴

O76 → O51 → O117（診斷）→ O170（徑向律取代，`docs/06_arch_kernel_closure.md`）→ O118（已閉合：前提作廢）

## 判詞一覽

- ✅ 存活：`D_H ≠ dD_A/dz`（獨立投影；O169 + O170 確認）
- 🔴 作廢：DH 全式、`C_DM`、`C_DH`、`4/3`、`δ_k0` Gaussian、AP χ²=4.65/5、Σm_ν=0.08711 eV、`T̂⁵`
- 🔴 取代：`χ²(D_H)=7.41`（Lyα σ 錯）→ 29.50/6；現行 O170 arch 核 3.4712/6
- ✅ Lyα：−4.76σ 假象解除；arch 核 −0.30σ（零新參數）
