# O268 SESSION_START — L-QFT 散射：細化流極限下之散射振幅與 S 矩陣

<!-- registry
pid:     O268
title:   L-QFT 散射：細化流極限下之散射振幅與 S 矩陣（continuum-limit scattering）
state:   registered
verdict: -
flags:   opened-only (no derivation); prereq O221 L/L-WP; discrete precedent O244/O125/O231-Q1
owner:   O268
created: 2026-12-28
updated: 2026-12-28
prereq:  O221, O244, O125, O231, O140
source:  調律者指令 2026-12-28（O221 殘留「L-QFT 散射」獨立成 O；只開不做）
-->

> **Session**: 2026-12-28（新建立 — 調律者明示：O221 殘留 L-QFT 散射獨立成 O）
> **狀態**: 📄 **registered（只開不做）** — 推導未開始
> **來源**: 調律者 2026-12-28「L-QFT 開新O, 其餘繼續在O221內」
> **前置**: O221 · O244 · O125 · O231 · O140（並列 O139）
> **位置**: `open_problems_fresh/o268_l_qft_s_continuum_limit_scattering/`

---

## 一、接手起點

**未開始推導（只開不做）。** 本 session 只完成開題：

1. 由 O221 殘留表抽出「L-QFT 散射」一項（O221 docs/30 明記「散射幅、φ⁴ 相互作用未做」）。
2. 建 `01_problem_record.md`（問題陳述、邊界、初始開放問題 LQ1–LQ6、驗證標準）、四件套骨架。
3. `problem_register` 註冊 `v10.0/O268`（state = registered）。

## 二、已知起點（引 O221，不重推）

- **極限程序 L**：M → 4M、a → a/4、√J → 4√J；x = πn/M = ka/2；ω_n = c k_n sin(x)/x（O221 docs/01–02）。
- **L-WP 波包**已做（O221 docs/30/32/33）；**散射 = 零**（O221 docs/30 明記缺口）。
- **離散層前例**：O244（FSR-QFT）、O125、O231/Q1（closed）。
- **簽名**（Euclidean→Lorentzian）仍為輸入 🔴（O221 U3-4）。

## 三、範圍（邊界）

| 類 | 內容 |
|:--|:--|
| 範圍內 | ℓ→∞ 連續層：漸近態、S 矩陣、2→2 振幅、么正性、截面、判據 |
| 範圍外 | FSR 離散 QFT（O244）｜L-WP（O221 docs/30）｜質量譜（O137 系） |

## 四、下一步（起手命令）

1. 讀 O221 docs/30、32、33（L-WP 之極限結構）＋ O244 final_result（離散 FSR-QFT 之費曼規則）。
2. 預註冊 LQ1（漸近態定義）之判據文件（見數前凍結）。
3. 開 `scripts/01_*` 做 ℓ→∞ 極限之散射量第一輪。

---

**狀態**：`registered`（只開不做）。本檔為開題快照，**唔係**狀態權威（以 `problem_register` 為準）。
