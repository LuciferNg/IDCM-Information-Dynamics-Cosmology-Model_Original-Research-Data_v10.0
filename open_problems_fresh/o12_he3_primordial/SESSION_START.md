# O12 新 Session 啟動文件 — ³He/H primordial

## 所需 Skills

1. `web-access-protocol` (核心, 下載文獻)
2. `grounded-citations` (輔助, 引用驗證)

## 前置資料

```
IDCM: ³He/H = D/H × φ⁻² = 9.76e-6
ΛCDM: ~1.04e-5
觀測上限: ~1.1e-5
D/H = 2.555e-5 (已閉合)
```

## 啟動 Prompt

```
開 O12 ³He/H 專案: /home/wsl/Projects/IDCM/IDCM-v10.0/open_problems_fresh/o12_he3_primordial/

任務: 確定 2026 年 ³He/H primordial 最好觀測約束, 分辨 IDCM vs ΛCDM

背景: IDCM 9.76e-6 vs ΛCDM 1.04e-5 — 分辨力喺誤差內?

步驟:
1. 文獻搜索: ³He/H 觀測 (DLA, HII, PNe)
2. 最新上限/測量 + 誤差
3. 分辨力: IDCM 定 ΛCDM 被支持?
4. 結論 + 建議未來量度

載入 skills: web-access-protocol, grounded-citations
下載: arXiv + 期刊 (anti-bot chain)
誠實: 如果觀測分辨唔到 → 🟡 記錄
最後: 更新 01_problem_record + README
```

## 常見坑

1. ³He/H 觀測極難 — 大部分係上限, 唔係測量
2. PNe 方法 (Bania et al.) 係銀河系內 — 唔係 primordial
3. DLA ³He 好罕見 — 樣本極少
4. 分辨力可能唔夠 (9.76e-6 vs 1.04e-5 = 6% 差, 誤差 >10%)

---

## 狀態更新 (2026-12-26, append-only)

**本 session 完成事項：**
1. **上游更正傳播**：p1_bbn 更正註 R2 (2026-10-09) / 11_o163 §4.2 (2026-11-04) 把 D/H 改為 **2.456846×10⁻⁵**
   （η_B 傳播）⟹ ³He/H_IDCM 由 9.76e−6 重算為 **9.384e−6**。新 script `scripts/04_downstream_recompute.py`。
   下游數字（σ、³He/⁴He、模型差距）全部重算，見 `02_results.md` §上游更正傳播。
2. **audit-verify**：`scripts/05_audit_verify.py` — 5 支 scripts 全部重跑 + 文檔數字/引用一致性檢查。
3. **四件套補齊**：`README.md` 新建（原本缺失）；`01_problem_record.md` / `final_result.md` / `SESSION_START.md` 同步最新狀態。
4. **register**：入站 0 / 發還 0 / ghost handoff 0（掃描 SESSION_START + 01_problem_record 關鍵詞 0 命中）。
5. **判詞不變**：🟡 分辨唔到 IDCM (9.384e−6) vs ΛCDM (1.04e−5)；Cooke 2022 limit (1.09±0.18)e−5，兩者 1σ 內。

**現行關鍵數字**：IDCM ³He/H = 9.384e−6 ｜ ΛCDM 1.04e−5 ｜ 模型差距 9.77% ｜
需要 <4.88% 誤差先 2σ 分辨 ｜ IDCM vs Cooke 0.84σ ｜ vs S209 0.58σ ｜ ³He/⁴He_IDCM 1.1285e−4 ｜
³He/⁴He vs SM 名義 7.6σ（組合誤差 3.90σ）。
