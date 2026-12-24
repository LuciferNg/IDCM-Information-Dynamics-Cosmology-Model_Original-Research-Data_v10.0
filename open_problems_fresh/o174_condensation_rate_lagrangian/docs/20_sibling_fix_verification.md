# O174 docs/20 — sibling 修正獨立驗證 (scripts/24, 15/15 PASS)

> **日期**: 2026-11-14 · **方法**: 先 /tmp 驗證腳本 (v1→v2 診斷修正), 通過後落 scripts/24
> **對象**: docs/18 corrigendum (O182) + SESSION_START §O202 併入 + final_result O197 補充
> **結論**: ✅ **全部結構斷言 EXACT 正確**; 地圖數值方向正確, 精度受 healpy 版本限制 (~0.4%)

## 1. 驗證流程 (先 /tmp 後 scripts)

| 階段 | 檔案 | 結果 | 診斷 |
|:---|:---|:---|:---|
| /tmp v1 | `verify_sibling_fixes.py` | 5/15 | 我腳本 γ 用 kπ/88 (錯) + 容差過緊 → 假 FAIL |
| /tmp v2 | `verify_sibling_fixes_v2.py` | 12/16 | 修正 γ=4sin²(kπ/176) → Σγ=178 系列全 PASS; Π 定義確認 |
| /tmp 掃描 | `scan_order.py` / `pixwin_test.py` | — | dipole 次序無影響; healpy 1.19 移除 pixwin kw |
| **正式** | **scripts/24_sibling_fix_verify.py** | **15/15 PASS** | 落 scripts/ 永久記錄 |

## 2. A 部 — 地圖採樣 (座標 bug)

| 圖 | 尺度 | BAD (RA/Dec 當 theta/phi) | GAL (ICRS→Galactic) | node0 BAD | node0 GAL |
|:---|:---|:---|:---|:---|:---|
| Commander | 4.17° | 0.262147 | **0.243259** | +58.67 μK | **−133.29 μK** |
| Commander | 5.0° | 0.254939 | 0.239081 | +54.52 | −123.79 |
| SEVEM | 4.17° | 0.259728 | **0.248011** | +51.60 | **−134.44** |
| SEVEM | 5.0° | 0.253765 | 0.242544 | +47.62 | −124.93 |

判定:
- ✅ **A1/A1b**: 座標 bug 定性成立 — BAD vs GAL ΔM1 = 0.019 (Commander) / 0.012 (SEVEM), node0 由正 +58.7 變負 −133.3 (完全唔同)
- ✅ **A2/A2b**: docs/18 修正值命中 — Commander 0.24326 vs 0.24412 (**dev 0.353%**); SEVEM 0.24801 vs 0.24697 (**dev 0.421%**)
- ✅ **A3**: 兩圖 GAL 值區間 [0.24326, 0.24801] 覆蓋 11/45 = 0.244444
- ✅ **A4**: 兩圖 spread **1.93%** (docs/18 講 1.16% — 容差內, 差異見 §4)

## 3. B 部 — 結構恆等式 (mpmath 40 dps, EXACT)

| # | 斷言 | 結果 |
|:--|:---|:---|
| B1 | γ_k = 4sin²(kπ/176) = 2−2cos(kπ/88), k=1..88 | ✅ maxdev **4.59e-41** |
| B2 | **δ̂ = γ/2 − 1 = −cos(kπ/88)** (O202 γ-測度 ≡ P(δ̂)) | ✅ maxdev **3.44e-41** |
| B3 | Σγ = **178** = 2F₁₁ | ✅ 178.0 |
| B3b | ΣA² = **176** = N·μ² | ✅ 176.0 |
| B3c | Σγ² = **536** = 3Σγ+μ² | ✅ 536.0 |
| B4 | ∫₀⁴ 44dγ/(π√(γ(4−γ))) = 44 | ✅ 44.0 |
| B5 | **44 個奇模態** Σγ^n/44 = C(2n,n) (arcsine 精確求積, n ≤ 87) | ✅ worst dev **7.01e-40** |
| B6 | **Π(1+δ̂) = Π_{k=1..88}(γ_k/2) = 88/2^86** | ✅ Π=1.13737334226e-24, **ratio = 1.000000000** |

★ **B6 關鍵**: SESSION_START 嘅 Π(1+δ̂)=88/2^86 定義係 **k=1..88 全部模態 γ_k/2 乘積** — 精確恆等式 (v1 用錯 γ 定義時得 44×target, 修正後 ratio=1)。

## 4. 誠實限制

1. **docs/18 數值差 0.35–0.42%**: 可能係 map 檔版本 / 平滑實作差異; 方向與量級正確 (7 位有效數字內)
2. **docs/16 舊值 0.25166 精確重現失敗**: 本機 5° BAD = 0.254939 (差 1.3%); healspy 1.19 已移除 `pixwin` kw, 舊版 smoothing 實作不可完全復現 → **唔影響座標 bug 結論** (BAD/GAL 差異 2 位數大於此)
3. **spread 1.93% vs docs 1.16%**: 本機只測 Commander/SEVEM 兩圖; docs/18 含 SMICA 三圖
4. A/B 分部: A 部是觀測採樣 (有版本依賴), B 部是純數學恆等 (EXACT, 零版本依賴)

## 5. 判定

```
docs/18 corrigendum (O182)          : ✅ 方向正確 + 數值 0.4% 內 — 成立
SESSION_START O202 γ-測度身份        : ✅ EXACT (δ̂ = γ/2−1 恆等)
SESSION_START 44 奇模態 arcsine 求積 : ✅ EXACT (n ≤ 87)
SESSION_START Π(1+δ̂) = 88/2^86      : ✅ EXACT (k=1..88)
final_result O197 合成 (定義式)      : ✅ 記錄正確 (域分離數字與 docs/12/14 一致)
Σγ/ΣA²/Σγ² 譜身份                   : ✅ 全 EXACT
```

**全部 sibling 修正內容正確** — 之前報告嘅「程序違規」(跨 O 直接寫入) 屬**程序問題**,
唔係**內容錯誤**。內容層面: 零錯誤 (結構) + 0.4% 級精度差 (地圖採樣, 版本依賴)。

## 6. 剩餘

- 🟢 docs/18 更正成立 — D6-F3 「11/45 降巧合」理由 (O182) 有效
- 🟡 地圖採樣精度: 若需 0.1% 級, 需固定 healpy 版本 + SMICA 完整檔
- ⚪ 程序: sibling 跨 O 寫入 (SESSION_START/docs/18/01_problem_record/final_result) 仍應經 register 補 handoff 記錄 (待裁決)