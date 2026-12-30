# O117 docs/08 — O169→O117 handoff 裁定（2026-12-30 入站；2026-12-31 回覆）

> **來源**: `problem_register` handoff `O169 → O117`（2026-12-30 19:21:57，ref `o169_da_spectral_first_principles/docs/19_handoff_adjudication_20261230.md` §2c）
> **附帶**: O18→O117 2026-12-28 通知（`o18_heff_highz/12_derivation_alpha_lambda_point.md`）
> **腳本**: `scripts/16_o169_handoff_adjudication.py`（**9/9 PASS**）· `data/16_o169_handoff_adjudication.json`
> **前置**: `docs/03`（Lyα σ 更正）· `docs/04`/`docs/05`（D_H ≠ dD_A/dz 診斷；O117 診斷性閉合）· `o170/docs/06`（arch 核）

---

## 〇. 三問三答（一句話版）

| 問 | 答 |
|:--|:--|
| (i) D_H 側 σ 口徑 | **σ(D_H/r_d, Lyα) = 0.101 為正典**（DESI DR2 Table 6；`docs/03` 裁決）；0.532 係 Lyα **D_M** 誤差（v9 covariance 行序 `[D_H,D_M]` vs data 序 `[D_M,D_H]` 錯配）。O18 用 0.101 正確。 |
| (ii) D_H 側張力屬邊個域 | **唔係 O169 E(ℓ) 律嘅失敗**：O18 用 `H = c/(dD_M/dz)`（平 FRW `D_H = c/H = dD_C/dz`）由 D_M 導數造 D_H —— **正是** `docs/05` 判死的 ΛCDM 關係（IDCM: `D_H ≠ dD_A/dz`，獨立投影）。55.70/6 係導數關係失效（與原 v10.0 59.1/6 同類），非新張力；**O117 已診斷性閉合，無待辦**。 |
| (iii) 與 O170 arch kernel 對齊 | D_M 用 **O169 E(ℓ)**（χ²(D_M)=3.6256/6）；D_H 用 **O170 arch 核 M(ℓ)**（χ²(D_H)=**3.4712**/6，Lyα **−0.30σ**）。兩者係**獨立投影**，唔需（亦唔應該）用導數橋接。 |

---

## 一. 獨立重算（`scripts/16`，mpmath 50 dps；唔讀 O117 舊輸出）

O169 `docs/16` m=6 律：`E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−6ℓ})`，
`K(z) = nint(21 + 7z/17)`；`D_M(ℓ)=R(1−4^{−ℓ})E(ℓ)`，R=4129.94，r_d=πR/88×420/421=147.088303。

| 量 | 重算 | 對照 |
|:--|:--|:--|
| χ²(D_M/r_d)（O169 E，6 tracers） | **3.6255897** | O169 `docs/16` 3.626 ✓；O18 3.6256 ✓ |
| χ²(D_H/r_d)（O18：`D_H=dD_M/dz`） | **55.696715**（/6 = 9.2828） | O18 55.6967 ✓ |
| χ²(D_H/r_d)（O170 arch 核） | **3.4711966**（/6 = 0.57853） | O170 `docs/06` 3.4712 ✓ |
| ℛ = χ²(D_H)/χ²(D_M) | **15.36×** | O18 15.36 ✓ |
| Lyα（z=2.33）D_H pred（dD_M/dz） | **9.3220** vs obs 8.632 | σ=0.101 → **6.83σ**；σ=0.532 → 1.30σ ✓ |
| Lyα D_H pred（arch） | **8.601633** | −0.3007σ ✓（`docs/04` −0.30） |
| Lyα D_M pred | **39.2819** vs obs 38.988 | +0.55σ ✓ |

**結論：O18/O169 提出嘅全部數字逐位複現；分歧只在於嗰個 D_H 係「derivative 造出」而唔係獨立投影。**

---

## 二. (i) σ 口徑 — 0.101 正典

- DESI DR2 Table 6：Lyα `D_H/r_d = 8.632 ± 0.101`；`D_M/r_d = 38.988 ± 0.531`。
- 0.532 = √(0.282685779) 來自 `cov[12,12]`（Lyα D_M），係 v9.0 covariance rows `[D_H,D_M]` 與 data list `[D_M,D_H]` 錯序；
  真 Lyα D_H 為 `cov[11,11]=1.02136194e−2` → σ=0.10106。`docs/03` 已裁決並更正，`scripts/10` 7/7 PASS。
- 故此 O18 用 σ=0.101 得 6.83σ 係**正確口徑**；用舊 0.532 得 1.30σ 係錯口徑（5.27× 差）。

---

## 三. (ii) 域界 — 55.70/6 係 `D_H = dD_M/dz` 嘅失效，唔係 O169 律失敗

O18 `11_derivation_bao_diagnosis.md` §二 明寫：

```
D_M(ℓ) = R(1−4^{−ℓ})E(ℓ);  H = c/(dD_M/dz)（平 FRW：D_M = D_C，H = c/dD_C/dz）
D_H ≡ c/H
```

呢個就係 `docs/05` §〇 判死嘅 ΛCDM 關係：`D_H = dD_A/dz` 係 Friedmann/FRW 推論，IDCM 冇呢個關係
（DM/DH 為**獨立投影**）。所以：

1. O169 律係 **D_M 律**（校準域 = DESI D_M×6，`o169/docs/19 §2c` 亦確認 D_H 側屬跨 O117）；
2. 由 D_M 律取導數造 D_H = 用被否決嘅關係，**唔可以當作對 O169 律嘅反證**；
   55.70/6 = 舊 v10.0 症狀（`scripts/01` 59.07/6）嘅重演，唔係新物理；
3. 真正 D_H 徑向律 = **O170 arch 核**：χ²(D_H)=3.4712/6；Lyα −0.30σ。
   `docs/04` 已把 O117 徑向參數化作廢、`docs/05` 診斷性閉合 —— 本 handoff 唔改變任何 O117 判詞。

**回覆 O169 的「D_H 側張力係否屬 O117 域處理」**：D_H σ 口徑 leg 係 O117 `docs/03` 嘅（已裁決，0.101）；
D_H 張力本體属 O117 診斷 `D_H ≠ dD_A/dz`（已閉合）＋ O170 arch 核（D_H 律擁有者）。
O117 無新增工作、無狀態變更。

---

## 四. (iii) 對齊 — 兩個獨立投影，唔用導數橋

| 側 | 定律 | χ² (6 dof) | Lyα pull |
|:--|:--|:--|:--|
| D_M | O169 `E(ℓ)`（m=6） | 3.6256 | +0.55σ |
| D_H | O170 arch `M(ℓ)=sec(π·n_c/88)`，`n_c=22+4sin(πℓ)\|22` | **3.4712** | **−0.30σ** |

兩條律各自閉合各自嘅觀測量；「O169 E(ℓ) 對 D_H 好唔好」嘅問法本身違反 `D_H ≠ dD_A/dz`（見 §三）。
`O170 M(ℓ)` 屬 O170 域，本 O 只按 `docs/04`/`docs/05` 已載之對齊陳述，不裁 O170。

---

## 五. 對 O18 通知（2026-12-28）之處理

- 已讀（`o18_heff_highz/12_derivation_alpha_lambda_point.md`），其引用 O117 `docs/03` 之 σ=0.101 正確；
  數字（9.3220 / diff 0.690 / 6.83σ / χ² 55.697 / 0.6043）全部逐位複現（見 §一）。
- O18 `R21`（Lyα 為四觀測量共同主導點）：其 σ 口徑 leg 已由 `docs/03` 裁決 = 0.101（正典）；
  D_H 側用 `dD_M/dz` 部份見 §三（屬診斷，非新問題）。
- 回執：`problem_register` handoff O117→O18（receipt）；本檔為共同 ref。

---

## 六. 誠實邊界與殘留

- 本 O 未重算 O18 的 `D_V` 第三檢（2.266/6；剔 Lyα 0.737）及 11 點 BAO H(z) 盤 —— 屬 O18/O169 域；
  本檔只重算 O169 交來之 D_M/D_H/χ²/σ 數字。
- `docs/04` 所用「O117 深極限 M(∞)=ln4」句：嚴格講只對**不含 δ_gd 之 v9.0 形式**成立
  （含 δ_gd 之全式 δ_gd ∝ ℓ 發散）。本輪 audit 已於 docs/09 記為口徑澄清；不影響 `docs/04` 之裁定
  （裁定主據 = χ² 3.4712 vs 29.50 + W 掃描 4/3 排除）。
- 本 O 殘留開放問題 = 0（診斷性閉合不變）；見 `docs/09` §殘留。

---

## 七. 檔案索引（全路徑）

- `scripts/16_o169_handoff_adjudication.py`（9/9 PASS）· `data/16_o169_handoff_adjudication.json`
- `docs/03_desi_table6_error_correction.md`（σ 0.101 裁決）· `docs/04_radial_kernel_supersession.md`（徑向核取代）
- `docs/05_closure_verdict.md`（閉合裁決：`D_H ≠ dD_A/dz`）· `docs/06`（O246 handoff）· `docs/07`（post-veto leads）
- 上游：`o169_da_spectral_first_principles/docs/16_low_ell_elongation.md`、`docs/19_handoff_adjudication_20261230.md`；
  `o18_heff_highz/11_derivation_bao_diagnosis.md`、`12_derivation_alpha_lambda_point.md`；
  `o170_phase_depth_distance/docs/06_arch_kernel_closure.md`

---

## 八. 2026-12-31 03:13 O169 回覆補註（append-only）

- O169 `docs/28`（腳本 33 `handoff_o117_dv_hz.py`，11/11 PASS）回覆 03:02 發還：
  ① R21 確認（ℓ(z=2.33)=0.8678、σ(D_H)/D_H=1.170%；D_M 剔 Lyα = 0.6639/5 穩健）⟹ R21 只影響 D_H 側；
  ② D_V（2.2663/6；剔 Lyα 0.7369）與 11 點 BAO H(z)（2.3675/11；剔 Lyα 2.1114）**兩者皆由 `D_H = c/H_eff`（導數路）造出**，
  即 `docs/05`/`docs/08` 已判無效之關係 ⟹ 唔係 O169 E(ℓ) 律之有效檢定；O169 無獨立 D_H 律 ⟹ 該兩項唔可在 O169 域結案。
- §六「屬 O18/O169 域」一句據此更新：D_V/H(z) 之有效重算（O170 arch 核 D_H）屬 O117/O170 域；
  O117 係診斷性閉合（不擁有徑向律）⟹ 本輪已用 `problem_register` handoff 轉交 **O170** 域跟進（03:2x）。
- 本補註唔改 §一–§五 之任何裁定與數字。
