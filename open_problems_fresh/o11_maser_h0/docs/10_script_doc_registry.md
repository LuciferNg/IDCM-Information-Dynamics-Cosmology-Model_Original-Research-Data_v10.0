# O11 docs/10 — 腳本↔文檔註冊表 (推導過程索引)

> **日期**: 2026-12-26
> **稽核器**: `scripts/16_script_doc_registry.py`
> **用途**: 三向對賬 —— 每支推導腳本去邊、每份文檔覆蓋邊個推導步驟、邊個審計層核它

---

## 一、註冊表（16 支腳本 / 10 份 docs）

| # | Script | 推導內容 | 文檔 | 審計層 |
|:--|:--|:--|:--|:--|
| 01 | `01_structural_search.py` | 偏移 +1.8047% 之 5 軸結構搜索（κφ⁻¹ 家族 20 候選 / γ_n 譜 / 密度組合） | **docs/04** | 09,10 |
| 02 | `02_statistical_analysis.py` | 顯著性 z-score + 誤差結構 + H_eff(z) 低紅移表 | **docs/05** | 09,10 |
| 03 | `03_mendeleev_test.py` | 零參數 D_app vs ΛCDM D_A（MCP XIII 六星系）+ NGC4258 | **docs/06** | 09,10,14 |
| 04 | `04_model_dependence.py` | 形狀測試（簡化 fit）+ mock bias 200 次 + v_pec 診斷 | **docs/07** | 09,10 |
| 05 | `05_mcp_reproduction.py` | 簡化 likelihood 重現（**方法缺陷，歷史**） | **docs/07** §五 | 09 |
| 06 | `06_full_mcp_reproduction.py` | 完整 likelihood（z_i nuisance 網格邊際化）⟹ 73.25/75.75 | **docs/07** §四 | 09,10,14 |
| 07 | `07_final_verification.py` | 六閉合點壓縮 + P1–P3 可證偽預測 | **docs/08** | 09,10 |
| 08 | `08_doc_verifier.py` | 文檔 verifier v2（語意 substring，20 聲稱） | **docs/08** §二 | 09 |
| 09 | `09_session_check.py` | L1 完整性 + 13 支 smoke | **docs/09** §二 | self |
| 10 | `10_derivation_audit.py` | L2 公式級重算（不 import 任何 script） | **docs/09** §三 | self |
| 11 | `11_new_law_recompute.py` | 線性律 E=ℓ+1.1191 重算（H_eff(0)=64.86 ⟹ 反證） | **docs/01** §1 | 09,14 |
| 12 | `12_new_law_low_ell_recompute.py` | 現行律（低 ℓ 修正 m∈{5,6,7}）全面重算 | **docs/01** §2–§4 | 09,12,14 |
| 13 | `13_mc_null_and_exclusion.py` | MC null (N=10⁵, p=0.30285) + MCP 協方差 + NGC4258 排除重論證 | **docs/01** §5–§6 | 09,14 |
| 14 | `14_audit_verify.py` | L3 全鏈 31/31（A–G）+ Planck 獨立重算 | **docs/09** §四 | self |
| 15 | `15_rms_angle_structure.py` | 平滑角 14.5669° 結構搜索（217 候選 0 命中；ℓ=12 −1.28%） | **docs/03** | 09,14 |
| 16 | `16_script_doc_registry.py` | L4 索引三向對賬 | **docs/10**（本檔） | self |

## 二、文檔覆蓋表（10 份）

| 文檔 | 覆蓋推導 | 對應腳本 | 時期 |
|:--|:--|:--|:--|
| `docs/01_new_law_recompute.md` | 現行律重算 + O79 回執 | 11,12,13 | 2026-12-26 |
| `docs/02_o79_handoff_reply.md` | O79 handoff 線性律對照與否證 | 11 | 2026-12-26 |
| `docs/03_rms_smoothing_angle_closure.md` | 平滑角結構攻堅 + 殘留閉合 | 15 | 2026-12-26 |
| `docs/04_structural_search_derivation.md` | 結構搜索全過程（5 軸） | 01 | 2026-08-20 |
| `docs/05_statistical_significance_derivation.md` | 顯著性 + 誤差結構 | 02 | 2026-08-20 |
| `docs/06_mendeleev_test_derivation.md` | Mendeleev 零參數測試 | 03 | 2026-08-20 |
| `docs/07_model_dependence_derivation.md` | 模型依賴 / likelihood 重現（含方法缺陷教訓） | 04,05,06 | 2026-08-20 |
| `docs/08_final_verification_derivation.md` | 六閉合點 + verifier v2 | 07,08 | 2026-08-20 |
| `docs/09_audit_chain.md` | 四層審計架構 | 09,10,14,16 | 2026-12-26 |
| `docs/10_script_doc_registry.md` | 本註冊表 | 全部 | 2026-12-26 |

## 三、補齊前後對照（本次修正之真缺陷）

| 缺陷 | 補齊前 | 補齊後 |
|:--|:--|:--|
| 推導過程文檔 | docs/ 只有 3 份（僅 12-26 時期） | **10 份**（01–10 全時期覆蓋） |
| scripts 01–10 之推導 | 只散在 `02_closure_record.md` 摘要 | 每支腳本有獨立推導過程文檔 |
| 懸空引用 | `scripts/01` 尾行指向從未存在之 `02_structural_search.md` | 已改指 `docs/04_structural_search_derivation.md` |
| 審計鏈記錄 | 無文檔記錄「如何驗證」 | `docs/09_audit_chain.md` |
| 索引 | 無腳本↔文檔對賬 | `scripts/16` + 本註冊表 |

## 四、實跑結果（`scripts/16`，2026-12-26）

```
scripts=16  docs=10  root_md=5  data=0
[A1] 孤兒腳本 = 0
[B1] 腳本斷鏈 = 0        (被引用 16/16)
[C1] 文檔斷鏈 = 0        (跨主題完整路徑 11 個全解析: docs/01–10 + main_problems/p8_h0_tension/08_calibration_mechanism.md)
[C2] 歷史引述白名單皆有標記 = 0 違規
[D1] 無溯源文檔 = 0
[E1] 腳本內懸空指引 = 0
[F1] data/ 內 .py = 0
REGISTRY RESULT: 7/7 PASS
```

各腳本被文檔引用次數：01–10 → 4–5 次；11–13 → 2–3 次；14–16 → 2–4 次（零孤兒）。

## 五、本輪捉到並修好嘅 4 個真缺陷

| # | 缺陷 | 修法 |
|:--|:--|:--|
| 1 | `scripts/01` 尾行指引 `02_structural_search.md`（從未存在） | 改指 `docs/04_structural_search_derivation.md` |
| 2 | `01_problem_record.md` §相關檔案寫 `docs/02_closure_record.md`（前綴錯，實為根目錄） | 改為 `02_closure_record.md` |
| 3 | `14` D1/H4 把「歷史引述之失效路徑」誤判為活斷鏈 | 白名單 + 同檔須有標記詞（已修/前綴錯/從未存在…） |
| 4 | `16` C2 白名單過寬（正常引用亦被當引述） | 收窄至僅「未解析之失效路徑」 |