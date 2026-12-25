# O15 推導 03 — 替代驗證路徑與可證偽性分級

> **座標**：`open_problems_fresh/o15_li7_linearity/scripts/02_alternative_paths.py` ·
> `logs/02_alternative_paths.log` · **判詞：🟢 5 條替代路徑成立（3 條 🟢 + 2 條 🟡）** · 最後同步 2026-12-26
>
> 本檔記錄「既然直接斜率不可行（§推導 02），仲有咩路徑可驗 IDCM ⁷Li 預言」嘅推導鏈。

---

## 一、問題

直接測 α（η_B 指數）不可行 ⟹ 需列**不依賴 η_B 掃描**嘅替代檢驗路徑，並逐條分級（可證偽性）。

## 二、前設

| 量 | 值 | 來源 |
|:--|:--|:--|
| ⁷Li/H IDCM（現行） | 1.6229×10⁻¹⁰ | `scripts/08`（η_B = 6.2116238e-10） |
| ⁷Li/H SBBN | ≈5.24×10⁻¹⁰ @ η_B 6.1e-10 | Cyburt+2008 |
| ⁷Li/H 觀測 | 1.58×10⁻¹⁰（Spite plateau, A(Li)=2.20±0.06） | Sbordone+2010 |
| τ 公式 | τ = κ(1−ε)(1+ε²) | 本記錄 §推導 3（共享 (1−ε)） |

## 三、五條路徑（逐條推導與判定）

### 路徑 1 — ⁷Li 絕對值閉合 🟢（最強）

```
IDCM  : 1.6229e-10  vs  1.58e-10  →  +2.72%  = 0.14σ
SBBN  : 5.24e-10    vs  1.58e-10  →  3.1× 張力（40 年未解）
自由度：IDCM 0 個（η_B、2ε、1−ε 全部結構）；SBBN 至少 1 個（η_B 由 D/H 定）
```
（舊值 1.5839e-10 / 0.25% 用 η_B = 6.0622e-10，🔴 已作廢。）

### 路徑 2 — Spite plateau 平坦度 🟢

```
IDCM: ⁷Li 係 primordial ⟹ 平坦係結構必然（唔需要任何調節）
SBBN: 需「恆星精細耗盡」解釋 3.1× 下降 ⟹ 平坦係巧合，且耗盡機制無獨立證據
觀測: Sbordone+2010 A(Li) = 2.20 ± 0.06，[Fe/H] = −3 … −1.5 無 intrinsic scatter
      Gao+2020 (GALAH 100k 星) 覆核：plateau 平坦
```

### 路徑 3 — 跨公式共享 (1−ε) 🟢

```
τ   = κ (1−ε)(1+ε²)        → 0.19% 閉合
⁷Li = η_B × 2ε × (1−ε)     → +2.72% = 0.14σ
同一 (1−ε) = 0.8454915028125263 喺兩條獨立公式出現 ⟹ 跨公式共享結構常數，非新 fit 參數
```

### 路徑 4 — 天體物理一致性 🟡（部分）

```
SMC 星際 Li (Howk+2012): ⁷Li ~ BBN 預測量級 ⟹ 支持 primordial（單點）
矮星系極貧金屬星: 與 Spite plateau 一致
缺口: 高 z ⁷Li 直接量度近零（λ6708 線極弱）
```

### 路徑 5 — JWST 年齡測試 🟡（部分）

```
IDCM: ⁷Li primordial ⟹ 高 z 無年齡限制
SBBN: 若高 z 有老齡恆星 ⟹ 早期宇宙矛盾（另見 §推導 07 幾何鎖定）
缺口: 需 JWST/ELT 高 z 星系年齡＋金屬量聯合樣本
```

## 四、可證偽性三分級

| 級 | 內容 | 判 |
|:--|:--|:--|
| 🔴 不可直接證偽 | d log⁷Li/d log η_B = 1 vs 2.1–2.4 | η_B 全域常數，除非發現 local 變化 |
| 🟢 可間接證偽 | ⁷Li 絕對值 = 1.6229×10⁻¹⁰ | 未來高 z 量度偏離 > 3% ⟹ 2ε(1−ε) 失敗 |
| 🟡 可累積證偽 | plateau 平坦度 | 若見 intrinsic scatter／metallicity trend（WEAVE、4MOST）⟹ 失敗 |

## 五、驗證

- 腳本 `scripts/02_alternative_paths.py` → exit 0；`logs/02_alternative_paths.log`。
- 重跑決定性：與 `logs/_determ/02_alternative_paths.log` byte-identical。
- 路徑 1 數值由 `scripts/08` 獨立重算（上游 4/4 復現 <1e-6）；路徑 3 之 τ 閉合由上游 τ 公式（非本 O 推導）提供，本 O 只核 (1−ε) 同值。

## 六、判詞與殘留

| 項 | 判 |
|:--|:--|
| 絕對值閉合 | 🟢 一致（+2.72% = 0.14σ，非「0.25% 精確閉合」） |
| plateau 平坦 | 🟢 結構必然（IDCM 側） |
| 共享 (1−ε) | 🟢 跨公式 |
| SMC／高 z | 🟡 各只有單點／無量度 |
| 路徑 5 | 🟡 未有樣本（轉 §推導 07） |

## 七、檔案索引

- 腳本：`open_problems_fresh/o15_li7_linearity/scripts/02_alternative_paths.py`
- log：`open_problems_fresh/o15_li7_linearity/logs/02_alternative_paths.log`
- 上游重算：`open_problems_fresh/o15_li7_linearity/scripts/08_o5_3_upstream_recompute.py`
- 記錄本體：`open_problems_fresh/o15_li7_linearity/01_problem_record.md` §推導 2