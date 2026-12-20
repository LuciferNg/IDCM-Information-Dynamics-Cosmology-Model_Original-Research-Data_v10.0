# O60 — 星系合併歷史與中小尺度自洽性：IDCM 檢驗

**狀態**: 🟡 部分閉合（合併時鐘候選閉合｜質量階梯合併規則 ✅｜M31 內圈 RAR 🟢｜VPOS 🔴）

用 Massari+2026 (HST, arXiv:2601.18896) 嘅銀河系早期合併 LKH 事件 + Zhang+2024 M31
旋轉曲線 (arXiv:2401.01517)，檢驗 IDCM 喺**星系/本星系群尺度**嘅自洽性。

## 入口

| 檔案 | 內容 |
|:--|:--|
| `01_problem_record.md` | 問題定義、推導鏈、時序索引、殘留清單 |
| `final_result.md` | 現行結果態（零歷史） |
| `docs/02_m31_rar_verification.md` | M31 RAR 零參數檢驗 + 外圈方法論 |
| `docs/03_merger_mass_ladder.md` | 質量階梯合併規則（f_star 正典 = 1/L₇） |
| `docs/04_three_directions.md` | 三方案（外圈／VPOS／合併時鐘）推進結果 |
| `docs/05_audit_verify.md` | 本輪 L1/L2/L3/audit 全鏈審計報告 |
| `docs/06_handoff_O57_vpos_projection.md` | → O57 handoff 包（VPOS 投影幾何請求，六節） |
| `scripts/` | 20 支 L1 分析腳本 ＋ `l2_`/`l3_`/`audit_` 三層驗證 |
| `data/` | 2 篇原始論文（PDF+TXT）、`l2_independent_verify.json`、`l3_doc_crosscheck.json` |

## 關鍵數字（現行正典，均由 L2 獨立重算）

- τ = R_H/c = **13.4701 Gyr**；T_sync = 2πτ = **84.6349 Gyr**；step = T_sync/88 = 0.9618 Gyr
- K_Chain 模式週期 T_n = T_sync·sin(π/88)/sin(nπ/88)：T₇=12.215、T₈=10.722、T₁₅=5.920
- 合併時鐘：LKH→n=7 (0.69%)、GSE→n=8 (2.12%)、Sgr→n=15 (1.33%)、M31 盤→n=15 (1.33%)
- 質量階梯 M_d = M₀/64^d：d=3 4.53e12｜d=4 7.08e10｜d=5 1.11e9 (M☉)
- f_peak = 1/L₇ = 1/29 → LKH M_tot = **1.45e10 M☉**，d = **4.38**，合併質量比 **0.24**
- M31 內圈 RAR χ²/dof = **1.041**（零參數）；IDCM 外圈跌 6.6% vs 觀測 23.1%
- M31–MW 軌道 43.5 Gyr（= 0.514 T_sync）

## Dependencies

O32（質量階梯／RAR／f_peak） → O39/O51（T_sync、τ） → **O60**
O60 → O57（VPOS 投影幾何，未解鎖）

## 審計水位

L1 **20/20**（雙跑 byte-identical）｜L2 **85 keys**｜L3 **61/61**｜audit **16/16**

## 邊界

- 唔得將 ΛCDM 嘅「X Gyr ago」直接映射為 IDCM 相位距離（IDCM 無宇宙年齡）
- 跨 O 只經 register handoff／note，唔改其他 O 任何檔案
