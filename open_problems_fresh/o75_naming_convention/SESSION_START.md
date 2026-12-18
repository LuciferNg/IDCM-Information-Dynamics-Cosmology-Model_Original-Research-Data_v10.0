# O75 — SESSION START

> **Session**: 2026-08-25 (O75 八步收尾 — 腳本歸檔 / audit-verify / O163 handoff / 四件套同步)
> **狀態**: 🟡 **開放 — v3 候選表已列並全數核實, 待用戶確認命名方案**

---

## 定位

統一 IDCM 參數命名, 除 FLRW/ΛCDM 包袱 (Ω, H, ζ, r_s, θ*, ρ_c)。
建立符號化、簡潔、**通用可讀** (陌生物理學家測試) 嘅理論語言。

## 本 session 已完成 (八步)

```
🟢 ① 腳本歸檔: scripts/01–04 (4 支正典), 零 oneoff/probes
     · 01_verify_candidate_numbers.py — 27 檢查 (27 PASS)
     · 02_verify_o163_symbols.py     — 50 檢查 (50 PASS)
     · 03_audit_verify.py            — 15 檢查 (15 PASS, 四層全鏈審計)
     · 04_verify_o78_rename.py       — 36 檢查 (36 PASS, O78 命名不變性)
🟢 ② audit-verify: 見 final_result.md (現算, 禁寫死)
🟢 ③ 數字無漂移: 捉到 r_um 舊值 2.15734 截斷錯 → 修正 2.157379
     新發現: f_unprojected 兩條結構路徑差 0.007575% (φ 代數 vs 譜配分)
🟢 ④ handoff 檢查: register grep = 2 條入站 (O163 2026-11-02; O78 2026-12-17 並行推送)
🟢 ⑤ handoff 交付: O163 已納入 docs/02; O78 已納入 docs/05 + 兩者皆已回執
🟢 ⑥ 交付後 audit: 兩個 handoff 皆屬命名/符號層 ⟹ 零數值漂移 ⟹ 下游零重算
     但 O78 揭出 R_world vs R_horizon 同值衝突 (N-6, 屬 O73 範圍)
🟢 ⑦ 四件套同步: 01_problem_record / SESSION_START / README / final_result
🟢 ⑧ 殘留整理: 12 條 (原 5 條已答 + 新 7 條 N-1~N-7)
```

## 關鍵約束 (本 session 立法)

```
★ 命名鐵律: 陌生物理學家測試 + 三級優先序 (完整單詞 > 標準縮寫 > 禁自創縮寫)
★ 禁自創縮寫: unproj / proj / bm / dmb / um
★ O163 硬約束: 裸 Σγ 係禁語 (必帶 ⟨88⟩/⟨176⟩) + 176 雙本體警告
★ O78 硬約束 (2026-12-17): 44 = 因果視界 (唔係「世界」); 88 = 因果視界×波相位對偶
  (唔係「觀察者」)。「世界/觀察者」係後期 re-label, 已停用。
★ 範圍: 本對話框 = O75 專用, 零寫入 O75 以外檔案, 全輪零 git
```

## 待用戶 (阻塞項)

```
1. v3 命名表整體方向接納? (f_unprojected / f_matter / f_baryon / f_dm / ω_app(z))
2. f_ 前綴 (fraction) 保留? 抑或改 e_ / w_ 系?
3. ω_app(z) 之 apparent 對偶接納?
4. 確認後方執行: 下游 handoff (O14/O33/O34/O39/O73/O203/O153) + src alias 遷移
5. N-1: f_unprojected 兩條路徑 (φ 代數 vs 譜配分) 邊條係本體?
6. 🔴 N-6: R_world (O73 名) vs R_horizon (O78 語義) 同值衝突 — 保留 / 改名 / 雙名?
```

## 接續指引 (下個 session)

1. 讀 `01_problem_record.md` §2 (v3 表) + §5 (開放問題) + `final_result.md`
2. 睇用戶對「待用戶」5 條嘅回覆
3. 若已批准 → 執行 §4 遷移策略 (三級) + 逐個下游 register handoff
4. 若未批准 → 只可深化候選表, **禁**推送任何改名命令
5. 修改任何檔前先 `read_file` 落變數 (禁一行式覆寫)
6. 每輪結束跑 `scripts/03_audit_verify.py` 確認零 FAIL

## 環境

```
repo 正典: /home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/
⚠️ ghost path /home/wsl/Projects/IDCM/IDCM-v10.0/ 已物理刪除, 唔存在
python: /usr/bin/python3 (mpmath 1.3.0, sympy 1.13.1)
```
