# P12 — uhecrs（UHECR 超高能宇宙射線）

## 狀態: 主體已閉合（P5 45/45）/ 詳情等數據（AugerPrime / CMB-S4/SO / Euclid）｜階段閉合 2026-10-20｜審計 2026-11-07（2 項撤回）｜**Euclid DR1-F 評估 2026-11-15（2/60 節點，60 節點檢驗未解鎖）**

**UHECR = 空間晶格應力釋放**（Topological Stress Release）：宇宙 = 88-site 對偶鏈晶格（K_chain ⊗ K_tree），
60 個 A₅ 節點 + 32 條阻挫邊係應力集中點；相位滑動／阻挫邊重聯一次性釋放 10²⁰ eV 級，唔使逐次加速。
GZK = Nyquist 天花板（2.18%；κ=1 已裁定 2026-12-25）、Oh-My-God 上限（1.08%）、Auger 各向異性（~~3.99σ~~ → 2026-11-07 撤回，見 docs/08）、星系團節點真空（3.43σ naive / LEE 2.33σ；DESI 4.22σ 獨立腿）——全部零自由參數。
主體閉合屬 **P5**；本目錄 = 分拆後嘅詳情（能量尺度敏感度、各向異性掃描、LSS 真空、偏振／GRB／盲測路線）。
⚠️ 修訂（2026-10-18, docs/07）：**32 條阻挫邊嘅方向預言已用 Auger 109 事件檢驗 → 否證**（修正球面弧段判定後無訊號）；
方向證據只支持**節點側**（+1.40σ 邊際）；機制敘述保留（邊 = 重聯位置）但「邊方向集中」呢個推論唔成立。

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 問題陳述 + 已確立結構 + 開放問題 + 攻堅路線 | 🟢 |
| `docs/03_uhecrs_record.md` | 主記錄：能量尺度 + 各向異性 + 可證偽預言 | 🟢 |
| `docs/05_psz1_vacuum_result.md` | 路線 2：四目錄節點核心真空 3.43σ | 🟢 |
| `docs/06_desi_inner_grid_gaussian.md` | 路線 2 精化：inner grid + Gaussian/exact p，Fisher5 5.153σ | 🟢 |
| `docs/07_frustration_edge_and_lowenergy.md` | 路線 3 補完：32 阻挫邊預言檢驗（🔴 否證）+ 低能段避開 p=0.009 | 🔴/🟡 |
| `docs/08_script_chain_audit.md` | 全鏈審計（2026-11-07）：28 支 script 盤點 / 2 項統計構造撤回 / Fisher4 LEE | 🔴 |
| `docs/09_euclid_dr1_assessment.md` | Euclid DR1-Foundation 評估（2026-11-15）：覆蓋 2/60 節點；60 節點要全天空 | 🟡 |
| `docs/10_euclid_node_pilot.md` | 2 節點 pilot（星系密度）：node34 ratio 0.9992（z=−0.23, NULL）；node58 面積不足 | 🟡 |
| `docs/11_node_core_condensate_vs_void.md` | 核心 = 凝聚極大（|Φ|²=61.5）唔係空洞；ξ≈0.71 晶格單位 → ξ_ang 15–19° | 🟢 |
| `scripts/32` | Euclid pilot（nside=64 skymap 密度剖面 + erosion 面積校正）| 🟡 |
| `SESSION_START.md` | 起手式 + 交接（下一 session 起點） | 🟢 |
| `final_result.md` | 結論摘要（RESULT_TEMPLATE 格式） | 🟢 |
| `scripts/01-21` | 能量尺度 / GZK / 各向異性 / LSS / 偏振 / 盲測 21 支 | 🟢（歷史，重驗見 P5 scripts/10-16） |
| `scripts/22-23` | 路線 2 精化（inner grid + exact Binomial）| 🟢 |
| `scripts/24-25` | 路線 3 補完（阻挫邊 MC null + 條件化三分區判決）| 🟢 |
| `scripts/26` | look-elsewhere family-max 校正（LEE）| 🟢 |
| `scripts/27` | RA 曝光 null 硬化（平坦度 + 實證-RA 對照）| 🟢 |
| `scripts/28` | closeout 一致性核對（21/21 PASS）| 🟢 |
| `scripts/29-31` | 審計：鏈盤點 / 星系團真空離線重算+LEE / 聯合檢驗重推 | 🟢 |
| `data/` | Auger 目錄 + 掃描輸出（**29 份** json/csv/txt） | 🟢 |

## 依賴

IDCM-v10.0（K_chain ⊗ K_tree）→ O140 FSR → **P5 crystal_stress** → **P12 uhecrs**（UHECR 詳情，2026-09-27 分拆）＋ P11 little_red_dots（LRD，2026-09-13 分家）
O-series 同步：O7（阻挫邊重聯機制）· O110（全譜缺口）· O121（返池 f_UHECR=0.8028）· O173（應變能循環 φ⁴⁴ 釋放）→ 已 register handoff 入本問題（2026-10-18）

## 來源

- 原 `open_problems_fresh/crystal_stress/uhecrs/`（2026-08-16 開題）；2026-09-27 分拆 → `main_problems/p12_uhecrs/`；`records/` → `docs/`（2026-10-18）
- 重驗：P5 `scripts/00_master_verification.py` 45/45 + scripts/10-16（2026-09-27）；DESI 第 5 重 F5=4.69σ（2026-10-17, P5 docs/08）