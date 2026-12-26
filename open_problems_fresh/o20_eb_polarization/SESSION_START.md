# O20 新 Session 啟動文件 — E/B 極化峰

## 所需 Skills

1. `camb-cmb-verification` (核心)
2. `web-access-protocol` (輔助)

## 前置資料

```
T 峰公式: ℓ_m=44×(M−C(9−m,2))+((m−1)×9 mod 25)
T m=1-4: 220/537/810/1014 (0.00-0.49% ✅)
M=33, 44=2N_d
E 峰: 同 T 峰有相位偏移 (ΛCDM: E 領先 T ~π/2)
B lensing: ℓ≈1000
```

## 啟動 Prompt

```
開 O20 極化峰專案: /home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization/

任務: 推導 E/B 極化峰位置結構公式

背景: T 峰公式已閉合 (m=1-4)。極化峰 (E, B) 未推導。
ΛCDM: E 峰同 T 峰有相位偏移 (聲波速度差)

步驟:
1. E 峰位: Planck PR4 E-mode 譜 → 峰位置
2. TE 相位: T-E 峰位 offset (=結構常數?)
3. B lensing: 透鏡 B 峰 (ℓ≈1000) vs 公式預測
4. 結構: 極化峰 = 溫度峰 + 偏移量 (偏移 = ?)

載入 skills: camb-cmb-verification, web-access-protocol
數據: Planck PR4 (pla.esac.esa.int) 或 CAMB E-mode 模擬
誠實: 如果 E 峰冇簡單結構公式 → 🟡
最後: 雙重驗證 + 更新 01_problem_record + README
```

## 常見坑

1. Planck PR4 極化數據未完全公開 — 可能要 CAMB 模擬
2. E 峰比 T 峰更闊 (damping tail) — 峰檢測更難
3. B lensing 好弱 — 峰位誤差大
4. 相位偏移 (TE offset) 可能係結構常數 — 但有冇 φ 公式?

---

## 審計節處理狀況

> append 2026-12-26（原文以上**一字不改**，append-only）。本節只記錄審計輪處置，**非新推導**。

### 本節性質

- 審計輪（2026-12-26）：補齊推導文檔層、修偵測器缺陷、建立 canon 檔、register 入站掃描、四件套同步。
- 判詞：EE 🟢 不變（7/7 零殘差）· TE 🟡 不變 · B lensing 🔴 不變 ⟹ **零判詞改動**；本輪只改**偵測器實作**與**文檔層**。
- 詳情：`AUDIT_VERIFY_20261226.md`（審計）／`REGISTER_INBOUND_20261226.md`（入站裁定）／`08_independent_verification_record.md`（三層核與快照語義）。

### 幽靈 handoff 掃描（正向證據四件）

| 證據 | 實測 |
|:--|:--|
| 檔 mtime | 本檔 = 2026-10-15 23:34:44（早於本輪 2026-12-26）⟹ 無他人近日 append |
| 塊標題 | 只有 `所需 Skills`／`前置資料`／`啟動 Prompt`／`常見坑` ＋ 本節 |
| register | `target_pid == O20` 未回應事件 = **0**（入站 0、出向 0）|
| 關鍵詞 | `移交|handoff|處置|待處理|待辦|TODO` = **0 命中**（append 前段）|

**判定：幽靈 handoff = 0 條。**

### 本輪對本檔之唯一改動

append 本節。`啟動 Prompt` 內之路徑已於 2026-08-20 更新為現址（repo 搬遷後之機械修正，非內容改動）。