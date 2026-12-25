# O6 — 對徑點檢驗 — 節點 57 冷色但正溫度矛盾

## 狀態: 🟢 已閉合 — 已解釋 (scripts 01-15; 06 23/23 · 07 77/77 · 08 97/97 · 09 19/19 · 10 audit-verify 50/50 · 殘留 #2 閉)

**核心矛盾**: 節點 57 (對徑點, hop=8, 冷色著色) 溫度 = +8.21 μK (冷色但正溫)

**解釋**: 冷色 = BFS parity (hop 偶數), 唔係溫度預測器; 小尺度 0.5-2° 節點 57 係負溫 (-5.8 到 -36.4 μK); 大尺度 +8.21 μK 反映 CMB 大尺度背景 (對徑區 10° mean=+12.99 μK); A₅ 冇反演, 對徑點係圖自同構產物, 唔係「第二個冷斑」。

## 檔案

| 檔案 | 內容 |
|:-----|:-----|
| 01_problem_record.md | 問題記錄 (✅ 已更新) |
| 02_results.md | 結果摘要 |
| 03_derivation.md | 完整推導過程 (問題→假說→測試→數據→判讀→結論) |
| README.md | 本文檔 |
| SESSION_START.md | Session 啟動文件 |
| `scripts/01_antipode_region.py` | 節點 57 5° 區域掃描 |
| `scripts/02_neighbors.py` | 4 個圖鄰居溫度分析 |
| `scripts/03_sign_analysis.py` | 冷色/熱色 vs 溫度符號 |
| `scripts/04_scale_test.py` | 平滑尺度效應測試 |
| `scripts/05_theory_check.py` | 理論檢驗: 對徑對/相位模型 |
| `scripts/06_verify.py` | 雙重驗證 (23/23) |
| `scripts/07_hallucination_check.py` | 獨立幻覺檢查 (77/77) |
| `scripts/08_audit_independent.py` | 獨立審計 (97/97) |
| `scripts/09_p4_handoff_verify.py` | P4 入站重驗 (19/19) |
| `scripts/10_audit_verify.py` | 全鏈 audit-verify (50/50) |
| `scripts/11_regen_4p17_cache.py` | 4.17° pipeline 再生 script |
| `scripts/12_residual_signflip.py` | 殘留 #2 符號翻轉機制 (s*=2.64°) |
| `scripts/13_residual_phase_test.py` | 殘留 #1 相位檢定 (perm p/功率) |
| `scripts/14_new1_scalepairs.py` | NEW-1 覆核 (7 尺度對 max-stat) |
| `scripts/15_phase_smallscale.py` | 殘留 #1 小尺度延伸 (0.1–0.4°) |
| `04_residual_20261225.md` | 殘留攻堅報告 (2026-12-25) |
| `05_new1_robustness_20261226.md` | NEW-1 穩健性覆核 (2026-12-26) |
| `06_phase_smallscale_20261226.md` | 殘留 #1 小尺度延伸 (2026-12-26) |
| `REGISTER_INBOUND_20261225.md` | P4 入站裁定 (2026-12-25) |
| `PATH_HYGIENE_HANDOFF_20261225.md` | 路徑衛生幽靈交接處理 (2026-12-25) |
| `data/antipode_region.txt` | 區域掃描結果 |
| `data/antipode_neighbors.txt` | 鄰居分析結果 |
| `data/sign_analysis.txt` | 符號分佈結果 |
| `data/scale_test.txt` | 尺度效應結果 |
| `data/theory_check.txt` | 理論檢驗結果 |
| `data/s06_rerun_20261225.txt` | 06 重跑 (23/23) |
| `data/s07_rerun_20261225.txt` | 07 重跑 (77/77) |
| `data/s08_audit_run_20260911.txt` | 08 首跑 (97/97) |
| `data/s08_audit_rerun_20261225.txt` | 08 重跑 (97/97) |
| `data/s09_p4_handoff_verify_20261225.txt` | 09 輸出 (19/19) |
| `data/s10_rerun_determinism_20261225.txt` | 01-05 重跑 byte-identical 記錄 |
| `data/s10_audit_verify_20261225.txt` | 10 audit-verify 執行記錄 |
| `data/s10_doc_ref_scan_20261225.txt` | 文檔引用掃描 (0 本地斷鏈) |
| `data/s11_regen_check_20261225.txt` | 11 regen --check 記錄 (allclose=True) |
| `data/s12_signflip_20261225.txt` | 12 符文翻轉機制輸出 |
| `data/s13_phase_test_20261225.txt` | 13 相位檢定輸出 |
| `data/s14_new1_scalepairs_20261226.txt` | 14 NEW-1 尺度對覆核輸出 |
| `data/s15_smallscale_20261226.txt` | 15 小尺度色–T 相關輸出 |

## 關鍵數字 (77/77 · 97/97 · 19/19 · audit-verify 50/50)

- 節點 57: T=+8.21 μK (4.17°), hop=8, 冷色, b=52.71°
- 5° 區域: mean=+0.20 μK, z=-0.01σ (完全普通)
- 符號翻轉: 0.5-2° 負, 3-10° 正 (小尺度同冷色一致)
- 匹配率: 61.7% (37/60), Fisher p=0.12
- 對徑對: 30 對, 11/30 同號, |ΔT| mean=56.0 μK (z=+1.31σ vs 隨機)
- 77/77 驗證通過 ✅ (06 23/23 · 08 97/97 獨立審計 · 09 19/19 入站重驗 · 10 audit-verify 50/50)

## 相關

- O22: 對徑對溫度相關性 (30 對數據已產生, 可繼續)
- O26: 節點 57 區域大尺度結構 (5° 分析已完成)