# O15 推導 06 — ³He/H = φ⁻² × D/H 及其對 ⁷Li 之獨立性

> **座標**：`open_problems_fresh/o15_li7_linearity/scripts/04_he3_stability.py` ·
> `logs/04_he3_stability.log` · **判詞：🟢 公式獨立；🟡 觀測側只係「Cooke 2022 上限 1σ 內一致」** · 最後同步 2026-12-26
>
> ⚠️ **本檔同時更正一個上游已判死嘅循環引用**（原 `scripts/04` L23 之 `He3_H_obs = 9.76e-6 # Cooke 2022`）：
> 9.76e-6 = φ⁻² × 2.555e-5 = **IDCM 自己舊預測**，唔係 Cooke 量度。詳見 §四。

---

## 一、問題

兩問：
1. ³He/H 有冇獨立結構預測（唔靠 ⁷Li 嘅 ε 尺度）？
2. 若未來 ³He/H 觀測更新，會否污染 ⁷Li 閉合？

## 二、前設

| 量 | 值 | 來源 |
|:--|:--|:--|
| φ⁻² | 0.3819660112501051 | φ 代數 |
| D/H 預測（現行） | 2.456846×10⁻⁵ | D/H = 2.53e-5 × (η_B/6.1e-10)^(−φ)（`scripts/08`） |
| D/H 觀測 | 2.527×10⁻⁵ | Cooke+2018 DLA 加權平均 |
| (³He/H)_p 觀測**上限** | < (1.09 ± 0.18)×10⁻⁵ | Cooke+2022, ApJ 932:60 |

## 三、推導

### 3.1 ³He 用 φ-powers 而非 ε-scale（結構理由）

```
³He 合成：D + p → ³He   （單步強核反應）
  ⟹ 「兩步」= MERA 樹兩層，每層成本 φ⁻¹  ⟹ 係數 = φ⁻²
⁷Li 合成：兩步涉 W-field 投影，每次成本 ε  ⟹ 係數 = 2ε(1−ε)
兩者用**唔同結構常數**（φ-powers vs ε-scale）⟹ 公式互相獨立
```

```
³He/H = φ⁻² × D/H = 0.3819660112501051 × 2.456846e-5 = 9.384318×10⁻⁶   （現行）
```

### 3.2 獨立性論證

⁷Li 公式 = η_B × 2ε × (1−ε)，其參數只有 {η_B, ε}；³He/H 唔出現在公式內（³He 只係**原料**，唔係參數）。
⟹ ³He/H 之觀測更新**唔直接**改 ⁷Li 閉合。

### 3.3 敏感度掃描（若 ³He/H 偏離）

| ³He/H 變化 | 新值 | 對 ⁷Li 直接影響 |
|:--|:--|:--|
| −30% | 6.83e-6 | 無（³He 用 φ⁻²） |
| −10% | 8.78e-6 | 無 |
| −5% | 9.27e-6 | 無 |
| ±3% | 9.47e-6／1.005e-5 | 無 |
| +10% | 1.07e-5 | 無 |
| +30% | 1.27e-5 | 無 |

只有 > 30% 偏離才需**間接**重評 ³He(α,γ)⁷Be 管道效率（預期 2ε 變動 < 1%）。

## 四、🔴 觀測引用更正（循環引用，2026-10-09 上游 R2 判死）

```
舊表述（scripts/04 L23 ＋ 記錄 §所有計算結果 表）：
  ³He/H_obs = 9.76e-6 (Cooke 2022)，IDCM 9.6523e-6 → 偏差 1.10% ✅
問題：
  9.76e-6 ≈ φ⁻² × 2.555e-5 = IDCM 自己用舊 D/H 嘅**預測值**（圓整）
  ⟹ 自己對自己 ⟹ 循環引用（互證三級之 ③ 恆等還原，0 bit）
Cooke 2022 (ApJ 932:60) 真實結果：
  (³He/⁴He)_p = (1.043 ± 0.089)×10⁻⁴ → (³He/H)_p < (1.09 ± 0.18)×10⁻⁵
  係**經驗上限**，唔係測量值（PDG 2022: ³He 係所有輕核素中觀測最差者）
現行判定：
  IDCM ³He/H = 9.384318×10⁻⁶ 落喺上限 1σ 範圍 [9.10e-6, 1.27e-5] 內
  （+3.12% vs lower edge）⟹ 🟡 一致性（唔可以寫「閉合 0.01%/1.10%」）
```

## 五、數值（現行 canon）

| 量 | 現行值 | 舊值 🔴 已作廢 |
|:--|:--|:--|
| ³He/H IDCM | **9.384318×10⁻⁶** | 9.6523×10⁻⁶（用舊 η_B/D/H） |
| 對照 | Cooke 2022 **上限** (1.09±0.18)e-5，1σ 內一致 | 「9.76e-6 (Cooke 2022) 1.10%」= 循環引用 |
| ³He/D | φ⁻² = 0.3819660112501051 | 同（結構） |

## 六、驗證

- 腳本 `scripts/04_he3_stability.py` → exit 0（歷史快照；其 `He3_H_obs` 標籤已由 §四 更正）。
- 現行值由 `scripts/08_o5_3_upstream_recompute.py` 以 mpmath 50 dps 重算：
  `D/H = 2.456846347e-5 → ³He/H = 9.384317996e-6`；對 P1 自報值相對差 4.67e-10（<1e-6）。
- `scripts/09_audit_verify.py` B5 檢查：現行 ³He token 入四件套 ＋ 與重算值 <1e-4 一致 → PASS。
- 重跑決定性：`logs/` vs `logs/_determ/` byte-identical。

## 七、判詞與殘留

| 項 | 判 |
|:--|:--|
| ³He/H 公式獨立於 ⁷Li | 🟢 結構 |
| ³He/H 觀測對照 | 🟡 只係上限 1σ 內（無直接 primordial 量度） |
| 舊「0.01%／1.10% 閉合 vs Cooke 2022」 | 🔴 循環引用，已作廢 |
| > 30% ³He 偏離之 2ε 重評 | 🟡 未做（無數據支持） |

## 八、檔案索引

- 腳本：`open_problems_fresh/o15_li7_linearity/scripts/04_he3_stability.py`
- 現行重算：`open_problems_fresh/o15_li7_linearity/scripts/08_o5_3_upstream_recompute.py`
- log：`open_problems_fresh/o15_li7_linearity/logs/04_he3_stability.log` ·
  `open_problems_fresh/o15_li7_linearity/logs/08_o5_3_upstream_recompute.log`
- 記錄本體：`open_problems_fresh/o15_li7_linearity/01_problem_record.md` §推導 5／§六 6.3
- 上游判死來源：`main_problems/p1_bbn/10_residual_resolution.md` §R2