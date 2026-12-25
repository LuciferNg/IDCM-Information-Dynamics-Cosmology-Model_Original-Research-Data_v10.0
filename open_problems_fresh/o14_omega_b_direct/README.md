# O14 — Ω_b 直接結構推導

## 狀態: 🟡 已撤回／上游取代 (2026-12-26)

> 原結論（φ-form 鏈）已**正式撤回** — 見 `docs/02_o169_ghost_handoff_2026-12-26.md`。
> 現行 v10.0 正典（O163/O214/O73 docs/16）：**Ω_b = 3/60 = 1/20 = 0.05**、Ω = (3:16:41)/60。

**核心發現（已撤回）:** ~~Ω_b = 2φ⁻¹/(5(φ⁴-1)) = 0.042229~~ — 被 Planck 同 h 無關比值排除
（Ω_c/Ω_b 17.58σ、Ω_b/Ω_m −14.47σ）。

## 檔案結構

```
o14_omega_b_direct/
├── SESSION_START.md                  # 啟動文件 (+ O169 修正點 幽靈 handoff + 處理狀況)
├── 01_problem_record.md              # 問題記錄 (+ §撤回及更正)
├── 03_omegab_direct_closure.md       # 完整推導記錄 (+ §撤回註)
├── final_result.md                   # 結論摘要 (RESULT_TEMPLATE 格式)
├── docs/
│   ├── 01_audit_verify_2026-12-26.md
│   └── 02_o169_ghost_handoff_2026-12-26.md
└── scripts/
    ├── 01_omegab_direct_derive.py    # 路徑探索 (舊 φ-form)
    ├── 02_omegab_closure_verify.py   # 閉合驗證 (舊)
    ├── 03_full_verify.py             # 全面核對 (37/37, 舊)
    ├── 04_independent_verify.py      # 獨立驗證 (needle 34/34)
    ├── 05_o169_handoff_reverify.py   # O169 重驗 + 現行值重算 (21/21)
    └── 06_audit_verify.py            # audit-verify 閘
```

## 關鍵推導（現行 v10.0 = O163/O214/O73）

```
Ω = (3:16:41)/60   (和 = 1 EXACT)
Ω_b = 3/60 = 1/20 = 0.05； Ω_m = 19/60； Ω_Λ = 41/60
Ω_DM/Ω_b = 16/3 = 5.3333；  Ω_b/Ω_m = 3/19 = 0.157895
Ω_b h² = 1/45 (h=2/3) / 0.0227186 (h=0.674071) vs Planck 0.02237 (+1.56%, 2.32σ)
η_B = 6.2116e-10
```

## 開放跟進

- 🔴 Ω_b = 3/60 之「3」能量本體未閉合（O163 docs/25/28：屬觀測輸入 η_B）
- 🟡 Ω_b = 3/60 對 Planck = +1.42% (2.33σ) — CMB-S4 判生死
- 🟡 Ω_b h² (h=0.674071) +1.56% (2.32σ)
- 撤回剩餘：無（φ-form 鏈全撤回；下游引用者已 handoff）
