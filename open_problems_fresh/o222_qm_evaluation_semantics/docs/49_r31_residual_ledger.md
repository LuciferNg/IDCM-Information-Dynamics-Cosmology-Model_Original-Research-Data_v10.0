# O222 — R31：殘留台賬與兩項收口（2026-12-28）

> append-only；本輪無新計算（收口依據 R19–R30 既有結果）。

## 一、本輪收口（2）

- **`O222/Q5` → closed**：其三個子項全閉 — `Q5a`（符號碰撞，closed）、`Q5b`（三重身份 17 = N_d−n* = L₅+C(4,2) = L₆−1，closed）、`Q5c`（能量側，R30 closed：`E_bottleneck = 53/2 − sin(3π/8)/sin(π/88)`）⟹ 「身份統一」完成。

- **`O222/K3` → closed**：其目標「G1 語義修訂形式化」已由 R26 完成（`docs/40 §一` G1 ✅ 完成：值層規則 + override ⟺ 狀態前進）；R19 兩項預測之否證屬記錄更正（R20/M5；R26 分布 `[52,80]`）。


## 二、殘留台賬（55 項：真開放 18；已判 37）

| pid | state | verdict | 標題 |
|:--|:--|:--|:--|
| B1 | partial | partial | Bell 前提判別: 反事實確定性在延遲求值語言中類型級不成立 (未強制項=未存在, 非未知) |
| B2 | open | - | 相關函數 C(θ) 由晶格導出 (零參數; 禁假設 C=-cosθ; 注意 A5/I_h cos 值集離散) |
| B3 | open | closed | CHSH 上界盲測: S_max = 2 (失敗但硬) / 2√2 (Tsirelson, 須證結構強制) /… |
| B3R2 | partial | partial | B3 第二輪（資源界限內之公平讀取分配）：Bell 型統計量在 44 讀預算下可否構成、其精確值、判定力與前提… |
| B4 | open | - | 無信號定理: 強制係局部事件 + memo 一致 ⟹ 邊際與對手 setting 無關 (不得循環/禁假設 Q… |
| B5 | open | - | Bell 與回滾機制接: 貝爾測試兩翼強制次序 ↔ tick / τ_deco (可觀測後果?) |
| C2 | open | closed | 判準獨立性: 廣延-內涵 (C2) 須獨立於 C1, 否則報冗餘 FAIL |
| C2G7 | partial | partial | O222 C2+G7 概率結構對照 |
| D6 | partial | partial | D6 對映表（操作化）：thunk↔態 / force↔測量 / memo↔記錄 / sharing↔糾纏 ＋… |
| G1G8 | partial | closed | O222 G1+G8 缺口可否由凍結記錄推導（ctx→s 映射 ＋ 記錄冗餘分層） |
| G2a | registered | negative | 上游 O206 f(n) 之身份釐清（質量閉合因子 vs 資源頻率） |
| G2b | registered | closed | 資源側逐模頻率之可用性（ω_n^dyn=√γ_n；I4 uniform 係 fiducial） |
| G2c | partial | partial | 非均勻歷階之讀數界（read↦mode 未定義 ⟹ 只報界） |
| G4 | partial | closed | G4 = 讀取次序之結構導出與唯一性（memo 有向圖之 Eulerian 問題）：由 D6 命中律把次序問題… |
| G5 | partial | closed | G5 = 矩形判據之充要刻畫（可構成性之精確判準 + 必要／充分條件階梯） |
| K1 | partial | closed | 2026-09-30 R19 格 K1 — sign_rank(K) 精確值 |
| K1b | partial | closed | 2026-09-30 R19 格 K1b — amplitude 尖銳化（推論格） |
| K2 | registered | closed | 2026-09-30 R19 格 K2 — C2 一般閉式 |
| K3 | partial | partial | 2026-09-30 R19 格 K3 — G1 語義修訂形式化 |
| K4 | registered | closed | 2026-09-30 R19 格 K4 — G8 冗餘判準 |
| K5 | partial | closed | 2026-09-30 R19 格 K5 — Q5c 成因 |
| K5add | registered | closed | 2026-09-30 R19 補做 — Q5c 殘差非有理（精確代數） |
| K6 | partial | partial | 2026-09-30 R19 格 K6 — G4 類內代表原則 |
| K7 | registered | closed | 2026-09-30 R19 格 K7 — 窗內 /S/ ≤ 2 定量版 |
| M1 | registered | negative | 2026-09-30 R20 格 M1 — fooling-set⟹sign-rank 蘊含之審計（有效性判定） |
| M2 | registered | closed | 2026-09-30 R20 格 M2 — sign_rank(K) 之有效下界（僅接受可證命題） |
| M3 | registered | closed | 2026-09-30 R20 格 M3 — rank-r 符號實現之構造搜尋（r=5,4,3,2；精確驗證） |
| M4 | registered | closed | 2026-09-30 R20 格 M4 — Q5c 殘差之精確極小多項式（次數 20） |
| M5 | registered | negative | 2026-09-30 R20 格 M5 — G1 override 機制之值層定理（取代兩項被否證之預測） |
| M6 | registered | closed | 2026-09-30 R20 格 M6 — G4 類內代表之結構選擇子（最小總讀數之唯一性） |
| M7 | registered | closed | 秩 2 簽名實現之組合排除（sign_rank(K) 精確值） |
| N1 | registered | closed | 秩 3 實現之剛性（600 認證候選之組合型） |
| N2 | registered | closed | 秩 3 實現之結構來源（是否為凍結結構之線性讀出） |
| N2a | partial | partial | 秩 3 唯一構型之結構辨識（K 相關號差） |
| N2b | partial | partial | 秩 3 構型 V 側辨識（凍結 62 軸自身內積） |
| N2c | registered | negative | V 側再辨識：軸剖面／Galois 共軛 |
| N2d | partial | closed | V 側：最大邊界／最小二乘法向 |
| N2e | partial | partial | 秩 3 構型兩半邊之精確認證（零浮點） |
| Q1 | partial | partial | 粒子態/波動態結構判準: Aut-分辨 C1 (ℓ_read<=2 受120保護⟹波動態 / ℓ_read>=… |
| Q2 | partial | partial | 量子態身份: 表示定理 RT1–RT3 (唯一性 / 回收 γ_n 譜 / Born 最小性) |
| Q3 | partial | partial | 自洽性回滾機制: 觸發條件 / 預算邊界 <= 61.5 / 窗口 τ_deco |
| Q4 | partial | partial | lazy ↔ QM 連接通道: 對映表 thunk↔態 / force↔測量 / memo↔記錄 / shar… |
| Q5 | partial | partial | 惰性邊界身份: F_proj = 17 = dim ker T_pipe (O121 同數字, 身份待統一) |
| Q5a | registered | closed | F_proj 符號碰撞（維數 17 vs 質量形狀因子 C_f） |
| Q5b | registered | closed | 三重身份 dim ker=N_d−n*=L₅+C(4,2)=L₆−1=17 之代數收斂 |
| Q5c | partial | closed | 能量側三數與 8/13 檢定（E_bottleneck 偏差 7.848e-5） |
| QV | partial | closed | 完整 QM 數學驗證（群論／旋量／不可約性／Bell） |
| R0 | closed | closed | W-field 引用清單獨立驗證 (W1–W12, zero-import, mpmath 50dps, 21… |
| R24 | closed | - | 四項長期缺口：K5 殘差閉式 / C2 一般閉式 / rz(n) / n≥6 全類比例 |
| R25 | closed | - | K1b 收束 + amplitude/Hilbert 對應之定位 |
| R26 | closed | - | G1 語義形式化 + G8 冗餘 no-go |
| R27 | closed | - | Gemini P1–P6 路線對賬：RT3 刪除測試 / C2G7 正交矩陣 / 互補性 / 三項 no-go |
| R28 | closed | - | 四項殘餘：最小幀結構 / RT1 態側唯一性 / 正確 (V,D) 對 / 回滾窗口身份 |
| R29 | closed | closed | RT1 典範版表示定理 + 機制層邊界量化 + R7 預言改寫 |
| U1 | partial | closed | V 側辨識之更正 + vsign 不變量之來源 |

## 三、真開放（partial verdict / open）分類

### A. 本體四問（Q1–Q4，partial）— 最終裁決角色，待 O224–O228 結果回籠對賬

- Q1（判準）、Q2（RT1–RT3）、Q3（回滾 no-go）、Q4（通道）

### B. 已分流 O224–O228 之 open 項

- B2（C(θ) 晶格導出 → O224）· B4（無信號 → O227）· B5（Bell↔回滾 → O226）· B3R2（→ O224）· C2G7（→ O225）· D6（→ O224/O225/O226/O227）· G2c（partial，讀界）· K6（代表原則 = 約定）· N2a/N2b/N2e（V 側未辨識）

### C. 阻塞（非 O222 可動）

- `read ↦ mode` 對應未定義（G2c 只報界）· 一級上游輸入缺（O206 f(n) 已否證路線）· 須新觀察／新公設者轉 register 手交

## 四、外部寫入例外（2026-12-28）

- O225 session 於 `2026-12-28T04:51:25` 以 **pid=O222** 寫了一條 note（ref = `open_problems_fresh/o225_mechanism_born_forcing/scripts/100_register_sync.py`，越界）— 屬**外部代寫**，本 session 未寫；內容 = 回執（已加 REGDIR fallback）。已列入 out-of-scope 例外（連同 2026-10-03 之 legacy 一條）：**共 2 條**。
