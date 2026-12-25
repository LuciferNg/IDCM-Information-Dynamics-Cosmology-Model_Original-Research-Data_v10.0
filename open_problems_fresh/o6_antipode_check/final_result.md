# O6 — 節點 57 對徑點檢驗 (對徑點「冷色但正溫」矛盾)

## 狀態: 🟢 已閉合

推導閉合 2026-08-17 (scripts 01-07: 23/23 + 77/77); 審計輪 2026-09-11 (08: 97/97); 入站/路徑衛生 2026-12-25 (09: 19/19); audit-verify 2026-12-25 (10: 50/50)。

## 結論

節點 57 (對徑點, hop=8, 冷色) 喺 4.17° 平滑係 **+8.21 μK** (正溫) —「冷色但正溫」矛盾已 **4 層解釋**:

1. **冷色 = BFS parity, 唔係溫度預測器** — hop 偶數=冷色, 同溫度符號只有 61.7% 匹配 (Fisher p=0.12)。
2. **小尺度節點 57 其實係冷嘅** — 0.5-2° 平滑全負溫 (-5.8 到 -36.4 μK); 矛盾只喺 ≥3° 尺度出現, 係尺度依賴假象。
3. **大尺度 +8.21 μK 反映 CMB 大尺度背景** — 10° 區域 mean=+12.99 μK; 節點 57 係微熱背景入面嘅相對冷點 (低 4.78 μK)。
4. **A₅ 冇反演** — 對徑角 174.66° ≠ 180°; 對徑點係圖自同構產物 (anchor 0↔57 著色 60/60 一致), 唔係「第二個冷斑」。

## 關鍵量

- 節點 57: T=**+8.21 μK** @4.17°, hop=8, 冷色, b=+52.71°; 節點 0 (冷斑): -134.19 μK, b=-57.00°
- 5° 區域: mean=**+0.20 μK**, z=-0.01σ — 完全普通, 冇熱斑結構
- 符號翻轉: 0.5-2° 負 (-5.76/-36.37/-15.37), 3-10° 正 (+4.78/+8.21/+6.19/+2.60/+5.46)
- 匹配率: **61.7% (37/60)**, 跨尺度 58.3-63.3%
- Fisher exact: p=**0.1205**, OR=2.591; 色-T 相關 r=-0.18 到 -0.27 (全尺度弱負)
- 對徑對: 30 對全同色, hop 和=8 (圖自同構強制); 同號 11/30; |ΔT| mean=**56.0 μK** (z=+1.31σ vs 隨機 50.0±4.6) — 同普通對無分別
- 對徑角: **174.66°** (180°−174.66°=5.34° 差, A₅ 冇反演)

## 驗證

- `scripts/06_verify.py`: **23/23 PASS** (原輪)
- `scripts/07_hallucination_check.py`: **77/77 PASS** (原輪)
- ★ `scripts/08_audit_independent.py`: **97/97 PASS** (2026-09-11 審計輪 — 完全獨立: 唔 import 原 scripts, 唔讀 O6 data/*.txt, 由原始來源重算 A-I 九節)
  - 地圖源: `o5_catalog_compare/data/smooth_cache` (同源代理, 節點值 vs 聲稱值 ≤0.01 μK)
  - ★ J 節 pipeline 再生證: 由 `o26_node57_region/data/smica_iqu_2048.fits` (2GB 原圖, std=108.37 μK) 重建 4.17° 平滑 → std 44.27 μK, 節點 0/57 值完全重現 (-134.19/+8.21) — 全鏈由原始數據到文檔數字閉合
  - 唯一發現 (標籤問題, 非算術錯誤): 02/03 文檔將 **-1.37σ** 掛喺「同號 11/30」, 實為「和 std」隨機對照嘅 z (F9b); 同號率二項 z=**-1.461σ** (F10)。結論不變。
- `scripts/09_p4_handoff_verify.py`: **19/19 PASS** (2026-12-25 P4 入站重驗: 174.659949°/174.659897°, 120 邊 deg4, F=62, χ=2, 30 對同色 hop 和=8)
- `scripts/10_audit_verify.py`: **50/50 PASS** (2026-12-25 audit-verify — 全鏈重跑 01-05 byte-identical; 06 23/23; 07 77/77; 08 97/97; 09 19/19; anchor 0↔57 著色 60/60; 路徑衛生 ghost 0)
- `scripts/11_regen_4p17_cache.py`: 4.17° pipeline 再生 script (o26 2GB raw → smooth → `data/audit_cache/SMICA_4.17_regen.fits`)
- 入站裁定: `REGISTER_INBOUND_20261225.md`; 路徑衛生幽靈交接: `PATH_HYGIENE_HANDOFF_20261225.md`
- 跨主題: O4 README L70 誤標 O6 = 阻挫邊分佈 → 已 register `handoff --receipt` 提醒 O4 (不代改其檔)
- `scripts/12_residual_signflip.py` → `data/s12_signflip_20261225.txt`: 殘留 #2 閉 — 細掃 s*=2.64°, 條件虛無 P(T3>0|T2=−15.37±1)=11.2% (z=+1.70); 60 節點 flip 9/60 vs 4.40 條件期望 (z=+2.28, 新弱 hint)
- `scripts/13_residual_phase_test.py` → `data/s13_phase_test_20261225.txt`: 殘留 #1 統計 — 8 尺度 perm p 0.035–0.171, 組合 p=0.045; 5σ 需 n≈317–422
- `scripts/14_new1_scalepairs.py` → `data/s14_new1_scalepairs_20261226.txt`: NEW-1 覆核 — 7 對 max z=+2.55, max-stat p=0.0666, Bonferroni 0.113 → 收回 ⚪
- `scripts/15_phase_smallscale.py` → `data/s15_smallscale_20261226.txt`: 殘留 #1 小尺度 — 0.1–0.4° r −0.244..−0.239 無轉強; bootstrap CI 2° [−0.483,−0.036] P=0.013 → 維持 🟡

## 開放項目 (🟡)

- **O22** (狀態: open): 對徑對溫度相關性 — 其記錄已 H1 接受 (ρ=−0.3001, p=0.1071), 交由 O22 處置
- **O26** (狀態: open): 節點 57 區域大尺度結構 — 交由其記錄處置
- ~~符號翻轉物理機制 (2°→3° 之間點解翻轉)~~ ✅ 2026-12-25 閉 (普通尺度交叉; `04_residual_20261225.md` §一)
- 「冷色 = 干涉相位」理論: 🟡 未證 (弱相關 ~2σ; 5σ 需 n≈317–422; 小尺度 0.1–0.4° 無轉強) — `04_residual_20261225.md` §二, `06_phase_smallscale_20261226.md`
- ~~NEW-1 (60 節點 2°→3° sign-flip 9/60)~~ ⚪ 2026-12-26 收回 — max-stat p=0.0666, Bonferroni 0.113 (`05_new1_robustness_20261226.md`)
- 重跑 01-07 需 `data/audit_cache/cache_o3/` (symlink o5 smooth_cache; 原 /tmp/cache_o3 已被 WSL 重啟清)

## 依賴

O3 (著色=parity, 節點溫度, ΔE=0 群) → O6 → O22 / O26
