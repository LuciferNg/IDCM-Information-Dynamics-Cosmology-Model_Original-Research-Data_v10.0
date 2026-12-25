# O12 — ³He/H primordial

## 狀態: 🟡 部分閉合（分辨唔到）

## 結論
2026 年止 ³He/H primordial 觀測分辨唔到 IDCM (9.76×10⁻⁶) vs ΛCDM (1.04×10⁻⁵) — 模型差距 6.16%, 觀測誤差 16.5-25.5% (Cooke 2022 empirical limit (1.09±0.18)×10⁻⁵ 係最強約束, 兩模型都喺 1σ 內)。

## 關鍵公式
- ³He/H_IDCM = D/H × φ⁻² = 2.555×10⁻⁵ × 0.381966 = 9.76×10⁻⁶
- (³He/H)_p ≤ (1.09±0.18)×10⁻⁵ (Cooke 2022 empirical limit)
- S209 ³He/H = (1.10±0.28)×10⁻⁵ (Balser & Bania 2018, 最接近 primordial)
- ³He/⁴He_IDCM = 1.174×10⁻⁴ vs SM (1.257±0.017)×10⁻⁴ → 名義 4.9σ, 組合誤差法 ~2.5σ

## 依賴
O12 → bbn (D/H, Y_p 已閉合) → O12

*驗證: scripts/01_resolution_analysis.py + 02_verifier.py (14/14) + 03_doc_crosscheck.py (23/23)*

---

### ⚠️ 上游更正 (2026-12-26, append-only)

上游 p1_bbn 更正註 R2 (2026-10-09) / 11_o163 §4.2 (2026-11-04) 把 D/H 改為 **2.456846×10⁻⁵**
⟹ ³He/H_IDCM = **9.384×10⁻⁶**（舊 9.76×10⁻⁶ 作廢）。模型差距 **9.77%**；IDCM vs Cooke limit **0.84σ**；
vs S209 **0.58σ**。結論不變: 🟡 分辨唔到。³He/⁴He_IDCM **1.1285×10⁻⁴**（vs SM 名義 7.6σ, 組合誤差 3.90σ）。

*重算: scripts/04_downstream_recompute.py；詳 02_results.md §上游更正傳播*
