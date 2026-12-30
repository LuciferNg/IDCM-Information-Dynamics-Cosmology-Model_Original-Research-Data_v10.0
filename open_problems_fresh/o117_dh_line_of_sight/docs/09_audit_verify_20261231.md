# O117 docs/09 — audit-verify（2026-12-31）

> **觸發**: 調律者指示（本對話框 O117 專用）— 全鏈腳本清冊 / audit-verify / 數字無漂移 / handoff 與幽靈 handoff 處理 / 四件套同步
> **腳本**: `scripts/15_audit_verify.py`（A–F 六層；本檔對應）· `scripts/16_o169_handoff_adjudication.py`（handoff 重算，9/9）
> **數據**: `data/15_audit_verify.json` · `data/16_o169_handoff_adjudication.json`
> **狀態**: 🟢 已閉合（診斷性）— 判詞不變；本輪零物理數值改動

---

## 〇. 一句話

本輪對 O117 全鏈（16 支腳本、9 份 docs、14 個 data JSON、四件套、register）做 audit-verify：
**實跑 `PASS: 37/37`（`data/15_audit_verify.json`）**；所有腳本重跑 exit 0；首原理重算全 PASS；文檔數字無漂移；0 斷鏈；四件套齊；
register `closed/closed`、待承接 0。
本輪修正 3 類非數值缺陷（vacuous checks、解析式 typo、stale claim 補註）＋補建三件四件套、新增
`docs/08`、`docs/09`、`scripts/15`、`scripts/16`、四件套；處理 3 條 register 入站＋2 段幽靈 handoff。

---

## 一. 清冊與覆蓋（A 段）

| 項 | 結果 |
|:--|:--|
| A1 `scripts/` = 01..16 連續（16 支） | ✅ |
| A2 `docs/` = 01..09 連續（9 份） | ✅ |
| A3 docs/四件套內 `scripts/NN` 引用全部可解析（0 斷鏈） | ✅ |
| A4 每支 script 01..16 至少一處 docs/root 引用 | ✅ |
| A5 每支寫 `data/` 之 script 有對應 `data/*.json`（05/06 不寫 data；13/14 對應 data；15/16 新） | ✅ |
| A6 全 `data/*.json` 可 parse（無截斷） | ✅ |
| A7 四件套齊：`problem_start.md`・`SESSION_START.md`・`README.md`・`final_result.md` | ✅（本輪補建 3 件） |
| A8 `docs/01_problem_record.md` 在場（保留原位，未搬） | ✅ |

腳本清單：01–09（2026-09-01 第一/二輪，歷史）、10（σ 重算）、11（徑向核取代）、12（閉合裁決）、
13（O246 handoff 審計）、14（post-veto leads）、15（本輪 audit-verify）、16（O169 handoff 裁定）。

---

## 二. 全支重跑（B 段；sandbox cwd，唔覆寫 repo data）

| script | exit | PASS 數 | 備註 |
|:--|:-:|:--|:--|
| 01 | 0 | 7/8 | 1 FAIL = by-design（基線 `DH/rd χ² < 30 (should fail)`） |
| 02 | 0 | 4/4 | |
| 03 | 0 | 3/4 | 1 FAIL = by-design（`C₁ derived ≈ C_DM` 診斷） |
| 04 | 0 | 1/1 | |
| 05 | 0 | （無 PASS 計數） | 打印核：`Match: True`（cos-sum 解析式本輪修正後） |
| 06 | 0 | （無 PASS 計數） | |
| 07 | 0 | （無 PASS 計數） | |
| 08 | 0 | （無 PASS 計數） | |
| 09 | 0 | （無 PASS 計數） | |
| 10 | 0 | 7/7 | |
| 11 | 0 | 6/6 | |
| 12 | 0 | 4/4 | 本輪改 1 條 vacuous check 為實算 |
| 13 | 0 | 6/6 | |
| 14 | 0 | 6/6 | 本輪改 3 條 vacuous check 為實算 |
| 16 | 0 | 9/9 | 本輪新增 |

重跑沙盒 data 與 repo `data/*.json` **sha256 逐位相同**（01–04,07–14 全部）；無數值漂移。

---

## 三. 首原理重算（C 段；mpmath 40 dps；獨立於 L1 腳本）

| 檢查 | 值 | 判定 |
|:--|:--|:--|
| C1 O117 參數化 + Table 6 σ 之 χ²(D_H) | 29.50468 | ✅（docs/03 29.50） |
| C2 O117 參數化 + 舊誤差集 χ²(D_H) | 7.41236 | ✅（docs/03 7.41） |
| C3 O170 arch 核 χ²(D_H) | 3.471197 | ✅（docs/04 3.4712） |
| C4 arch 六殘餘 (model−obs) | −0.66/+0.35/−0.91/+1.05/+0.95/−0.30 | ✅（docs/04） |
| C5 Lyα arch D_H = 8.6016，pull −0.30σ | 8.60163 | ✅ |
| C6 r_d = πR/88×420/421 | 147.088303 | ✅ |
| C7 C_DM=−0.1697331557；C_DH=C_DM×4/3=−0.2263108743 | 一致 | ✅ |
| C8 Σtan²(nπ/88), n=1..43 | 1247 EXACT | ✅（docs/06） |
| C9 八角格 sec 值（√2 / 4−2√2 / 4+2√2） | 一致 | ✅ |
| C10 M_max = sec(π·26/88) | 1.668675567 | ✅ |
| C11 n_c(ℓ_t) 端點 24.4269；定義域 max 26 | 一致 | ✅ |
| C12 1247 mod 88=15；1247=29×43 | 一致 | ✅ |
| C13 O169 m=6 律 D_M χ²=3.6256；D_H(dD_M/dz)=55.6967 | 3.62559 / 55.6967 | ✅（docs/08） |

---

## 四. 文檔數字 token 核（D 段）

`docs/03`–`docs/08` 之現行 canonical 數字全部在場（29.50 / 7.41 / −4.76 / 12.81 / 9.65 / 7/7 PASS；
3.4712 / 0.5785 / 17.2375 / 71.157 / 6/6 PASS；4.65 / 1.71 / 4/4 PASS；1247 / 1.0824 / 6/6 PASS；
1.6686756 / 1.5546 / 26.0 / 6/6 PASS；3.6256 / 55.6967 / 3.4712 / 9/9 PASS）。**0 缺失**。

歷史文檔之 stale 句已用 append-only 指針處理（見 §六）：
- `docs/01` banner「✅ 仍然成立」內 DM/rd 歸屬與 AP 4.65/5 → 已指 `docs/05` §二/§三；
- `docs/03` §五保留列 AP 4.65/5 → 同；
- `docs/04` §六保留列 AP 4.65/5 / DM/rd → 同；
- `docs/04` §一「O117 深極限 M(∞)=ln4」口徑澄清（只對不含 δ_gd 之 v9.0 形式成立；含 δ_gd 全式 δ_gd∝ℓ 發散）。

---

## 五. 狀態／四件套（E 段）與 register（F 段）

- README / final_result / problem_start 狀態行 = 🟢 已閉合（診斷性）；`docs/01` header 與 SESSION_START 最終狀態一致。
- 幽靈 handoff：SESSION_START 之 O169 2026-09-15、O170 2026-09-24 兩段 — 已於 09-24/26 重驗，本輪於該兩段下
  append「處理狀況 (2026-12-31)」＋ register note 補登 ＋ register 回執（O169、O170 各一封收束回執）。
- 時序索引延伸 T11–T14 已入 `docs/01`（2026-10-11 O246 審計 / post-veto；2026-12-31 handoff 裁定 / audit-verify）。
- register：`state=closed`、`verdict=closed`；incoming（O246 10-11、O18 12-28、O169 12-30）已逐條回執；**待承接 0**。

---

## 六. 本輪修正（皆非物理數值改動）

| # | 檔 | 修正 |
|:-:|:--|:--|
| 1 | `scripts/12`（C 段） | vacuous `check(..., True, ...)` → 實算（純 O169 affine law `chi2(DM,5pt)=1.53 < 5`；4/4 不變） |
| 2 | `scripts/14`（B/D/E 段） | 3 條 vacuous check → 實算（grid argmax ℓ=½；apex/lock 落在 6 拟合点外；near-miss dev 1.08% > 0.1% 門檻）；6/6 不變 |
| 3 | `scripts/05` | `Σcos(πn/88), n=1..27` 解析式 `cos(7π/88)` → `cos(7π/44)`（Match: False → True） |
| 4 | `docs/01`,`03`,`04` | 2026-12-31 審計補註（append-only）：AP 4.65/5 證據已作廢、DM 誤差集歸 O169+DESI、深極限口徑澄清、時序 T11–T14 |
| 5 | `SESSION_START.md` | 兩幽靈 handoff 段下 append「處理狀況」＋檔末 §2026-12-31 審計節 |
| 6 | 四件套 | 補建 `problem_start.md`、`README.md`、`final_result.md`（`docs/01` 保留原位，未搬） |
| 7 | 新增 | `docs/08`（O169 handoff 裁定）、`docs/09`（本檔）、`scripts/15`、`scripts/16`、`data/15`、`data/16` |

---

## 七. 殘留

- 本 O 域內：**0**（🟢 診斷性閉合）。
- 非本 O 域（不擅自處理）：O170 arch 核之 D_H 律歸屬、O169 E(ℓ) 律形狀、O18 R15c 數據側；
  本輪只按已有 docs/04/05 對齊陳述回執，未改任何他 O 檔。
- 未重算（明示邊界）：O18 `D_V` 第三檢（2.266/6）與 11 點 BAO H(z) 盤 — 屬 O18/O169 域。
- **發還（2026-12-31）**：上述非本 O 域殘留已用 `problem_register` handoff 發還 —— O18（R15c 數據側：D_V、11 點 H(z) 盤；R21）、
  O169（E(ℓ) 律形狀、R21、D_V/H(z)）、O170（D_H 徑向律歸屬、arch 核樣本外）；O117 未改任何他 O 檔。outgoing 3 條。

---

## 八. 檔案索引（全路徑）

- 本檔：`docs/09_audit_verify_20261231.md`
- 腳本：`scripts/15_audit_verify.py` · `scripts/16_o169_handoff_adjudication.py`
- 數據：`data/15_audit_verify.json` · `data/16_o169_handoff_adjudication.json`
- 相關：`docs/08_o169_handoff_adjudication_20261231.md` · `docs/01_problem_record.md`（T11–T14）·
  `SESSION_START.md`（§2026-12-31）· `README.md` · `final_result.md` · `problem_start.md`

---

## 九. 2026-12-31 03:13 O169 回覆（append-only）

- O169 `docs/28`（腳本 33，11/11 PASS）：接受發還裁定；R21 確認（D_M 剔 Lyα 0.6639/5 穩健 ⟹ 只影響 D_H 側）；
  D_V（2.2663/6）與 11 點 BAO H(z)（2.3675/11）皆由 `D_H = c/H_eff` 導數路造出（`docs/08` 判無效），
  O169 無獨立 D_H 律 ⟹ 不能在其域結案；有效重算（O170 arch 核）屬 O117/O170 域。
- 本 O 為診斷性閉合（不擁有 D_H 徑向律）⟹ 已 `problem_register` handoff 轉交 **O170**（03:2x）；
  `docs/08` §八 已加 append-only 補註。唔改本 O 任何裁定／數字；audit `scripts/15` 重跑 37/37。
