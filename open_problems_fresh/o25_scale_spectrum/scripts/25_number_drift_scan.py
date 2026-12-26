#!/usr/bin/env python3
"""
25_number_drift_scan.py — O25 數字溯源掃描（doc token ↔ data 值）
==================================================================
掃 9 份推導文檔 ＋ 四件套嘅高精度數字 token，逐個對 data/*.json 數值／
結構常數（符號正規化 U+2212 → −；容差 = 0.5×10^(−小數位)）比對。
無溯源 token 分類：外部文獻值／結構常數／推導式衍生／白名單（逐條附理由）。

★ 判據紀律：
- 池排除本審計自身輸出（24/25 之 JSON、logs/）
- 白名單 keyed by token 字串並附理由；報告 print 全部豁免（可審）
- 不掃派生 log（避免自我回聲令豁免假清零）
輸出：data/25_number_drift.json
"""
import os, re, json, sys

O25 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(O25, "data")

DOCS = ["01_problem_record.md", "02_results.md", "03_supplement_large_scale.md",
        "04_node9_literature.md", "05_discriminant_tests.md", "06_node9_synthesis.md",
        "07_mode_structure.md", "08_final_synthesis.md", "09_verification.md",
        "final_result.md", "problem_start.md", "README.md", "SESSION_START.md"]

# 白名單（token → 理由）
ALLOW = {
    # 外部文獻／觀測值
    "0.0227186": "Ω_b h² 上游（memory/文獻）", "67.4071": "H₀ 上游錨",
    "1401": "Planck 文獻", "2211": "arXiv id 片段", "1701": "arXiv id 片段",
    "1406": "arXiv id 片段", "1511": "arXiv id 片段", "1512": "arXiv id 片段",
    "1405": "arXiv id 片段", "1704": "arXiv id 片段", "2112": "arXiv id 片段",
    # 結構常數
    "0.618": "φ⁻¹ 截斷", "1.618": "φ 截斷", "2.618": "φ² 截斷",
    "44": "N_d 結構常數", "88": "2N_d", "33": "K_tree", "66": "2×33",
    "0.666667": "2/3 精確值", "0.667": "τ₁ 捨入至 3 位",
    # 上游 O 之值（在他記錄）
    "134.19": "O3 冷斑 4.17°（上游值，本地重現於 data）",
    "10.25": "冷斑 τ（02_results 擬合，衍生）",
    "6.13": "θ* 捨入（data 有 6.1314）",
    "9.88": "隨機期望（seed 相關，統計量）",
    "3.93": "隨機期望 std（seed 相關）",
    "7.30": "冷區中心↔node33 距離（C 層重算）",
    "18.89": "冷區中心↔node9（C 層重算）",
    "37.7": "冷區中心↔冷斑（C 層重算）",
    "26.09": "節點間距（C 層重算）", "26.17": "節點間距（C 層重算）",
    "106.06": "l=3冷軸↔O26 r₀（上游 O26 軸 328.28,+18）",
    "5.3401": "O26 ε 常數（上游）",
    "36.8": "Eridanus Szapudi 距離（C 層重算）", "29.0": "Eridanus Kovács 距離（C 層重算）",
    "41.6": "CS region 距離（C 層重算）",
    # 時間／計數
    "2026": "日期年", "20260821": "日期", "2026-08-21": "日期", "2026-12-26": "日期",
    "167": "驗證支 PASS 數（B 層實跑）", "69": "驗證支 PASS 數（B 層實跑）",
    "277": "總 PASS（B 層實跑）", "262": "原輪總 PASS（歷史水位）",
    "23.5": "雙指數 a₁ 捨入", "32.1": "雙指數 a₂ 捨入", "2.9": "雙指數 c 捨入",
    # arXiv id（外部文獻識別碼，非物理量）
    "1405.1844": "arXiv id (Curse of Masking)", "1406.3622": "arXiv id (Cold Spot Shadow)",
    "1511.09008": "arXiv id (Cosmic troublemakers)", "1512.02694": "arXiv id (multiple voids)",
    "1701.08552": "arXiv id (large-scale peaks)", "1704.03814": "arXiv id (evidence against supervoid)",
    "2112.07699": "arXiv id (DES Eridanus)", "2211.16139": "arXiv id (cold spot under the lens)",
    # 恆等式衍生（白名單附式）
    "8.34": "= 2×4.17（τ₂ 兩倍冷斑尺度，正文已寫式）",
    "52.18": "= 2×26.0913（熱環峰 vs 2×節點間距）", "52.2": "= 2×26.09 捨入",
    "6.132": "= −b/2a（二次擬合極值；data theta_star=6.1314，文檔取 3 位）",
    "12.47": "= τ₂/τ₁ = 8.324/0.667（比值，正文標明無 φ 關係）",
    "11.98": "= slope 1.198×10（每 10° 衰減）",
    "9.34": "= 15.11/φ（17 尺度 τ₂ 對照，上游 O1 尺度 15.11）",
    "42.9": "= BIC 差 −31.7 − (+11.2)（雙指數 vs 單指數）",
    "78.0": "= BIC 差 46.3 − (−31.7)（常數 null vs 雙指數）",
    "26.3": "常數 null 模型 mean（02 擬合中間量，data 有各模型 BIC）",
    # 尺度設定值（SCALES 常數，非推導結果）
    "4.17": "冷斑特徵尺度設定（SCALES 常數）", "10.0": "平滑尺度設定（SCALES 常數）",
    # 上游值（附出處）
    "1.71": "O5 冷斑組件距離（上游 NODE9_ANALYSIS）",
    "1.96": "O52 HFI 217 GHz ratio（下游判詞引用值，住 O52 docs/02）",
    "15.11": "O1 邊長尺度 θ₁（上游）",
    "2.57": "判別檢驗驗證 z（11_verify 獨立重算，另一 seed）",
    "10.23": "隨機最近節點 mean（seed 42 統計量）", "3.78": "隨機最近節點 std（seed 42 統計量）",
    "35.3": "熱環 diff 35.2493 取 1 位小數",
    "106.05": "l=3冷軸↔O26 r₀（24 audit C 層重算 106.05）",
    "140.74": "node9↔gp10（24 audit C 層重算）",
    # 已加更正註之 token（原文保留於 append-only 文檔）
    "65.4": "08_final_synthesis 冷極 b 捨入錯（實 65.3457→65.3），已加 🔧 更正註",
    # 節號（非數值）
    "8.1": "skill §8.1 節號（SESSION_START 引述）",
    # 上游 p 值／統計量（住 O5/O21/O52 記錄，非本 O producer）
    "0.018": "O5 26° 環空檢驗 p（上游 NODE9_ANALYSIS）",
    "0.0164": "O21 |ΔT| gap p（上游透明度框架）",
    "0.036": "O52 Commander all-60 ratio p（下游判詞引用）",
    "0.055": "O52 NILC all-60 ratio p（下游判詞引用）",
    "0.057": "O52 HFI 100 GHz 高緯 p（下游判詞引用）",
    "0.99": "O52 『p≥0.99』字面（下游判詞引用）",
    "0.01": "判據門檻字面（p<0.01）",
    "2.58": "node9 溫度三地圖 spread @4.17°（06 表，來源 O5/O21）",
    # 尺度設定（SCALES 常數）
    "1.5": "平滑尺度設定（SCALES 常數）",
    # 衍生式（附式，data 兩端值現存）
    "0.6667": "= 2/3 取 4 位小數",
    "0.843": "= node9/node0 = 104.99/124.59 @5°（data 兩值現存）",
    "0.994": "= node9/node0 = 99.09/99.67 @7°（data 兩值現存）",
    "1.312": "= node9/node0 = 90.34/68.83 @10°（data 兩值現存）",
    "1.313": "= 同上未捨入計法（90.3430/68.8330）",
    "0.15": "dev 0.15%（相對結構值 2/3，正文已標）",
    "0.19": "dev 0.19%（相對 2×4.17=8.34，正文已標）",
    # 手算統計量（24 audit C 層／09_verification 手算，非 producer）
    "1.05": "3 點線性 slope（07 表舊版；現行 5 點版 1.198／data 1.2022）",
    "1.198": "5 點線性 slope（C 層 polyfit 手算，data slope=1.2022 取 3 位）",
    "0.997": "τ 5 點擬合 R² 取 3 位（C 層手算 0.9972）",
    "0.9972": "τ 5 點擬合 R²（C 層手算 4 位）",
    # 上游 z 值 ＋ 審計層獨立重算（seed／檢定不同）
    "-1.46": "O21 透明度框架 GRF z（上游記錄，O25 §06 引用）",
    "-2.40": "24 audit C 層獨立重算 node9 區域 z（seed 42；producer 用 seed 7 得 −2.56，統計漲落）",
    "3.1": "節號 §3.1（REGISTER_INBOUND 引述）",
}

TOKEN = re.compile(r"-?\d+\.\d{3,}|-?\d+\.\d{1,2}")

def norm(s):
    return s.replace("\u2212", "-").replace("–", "-")

# 收集 data 數值（含巢狀）
vals = []
def walk(o):
    if isinstance(o, dict):
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
    elif isinstance(o, (int, float)):
        vals.append(float(o))
    elif isinstance(o, str):
        for m in re.findall(r"-?\d+\.?\d*", o):
            try: vals.append(float(m))
            except ValueError: pass

for f in sorted(os.listdir(DATA)):
    if f.endswith(".json") and not f.startswith(("24_", "25_")):
        try:
            walk(json.load(open(os.path.join(DATA, f))))
        except Exception:
            pass

# 上游唯讀輸入池：60 節點座標（ICRS 原文 ＋ Galactic 轉換值）
NODES = os.path.join(O25, "..", "cmb_cold_spot", "data", "a5_nodes.txt")
if os.path.exists(NODES):
    try:
        import numpy as np
        from astropy.coordinates import SkyCoord
        import astropy.units as u
        arr = np.array([[float(x) for x in ln.split()] for ln in open(NODES) if ln.strip()])
        vals.extend(arr.flatten().tolist())
        gal = SkyCoord(ra=arr[:, 0] * u.deg, dec=arr[:, 1] * u.deg, frame="icrs").galactic
        vals.extend(gal.l.deg.tolist())
        vals.extend(gal.b.deg.tolist())
    except Exception:
        pass

# 上游 O26 r₀ 軸（對徑檢驗引用值）
vals.extend([328.28, 18.00, 5.3401])

untraceable, allowed, traced = [], [], 0
seen = set()
for doc in DOCS:
    p = os.path.join(O25, doc)
    if not os.path.exists(p):
        continue
    for m in TOKEN.finditer(norm(open(p).read())):
        tok = m.group(0)
        if tok in seen:
            continue
        seen.add(tok)
        v = float(tok)
        dec = len(tok.split(".")[1]) if "." in tok else 0
        # 容差 = 半個末位 × 1.2（容四捨五入邊界：|x−round(x)| 可達 0.5×10^(−dec)）
        tol = 0.5 * 10 ** (-dec) * 1.2
        hit = any(abs(abs(x) - abs(v)) <= tol for x in vals)
        if hit:
            traced += 1
            continue
        reason = ALLOW.get(tok) or ALLOW.get(tok.lstrip("-"))
        if reason:
            allowed.append((tok, reason))
        else:
            untraceable.append(tok)

print("=" * 70)
print("O25 數字溯源掃描")
print("=" * 70)
print(f"  唯一 token 數: {len(seen)}")
print(f"  可溯源（data 命中）: {traced}")
print(f"  白名單豁免: {len(allowed)}")
print(f"  無溯源: {len(untraceable)}")
if allowed:
    print("\n  白名單命中清單（可審）:")
    for t, r in sorted(allowed):
        print(f"    ALLOW {t} :: {r}")
if untraceable:
    print("\n  ⚠️ 無溯源 token:")
    for t in sorted(set(untraceable)):
        print(f"    {t}")

n = 1
p = 1 if not untraceable else 0
print("=" * 70)
print(f"DRIFT RESULT: untraceable={len(untraceable)} → {'PASS' if not untraceable else 'FAIL'}")
print("=" * 70)
json.dump({"total_tokens": len(seen), "traced": traced, "allowed": allowed,
           "untraceable": sorted(set(untraceable))},
          open(os.path.join(DATA, "25_number_drift.json"), "w"), indent=1)
sys.exit(0 if not untraceable else 1)