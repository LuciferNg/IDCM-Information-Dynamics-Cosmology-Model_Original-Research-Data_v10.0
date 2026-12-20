# O75 — 腳本清冊 (Scripts Manifest)

> **日期**: 2026-08-25
> **狀態**: 🟢 4 支正典腳本, 零 oneoff, 零 probes
> **定位**: 逐支列「產物 data」與「對應文檔」; 缺口誠實聲明在 §3

---

## 1. 正典腳本 (scripts/NN_*.py)

| # | 腳本 | 檢查數 | 產物 data | 對應文檔 |
|:-:|:-----|:------:|:----------|:---------|
| 01 | `01_verify_candidate_numbers.py` | 27 (26 PASS / 1 FAIL→已修) | `data/01_verify_candidate_numbers.json` + `data/log_01.txt` | `docs/03_naming_v3_candidates.md` §1-§5 |
| 02 | `02_verify_o163_symbols.py` | 50 (50 PASS) | `data/02_verify_o163_symbols.json` + `data/log_02.txt` | `docs/02_o163_symbol_incorporation.md` §1-§2 |
| 03 | `03_audit_verify.py` | 15 (15 PASS) | `data/03_audit_verify.json` + `data/log_03.txt` | `final_result.md` 審計節 |
| 04 | `04_verify_o78_rename.py` | 36 (36 PASS) | `data/04_verify_o78_rename.json` + `data/log_04.txt` | `docs/05_o78_causal_horizon_rename.md` |

**註:** 檢查總數一律現算 (`data/03_audit_verify.json` 之 `derived`), 禁寫死喺本文。上表數字為本輪實跑值。

---

## 2. 每支腳本之性質

### `01_verify_candidate_numbers.py`
- **引擎**: mpmath 1.3.0 (dps=60) + sympy 1.13.1 (精確代數)
- **職責**: O75 命名候選表**所有**引用數字之唯一產者。唔抄任何上游數字。
- **覆蓋**: φ 恆等式 6 條 / 能量配分 4 條 / 結構比 5 條 / 世界環幾何 6 條 / CMB 投影 2 條 / O203 速率族 2 條
- **捉到嘅問題**: `f_unprojected/f_matter` 舊文檔值 2.15734 係截斷錯 (真值 2.157379)
- **發現**: `f_unprojected` 兩條結構路徑 (φ 代數 0.683282 vs 譜配分 0.683333) 差 0.007575% — 唔係恆等

### `02_verify_o163_symbols.py`
- **引擎**: mpmath 1.3.0 (dps=60)
- **職責**: 獨立重算 O163 handoff 全部恆等式 (唔抄 O163 數字, 只抄佢嘅判詞去核)
- **覆蓋**: 七數生成式 8 / 三制分母 10 / 三制比例相等 3 / 四鏈譜和 12 / 撞值恆等 5 / 176 雙本體 3 / 附註2 零點能 2 / 撞名禁區 4 / O153 三聯體 3 = 50
- **結果**: 50/50 PASS, 全為整數 (偏差 < 1e-45) ⟹ 精確閉合, 非浮點巧合

### `03_audit_verify.py`
- **職責**: 四層全鏈審計
  - L1 基建: scripts/data/log 齊全 + 自寫 log + json↔log 計數一致
  - L2 數字: docs/四件套 數字溯源 (字串前綴 → 數值容差 ≤5e-5 兩層判)
  - L3 符號: O163 撞名禁區 + 鏈標籤鐵律 (裸 Σγ 檢查)
  - L4 四件套: 存在/非空/state emoji 一致/重複檔
- **自撞防護**: 排除自己 (`SELF_STEM`), 唔計入 L1 水位; json 只存狀態與派生量, 唔存歷程量

### `04_verify_o78_rename.py`
- **引擎**: mpmath 1.3.0 (dps=60)
- **職責**: 證明「O78 改名不改變任何數值」+ 獨立核 O78 數值主張
- **覆蓋**: 命名不變性 6 / O78 數值主張 4 / H2 平凡性掃描 24 (6 個偶數 N × 4) / 因果視界幾何 1 / π/44 語義 1 = 36
- **捉到嘅問題**: O78 docs/06 判決總表寫「任何偶數 N 都係 N/2, N/2+1」— 實算通用式為
  `(odd, even) = (N/2, N/2+2)`, `Σ = N+2` (even 部分應為 N/2+2)。但「奇偶差 = 2」結論正確 ✅
- **揭出衝突**: `R_world` (O73) = `R_horizon` (O78 語義) 同值 4129.94 Mpc ⟹ N-6

---

## 3. 缺口誠實聲明

```
1. 本記錄零 oneoff／probes 目錄 — 因 O75 屬「命名規範」類問題, 無 ckpt 探針推導。
   已核 /home/wsl/idcm_ckpt: 無 o75/naming 相關探針檔 ⟹ 無未歸檔探針。
2. 無 runtime 大檔 (.npy/.fits), data/ 只有 json + txt。
3. 所有腳本用 /usr/bin/python3 (mpmath 1.3.0, sympy 1.13.1 已驗可用)。
4. LSP 曾報 mpmath/sympy import-not-found — 假警報 (LSP 用另一個 env);
   實跑 /usr/bin/python3 正常, 見 data/log_01.txt 引擎行。
```

---

## 4. 執行方式

```bash
cd open_problems_fresh/o75_naming_convention
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/01_verify_candidate_numbers.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/02_verify_o163_symbols.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/03_audit_verify.py
```

每支自寫 `data/log_NN.txt`, 無需 driver 重定向 (避免雙寫者)。
