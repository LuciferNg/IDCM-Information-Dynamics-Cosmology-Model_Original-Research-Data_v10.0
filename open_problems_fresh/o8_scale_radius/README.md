# O8 — 尺度半徑之謎 — 節點影響範圍 vs 間距

## 狀態: 閉合 (2026-08-19)

**核心發現: 節點影響半徑 = 節點間距 / 2π = 約化波長 λ̸ = 4.1526°**

| 量 | 值 |
|:---|:---|
| 節點間距 a | 26.0913° (o1 群論閉合) |
| 影響半徑 r = a/2π | **4.1526°** |
| 冷斑 HWHM (去平滑) | **4.14 ± 0.13°** (方法帶 4.078–4.328°; 舊 0.01% 為最有利單一估計) |
| 冷斑 R8 (Vielva) | 4.17° (+0.4% 平滑) |
| 星系團真空 | 4.5-5.0° (1.08-1.20×) |
| ℓ = 180/r | 43.347 ≈ 44 = 2N_d (44 = 最近整數, 非精確) |
| **節點 53 (第二節點)** | +130 μK 熱斑, 4 尺度 3.9–4.0σ, 三圖 1.2%, HWHM **4.35–4.96°** |

**驗證 (五重)**: 7/7 (99) + 23/23 (FINAL_AUDIT) + 60/60 (DOC_AUDIT) + 16/16 (AUDIT_VERIFY 12-26)

## 檔案

- `01_problem_record.md` — 問題 + 狀態 (+ 推導時序索引)
- `02_results.md` — 完整閉合記錄
- `SESSION_START.md` — 啟動文件 (含 2026-10-02 審計節 已處理註)
- `final_result.md` — 極簡結論 (RESULT_TEMPLATE)
- `scripts/01-08` — 分析腳本
- `scripts/99_double_verification.py` — 雙重驗證 (7/7 PASS)
- `scripts/FINAL_AUDIT.py` — 最終核對 (23/23 PASS)
- `scripts/DOC_AUDIT.py` — 文檔完整性核對 (60/60 PASS)
- `scripts/AUDIT_VERIFY_20261226.py` — 第 5 重 audit-verify (16/16 PASS)
- `HANDOFF_ghost_path_20261226.md` — 幽靈交接處理記錄
- `data/o8_scale_closure.png` — 閉合圖

## 關鍵圖

![O8 閉合](data/o8_scale_closure.png)

---

*IDCM v10.0 · open_problems_fresh/o8_scale_radius*