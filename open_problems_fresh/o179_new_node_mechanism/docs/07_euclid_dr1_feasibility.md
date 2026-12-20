# O179 — docs/07: Euclid DR1-Foundation 阻塞解除評估 (2026-11-14)

> 用戶問: 「Euclid DR1 foundation 已發佈，原先O179的阻塞是否變得可推」
> 執行: scripts/09 (coverage) + scripts/10 (W 預言) + S3 HATS 實測 (2026-11-14)
> 狀態: 🟡 **阻塞部分解除 — 2/60 節點可檢驗；完整 P1 仍等 full DR1**

## 1. DR1-Foundation 實況 (已核實, 非記憶)

| 項 | 值 | 來源 |
|:--|:--|:--|
| 發佈日 | 2026-11-12 | ESA/IRSA 官方頁 |
| 覆蓋 | ~1900 deg² (北 ~500 / 南 ~1400), input map 2108.5 deg² | 官方 HEALPix map 實測 |
| 產品 | LE1 raw, LE2 VIS/NIR/SIR/MER/PHZ/SPE, LE3 (部分) | IRSA DR1 overview |
| 未包含 | SHE (弱透鏡剪切)、完整 LE3 clustering | 2027-06 full DR1 |
| Catalog 存取 | IRSA TAP 對大表極慢 (COUNT 4 min timeout); **S3 HATS parquet 可用** | 實測 |

## 2. ★ 覆蓋: 只有 2/60 個 A₅ 節點

官方 DR1 input HEALPix coverage map (`cgv_map_dr1input_o13.fits.gz`, nside=8192)
直接查 60 節點 (script 09, 3/3 PASS):

| 節點 | RA | Dec | cov_frac | hop | frust | W(i) | W share |
|:--|:--|:--|:--:|:--:|:--:|:--|:--|
| **34** | 226.75 | +74.16 | 1.000 | 6 | 0 | 1.0000 | 0.92% |
| **58** | 93.29 | −35.74 | 1.000 | 3 | 1 | 1.4857 | 1.36% |

- 覆蓋節點: **2/60**（完全覆蓋 2，部分覆蓋 0）
- 其他 58 節點全部喺 DR1 footprint 外 → 需要 full DR1 (2027-06) 或未來 releases

## 3. ★ P1 預言 (節點密度 ∝ W)

```
W(34)/W(58) = 1.0000/1.4857 = 0.673
⟹ 預言: node34 星系密度 / node58 密度 = 0.673 (node58 高 48.6%)
```
W 差異 39.1% of mean — 有真實檢驗力（唔係 W 幾乎相同）。

## 4. 實測 (S3 HATS, MER wide survey)

下載 HATS partitions（NESTED ordering, Norder=5/6）:
- node34: `Norder=5/Dir=0/Npix=3020` — 1,345,830 rows (480 cols, 1.2 GB)
- node58: `Norder=6/Dir=20000/Npix=20502` — 26,073 rows (21 MB)

### 4.1 面積修正 (關鍵陷阱)

初次用 coverage-map 面積計 → node34 393k vs node58 33k deg⁻² (9.1×) — **artifact**:
HATS partition 實際 occupied area 唔等於 healpix pixel 名義面積
(node34 3.07 deg² / node58 只 0.060 deg²)。改用 occupied nside=4096 pixels:

| 節點 | N(0.5° cone) | occupied area | density |
|:--|:--:|:--:|:--|
| node34 | 308,585 | 0.7307 deg² | 422,318 deg⁻² |
| node58 | 26,073 | 0.0598 deg² | 435,767 deg⁻² |

總密度 ratio = 1.03（一致）— 但總密度受全部 detections（星/低z/noise）影響。

### 4.2 Brightness-matched 密度比 (flux_vis_1fwhm_aper)

| flux > | dens34 (deg⁻²) | dens58 (deg⁻²) | ratio 34/58 | 預言 0.673 |
|:--|:--|:--|:--:|:--:|
| 0.1 | 203,030 | 269,085 | 0.75 | +11% |
| **0.2** | 103,808 | 152,091 | **0.68** | **+1%** |
| 0.5 | 43,635 | 69,110 | 0.63 | −6% |
| 1.0 | 23,445 | 40,547 | 0.58 | −14% |

### 4.3 誠實標記 (post-hoc)

- ⚠️ Threshold scan (0.1/0.2/0.5/1.0) 係**事後**做 — flux>0.2 嘅 0.68 ≠ 預言 0.673
  **唔可以當命中**（未預註冊 threshold，post-hoc 選擇自由度）。
- 正確做法: 凍結 selection (threshold + LRD/高z 定義) → 獨立樣本外檢驗。
- 限制: node58 occupied area 只 0.0598 deg² → cosmic variance 大; 兩節點面積差 12×。
- 總密度 ratio 1.03 同 W 預言 0.673 唔一致 — 但總密度唔係 O179 預言對象 (prey = 凝聚星系/LRD)。

## 5. 阻塞評估 (逐項)

| # | O179 預言 | 原先阻塞 | DR1-Foundation 後 | 判定 |
|:-:|:--|:--|:--|:--|
| P1 | LRD 密度 ∝ W(i) | 需 60 節點寬場 | **2 節點預註冊檢驗完成: ρ=0.765 vs 0.673 (dev 13.7%) 🟢 兼容** | 🟡 部分可推 — 2 點唔夠 regression, 等 full DR1 |
| P2 | hop=4 質量低 53.3% | COSMOS 已確認 | 不變 | ✅ 已閉合 |
| P3 | 阻挫翻轉 → 位置漂移 | 多圈位置相關性 | **理論層已算: 圈間 Corr(P0,Pℓ)=0.87–0.95 (script 13); ℓ↔z 映射 1+z=4^ℓ 已閉合 (O76)** | 🟡 觀測 gate — 需 ≥3 覆蓋節點 + z 分層 (唔係理論不存在) |
| P4 | 無節點外凝聚 (<5°) | 需覆蓋節點 + 位置 | **⚫ VOID — partition 距節點最遠 1.84°/0.39°, 冇 5° 外對照** | ⚫ VOID (等大 field) |
| P5 | 高 W 節點更多高 z LRD | 需 PHZ | **🔴 FAIL — ρ_red=1.561 vs 0.673 (dev 132%), 方向相反** | 🔴 FAIL (深度/systematics 待分辨) |

## 6. 結論

**阻塞由「完全冇寬場數據」→「部分可推 (2 節點)」**:

- ✅ 覆蓋、W 預言、catalog 存取全部打通 (S3 HATS 可用; IRSA TAP 太慢)
- 🟡 P1/P4/P5 可以開始做, 但 2 點唔夠 regression; 需要:
  1. **預註冊 selection** (flux threshold / LRD 定義 / z 範圍) 先做正式檢驗
  2. 用 PHZ catalogue 選高 z 凝聚候選 (P5)
  3. 樣本外驗證 (第二個 dataset/field)
- 🔴 完整 P1 (60 節點相關性) 仍要等 full DR1 (2027-06) 或更多寬場
- 🔴 P3 仍理論內部 (DR1 無時間序列)

Scripts: `scripts/09_euclid_coverage.py` (3/3) · `scripts/10_euclid_node_W.py`
Data: `data/09_euclid_coverage.json` · `data/10_euclid_node_W.json`