# O6: 節點 57 對徑點檢驗 — 已完成 ✅

## 狀態: 🟢 已閉合 — 矛盾已解釋 (scripts 01-15 + AUDIT 97/97 · AV 50/50; docs 01-06)

> 日期: 2026-08-16 (註冊) · 2026-08-17 (推導閉合) · 2026-09-11 (審計輪 97/97) · 2026-12-25 (register 入站 · 路徑衛生移交 · audit-verify · 殘留攻堅) · 2026-12-26 (NEW-1 覆核 · 小尺度延伸)

## 核心矛盾

**節點 57 (對徑點, 冷色著色) +8.21 μK 正溫度 — 已解釋**

### 解釋 (4 層次)

1. **冷色 = BFS parity (hop 偶數), 唔係溫度預測器** — 61.7% 匹配率, r=-0.24
2. **小尺度節點 57 其實係冷嘅** — 0.5-2° 全部負溫 (-5.8 到 -36.4 μK)
3. **大尺度 +8.21 μK 反映 CMB 大尺度背景** — 對徑區 10° 區域 mean=+12.99 μK
4. **A₅ 冇反演** — 對徑角 174.66°, 對徑點唔係「反向冷斑」

## 關鍵發現

| 發現 | 值 | 結論 |
|:-----|:---|:-----|
| 節點 57 5° 區域 mean | +0.20 μK, z=-0.01σ | 完全普通 |
| 節點 57 符號翻轉 | 0.5-2° 負, 3-10° 正 | 小尺度同冷色一致 |
| 匹配率 | 61.7% (跨尺度 58-63%) | 穩定但弱相關 |
| 對徑對同號 | 11/30 (反相關傾向) | 對徑冇強制溫度關聯 |
| 對徑對 ΔT | 56.0 μK, z=+1.31σ | 同隨機對無分別 |

## 已完成分析

- [x] 01_antipode_region.py — 節點 57 5° 區域掃描 (普通區域, 冇熱斑)
- [x] 02_neighbors.py — 4 個鄰居全部 hop=7 熱色, mean=+23.71 μK
- [x] 03_sign_analysis.py — 冷色 30 vs 熱色 30 符號分佈 (Fisher p=0.12)
- [x] 04_scale_test.py — 節點 57 符號翻轉 (0.5-2° 負, 3-10° 正)
- [x] 05_theory_check.py — 理論檢驗: 對徑對|ΔT|同隨機無分別
- [x] 06_verify.py — 23/23 通過 ✅

## 剩餘開放問題 (🟡)

1. **O22**: 對徑對溫度相關性 (30 對已有數據, 可正式分析)
2. **O26**: 節點 57 區域大尺度結構 (5° 已完成, 可合併)

## 結論

**「節點 57 冷色但正溫度」矛盾已完全解釋**: 冷色 = BFS 圖論 parity, 唔係溫度預測器; 小尺度上節點 57 係負溫; 大尺度 +8.21 μK 反映 CMB 大尺度背景; 對徑點冇特殊物理。A₅ 冇反演, 對徑點係圖自同構產物, 唔係「第二個冷斑」。

---

## 八、推導時序索引 (2026-09-11 審計輪附加)

| T | 步驟 (真實順序) | 產物 | 時間 (mtime) | 狀態 |
|:--:|:-----|:-----|:-----|:-----:|
| T1 | 開項 — 問題註冊 + Session 啟動 | `01_problem_record.md` 初版, `SESSION_START.md` | 08-16 20:57 | ✅ |
| T2 | 節點 57 區域掃描 script | `scripts/01_antipode_region.py` → `data/antipode_region.txt` | 08-17 16:50 → 16:53 | ✅ |
| T3 | 圖鄰居分析 script | `scripts/02_neighbors.py` → `data/antipode_neighbors.txt` | 08-17 16:48 → 16:54 | ✅ |
| T4 | 符號分佈 script | `scripts/03_sign_analysis.py` → `data/sign_analysis.txt` | 08-17 16:58 → 16:59 | ✅ |
| T5 | 平滑尺度測試 script | `scripts/04_scale_test.py` → `data/scale_test.txt` | 08-17 16:49 → 16:59 | ✅ |
| T6 | 理論檢驗 script | `scripts/05_theory_check.py` → `data/theory_check.txt` | 08-17 16:50 → 16:59 | ✅ |
| T7 | 雙重驗證 script | `scripts/06_verify.py` (23/23) | 08-17 17:00 | ✅ |
| T8 | 幻覺檢查 script | `scripts/07_hallucination_check.py` (77/77) | 08-17 17:14 | ✅ |
| T9 | 記錄文檔更新 | `01_problem_record.md` (狀態/發現) | 08-17 17:02 | ✅ |
| T10 | 結果 + 推導文檔 | `02_results.md`, `03_derivation.md` | 08-17 17:13 | ✅ |
| T11 | 專案摘要 | `README.md` | 08-17 17:14 | ✅ |
| T12 | ★審計輪: 獨立核對 script | `scripts/08_audit_independent.py` (97/97 PASS) | 2026-09-11 09:46 | ✅ |
| T13 | 審計輪: pipeline 再生證 | `data/audit_cache/SMICA_4.17_regen.fits` (由 o26 2GB 原圖重建) | 2026-09-11 09:44 | ✅ |
| T14 | 審計輪: 執行記錄 | `data/s08_audit_run_20260911.txt` | 2026-09-11 09:47 | ✅ |
| T15 | 審計輪: 時序索引 + final_result | 本節 §八 + `final_result.md` | 2026-09-11 | ✅ |

### 時序完整性規則

1. **推導順序**: scripts → data → docs → audit。docs 不得早於其 script 結果。
2. **SESSION_START.md 係開項快照** (08-16 20:57), 永不修改。
3. **舊文檔 (01-03, README) 保留 08-17 原貌**: 審計輪只允許 ⚠️ 註記 (O147 模式), 禁止改寫歷史數值。
4. **新推導/新發現一律入新檔**: `scripts/08_*`, `final_result.md`, 唔可以回填舊文檔 (禁止誇文檔以新推導污染舊記錄)。

### ⚠️ 審計發現 (2026-09-11, 唯一項 — 標籤問題, 非算術錯誤)

- **z=-1.37σ 標籤歸屬**: `02_results.md`「對徑對同號 11/30 ... z=-1.37σ」及 `03_derivation.md` §6 item 3「11/30 ... (z=-1.37σ)」將 **-1.37σ** 掛喺同號率。實情: **-1.37σ 係「和 std」隨機對照嘅 z** (`scripts/05_theory_check.py`); 同號率 11/30 嘅二項 z = **-1.461σ**。
- 結論不變: 兩者皆 |z|<2σ, 唔顯著, 傾向反相關 — 原判讀完全成立。
- 詳見 `scripts/08_audit_independent.py` F 節 (F9b: 和std z=-1.37; F10: 同號二項 z=-1.461)。原數值保留做時序歷史。

---

## 九、Register 入站裁定 (P4, 2026-12-25 處理)

- 入向 2 條（`target_pid == O6`，均 `handed_off`，來源 P4）：
  - #1 2026-11-05T00:39:02 — 「O6 前提消失」（a5_nodes 非真 A5 orbit / 對徑不存在）
  - #2 2026-11-05T02:06:13 — **P4 更正，撤回 #1**：a5_nodes = Rhombicosidodecahedron = IDCM 原選圖；RID 最大角距 174.659949°、node0↔57 = 174.659897° ⟹ 對徑結論仍成立
- 裁定：**#1 `closed-superseded`（被同源 #2 撤回；P4 docs/27 已標作廢）；#2 接受**。O6 依賴面 = a5_nodes 60 點座標 + 圖拓撲（RID），前提不變，四層解釋結論不變。
- 獨立重驗（2026-12-25）：`scripts/09_p4_handoff_verify.py` **19/19 PASS** → `data/s09_p4_handoff_verify_20261225.txt`
  （max 174.659949° / node0↔57 174.659897° / 30 對 >170° / 120 邊 deg4 / F=62 {3:20,4:30,5:12} χ=2 / hop[57]=8 color=1 / 同色 30/30 hop和8 30/30）
- 回執：2 × `handoff --receipt` 至 P4（`kind=handoff_receipt`，不計 P4 待承接）＋ 1 條自身 note；`status --pid O6` 待承接 **2 → 0**。
- 裁定全文：`REGISTER_INBOUND_20261225.md`。

---

## 十、2026-12-25 收束輪 (register 入站 · 路徑衛生幽靈交接 · audit-verify)

- **register 入站**: P4 兩條 (11-05) 已回執 (`handoff_receipt` ×2 + note) — 見 §九 / `REGISTER_INBOUND_20261225.md`; `status --pid O6` 待承接 **0**。
- **路徑衛生幽靈交接** (SESSION_START 2026-10-02 審計節, 17 ghost-tree call site): 已接納/已處理 — 見 `PATH_HYGIENE_HANDOFF_20261225.md`; ghost path 0 命中。
- **audit-verify (全鏈)** — `scripts/10_audit_verify.py` **50/50 PASS** → `data/s10_audit_verify_20261225.txt`
  - 重跑: 01-05 輸出 byte-identical (`data/s10_rerun_determinism_20261225.txt`); 06 23/23 (`data/s06_rerun_20261225.txt`); 07 77/77 (`data/s07_rerun_20261225.txt`); 08 97/97 (兩跑同); 09 19/19。
  - anchor 0↔57 著色 60/60 一致 (舊 inline; 今 C5 check)。
  - 需 /tmp/cache_o3 之原 01-07 重跑: 以 `data/audit_cache/cache_o3/` (symlink 到 o5 smooth_cache, 同源) 供給。
  - pipeline 再生 script 已補: `scripts/11_regen_4p17_cache.py` (`--check` → allclose=True, `data/s11_regen_check_20261225.txt`)。
- 四件套 (01_problem_record / SESSION_START / README / final_result) 同步至 2026-12-25。
- 跨主題: O4 README L70 寫「O6 (阻挫邊分佈) 待做」— 本 O 實為「節點 57 對徑點檢驗」; 已以 register `handoff --receipt` 提醒 O4 自行更正 (不代改其檔)。

---

## 十一、2026-12-25 殘留攻堅 (推殘留)

- 殘留 #2 (2°→3° 符號翻轉機制): **🟢 閉** — 普通平滑場尺度交叉; 細掃 s*=2.64°; 條件虛無 P(T3>0|T2=−15.37±1)=11.2%, z=+1.70。見 `04_residual_20261225.md` §一。
- 殘留 #1 (「冷色=干涉相位」): **🟡 未證** — 8 尺度 r −0.18..−0.28 (perm p 0.035–0.171), 組合 p=0.045; Fisher p=0.12, 二項 p=0.046; 5σ 需 n≈317–422 (現 n=60)。見 §二。
- 新弱 hint **NEW-1**: 60 節點 2°→3° sign-flip 9/60 vs 條件期望 4.40 (z=+2.28, p≈0.011) — 未達 5σ, 列新開放。
- scripts: `12_residual_signflip.py`, `13_residual_phase_test.py`; data: `s12_signflip_20261225.txt`, `s13_phase_test_20261225.txt`; 文檔 `04_residual_20261225.md`。

---

## 十二、2026-12-26 NEW-1 穩健性覆核

- 7 個相鄰尺度對條件虛無: 只有 2.0→3.0 顯著 (obs 9/60 vs cond E 4.40, z=**+2.55**, p_cond=0.0161); 其餘 z −1.58..+1.69。
- **max-stat null 校正 (20,000 draws): P(max z ≥ +2.55) = 0.0666**；Bonferroni ×7 = **0.113** → 校正後**不顯著**。
- 判: **NEW-1 收回 ⚪**（不合格列 signal）; 其餘殘留不變 (#2 🟢 閉; #1 🟡 未證; #3 留 O22)。
- scripts `14_new1_scalepairs.py`; data `s14_new1_scalepairs_20261226.txt`; 文檔 `05_new1_robustness_20261226.md`。
- 附: 殘留 #1 LOO — 剔節點0 後 r −0.154..−0.246 (2° p=0.064); 非單點支撐, 但更弱 → #1 判不變 🟡 未證。

---

## 十三、2026-12-26 殘留 #1 小尺度延伸

- 0.1–0.4° r = −0.244..−0.239 (perm p 0.052–0.062, sign-match 33–36/60) → **小尺度無轉強**, 與 0.5° 幾乎同值。
- 弱負相關跨 0.1–10° 平坦 (~−0.24)。
- bootstrap 95% CI: 2° [−0.483, −0.036] (P(r≥0)=0.013); 4.17° [−0.449, +0.004] (P=0.027) → 邊際 ~2.2σ。
- 判: **#1 維持 🟡 未證** (5σ 需 n≈317–422)。
- scripts `15_phase_smallscale.py`; data `s15_smallscale_20261226.txt`; 文檔 `06_phase_smallscale_20261226.md`。
- O22 記錄已自閉 (H1 接受, ρ=−0.3001, p=0.1071) → 殘留 #3 已由 O22 處置。