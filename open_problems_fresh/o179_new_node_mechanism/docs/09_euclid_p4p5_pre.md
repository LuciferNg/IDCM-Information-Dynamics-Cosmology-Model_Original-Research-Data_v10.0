# O179 — docs/09: P4/P5 預註冊 (Euclid DR1, pre-registered)

> **預註冊時間**: 2026-11-16（喺 scripts/12 首次計算之前）
> **狀態**: 🔵 預註冊 — 候選/判準凍結
> **前置**: docs/07（2/60 節點）、docs/08（P1 檢驗 ρ=0.765, dev 13.7% PASS）

---

## §P5 — 高 W 節點更多「高 z / 紅」星系 (可推)

| 項 | 凍結定義 |
|:--|:--|
| 樣本 | MER wide × `phz_classification == 2` (galaxy) |
| 顏色 proxy | c = log10(flux_vis_1fwhm_aper / flux_vis_to_y_templfit)；越細 = 越紅 |
| 顏色 cut | **合併兩節點樣本最紅 10% quantile**（中立、唔偏袒）|
| 檢定量 | ρ_red = density(red, node34) / density(red, node58) |
| 預言 | W(34)/W(58) = **0.673**（P5: 事件率 ∝ W(i)·4^{−ℓ}）|
| 必要條件 | 每節點紅星系 N ≥ 50；有效 flux 兩欄；join_rate ≥ 0.9 |

**判準**（同 docs/08 一致）:
- 🟢 PASS: |ρ_red/0.673 − 1| ≤ 0.15
- 🟡 邊緣: ≤ 0.30
- 🔴 FAIL: > 0.30
- ⚫ VOID: 樣本 < 50

**限制聲明**: 冇 z（phz_photo_z_wide HATS 未釋出）；顏色 proxy 唔等於 LRD selection；
node58 面積 0.0598 deg² → cosmic variance ~20–30%。

## §P4 — 冇節點外凝聚 (LRD 距節點 < 5°)

**覆蓋評估（事前）**:
- node34 partition 實際 sky extent ~2.25° × 2.95°（RA spread 8.18° × cos 74°）→ 距 node34 最遠 ~1.9°
- node58 partition extent 0.22° × 0.52° → 距 node58 最遠 ~0.3°
- 判據要求對照「節點 5° 外」區域 → **現有 coverage 完全冇節點外區域**

**判定: ⚫ VOID（coverage 不足）** — 唔判 PASS/FAIL。
唔可以用細 coverage 造假對照。要等更大 field coverage（full DR1 / 其他寬場）。

## 誠實聲明
- 預註冊時間 < scripts/12 首次輸出
- P1 階段 brightness scan 污染唔影響 P5（P5 用顏色，唔用光度 scan）
- 若 P5 PASS: 只係 2 點兼容，唔係閉合

---

## 結果 (2026-11-16, script 12) — append-only

> §P5/§P4 預註冊原文不變。以下為執行結果。

### P5 結果: 🔴 FAIL

```
顏色 cut (合併 galaxy 最紅 10%): c = log10(flux_vis/flux_y) < −0.5673  (N_combined=253,957)
node34: N_red=24,130  density=33,023 deg⁻²
node58: N_red=1,266   density=21,159 deg⁻²
rho_red = 1.561  vs 預言 0.673  dev = 131.9%  → 🔴 FAIL
方向: node34 紅星系密度高 36% (同 P1 相反)
```

**診斷 (唔改判準)**:
- node58 紅星系 flux 分佈偏亮: flux_vis p84 = 3.81 vs node34 1.89 (2×)
  → node58 catalog 較淺, 漏暗紅星系 → 密度低估 → ρ_red 偏高 (consistent with
  depth systematics; 但**冇法定論**)
- node58 樣本只 1,266 (area 0.0598 deg²) → cosmic variance 大
- 顏色 proxy 用 template-fit flux (`flux_vis_to_y_templfit`), 非直接測量
- **唔可以改 colour cut / flux cut 重測** (post-hoc 禁令)

**狀態**: 🔴 P5 喺現有 selection FAIL。原因 (深度 vs 結構) 需 full DR1 更深 catalog
或多節點先可分辨。唔升格、唔補救。

### P4 結果: ⚫ VOID

```
node34 partition 距節點最遠 = 1.84°
node58 partition 距節點最遠 = 0.39°
判據需要節點 5° 外對照 → 現有 coverage 完全冇
```

**狀態**: ⚫ VOID — coverage 不足, 唔判 PASS/FAIL。要更大 field coverage
(full DR1 / 其他寬場) 先可檢驗。

### 綜合

| 預言 | 結果 |
|:--|:--|
| P1 全 galaxy 密度 ∝ W | 🟢 ρ=0.765, dev 13.7% PASS (docs/08) |
| P5 紅星系密度 ∝ W | 🔴 ρ_red=1.561, dev 132% FAIL |
| P4 無節點外凝聚 | ⚫ VOID (coverage) |

P1 PASS + P5 FAIL 嘅張力指向 **深度/systematics** (紅星系暗, 對 completeness 敏感),
但亦可能 P5 預言本身有問題 — 需樣本外分辨。

Script: `scripts/12_euclid_p4p5.py` · Data: `data/12_euclid_p4p5.json`