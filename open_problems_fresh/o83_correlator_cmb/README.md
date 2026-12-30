# O83 — Correlator ⟨φφ⟩ ↔ C_ℓ

## 狀態: 🟡 部分閉合（2026-10-23 審計降級，原聲稱 🟢 58/58）

**IDCM v10.0 由 W-field propagator 推導 CMB 角功率譜嘅橋接層**：mode expansion
δT(Ω)=Σ c_n φ_n → C_ℓ = Σ w_n² G_n(0) δ_{ℓ,ℓ_n} → 峰位 ℓ_m = 44(M−C(9−m,2)) + 相位_m。
**形式成立、數值可重現，但內容（峰位/振幅）係 P3/O9 後驗值之代數重讀 — 唔係 O83 結構推導。**

**🟢 保留（真）**：G_n(0)=1/(2ω_n)≡1/(4sin(nπ/88)) 代數恆等；Σγ 精確和
（44-site=90；88-site 偶90/奇88/總178=2F₁₁，sympy）；橋接與熱態形式（Z_0(β)、E_0=45）。

**🟡 降級（審計 10-23）**：
- 「零自由參數 142/142」→ **實質 129 check**（11 個 `check(...,True)` 恆真項已改 📝 註記）
- 峰位 RMS 0.335% → **權威 0.84%**（O9 最終閉合矩陣 obs；0.34% 只屬 P3 舊 obs）
- 「ℓ_sync = 44 = 2N_d 結構恆等」→ **定義恆等**（λ_sync ≡ L_ring/88 = πR_world/44 = 294.8770）
- 「振幅由 propagator 推導」→ w_m ≡ √(A_m/G_m(0)) **反解**（A_m 係輸入，O9 自認事後揀最靚）
- m=5 `F₆=8/F₈=21` **硬寫後驗**

**驗證（2026-10-23 全量重跑）**：scripts/01–07 exit 0；`07_file_verifier.py` **77/77 PASS**；
`08_audit.py` 審計 **20 項：🟢13 / 🔴7**。詳細：`docs/03_audit_report.md`。

## 檔案
```
01_problem_record.md     問題記錄 (10-15 骨架 + 08-25 原文重建 §2026-10-23)
final_result.md          結論摘要 (🟡 partial)
SESSION_START.md         session 錨點 (含 10-02 外部審計 + 10-23 裁決)
docs/01_problem_record.md  10-15 覆蓋事件物證 (811 bytes, 唔改)
docs/02_derivation_record.md  08-25 推導記錄 + 10-23 更正附註
docs/03_audit_report.md   ★ 全量審計報告 (20 項, 證據齊)
scripts/01–06            推導腳本 (129 實質 check)
scripts/07_file_verifier.py  文檔完整性 verifier (77/77)
scripts/08_audit.py      審計腳本 (獨立重算 + AST 空洞掃描)
```

## 路徑
```
/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o83_correlator_cmb
（舊址 /home/wsl/Projects/IDCM/IDCM-v10.0/... 已冇 o83 ⟹ scripts 已全改相對路徑）
```

## 未閉合（跨 O 移交）
🟡 母函數生成規則 → O9/O48　🟡 m=5 F₆/F₈ → O9　🟡 m=2 obs 527 vs 537 → O9　🟡 w_n 獨立生成 → 新問題
📤 P3 標籤錯：`ℓ_sync = 2N_d`（N_d=44 ⟹ 2N_d=88）、`T_CMB (0.01%)`（實 0.104%）— register handoff 已立

## 缺口清單
**`docs/04_current_gaps.md`** — A 本 O 內 4（A1 `w_n` 無獨立生成★ / A2 密度基準未建 / A3 88-site 未接入 / A4 熱態未接振幅）／B 已發還 P3 ×2／C 跨 O 5（已 handoff O9 ×2）／D 非缺口 5。
register: **state=partial, verdict=partial**（2026-10-23）。

## 攻堅進展（2026-10-23）
**`docs/05_w_n_and_thermal_derivation.md`**
```
A1 🔴→🟡  b_k = B·a_k − F₅ (單參數族); a_k = {Z₂,N_gen,B}; 族 243,360 → distinct 1
A2 🔴→🟡  q_obs = 0.00041% (振幅族); 峯位族未掃
A4 🔴→🟢  熱佔據 < 10^(−3.7×10⁹) ⟹ C_ℓ 振幅 ≡ 真空 propagator
A5 🔴新   w_n 絕對歸一化 ((δT/T)² 結構式) — φ-power 陷阱 ⟹ 只登記未掃
```
`scripts/09_w_n_structural.py` 6/6 ／ `scripts/10_thermal_amplitude.py` 4/4 ／ `07_file_verifier` **83/83**

## 第二輪攻堅（2026-10-23）
**`docs/06_a3_a5_a6_attack.md`** — 真 Planck PR3 譜實讀，腳本 `11`(5/5) + `12`(6/6)
```
A3 🔴→🟢  λ_sync=L_ring/88 已接入定義層; W_A=W_B=22 恆1/2 (87/87) ⟹ 唔提供振幅自由度
A6 🟡新    級聯吻合 D_ℓ binned 比 (1.85%), C_ℓ 比差 7.17× ⟹ A_m ≡ D_ℓ 比, 度量因子結構未推
A5 🔴      ε⁵/8 需 14.57° 平滑 (非結構角); 7峰+γ49.5 方差不足 ⟹ 需全ℓ包絡
A3′🟡新    44 奇模 (observer sector) 觀測通道
🟢 定理    Niven ⟹ γ/ω/sin/cos 算子族永久排除; w_n² 只可由計數原子構成
```
`07_file_verifier` **87/87 PASS**（含 11/12）

## 第三輪（2026-10-23）— O253 β 層 handoff 回應
**`docs/07_o253_beta_layer_handoff_response.md`**（推導在 O83、裁決在 O253）
```
H1 🔴 β* 無量綱 (維里 4/123) vs β_CMB 1/eV ⟹ 唔同層
H2 🔴 β 橋 4.9328e27 = (4/123)(k_BT/M₀)N_O38 代數恆等 ⟹ 單位 artifact
H3 🟢 Z(β): 域 Re β>0, 極點 2πik/ω_n; 44 模 ⟹ 無熱力學極限/無相變
H4 🔴 Z(β) 釘唔死 β; β*=B/E_J 屬維里; bath β 屬投影層
H5 🔴 s 算子未導出 (族 1,326 命中 1 ≈ 隨機 0.9); 鏈譜無理 ⟹ 有理 s 不可生成
```
`scripts/13_beta_layer_handoff.py` 8/8 ／ `07_file_verifier` **89/89**

---

## ★ 2026-12-30 六輪攻堅後現況（append-only，上方原文不動）

**狀態維持 🟡 partial**（register state/verdict = partial；審計驅動）。

```
新檔: docs/08–13（六份）· scripts/14–20（七支，全部機核 PASS）
四件套齊: 01_problem_record.md · SESSION_START.md · README.md（本檔）· final_result.md
```

### A 系列終判（12-30）

| 項 | 判 | 一句 |
|:-:|:--:|:--|
| A1 | 🟡→發還 | 偶峰 `A_{2k}=((k+1)/(Bk−1))²`（B=4, k=1,2,3）精確；計數詞彙 \|F\|=25、N_search=1,200 ⟹ **唯一命中**（密度 null 6.8e−4）。奇峰 (18/41, 3/14, 1/7) **判負**（RAW 池 m=3/m=5 零命中）。缺算子/作用量來源 ⟹ **發還 O269**（新開）+ P19/O36/O9 |
| A2 | 🔴 判負 | 峰位公式族盲掃：事前宣告族 N_search=2,100 ⟹ 7/7 命中 0、6/7 命中 1（公式本身, 後驗）；樣本外 m=8,9 外推 **0/2**；七峰對 Planck 真實局部極大只 **5/7**（m=4 1014、m=6 1340 唔對應真實極大）|
| A3 | 🟢 | 88-site 角色（子晶格權重恆 1/2）|
| A3′ | 🟢 | 奇模扇區 ℓ 對映導出 `ℓ_n = 44(n+½) = 22(2n+1)`；O20 EE 階梯 7/7 base 對齊（n=8,15,…,50 ≡1 mod 7），O20 六閘 AD1–AD6 全 PASS 確認 |
| A3″ | 🟢 | O20 裁定 (a)：扇區 88 模、γ_(87−n)=γ_n ⟹ 44 相異本徵值 ⟹ **n 無上限**（n=50 合法，退化伴 n=37）；k=7 已由 ACT DR6 b20 確認 |
| A4 | 🟢 | 熱態真空極限（n_B < 10^(−3.7e9)）|
| A5 | 🔴 | 阻塞 (i) 觀測量：ε⁵/8 = 29.9998 μK ↔ Planck 帶限 RMS 交叉 **ℓ* = 7 = L₄**，但 CV **21.2%** ⟹ 吻合無證據力；且 ℓ ≤ 7 帶**兩扇區皆 0 模** ⟹ 空洞吻合。阻塞 (ii) 全ℓ包絡 **O256 判負** ⟹ 本 O 內無路線；A5-core 屬跨 O |
| A6 | 🟢 | 度量因子 `ℓ(ℓ+1)/2π` = [−∇²_{S²} 本徵值]/(4π÷2)，**零自由度**（sympy 8 個顯式球諧）；D_ℓ vs L_ℓ 差 1−1/(2(ℓ+1)) ≤ 0.226%；Planck binned 四口徑 RMS：C 86.5% / **D 1.711%** / L 1.599% / V 70.9% ⟹ 級聯坐 D_ℓ 非 C_ℓ（差 50.6×）|
| A6′ | 🔴→併A1 | w_n² 口徑 ill-posed（Niven ⟹ w 全無理；口徑差 λ/(2π) 逐峰不同；A_m 屬反解輸入）|

### 驗證水位（12-30）

```
07_file_verifier   103/103 PASS（含 08–20 全部 exit 0）
06_final_verification  同源 expected_scripts 已列 01–20
08_audit           20 項（10-23 原批）＋ 新增 [I]–[O] 14 項（A6/A3′/A6′/A2/A1/A5 + docs 標記 + 四件套）
空洞 check：10/184（全部屬 11/12/13 之舊項；14–20 六處已改真條件）
```

### 對外（register）

```
入向 14 條 / 待承接 0；出向 20+ 條（P3×6, O9×8, O20×4, O78×3, P4×2, P17×2, O253×2,
O72×1, O10×1, O10/high-l-tail-transfer×1, O256×4, O269×4）
新開 O269（振幅級聯動力學, registered, owner 建議 P19）承接 A1-core
```
