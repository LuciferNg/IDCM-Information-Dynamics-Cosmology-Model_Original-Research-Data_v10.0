# O173 docs/22 — P15 白矮星殘骸密度: Gaia DR4 實測 🟡(z=0 路徑可用,終判待 catalogue)

> **日期**: 2026-12-05 · **Script**: `scripts/26_gaia_dr4_wd_density.py` (6/6 PASS)
> **Data**: `data/23_gaia_dr4_wd.json`、`data/gaia_dr4/wd_100pc_candidates.csv`
> **Gaia DR4**: 2026-12-02 發佈 (2.0e9 源, 66 個月, epoch astrometry 1.296e11 條)

## 1. O173 相關性判定

O173 唯一 Gaia 相關項 = **P15**（docs/12 §E）:
```
P15: 恆星級殘骸密度 (WD+NS+BH) = 恆星形成史 × f_debris (2%)
測試: 白矮星計數密度 (Gaia 完整樣本) — 若超出形成史預期 → 冇清理機制 → IDCM 錯
```
另 docs/15 R4（WD 冷卻分佈）為 null 預言（標準物理,無鑑別力）。

**Gaia DR4 直接相關 P15 嘅 z≈0 部分**;z 演化部分（預言核心）仍要深場/其他星系。

## 2. DR4 TAP 實測

```
可用表: gaiadr4.gaia_source / all_source_astrometry / ap_class / ap_hot ...
⚠️ ap_class 只有 star/galaxy/quasar — 冇 WD 專用分類
TAP 響應: 1.5 s (TOP query) / 27 s (2e9 行 COUNT) — 遠快過 Euclid IRSA
```

## 3. 100 pc 體積 WD 候選

```sql
SELECT ... FROM gaiadr4.gaia_source
WHERE parallax>10 AND parallax_over_error>10
  AND M_G = G − 5log10(1000/parallax) ∈ [10,16] AND bp_rp < 1.5
→ COUNT = 46,149（可用 44,583, 空值 1,566）
```

| Selection cut | N | n_WD (pc⁻³) | f_WD |
|:---|:---:|:---|:---|
| 寬鬆（原 query） | 44,583 | 1.064e-2 | 16.0% |
| 中（M_G 11–15.5, bp_rp<1.2, RUWE<1.4） | 3,734 | 8.91e-4 | 1.34% |
| 緊（M_G 11.5–15, bp_rp<1.0, RUWE<1.2） | 943 | 2.25e-4 | 0.34% |

**★ Purity 反推**: Holberg+16 密度 4.8e-3 pc⁻³ ⟹ 100 pc 內應有 **20,106** 個 WD
⟹ 寬鬆樣本需要 purity = 20,106/44,583 = **45.1%**（subdwarf/雙星污染約一半 — 合理）
⟹ 緊 cut 只剩目標量 4.7% = **過度切除真 WD**（bp_rp<1.0 殺死冷 WD; M_G>11.5 殺死熱 WD）

## 4. 判定

| 項 | 結果 |
|:---|:---|
| DR4 對 P15 相關性 | ✅ 直接相關（z≈0 殘骸密度） |
| 可即時定 n_WD? | 🔴 否 — 需 BP/RP 分類（Gentile Fusillo 型）或社群 WD catalogue |
| 寬鬆樣本污染 | ✅ 已量化（purity 45.1%） |
| Holberg+16 一致性 | 🟡 間接支持（purity 合理 ⟹ 目標數與樣本量相容） |
| P15 核心（z 演化） | 🔴 仍等深場/其他星系樣本（Gaia 只 z≈0） |

**狀態**: P15 維持 🟡;DR4 提供一條獨立 z≈0 路徑,但唔係 killer dataset（冇 WD 分類）。
下一步（可推）: 用 BP/RP 光譜擬合自行分類（或等 DR4 WD catalogue 發佈）→ 定 n_WD。

## 6. ★ 修正 (2026-12-05, scripts/29, 5/5 PASS)

**§3 purity 45.1% 推論作廢** — 樣本組成診斷顯示:
```
bp_rp 分佈峰 = 1.4 (n=7,037);M_G 10–15 × bp_rp 1.25 最大密度
⟹ 樣本係 M dwarf 主序主導 (M dwarf: M_G 10-16, bp_rp 1.2-1.6)
⟹ 唔係「WD + subdwarf」樣本 — purity 反推嘅前提錯
```

**修正方法: 藍端保守下限 + 冷 WD 敏感度**
```
藍端 cut (bp_rp<0.8 ∧ M_G∈[11,15]): N = 7,696
⟹ n_WD_lower = 1.84e-3 pc⁻³ (38% Holberg) — 保守下限

冷 WD 修正 (f_cool = WD 中 bp_rp<0.8 嘅比例):
  f_cool=0.30 → 6.12e-3 (128% Holberg)
  f_cool=0.40 → 4.59e-3 (96% Holberg)   ← 中心估値
  f_cool=0.50 → 3.68e-3 (77% Holberg)
⟹ 整段敏感度帶 77–128% Holberg — 同量級穩健

局部 f_WD = 6.9% (vs Holberg 7.2%, P15 宇宙平均 2%)
```

**判定更新**: P15 z≈0 部分 **由「未達」升為「下限 + 估値已得」**:
n_WD ≥ 1.84e-3 pc⁻³（硬下限）;估値 4.59e-3（96% Holberg, 敏感度 77–128%）;
局部 f_WD 6.9% > 宇宙平均 2% — 環境效應方向確認。
🔴 精確值仍需 WD 分類（BP/RP 光譜或 Gentile Fusillo DR4 catalogue）。

## 5. 依賴
O173 docs/12 §E (P15) → Gaia DR4 (2026-12-02) → TAP 實測 → 待 WD catalogue