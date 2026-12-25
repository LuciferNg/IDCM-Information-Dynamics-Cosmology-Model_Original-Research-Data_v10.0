# O12 — ³He/H primordial 觀測約束與分辨力

**狀態: 🟡 部分閉合（2026 年止觀測分辨唔到 IDCM vs ΛCDM）**

## 一頁摘要

IDCM 預測 primordial ³He/H = D/H × φ⁻² = **9.384×10⁻⁶**（最新 D/H = 2.456846×10⁻⁵，上游 p1_bbn R2 更正）。
ΛCDM 標準預測 ≈ 1.04×10⁻⁵。最強觀測約束 = Cooke et al. 2022 empirical limit **(³He/H)_p ≤ (1.09±0.18)×10⁻⁵**。

- 模型差距 9.77%；觀測誤差 16.5% (Cooke 1σ) / 25.5% (S209 1σ) ⟹ **需要 <4.88% 誤差先可 2σ 分辨**
- IDCM 9.384e−6 喺 Cooke 1σ range [9.10e−6, 1.27e−5] 內（0.84σ）；ΛCDM 1.04e−5 亦喺內（0.28σ）
- S209 外銀河系 HII 區 ³He/H = (1.10±0.28)×10⁻⁵：IDCM 0.58σ / ΛCDM 0.21σ
- ³He/⁴He 推導：IDCM 1.1285×10⁻⁴ vs SM (1.257±0.017)×10⁻⁴ → 名義 7.6σ（組合誤差法 3.90σ，系統誤差未計）
- Johnson et al. 2025：現有 ³He/⁴He 量度唔夠精確/唔夠多，需 ~4 個新量度先達 30% 精度 → 2030s 末有望分辨

**判詞：🟡 分辨唔到 — 兩模型都 compatible。**

## 檔案索引

| 檔案 | 內容 |
|:--|:--|
| `01_problem_record.md` | 問題記錄 + 驗證路徑 + 推導時序索引 + 上游更正傳播節 |
| `02_results.md` | 完整結果（文獻數字 + 分辨力 + Sources）+ 上游更正傳播節 |
| `03_verification_record.md` | 獨立驗證記錄（14/14 + 23/23）+ 2 修正 + 上游更正傳播節 |
| `final_result.md` | RESULT_TEMPLATE 結論摘要 |
| `SESSION_START.md` | 啟動文件（原版）+ 2026-12-26 狀態更新 |
| `scripts/01_resolution_analysis.py` | 分辨力分析（舊 D/H 版本；原文保留） |
| `scripts/02_verifier.py` | 獨立 re-derivation 14/14 PASS（舊 D/H 版本；原文保留） |
| `scripts/03_doc_crosscheck.py` | 文檔交叉核對 23/23 PASS（只讀） |
| `scripts/04_downstream_recompute.py` | **2026-12-26 上游 R2 更正傳播重算**（新 D/H → 9.384e−6） |
| `scripts/05_audit_verify.py` | **audit-verify**：全 scripts 重跑 + 數字/引用一致性 |

## 重跑指令

```bash
cd /home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o12_he3_primordial
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/01_resolution_analysis.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/02_verifier.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/03_doc_crosscheck.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/04_downstream_recompute.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/05_audit_verify.py
```

## 依賴

- 上游：`main_problems/p1_bbn/06_complete_record.md`（D/H、Y_p、η_B；更正註 R2）、
  `main_problems/p1_bbn/11_o163_handoff_absorption.md` §4.2（計數制正典 D/H = 2.456846e−5）、
  `open_problems_fresh/o13_np_ratio_mechanism/03_complete_closure.md`（³He/D = φ⁻² 推導）
- 文獻：Cooke et al. 2022 (arXiv:2203.11256)、Johnson et al. 2025 (arXiv:2510.08689)、
  Balser & Bania 2018 (arXiv:1810.09422)、Bania & Balser 2020 (arXiv:2012.11707)、Balser et al. 2006 (arXiv:astro-ph/0511504)
- 下游：無（本主題無下游 O 依賴）

## 殘留問題

1. 🔴 ³He/⁴He 名義張力 7.6σ（組合誤差法 3.90σ）— 需計入系統誤差或等更精確 ³He/⁴He 量度
2. 🟡 ³He 直接 primordial 量度唔存在（DLA ³He 無成功案例）— 需 ngVLA 2030s / JWST
3. 🟡 分辨需 <4.88% 誤差（現 16.5–25.5%）— 需 ~4 個新量度達 30%（Johnson 2025）
