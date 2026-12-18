# O176 docs/01 — 數據門檻審計: 新公布數據盤點 (2026-09-13) 🟢

> **日期**: 2026-09-13 · **執行**: 本 session · **狀態**: R1/R2 已解鎖, R3 部分, R4 繼續等

## 自 O173 閉合 (09-12) 以來新公布嘅關鍵數據

| 門檻項 | 所需數據 | 新公布 (2025-10 至 2026-09) | 狀態 |
|:---|:---|:---|:---:|
| R1 宿主×306 | JWST LRD 宿主質量 (NIRSpec) | **Kocevski+2025** (arXiv:2510.07376): 70 BLAGN 3<z<7, 43% LRD, 2D-profile+SED 宿主質量 | ✅ 已執行 |
| R1 種子上限 | UHz1 δ_eff | (O173 docs/17 已驗證 δ_eff 91.4) | ✅ 不變 |
| R1 宿主分解 | 空間分解宿主 | **Ishikawa+2026** (arXiv:2607.09647): NIRSpec IFU 分解 LRD = broad-line 紅核 + narrow-line 藍宿主 | 🟡 方法里程碑, 樣本細 |
| P12′ z=2-4 | LRD 宿主質量軌跡 | **Kocevski+2025** (bin medians) + **Zhang+2026** (arXiv:2606.02773: 98 LRD halo 演化) + **Billand+2025** (A&A 706 A29: z<4 後代) | ✅ 已執行 |
| P1 z<2 | mass-complete LRD 數密度 | **Billand+2025** (z=3±0.5: Φ=10^-4.15 Mpc⁻³, z=6→3 降 2 dex) + Zhang+2026 (Φ~10^-5-10^-4) | ✅ 方向閉合, z<2 仍開 |
| P9/P11 Auger | Cen A 過剩升級 | **Cen A 4.0σ post-trial** (LLWI 2026, Eth=38 EeV, 27°); local 5.2σ @ 20 EeV; AugerPrime 3000 km² 已部署 | ✅ 更新 |
| P13 高端 | 透鏡樣本 | **Euclid Q1** (2026-07): 63.1 deg² 強透鏡目錄 (星系 + 13 secure cluster); DR1 (2026 尾) ~7000 候選 | 🟡 樣本增長中 |
| R2 N(z) 幾何 | DESI/Euclid 統計 | DESI DR2 結果 (2026-07-30, Lyα full-shape); DR3 2026 尾/2027 初 | 🟡 等 DR3 |
| P15 WD | Gaia DR4 | 未公布 | 🔴 等 |

## 執行決定

- R1 用 Kocevski+2025 全樣本表直接裁決 P12′ (docs/02)
- P1 用 Billand+2025 + Zhang+2026 更新 (docs/03)
- P9/P11 用 Auger 2026 Phase I 更新 (docs/04)
- P13 用 Euclid Q1 樣本盤點 (docs/05)

## 仍未解鎖 (等數據)

1. **P9′ >5σ**: AugerPrime Phase II 統計 (2035 前)
2. **P13 統計力**: Euclid DR1 (2026 尾) ~7000 候選 → 完整高端樣本
3. **P15 精確化**: Gaia DR4 (未公布)
4. **R1 獨立光譜質量**: 寬線/RM 交叉驗證 (Ishikawa+26 開路)

## 附註 (2026-11-14): Euclid DR1-Foundation 已發佈 — 見 docs/12

- **DR1-Foundation (2026-11-12)**: 1900 deg², LE1+LE2 only (冇 LE3/SHE),
  **15,000 強透鏡候選** (預期 7,000 嘅 2.14×; 史上最大, 均勻選擇),
  900M 星系, 60M quasar 候選, 160M 光譜
- P13 統計排除上限: f(1e12+) < **2.0e-4** (95% CL, 零發現) — 原 4.3e-4
- 仍阻塞: D11/D12/D21/D22 (需 BH 質量; Foundation 冇 LE3, R~380 唔夠寬線)
- 完整 DR1 = 2027-06 (+SHE+LE3) — 真正宇宙學產品解鎖時點

原文不動 (閉合紀律: append-only 附註)。
