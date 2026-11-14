# O176 docs/10 — Euclid DR1 catalog 渠道實測 (2026-11-14) 🟡

> **日期**: 2026-11-14 · **數據**: IRSA Euclid TAP (實測)
> **定位**: docs/12 (sibling 統計裁決) 嘅**渠道補充** — 唔重複統計推導, 只記實測存取障礙

## 一、IRSA TAP 表實況 (已上線)

```
euclid_dr1_mer_catalogue_wide_survey        (880M 行, flux_vis/y/j/h_Nfwhm_aper, point_like_flag)
euclid_dr1_phz_classification_wide          (phz_classification: 2=galaxy, 3=QSO, -1=unclassified; phz_qso_prob)
euclid_dr1_phz_photo_z_wide                 (photo-z)
euclid_dr1_spectro_z_spe_classification_wide_survey
euclid_dr1_spectro_z_spe_galaxy_candidates_wide_survey
```

## 二、★ 實測障礙 (本 docs 核心)

| Query | 結果 |
|:---|:---|
| `SELECT TOP 10 ... WHERE point_like_flag=1 AND flux_vis > 500` | **timeout >180s** |
| `COUNT(*)` 全表 | timeout |
| `ORDER BY flux DESC` | timeout |
| `WHERE object_id IN (20 ids)` | timeout |
| `SELECT TOP 20 object_id WHERE class=3` | ✅ 快 (20 QSO ids 攞到) |
| TAP_SCHEMA columns / tables | ✅ 快 |

**結論**: 880M 行表嘅 non-indexed filter/join **不可用 TAP sync**;
只有 metadata + TOP n 無 filter 查詢可行。

## 三、渠道方案 (官方)

1. **Fornax Science Platform** (NASA, cloud 就近) — 官方推薦; 需 FORNAX 帳號
2. HATS 檔案分批 (catalog 分 tile) — 下載後本地 query
3. Spatial query (錐形搜索有 index — 未試)

## 四、QSO 光度 → M_BH 路線 (可行性判定)

```
原構想: 60M QSO 候選光度 → M_BH = L_bol/(λ_Edd × 1.26e38) (IDCM P3 λ=10%)
判定: 🔴 唔可行作直接解鎖 —
  ① Euclid 光譜 R~380 → 唔夠寬線 FWHM (冇 virial 質量)
  ② QSO 光度 → L_bol 需 k-correction + bolometric correction (模型依賴)
  ③ 文獻已知張力候選: J0529-4351 (L_bol 4.7e47 → λ=10% 需 M_BH 3.7e10 = 1.13× 上限)
     — 呢個位要靠 SDSS/其他寬線樣本, 唔係 Euclid
```

## 五、狀態

- P13 統計裁決: 見 sibling docs/12 (f(1e12+) < 2.0e-4, 2.14×) — ✅ 已記錄
- docs/10 本檔: **渠道實測 + QSO 路線否決** (誠實負結果)
- 行動: 若要完整統計 → Fornax/HATS (需帳號/大下載, 非 TAP)

## 依賴
docs/12 (統計) → docs/10 (渠道) → Fornax/HATS
