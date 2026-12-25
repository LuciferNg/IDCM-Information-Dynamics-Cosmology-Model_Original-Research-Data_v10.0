# O213 — docs/15: Register 發還／回執處理（2026-12-25）

> **日期**: 2026-12-25 ｜ **性質**: 純新增（append-only）｜ 觸發: 調律者「檢查並處理 register 推送至 O213 的發還和回執」
> **工具**: `problem_register/register.py`（status/--receipt）｜ **無新 scripts**（純 register 帳目 + 2 項裁定）

---

## 0. 帳目（`register.py status --pid O213`）

```
version/pid   state   verdict   flags  owner   created    title
v10.0/O213    closed  closed    -      -       2026-09-25 世界演化方程 = Cayley 細化流 Λℓ → Λ{ℓ−1}…
incoming: 6 addressed to O213, **待承接 5**
```

| # | id | ts | 來源 | 內容 | 處置 |
|:-:|:--|:--|:--|:--|:--|
| 1 | 1346 | 10-02 20:14 | O220 | 手性本體 δ=∏_{A2}(a·x)（= R5 之代數本體） | 已裁定 `docs/13` §3（確認）；舊 note 1560 無 target ⟹ **本輪補發 receipt** |
| 2 | 1525 | 10-05 12:25 | O232 | R5 渲染深度：z=17 截斷／216 Myr／τ+t_f | 已裁定 `docs/13` §4；舊 note 1561 無 target ⟹ **本輪補發 receipt** |
| 3 | 1860 | 10-08 22:36 | O86 | R_world 絕對值殘餘 = 零錨 → O213 | **已回應**（R9 雙重歸屬 → `docs/14` 五輪＋§12 校外核實） |
| 4 | 2786 | 10-20 21:43 | O255 | leapfrog 離散步進 = tick 物理演化橋 | **本輪新裁定**（§3）→ receipt |
| 5 | 3324 | 10-27 11:03 | O86/N3 | 補發：N3 ξ 非最小耦合二元岔路 | **本輪 receipt**（`docs/14` §2 已收，零錨 track 已五輪閉合） |
| 6 | 7324 | 12-22 19:35 | O183 | 發還 OB2：W(i) 冷斑錨定＝條件值；問「錨點之對稱破缺有冇結構選定原則」 | **本輪新裁定**（§5）→ receipt |

**「已回應」判定語義**（register.py 2026-12-25 修訂）：需要 `pid=O213, target_pid=來源, kind ∈ {handed_off, handoff_receipt, handoff_withdrawn}, ts ≥ 原 handoff`。
舊 closeout 之 reply note（1560/1561 等）無 `target_pid` ⟹ 唔計「已回應」⟹ 本輪以 `--receipt` 補齊（`handoff_receipt` 永不計入對方待承接，無迴圈）。

---

## 1. O220 receipt（#1346）— 手性本體（已裁決，`docs/13` §3）

- 裁定不變：**確認**。O220 之 δ = ∏_{A2}(a·x)（deg 15，|A2| = 15 奇 ⟹ 偽標量）=
  O213 R5 手性 χ = ±2.670063° 之**代數本體**；`docs/09` 光學本體（對稱群 det）＋ O220 代數偽標量
  雙通道互證（`scripts/14` F 段 5/5；F1–F5 ✅）。
- 本輪只補 register receipt（無新內容）。

---

## 2. O232 receipt（#1525）— R5 渲染深度（已裁決，`docs/13` §4）

裁定不變（三點）：① v10 中 **z=17 早端截斷唔成立**為宇宙齡（Nyquist 類比只為級聯內部刻度 ℓ = log₄18）；
② **216 Myr = ΛCDM t_age(z=17)**（外部換算；Planck 2018 225.7 / H0=70 模型 222.6 Myr），非 IDCM 結構量；
③ **τ + t_f 讀法 (A) 冇天花板成立**——(B) z=17 截斷讀法唔成立（附條件：只可叫 ℓ_cut = ⌈log₄18⌉）。
- 本輪只補 register receipt（無新內容）。

---

## 3. ★ O255（#2786）— leapfrog tick ↔ O213 幀／ℓ（新裁定）

**來源**: O255 `docs/04_causal_propagation_capacity.md` §四（2026-10-20）
「leapfrog 離散步進 = tick 物理演化橋 — u_j(t)=0 EXACT 錐外；呢個離散時間 tick 同 O213 時間投影／
物理演化嘅對應屬 O213 線」。

**O213 裁定（對應確認）**：

1. **O255 之 tick = t_hop = a/c**（1 leapfrog step = 1 site hop = 光錐步長；前沿速度 a/tick = c）。
   與 O213 `docs/12` §5.1 同一離散波方程：`ω(k) = 2√J·|sin(ka/2)|`，`a = λ_sync = 2πR_world/88`，
   `c = √J·a` ⟹ `t_hop = a/c = 1/√J`。兩 O 獨立同源一致（no-signaling 時間域版 = O213 離散色散之
   亮錐性質）。
2. **O213「幀」τ = 1/ω_ring = [1/(2 sin(π/88))]·t_hop = 14.0086 tick**（`docs/12` §5.3 C6；
   τ = 1/ω_ring、ω_ring = 2√J sin(π/88)；dev vs 14 = +0.0615%，🟡 事後性守則）。
   ⟹ **1 幀 = 14 個 O255 tick**。本輪重算確認：1/(2sin(π/88)) = 14.00861043（+0.0615%）；
   連續 88/(2π) = 14.00563499（+0.0402%）。
3. **O213 之 ℓ（L7 演化參數）≠ tick**：ℓ 係 RG 深度（N_ℓ = N_d·4^ℓ；1+z = 4^ℓ），**唔係時鐘**
   （`docs/01` §一：IDCM 冇外部時間）。故「tick → 時間投影」只落到「幀 = 14 tick」一層，
   唔進 L7 流參數 ℓ。
4. **判決**: 接受對應；O213 側記錄三層：**micro-tick（O255）= t_hop = a/c；幀（O213）= 14 tick
   （🟡）；ℓ（L7）= RG 深度（非時間）**。無新自由參數、無新結構常數。
   附註：O255 之 43 = N/2 − 1 信息載體（Nyquist 駐波 v_g=0 除外）與 O213 88-site 環一致，
   可作旁證（唔另立 claim）。

---

## 4. O86/N3 receipt（#3324）— N3 ξ 岔路補發

- N3（O86 docs/09 §2.4）：ξ 非最小耦合二元結構岔路 — ① 重力基本 ξ<1e-40 不可觀測（P1 作用域外）；
  ② 重力誘發 ξ = M_Pl²/(2⟨W⟩²) = 1.5567e39（效應恰 1/2）；**選擇 = 零錨 → O213**（與 R9 同源）。
- O213 側：`docs/14` §2 已收錄 N3；零錨 track 已推至第六輪 — scripts/15–19（46/46 PASS）＋ §12
  校外核實（O240 Q1 rem 定案：Trace = −30050/3 ∉ ℤ ⟹ monic ℤ 不存在；264 交叉橋
  Σγ² − B⟨W⟩² = 26 = L₆ − Σκ）。
- **收訖確認**（receipt），無新增求。

---

## 5. ★ O183（#7324）— OB2 錨點對稱破缺（新裁定）

**來源**: O183 `docs/02_anchor_audit.md`（2026-12-22）＋ OB2（`docs/01` §2）：
「W(i) 全部依 hop_from_cs = hop from 冷斑錨 node 0 ⟹ W 統計皆為『冷斑錨定下之條件值』，
其結構性裁決（定向係結構抑觀測輸入）屬 O213；請 O213 裁決：**錨點之對稱破缺有冇結構選定原則**」。

**O213 裁定**：

> **錨點（node 0 = 冷斑）之選定 = 觀測輸入；結構只給「有方向」＋「位置結構式」，唔給「邊個節點」。**
> **⟹ 冇結構選定原則**（transitivity 定理）。

1. **冇結構選定原則（證明）**：A₅ 60-節點 = **精確 I-軌道**（`docs/09` C6：proper 偏差 9.7e-5°；
   |I| = 60、|orbit| = 60）⟹ I 作用 **transitive**（stabilizer = 1）。任何 I-不變之結構量在 60 節點上
   取同值 ⟹ **唔可能**以結構揀出單一節點。⟹ 選「node 0」必經外部輸入 = 觀測（冷斑 Planck SMICA
   −134.2 μK，z = −3.25σ）。
2. **結構給的三樣**：
   - ① **定向（sense）係結構**：R5 手性 χ = ±2.670063°（偽標量；對稱群 I 全 proper，`docs/09` §4）——
     「邊個 sense 叫 forward」結構可判，唔需觀測。
   - ② **錨點位置有結構式**：`(209°, −57°) = (180+L₇, −(44+F₇))` EXACT（L₇=29、F₇=13、N_d=44；
     O182 裁定，`docs/13` §8）—— 觀測到嘅冷斑坐落喺結構允許的座標（本輪核：180+29=209、44+13=57）。
     注意：位置結構式 ≠ 結構選定節點（前者係觀測坐標反推之數值身份；後者被 transitivity 否決）。
   - ③ **錨點無關不變量**（可無條件使用）：hop 階梯 [1,4,8,11,12,11,8,4,1]、⟨hop⟩ = 4 = B、
     直徑 8 = 2B、M₄/M₀ = 7/15（O183 `docs/02` §3 已證兩錨逐桶相等）。
3. **對 O183 的結論**：
   - W(i) 統計（M1_W 等）＝ **「冷斑錨定條件值」**，只可標作 conditional / 探索級；按 OA1
     （W 加權無結構定義）亦未到預言級。修正錨點後 12/55 被否定（4.17°: +3.10/+2.89/+4.38%）
     與本裁定一致 —— O213 **無異議**。
   - 若日後要升格 W 統計為預言：須 (i) 由 Lagrangian 導出 W 權重（OA1），且 (ii) 用 anchor-independent
     統計或明示「條件於冷斑錨」。
4. **與 O182 §8 / `docs/13` §8 之關係（消歧）**：`docs/13` §8 講「位置屬結構」係指**位置數值身份**屬結構；
   本條講「**哪個節點被選為錨**」＝觀測輸入 —— 兩者層次不同，無矛盾。

---

## 6. 本輪 register 動作

- `handoff --pid O213 --target-pid O220 --receipt`（#1346 收據，ref `docs/13` §3）
- `handoff --pid O213 --target-pid O232 --receipt`（#1525 收據，ref `docs/13` §4）
- `handoff --pid O213 --target-pid O255 --receipt`（#2786 裁定，ref 本檔 §3）
- `handoff --pid O213 --target-pid O86/N3 --receipt`（#3324 收訖，ref 本檔 §4）
- `handoff --pid O213 --target-pid O183 --receipt`（#7324 裁定，ref 本檔 §5）

**結果**：`status --pid O213` 待承接 5 → **0**（incoming 6 全標 [已回應]）。
所有新事件 kind = `handoff_receipt` ⟹ 對方側永不計入待承接（零迴圈）。
