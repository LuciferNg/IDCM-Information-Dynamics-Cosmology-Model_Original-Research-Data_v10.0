# O74 — 投影幾何與相位相移機制 (Projection Geometry & Phase-shift)

## 狀態: 🟡 部分閉合

## 結論

**O74 之兩項目標，一成一敗：**

| 目標 | 判 | 內容 |
|:--|:--:|:--|
| 為何 `ω_cmb = ω_ring(1−π/44)`（2π 因子難題） | 🟢 **已推導** | 格林函數歸一化 `(1/2π)` × 環上正交測度 `2π` = 1 完全抵消，淨留 `θ_site = π/44` |
| 為何 `θ* = θ_site × 7/48`（7/48 結構） | 🟡 **部分** | 分母 `48 = B²N_gen = 3×16 = SM Weyl dof` 🟢 已推導（O88）；分子 `7 = L₄` 🟡 仍屬 O73 輸入 |

**已否證**：「`7 = rank(SU(12)) − B`」不是推導 —— 它係 Lucas 遞推恆等式 `L₄ = L₅ − L₃`（因 `B = L₃ = 4`），
對任何 `n` 皆然；且 `7` 之 ≤2 項組合寫法有 19 條（每值平均 2.91 ⟹ 6.54×），零鑑別力。

## 關鍵式（現行有效）

```
原始輸入：    R_world = 4129.94 Mpc（O73 5sf 正典；O171 精化 4129.99, dev 0.0011%）
              ω_ring  = 72.59 (km/s)/Mpc（c/R_world，5sf 正典）
環幾何：      θ_site = 2π/88 = π/44 = 0.0713998330361317 rad
              λ_sync = 2πR_world/88 = 294.8770264492 Mpc
              λ_sync/R_world = θ_site（幾何恆等，L2 差 0）

2π 抵消：     A = 1/(2π)（格林歸一化）｜ B = 2π（環上測度）｜ A×B = 1
              Δω/ω_ring = θ_site = π/44
              ω_cmb = ω_ring(1−π/44) = 67.4070861199（dev 0.0699022% vs Planck 67.36）
              反例：ω_ring(1−1/88) = 71.7651136364（dev 6.5396580% ✗）

聲學視界：    r_s = λ_sync/2 = 147.4385132246 Mpc
              D_A = 24R/7 = (2B·N_gen/L₄)R = 14159.7942857 Mpc
              θ*  = π·L₄/(4·B·N_gen·N_d) = 7π/2112 = 0.0104124756511025 rad
              θ*/θ_site = 7/48 = 0.1458333333333333

結構身份：    24 = 2·B·N_gen = 2 × su(12) fundamental（O73）
              2112 = 2N_d × 2BN_gen = 88 × 24
              48 = B²N_gen = 4²×3 = 3 × 16 = SM Weyl fermion 自由度（O88，獨立 enumeration）
              7  = L₄（Lucas；O73 D_A 分子，**輸入非推導**）
```

## 依賴

O34（環譜 γ_n）→ O59（su(12) 身份，rank=11）→ O85（SU(12) 破缺鏈，B=4）
→ O88（3×(12⊕12̄)，48 = SM fermion dof）→ **O74**
O73（ω_ring 身份 ＋ `D_A = 24R/7` 之 7）→ **O74**

## 下游派送

7 條 register handoff 已交付：O73 / O167 / O145（🔴 消費級，點名失效歸屬）
＋ O143 / O105 / O77 / O171（🟡 狀態級）。**數值影響 = 0**（7 / 48 / θ* / D_A / ω_cmb 全不變），
派送內容只涉「7 之結構歸屬」（成因見 `docs/03_audit_findings.md`）。provenance：`data/06_downstream_dispatch.json`。
register 狀態：`partial` / `partial`，`incoming 待承接 0`。

## 判據

| 層 | 檔 | 結果 |
|:--|:--|:--|
| L1 雙跑重現 | `scripts/01–05` | **5/5 IDENTICAL**（sha256 逐支相同）|
| L2 獨立重算 | `scripts/l2_independent_verify.py` | **28/28 PASS**（獨立 22 ＋ 定義性 6），容差 1e−40 |
| L3 文檔核對 | `scripts/l3_doc_crosscheck.py` | **23/23 PASS**（期望值只取 L2）|
| 全鏈審計 | `scripts/audit_verify.py` | **16/16 PASS**（A1–A16；連跑兩次 byte-identical）|

**四數**：L1 5/5 ｜ L2 28/28 ｜ L3 23/23 ｜ audit 16/16

各腳本自檢：

| 腳本 | 自檢 |
|:--|:--|
| 01_mechanism_candidates | 8/8 PASS（C≡D exact；E 差 3.783e−07 = ω_ring 5sf 捨入）|
| 02_theta_site_pivot | 7/7 PASS |
| 03_qft_decoupling | 13/13 PASS |
| 04_7over48_su12_derivation | 9/9 PASS（含降級斷言）|
| 05_expressibility_null_test | 8/8 PASS（否證 7 之 SU(12) 推導）|

## 密度基準

- `N_search = 1`（環幾何與 2π 抵消皆純代數恆等式，無掃描族）
- 可表達性 null：29 個註冊常數，≤2 項表達式 **2465** 條，相異值 **848** 個
  ⟹ `E_rand = 2465/848 = 2.9068` 條/值
- `mult(7) = 19`（6.54×）；`mult(48) = 10`（3.44×）
- Lucas 逐 n 掃描：`L_n = L_(n+1) − B` 只 n=4 命中（1/8）⟹ 係 `B = L₃` 之直接後果

## 🔴 否證（不得重推）

- **「7 = rank(SU(12)) − B」作結構推導** —— Lucas 遞推恆等式，零推導內容
- **「7/48 已由 SU(12) 群論推導」作閉合判詞** —— 7 之多重數 19（平均 2.91），零鑑別力
- **以「多重數高」反推某一寫法為結構源** —— 組合密度閘已判任何單一整數「命中」無鑑別力
- **候選 A 相位凍結 `ω_ring(1−1/88)`** —— dev 6.53966% ✗
- **候選 B 有效半徑 `c/(R−λ_sync)`** —— dev 16.0503% ✗

## ⚪️ 未推導 / 移交

- **`7 = L₄` 之結構來源**（`D_A = 24R/7` 之分子）—— 屬 **O73** `docs/07` §5 自標「機制詮釋 🔴 開放」，本記錄無獨立推導
- **`θ* = 7π/2112` 之樣本外確認** —— 四實驗 3/4 < 2σ：Planck 0.48σ、ACT DR6 1.48σ、SPT-3G D1 1.83σ；SPT-3G+DESI 2.51σ 🟡（全 < 3σ，無否證）。σ 值一律以 O167 `docs/02_theta_star_cross.md` 為權威。
- **波包退耦之非平衡時間演化** —— 非本記錄必要條件
- **命名規範化 Ω→f** —— 移交 **O75**

## 🔴 邊界

本記錄之 `ω_cmb` 閉合僅覆蓋「退耦面投影扣除單 site 角」之**一階**效應；
擴散阻尼（diffusion damping）、再電離光深之 $\theta_*$ 修正未納入。
`D_A = 24R/7` 係 O73 之結構取值，非本記錄推導。

## 禁區

- 禁以 `7 = 11 − 4` 形式重推 7 之結構來源（Lucas 恆等式，已否證）
- 禁把 `θ* = 7π/2112` 之「0.014% 命中」當作 7 之結構證據（命中係 O73 `D_A = 24R/7` 之擬合結果，非獨立確認；σ 判讀一律以 O167 `docs/02` 為準）
- 禁以單一整數「命中」升級任何候選（組合密度閘 `E_rand = 2.91`）

## 證據檔

```
scripts/01_mechanism_candidates.py    → data/01_mechanism_candidates.json    (8/8)
scripts/02_theta_site_pivot.py        → data/02_theta_site_pivot.json        (7/7)
scripts/03_qft_decoupling.py          → data/03_qft_decoupling.json         (13/13)
scripts/04_7over48_su12_derivation.py → data/04_7over48_su12_derivation.json (9/9)
scripts/05_expressibility_null_test.py→ data/05_expressibility_null_test.json(8/8)
scripts/l2_independent_verify.py      → data/l2_independent_verify.json     (28/28 IDENT)
scripts/l3_doc_crosscheck.py          → data/l3_doc_crosscheck.json
scripts/audit_verify.py               → data/audit_verify.json
docs/03_audit_findings.md             ← F1–F3 完整審計依據與降級表
```
