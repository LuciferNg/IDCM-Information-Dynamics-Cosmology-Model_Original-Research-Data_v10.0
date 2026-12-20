# O75 — 命名規範統一 (Naming Convention Unification)

> **狀態**: 🟡 開放 — v3 候選表已列並全數核實, 待用戶確認命名方案
> **日期**: 2026-08-25
> **上層**: IDCM v10.0 `open_problems_fresh/`

---

## 一句話

IDCM 冇膨脹 (PARADIGM BREAK) ⟹ 繼承自 ΛCDM 嘅符號 (Ω, H, ζ, r_s, θ*, ρ_c) 全部係語意包袱。
本記錄負責立法訂立 IDCM 本名, 並要求所有新名通過「**陌生物理學家測試**」。

---

## 四件套

| 檔 | 角色 |
|:---|:-----|
| `01_problem_record.md` | 問題陳述 + v3 候選表 + 開放問題 + 基建狀態 |
| `SESSION_START.md` | Session 接續指引 + 待用戶阻塞項 |
| `README.md` | 本檔 — 目錄導覽 |
| `final_result.md` | 收尾交付 (八步結果 + 審計現算) |

---

## docs/ 索引

| 檔 | 內容 |
|:---|:-----|
| `docs/02_o163_symbol_incorporation.md` | **符號硬約束層** — O163 七數符號 + 撞名禁區 + 鏈標籤鐵律 (50/50 核實) |
| `docs/03_naming_v3_candidates.md` | **v3 候選表權威** — 非通用縮寫禁令後修訂 + 數字核實 + 新開放問題 |
| `docs/04_scripts_manifest.md` | 腳本清冊 (逐支列產物 data + 對應文檔) |
| `docs/05_o78_causal_horizon_rename.md` | **O78 命名更正納入** — 44 = 因果視界 / 88 = 相位對偶 + `R_world` 衝突 (N-6) |
| `docs/01_problem_record.md` | ⚠️ **已作廢** — 舊版, 內容已併入根目錄 `01_problem_record.md` |

---

## scripts/ 索引

| # | 腳本 | 檢查 | 職責 |
|:-:|:-----|:----:|:-----|
| 01 | `01_verify_candidate_numbers.py` | 27 | 命名候選表全部數字之唯一產者 (mpmath dps=60 + sympy) |
| 02 | `02_verify_o163_symbols.py` | 50 | 獨立重算 O163 七符號 + 四鏈譜和 (唔抄 O163 數字) |
| 03 | `03_audit_verify.py` | 現算 | 四層全鏈審計 (基建/數字溯源/符號紀律/四件套) |
| 04 | `04_verify_o78_rename.py` | 36 | 核 O78 命名不變性 + 揭 `R_world` 衝突 |

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/03_audit_verify.py
```

---

## data/ 索引

| 檔 | 內容 |
|:---|:-----|
| `01_verify_candidate_numbers.json` | 候選數字值 + 27 檢查結果 |
| `02_verify_o163_symbols.json` | 七符號表 + 四鏈譜和 + 三制分母 |
| `03_audit_verify.json` | 審計結果 + 派生量 |
| `log_01.txt` / `log_02.txt` / `log_03.txt` | 各支自寫 log |

---

## v3 命名表速覽

| 舊 (包袱) | v3 名 | 值 |
|:----------|:------|:---|
| Ω_Λ | `f_unprojected` | 0.683282 |
| Ω_m | `f_matter` | 0.316718 |
| Ω_b | `f_baryon` | 0.042229 |
| Ω_DM | `f_dm` | 0.274489 |
| H(z) | `ω_app(z)` | c/(dD_app/dz) |
| CMB 家族 H₀ | `ω_cmb` | 67.407086 |
| r_s | 🛑 停用 → `λ_sync/2` | — |
| ρ_c | `ρ_world` | 3ω_ring²/8πG |
| ζ(z) | 🛑 demoted | — |

**命名鐵律:** 完整英文單詞 > 國際標準縮寫 > (禁) 自創縮寫。
禁 `unproj` / `proj` / `bm` / `dmb` / `um`。

---

## 範圍與邊界

```
★ 本對話框 = O75 專用; 零寫入 O75 以外任何檔案
★ 全輪零 git 命令 (多 agent 並行期間)
★ 命名未定案前: 零下游推送, 零 src 遷移
★ O163 七符號屬上游權威, O75 只引用不重定義
```

---

## 相關上游

| O | 關係 |
|:--|:-----|
| O73 | ω_ring / R_world / T_ring rename 已完成 (模式參考) |
| O14 | f_baryon 純 φ 代數來源 |
| O33/O34 | 能量配分 (61.5 / Σγ⟨88⟩) 來源 |
| O39 | f_unprojected/f_matter = 4φ/3 |
| O163 | 七數符號 + 鏈標籤鐵律 (**handoff 已納入**) |
| O153 | N_d⁻ / N_d / N_d⁺ 三聯體命名候選 |
| O203 | 同步速率族 N1–N6 命名候選 |
| O51 | D_app 投影距離 → ω_app(z) 對偶基礎 |
