# O237 — 質量路線圖：由 K-Chain 駐波到質量測量/感知

> **狀態**: 🟡 部分閉合（範圍內 done；跨 O handoff 已交付）
> **版本**: v10.0 ｜ **建立**: 2026-10-07 ｜ **最後審計**: 2026-11-07

## 一句話

把「K-Chain 駐波 → 質量測量/感知」全鏈拆成 10 步（S0–S9）＋7 個未知數（U1–U7），
逐步標明現狀／擁有 O／可證偽內容；本 O 已完成範圍內全部攻堅。

## 結構骨架

```
K_chain（88-ring）→ γ_n = 4sin²(nπ/88) = |1−U_n|²（U_n = e^{inπ/44}）
      → b_n = 2sin(nπ/88) = √γ_n（beat）
      → m_n = M₀√γ_n（譜層）｜m_f = M₀γ_n·C_f（公式層）
      → CY₃ 幾何 = chain 跡（Tr G = N_d+Σγ = 134；h11=36, h21=98）
      → 測量錨 dof=1（G≡ω_ring≡M_Pl）
```

## 未知數狀態

| # | 項 | 狀態 | 依據 |
|:-:|:---|:-----|:-----|
| U1 | H₀ 投影結構 | 🟢 閉合（剩振幅 B 配分級 → O170） | docs/12,13,15 |
| U2 | F_proj 生成 | 🟢 定案＝商殘餘（出路 O234） | docs/04,08-10,16 |
| U3 | Assignment label | 🟢 convention 收口 | docs/14 |
| U4 | Beat-space 幾何化 | 🟢 閉合 | docs/02,05 |
| U5 | 感知耦合 | 🟢 閉合（體驗層 O206 已收貨） | docs/14,17 |
| U6 | 時序阻尼假說 | 🟢 收口（no-go） | docs/03 |
| U7 | 兩層 gap κ | 🟢 先驗核實（κ 機制 → O147） | docs/14 |

## 審計狀態（2026-11-07）

```
L1 22/22 exit 0 · byte-identical 22/22
L2 16/16 PASS（65 derived keys）
L3 59/59 PASS（13 份 doc 全命中）
audit 32/32 PASS（六項＋⑦ 反向覆蓋 0 orphan）
```

## 檔案

- `01_problem_record.md` — 問題定義＋時序索引＋U 狀態＋水位
- `SESSION_START.md` — 第 1 輪快照（append-only）
- `final_result.md` — 當前結果摘要
- `docs/01–18` — 路線圖＋18 輪推導/收口
- `scripts/01–22`＋`l2_/l3_/audit_/run_chain.sh` — 全鏈可重跑
- `data/` — L2/L3/audit JSON＋run logs

## 跨 O handoff

U1→O170（振幅 B 配分）｜U2→O234（外部判準）｜U7→O147（κ 機制）｜U5↔O206（已收貨）｜O48→O237（已回送）