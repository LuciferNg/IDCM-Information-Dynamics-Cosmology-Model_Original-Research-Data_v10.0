# O207 — 玻色質量塔 (Boson Mass Tower: m_n = M₀√γ_n)

> **日期**: 2026-09-21
> **狀態**: 🔴 **已註冊 — 未開始推導**（bootstrap 層；新 session 處理）
> ⚠️ 2026-11-04 註: 以上為 bootstrap 原文（保留）。**現狀見 §六**: 🟢 主體閉合 + 全鏈審計 23/23。
> **來源**: 移交自 O206 第五輪（2026-09-21 玻色子扇區審計，`o206/docs/14_boson_sector.md`）；
>   用戶指示「玻色塔應開新O新session處理」
> **前置**: O37 → O38 → O39 → O82 → O83 → O164 → O204 → O206
> **編號註記**: 205 係墓碑（原 O205 已併入 O159）；206 為 O206 ⟹ 本 O 用 **207**
> **⚠️ 開新 O 授權**: 用戶明示批准（2026-09-21），符合「開新 O 必須用戶明示批准」紀律

---

## 一、問題

**結構診斷（O206 第五輪，2026-09-21）**：

```
★ IDCM 一直有玻色子扇區 (= W-field): O37/O38/O39 (Lagrangian/凝聚) → O204 (構成/分解) → O83 (傳播子)
★ 玻色質量塔 m_n = M₀√γ_n (O204) — 一個公式 44 個預言, 零自由參數
★ 但從未盲測: O204 docs/09 §C3 = 🔴 FAIL「未有專屬盲測協定」
   現有協定只鎖 m₇ = 13.8002 ± 0.0005 MeV (唯一盲測目標)
★ O206 F1 已為塔提供結構基礎: 鏈之【動態】頻率 ω_n = √γ_n = 2sin(πn/88) (逐模不同, 44/44)
   而唔係 O169 之 fiducial 共同值 μ² (兩者係唔同量, 見 O206 docs/14 §二)
```

**核心宣稱（待檢驗）**：玻色塔 m_n = M₀√γ_n 係 IDCM 之**玻色子質量譜**，
其 44 個模式對應可檢定之物理物件（輕玻色子 / 暗扇區），而唔係 SM 電弱玻色子。

**★ 核心目標（2026-09-22 調律者指示）**：**玻色子質量譜分解** —
將 m_n = M₀√γ_n 完整分解成譜學組件, 對照 O137 Decoupling (M = Γ·Φ):
```
m_n = M₀ · ω_n · C_b = M₀ · √γ_n · 1 = M₀ · 2sin(πn/88), n = 1..44
  L1 尺度層: M₀ = 27.900915 MeV (O38)
  L2 譜層:   ω_n = √γ_n (K_Chain 頻率譜 = 傳播子極點 O83)
  L3 形狀層: C_b = 1 (玻色 Z₂-偶世界介質, 無 CY₃ 投影修正)
  L4 結構層: 21 配對 + 不動點 + 邊界 (docs/02)
  L5 場論層: m_n·G_n(0) = M₀/2 (docs/03)
質量平方譜: m_n² = M₀²·γ_n — 質量平方 = 尺度² × 鏈譜能量
對照費米:   m_f = M₀·γ_n·C_f (O137) — 玻色用頻率 √γ, 費米用能量 γ × 形狀
```

---

## 二、已確立之結構（全部有出處，可直接引用）

```
🟢 玻色塔: m_n = M₀√γ_n, n = 1..44; M₀ = 27.900915 MeV (O38); γ_n = 4sin²(πn/88)
🟢 塔範圍: [1.9917, 55.8018] MeV (跨度 28.0×) — 【MeV 尺度輕扇區】
🟢 m₇ = 13.800155 MeV (O204 DM 候選; O204 docs/11 預註冊盲測協定)
🟢 徑向模: V''(W₀) = 4μ² = 8 ⟹ m_δW = M₀/2 = 13.9505 MeV (O204 T3/L3)
🟢 Goldstone: m_θ = 0 EXACT (相位模; 導數耦合保護, O204 T4 + U7 閉合)
🟢 傳播子: G_n(0) = 1/(2ω_n), ω_n = √γ_n (O83, 58/58 PASS); C_ℓ = Σ w_n²·G_n(0)·δ_{ℓ,ℓ_n}
🟢 質量-頻率鎖: m_n = h_eff·f_n, f_n ∝ √γ_n (O164 docs/04, 44/44 dev 2.7e-51)
🟢 ★★ 費米/玻色結構分離: X = diag(i−⟨i⟩) 之對角【精確零】⟹ 純 Z₂-奇
   ⟹ 費米子質量機制 (|Δm| 用 X 非對角元) 結構上觸唔到玻色扇區 (O206 docs/14 §三)
🟢 玻色扇區 = Z₂-偶 (不動點 n=22: γ_22 = μ² = 2); Σγ_even = 46
🟢 費米子質量 = 玻色子交換: m_n = κ²·ω_n, κ² = M₀ (O82 Q8/N5)
🔴 玻色塔盲測協定 (O204 docs/09 C3 = FAIL; 只鎖 m₇)
🔴 SM 電弱玻色子 W/Z/H 唔落喺塔上 (所需 n = 4.593 / 5.217 / 7.204, 全部非整數)
🔴 W/Z/H 質量值在 IDCM 中【未推導】 (O86 N6 只有 λ_WH ≡ λ_self = 2/123, 明示「非 P1 推導」)
```

---

## 三、未確立（🔴 開放問題）

```
🔴 B1 盲測協定 — 44 個模式只有 m₇ 有檢定路徑; 其餘 43 項如何獨立檢定?
   候選: 暗物質直接探測 (m₇ = 13.8 MeV) / 輕玻色子搜尋 / 星系尺度效應
🔴 B2 尺度起源 — 為何塔住 MeV 而 SM 電弱玻色子住 GeV? (標度差 ~10³)
   M₀ 之來源 (O38) 與 v_EW = 246.22 GeV 之關係未建立
🔴 B3 模式物理身份 — 44 個塔模式對應咩物件? 係唔係全部物理?
   (n=44 Nyquist 塔頂 = 55.80 MeV; n=1 = 1.99 MeV)
🔴 B4 與費米子之交互 — O82 之 m_f = κ²ω_n 只用費米子模; 玻色塔模式如何參與?
   ★ O206 已證 Z₂ 分離 (X 無對角) ⟹ 交互必經另一算子 (唔係位置算子) — 係咩?
🔴 B5 Goldstone 熱歷史 — θ 之宇宙學角色 (O204 U7 判為時鐘座標; 若熱化則 ΔN_eff = 2.20 ~13σ 排除)
🔴 B6 與 CY₃ 鏡頭之關係 — 塔之焦距 detent 係咩? (費米子側用 88; 玻色子側未定)
   ⚠️ O156/O162 已立: 焦距 detent {55, 88, 176} = h¹¹+{f_proj, F₆, 3F₆} (CY₃ 鏡頭)
🔴 B7 塔 vs 傳播子極點 — O83 之 G_n(0) 與 O204 之 m_n 係同一譜但唔同函數;
   「質量」與「傳播子極點」之精確對應未寫成場論陳述
```

---

## 四、攻擊路線

```
1. 【最平, 先做】B1 盲測協定 — 建 44 模式之檢定表: 每個模式之
   觀測通道 (DM 探測截面 / 輕玻色子搜尋 / 星系動力學 / CMB 額外輻射),
   附所需靈敏度 + 現時實驗狀態 (參考 O204 docs/11 之 m₇ 預註冊格式)
2. B3 模式身份 — 由 Z₂ 偶扇區結構 (γ_22 = μ² 不動點) 分類 44 模式
   (不動點 / 配對 (n, 44−n) / 邊界), 檢驗是否有結構性三分
3. B6 焦距 — 用 O156/O162 之 CY₃ 鏡頭框架定玻色扇區之 detent;
   塔之 √γ_n 係 sine 度量 (O156 docs/07: ω_n(N) = 2sin(nπ/N)) ⟹ N = 88 定其他?
4. B2 尺度 — M₀ (MeV) vs v_EW (GeV): 檢驗 M₀·φ^k 或 M₀·N 級數能否達 v_EW
   ⚠️ 必須 null test (φ-冪陷阱, 見 O206 docs/12 §C 池子 null 方法)
5. B4 交互算子 — 由 Z₂ 分離出發, 搵費米-玻色耦合之算子 (對角或雙線性)
6. B7 場論陳述 — 寫 G_n(0) 與 m_n 之精確關係 (pole vs mass-shell)
```

---

## 五、驗證標準

```
✅ B1 完成條件: 44 模式之檢定表建立, 至少一個模式有現行實驗可判定之預言
✅ B3 完成條件: 模式身份分類有結構來源 (非枚舉)
✅ B6 完成條件: 玻色扇區之焦距 detent 由 CY₃ 不變量導出 (零新參數)
✅ B2 完成條件: MeV↔GeV 標度差有結構解釋, 或明確證偽
✅ 閉合條件: 塔至少一項獲觀測支持, 或明確證偽塔假說
✅ 方法論紀律 (繼承 O136 五判準 + O206 新增):
   ① 範圍命中唔係證據 ② 置換 null 退化 ③ 度量必用對數 (冪律)
   ④ 參數可辨識性 (ΔRMS < σ ⟹ 不可辨識) ⑤ 過度吻合 (吻合優於輸入精度 ⟹ 反解)
   ⑥ ★ 池子 null (O206 docs/12 §C): 任何「命中結構值」必須對 607+ 表達式池做 null
   ⑦ ★ 扇區分離檢查 (O206 docs/14 §三): 用算子前先查其宇稱/對角性
   ⑧ 零新常數; 禁 φ-power fitting; 禁後驗湊算子
```

---

## 六、狀態

```
🟢 主體閉合 (2026-09-21/22, 11 計算 scripts + 1 移交 script:
   01-04 (44/44) + 05 審計 (62/62) + 06 (8/8) + 07 (15/15) + 08 (10/10)
   + 09 (8/8) + 10 (11/11) + 11 (5/5) + 12 移交)
   B1 盲測協定 ✅ | B3 模式身份 ✅ | B4 交互算子 ✅ | B5 Goldstone 熱歷史 ✅ (引用 O204 U7)
   B6 焦距 ✅ | B7 場論陳述 ✅ | B2 標度 🔴 誠實負結果 (兩獨立錨)
   ★ 核心目標質量譜分解 ✅ (docs/07)
⭐ 優先度: ★★（玻色扇區之唯一開放項; 費米側已於 O206 收尾）
🔴 剩餘: B2 標度差無結構解釋 (屬 O85/O86 SM 電弱鏈範圍, 已移交 O85)
🟡 塔假說存活 (2026-09-22 塔觀察已執行: 質量窗掃描完成, 零訊號, 未排除;
   映射機制已建 docs/11: φ_n=scalar → NA64 ε_S; 耦合歸一化 = B4 延伸, 已移交
   O82/O86/O137/O204)
🔴 巧合線索 4²+5²+7²=90 已關閉 (2026-09-22 look-elsewhere: 2 三元組含 {1,5,8},
   結構池 2 命中 = 隨機期望 ~2.4/值 ⟹ 巧合級, 唔移交 O209)
✅ O206 交接已處理 (2026-09-21 第二輪): 模式重合 {4,5,7} 動機消失 (A₅ 偽影);
   OPEN-4 由 O206 docs/26 收束; 新 🟡 巧合線索 4²+5²+7²=90=Σγ (無機制)
⚠️ 2026-09-21 第一輪: 已建 scripts/ data/ docs/ (由本 session 建立, 遵 SESSION_START 交接)
⚠️ 2026-09-21 審計: 修正 PASS 計數 (53→44: 14+12+9+9; docs/05 係引用無 script)
⚠️ 2026-09-21 第二輪: scripts/06 交接處理 8/8 PASS; docs/06; 時序索引更新
⚠️ 2026-09-22 第三輪: scripts/07 質量譜分解 15/15; docs/07
⚠️ 2026-09-22 第四輪: scripts/08 塔觀察 10/10 + 09 巧合 8/8 + 10 Gemini 11/11
   + 11 映射 5/5 + 12 移交; docs/08-11
⚠️ 2026-11-04 第五輪 (六項指令審計):
   全鏈審計 scripts/13 23/23 (L1 11 scripts 決定性; L2 12 獨立重算; L3 8 文檔;
   L3b 67 token 分類, 1 真漂移 docs/04 期望 4.5→0.45 已修)
   採納驗證 scripts/17 19/19: O86/P1a ✅ (y₇=7.9264e-5 結構數) + O137 T4 ✅
   (C_b=1 結構必然; ⚠️ 其「88-site Σγ_even=90」實算 88, 數字更正)
   下游: docs/07/08/11 附註; 無結論反轉
   交接: O86 ✅closed / O137 ✅已答 / O82 🔴 / O85 🔴 / O204 🔴；2026-11-04 新規則跨 O 用 Register：已正式 handoff 至 O85/O82/O204/O137 + O207 note
   開放問題全清單 → docs/13 (A 3 項 / B 3 項 / C 2 項 / D 4 項)
   ⚠️ 事故: scripts/13 首跑遞歸執行 scripts/12 ⟹ 5 外部 SESSION_START 重複 append;
   已修復 (scripts/14-16, 備份 data/backup/), 詳 docs/12 §五
```

### 推導時序索引

| 時間 | Script | 結果 | 記錄 doc |
|:-----|:-------|:-----|:---------|
| 09-21 | `scripts/01_tower_blindtest_protocol.py` | 14/14 PASS | docs/01 B1 |
| 09-21 | `scripts/02_mode_identity.py` | 12/12 PASS | docs/02 B3 |
| 09-21 | `scripts/03_focal_pole.py` | 9/9 PASS | docs/03 B6+B7 |
| 09-21 | `scripts/04_scale_interaction.py` | 9/9 PASS | docs/04 B2+B4 |
| 09-21 | (引用 O204 U7) | — | docs/05 B5 |
| 09-21 | `scripts/05_doc_crosscheck.py`（閉合審計, 2026-09-22 擴展至 docs/01-11） | 62/62 PASS | docs/01-11 全部核對 |
| 09-21 | `scripts/06_handover_processing.py`（O206 交接處理） | 8/8 PASS | docs/06 模式重合+OPEN-4 |
| 09-22 | `scripts/07_mass_spectrum_decomposition.py`（核心目標: 質量譜分解） | 15/15 PASS | docs/07 五層分解 |
| 09-22 | `scripts/08_tower_observation.py`（塔觀察執行） | 10/10 PASS | docs/08 m₇ vs 現行實驗 |
| 09-22 | `scripts/09_coincidence_90.py`（巧合線索 look-elsewhere） | 8/8 PASS | docs/09 巧合關閉 |
| 09-22 | `scripts/10_gemini_check.py`（Gemini 修正核實 G1/G2/G3） | 11/11 PASS | docs/10 m₇ 生存狀態更新 |
| 09-22 | `scripts/11_mapping_mechanism.py`（映射機制: m₇→NA64 scalar） | 5/5 PASS | docs/11 映射方案 |
| 09-22 | `scripts/12_cross_o_handover.py`（跨 O 移交: B4 延伸 5 目標） | — | 移交 O82/O85/O86/O137/O204 |
| 11-04 | `scripts/13_full_chain_audit.py`（全鏈審計 L1/L2/L3/L3b） | 23/23 PASS | docs/12 §一 |
| 11-04 | `scripts/14–16`（重複 append 事故修復，見 docs/12 §五） | 5 檔各 1 塊 | docs/12 §五 |
| 11-04 | `scripts/17_adoption_verification.py`（採納 O86/P1a + O137 T4） | 19/19 PASS | docs/12 §三 + docs/07/08/11 附註 |

依賴鏈: O37→O38→O39→O82→O83→O164→O204→O206→**O207**（B4 引用 O86 N5）

---

## 七、相關文件

**上游（依賴）**
- `o204_wfield_constitution/final_result.md` — 玻色塔 m_n = M₀√γ_n; m_δW; Goldstone
- `o204_wfield_constitution/docs/09_closure_criteria_audit.md` — C3 盲測 FAIL 原文
- `o204_wfield_constitution/docs/11_fifth_round_closure.md` — m₇ 預註冊協定
- `o83_correlator_cmb/docs/02_derivation_record.md` — 傳播子 G_n(0) = 1/(2ω_n)
- `o164_world_as_beat/docs/04_mass_frequency_lock.md` — 質量-頻率鎖 h_eff
- `o82_mass_generation/` — 費米子質量 = 玻色子交換 (κ² = M₀)
- `o156_rge_first_principles/docs/07,09` + `o162_projection_optical_defects/docs/02` — CY₃ 鏡頭 / 焦距 detent
- `o86_sm_gr_coupling/docs/04_open_problem_closure.md` — λ_WH ≡ λ_self; W/Z/H 未推導

**來源 O（本 O 之診斷）**
- `o206_per_mode_frequency/docs/14_boson_sector.md` — 玻色子扇區審計 + Z₂ 分離定理
- `o206_per_mode_frequency/scripts/12_boson_sector.py` (10/10 PASS)

**範圍警告（唔做）**
- ❌ 唔做費米子質量映射層 (屬 O206; 已於 O206 docs/12 收尾)
- ❌ 唔做 SM 電弱對稱破缺鏈 (屬 O85)
- ❌ 唔改任何上游檔案

---

## 遷移註記（2026-12-21, AUDIT）

以下一次性跨記錄工具已移出 `scripts/`（避免每次執行污染他人四件套），並加雙旗標硬閘：
無 `--apply --i-know-this-writes-other-records` 時 **exit 1、零寫入**。

- `o207_boson_mass_tower/scripts/12_cross_o_handover.py`
  → `o207_boson_mass_tower/data/oneoff/12_cross_o_handover.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o207_boson_mass_tower/scripts/14_remediate_duplicate_appends.py`
  → `o207_boson_mass_tower/data/oneoff/14_remediate_duplicate_appends.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o207_boson_mass_tower/scripts/15_remediate_dedup_v2.py`
  → `o207_boson_mass_tower/data/oneoff/15_remediate_dedup_v2.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o207_boson_mass_tower/scripts/16_remediate_final.py`
  → `o207_boson_mass_tower/data/oneoff/16_remediate_final.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）
- `o207_boson_mass_tower/scripts/18_final_dedup.py`
  → `o207_boson_mass_tower/data/oneoff/18_final_dedup.py`（加 `--apply --i-know-this-writes-other-records` 硬閘）

> 移出原因與完整清單見 `problem_register` 2026-12-21 事件；本節只記錄路徑變更。
