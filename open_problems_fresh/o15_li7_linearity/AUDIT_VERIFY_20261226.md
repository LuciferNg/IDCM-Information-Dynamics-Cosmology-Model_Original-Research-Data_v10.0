# O15 審計 — 全鏈 audit-verify 記錄（2026-12-26）

> **座標**：`scripts/09_audit_verify.py`（主審計）＋ `scripts/99_verify_all.py`（獨立 verifier）
> ＋ `scripts/99_final_audit.py`（歷史跨腳本核對）· `logs/09_audit_verify.log` 等
> · **判詞：🟢 全鏈一致（本檔只記不變量；計數見各 log）** · 最後同步 2026-12-26
>
> 本檔屬**新增**（2026-12-26）。目的：為 O15（原 flat、無 `docs/` 之記錄）補「腳本 ↔ log ↔ 文檔 ↔ 記錄節」溯源表，
> 令每一支腳本同每一條推導都有具名承載。**舊文檔原文一字不改。**

---

## 一、三層審計架構

| 層 | 支 | 檢查內容 | 判據落點 |
|:--|:--|:--|:--|
| L1 獨立重算 | `scripts/09_audit_verify.py` | A 檔案覆蓋／B 現行值（mpmath 自算）／C 舊值作廢標記／D 結構不變量／E 註記與狀態 | `logs/09_audit_verify.log` 末行 `AUDIT RESULT: n/n PASS` |
| L1 獨立 verifier | `scripts/99_verify_all.py` | 32 項由 x²+x−1=0 起獨立計算（純結構層，η_B 無關） | `logs/99_verify_all.log` |
| L2 跨腳本核對 | `scripts/99_final_audit.py` | 正則抽取各支核心值 ↔ ground truth ↔ 文檔 token（含 Unicode 記法正規化） | `logs/99_final_audit.log` |

**不變量（本檔可寫死）**：孤兒腳本 **0**、斷鏈引用 **0**、缺 log **0**、兩跑 stdout 差異 **0**、register 本 pid drift **0**。
**活計數（唔寫死，指向 log）**：各層 PASS 數、檔案數、token 命中數 ⟹ 見 `logs/`。

## 二、腳本 ↔ log ↔ 文檔 ↔ 記錄節 溯源表

| 腳本（全路徑在 `scripts/`） | log | 推導文檔 | 記錄節 |
|:--|:--|:--|:--|
| `01_li7_eta_sensitivity.py` | `logs/01_li7_eta_sensitivity.log` | `02_derivation_eta_b_sensitivity.md` | `01_problem_record.md` §推導 1／§六 6.2 |
| `02_alternative_paths.py` | `logs/02_alternative_paths.log` | `03_derivation_alternative_paths.md` | §推導 2 |
| `03_derive_2eps_mechanism.py` | `logs/03_derive_2eps_mechanism.log` | `04_derivation_2eps_channel.md` | §推導 3 |
| `05_derive_eps_origin.py` | `logs/05_derive_eps_origin.log` | `05_derivation_eps_first_principles.md` | §推導 4 |
| `04_he3_stability.py` | `logs/04_he3_stability.log` | `06_derivation_he3_independence.md` | §推導 5／§六 6.3 |
| `06_geometric_locking.py` | `logs/06_geometric_locking.log` | `07_derivation_geometric_locking.md` | §推導 5（幾何鎖定命題） |
| `07_geometric_locking.py` | `logs/07_geometric_locking.log` | `07_derivation_geometric_locking.md` | §六 6.4 |
| `08_o5_3_upstream_recompute.py` | `logs/08_o5_3_upstream_recompute.log` | `08_derivation_upstream_o5_3_recompute.md` | §六 6.1–6.10 |
| `09_audit_verify.py` | `logs/09_audit_verify.log` | `AUDIT_VERIFY_20261226.md`（本檔） | §六 6.5／6.9 |
| `99_verify_all.py` | `logs/99_verify_all.log` | 本檔 | §所有驗證結果 |
| `99_final_audit.py` | `logs/99_final_audit.log` | 本檔 | §6.6（原檔案清單漏列，已補） |

註：**文檔編號 ≠ 腳本編號**（例 `04_derivation_2eps_channel.md` 對 `scripts/03`；`05_derivation_eps_first_principles.md` 對 `scripts/05`）。
編號按「推導次序」，腳本按「寫作時序」，兩者刻意唔綁死 —— 對照一律以本表為準。

## 三、檢查項明細（`scripts/09_audit_verify.py`）

```
A 檔案覆蓋
  A1 scripts 期望集合齊（現行 11 支）
  A2/A4 文檔引用集合 == scripts 實體集合（雙向：缺檔 0 / 未引 0）
  A3  四件套（01_problem_record.md / SESSION_START.md / README.md / final_result.md）齊
  A3b backups/ 與 logs/ 存在
  A5  每支 script 有 logs/<stem>.log
B 現行值（mpmath 獨立重算，不借 08 中間值）
  B1a–B1d ε = φ⁻¹/4、2ε、1−ε、κ = 1/16
  B2 η_B = 6.2116238×10⁻¹⁰ 入四件套
  B3 ⁷Li/H = 1.6229×10⁻¹⁰（且與重算 <1e-4）
  B4 D/H = 2.4568×10⁻⁵
  B5 ³He/H = 9.3843×10⁻⁶
  B6 D/H DLA χ²/dof = 0.170
C 舊律值作廢標記
  C1–C4 舊 η_B / ⁷Li / D/H / ³He 皆帶「已作廢」
  C5 ³He 循環引用更正句（Cooke 2022 上限）
  C6 頂部更正 banner；C7 §六 更正節存在
D 結構不變量
  D1 2ε(1−ε)；D2 n/p = γ₇/γ₂₀；D3 Y_p；D4 Σγ = 90；D5 文檔可見
E 註記與狀態
  E1 舊支 docstring 2026-12-26 註；E2 SESSION_START 處理狀況節
  E3 四件套狀態 = 已閉合；E4 register 入站 O13 已記入本檔
F 推導文檔層（2026-12-26 新增）
  F1 推導文檔集合齊（7 份推導 ＋ 1 份審計）
  F2 編號連續 02–08 無缺（缺一即紅）
  F3 文檔→腳本引用存在（斷鏈 0）
  F4 腳本→文檔覆蓋（每支 script 至少被一份推導文檔引用；孤兒 0）
  F5 全部推導文檔列於 README 索引；F6 列於 01_problem_record.md §七
  F7 每份文檔有「檔案索引」段
```

## 四、決定性（兩跑 byte-identical）

```
做法：全支跑一次 → logs/；再跑一次 → logs/_determ/；逐檔 cmp
結果：11/11 log 逐字節相同（diff -rq 回報零差異）
禁項：stdout 不打印耗時／時間戳／隨機值（否則破壞比對）
```

## 五、已處理之自撞／假紅（記錄備查）

| 現象 | 根因 | 處置 |
|:--|:--|:--|
| `99_final_audit.py` 首跑 `FileNotFoundError` | 腳本內硬編碼**舊專案路徑**（專案已遷至 `IDCM-v10.0--It-From-Beat`） | 改為由 `__file__` 推導路徑（不改判據） |
| 文檔 Unicode 記法（`6.0622×10⁻¹⁰`）對 Python 記法（`e-10`）假 FAIL | 字串比對未正規化 | audit 側加 `normalize_notation()`（`×10`→`e`、上標轉 ASCII）；**唔改文檔字形** |
| `normalize_notation` 產生 `e0-10` | `i += 2` 漏跳一個字元 | 改 `i += 3` |
| `E3 狀態` 假 FAIL | README 內文引述「狀態: 開放」歷史字樣 | 判據收窄為標題行 `## 狀態: 開放` |
| 舊支 docstring 加註後 stdout 是否變 | 只加註釋，不影響輸出 | 已驗 11/11 log 兩跑相同 |

## 六、register 側核

```
register.py check | grep O15  → 零命中（本 pid drift 0）
register.py status --pid O15 → state=closed, verdict=closed, 待承接 0
（全域 HARD DRIFT > 0 屬別 O/M，逐條核對 o15 涉及 0 條）
```

## 七、檔案索引

- 主審計：`open_problems_fresh/o15_li7_linearity/scripts/09_audit_verify.py`
- 獨立 verifier：`open_problems_fresh/o15_li7_linearity/scripts/99_verify_all.py`
- 跨腳本核對：`open_problems_fresh/o15_li7_linearity/scripts/99_final_audit.py`
- logs：`open_problems_fresh/o15_li7_linearity/logs/`（含 `_determ/` 第二跑）
- 備份：`open_problems_fresh/o15_li7_linearity/backups/pre_o5_3_20261226/` ·
  `open_problems_fresh/o15_li7_linearity/backups/pre_docs_20261226/`