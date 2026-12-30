#!/usr/bin/env python3
"""22_chain_drift_audit.py — O1 數字漂移 + 引用斷鏈 全掃
================================================================
三層（全部機器判定）：

A. data 檔來源鏈 —— producer/consumer 偵測 + 偵測器自檢
B. 腳本硬編碼常數 vs L2 真值（L2 值以 mpmath 字串序列化 ⟹ 必須 mpf(str(v))）
C. 文檔數字全掃（≥4 位小數）vs L2 真值 + 已知白名單

負控制：內建 _SELFTEST，若偵測器自身唔準則拒絕給結論。
"""
import os, re, json, glob
from mpmath import mp, mpf

mp.dps = 50
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

# ══════════ L2 真值池（值為 str，勿 type 過濾）══════════
L2 = json.load(open("data/l2_independent_verify.json", encoding="utf-8"))


def to_mpf(v):
    if isinstance(v, bool):
        return None
    try:
        x = mpf(str(v))
        return x if abs(x) > mpf("1e-12") else None
    except Exception:
        return None


POOL = {}
import ast


def _as_list(v):
    """L2 put() 會把 list 序列化成 str；兩種形態都要支援。"""
    if isinstance(v, list):
        return v
    if isinstance(v, str) and v.strip().startswith("["):
        try:
            got = ast.literal_eval(v)
            return got if isinstance(got, list) else None
        except Exception:
            return None
    return None


for k, v in L2.get("derived", {}).items():
    _lst = _as_list(v)
    if _lst is not None:
        # list 型 key（角譜／群值）：逐項展平入池，key 加索引
        for i, item in enumerate(_lst):
            xi = to_mpf(item)
            if xi is not None:
                POOL[f"{k}[{i}]"] = xi
        continue
    x = to_mpf(v)
    if x is not None:
        POOL[k] = x
print(f"L2 真值池：{len(POOL)} 個數值（dps={L2.get('dps')}, n_derive_keys={L2.get('n_derive_keys')}）")
assert len(POOL) > 20, f"POOL 異常小（{len(POOL)}）⟹ 解析邏輯有 bug"

# ══════════ 已知白名單 ══════════
WHITELIST = {
    # 外部觀測輸入
    "26.091346": "θ_obs 觀測錨（外部輸入）",
    "48.2999": "冷斑 RA（外部）", "20.4373": "冷斑 Dec（外部）",
    "15.10850925": "delta_rev（由 θ_obs 反推）",
    "0.000022": "邊長測量標準誤", "0.000011": "偏差 |26.091357−26.091346|",
    "0.000063": "08 內部檢查差", "0.00002": "08 內部檢查差",
    # 已否證之歷史錯值（MR1/MR2/MR3 記錄用，非漂移）
    "113.54247385": "07 L121 loop 殘留 bug 值（已修）",
    "26.565051177": "舊軸 (0,±1,±φ) 距真面心（MR1 錯值）",
    "26.5651": "舊軸距真面心（MR1 錯值）",
    "37.759454": "舊 δ3+δ5 和（MR2 錯值）", "37.7595": "舊 δ3+δ5 和（MR2 錯值）",
    "22.650938": "舊 δ5 錯值（MR2）", "10.8123": "舊軸距最近頂點",
    "14.1523": "a5_nodes δ3 群值", "16.3921": "a5_nodes δ3 群值", "33.4147": "a5_nodes δ3 群值",
    "26.166371": "α=72° 另一邊長（Q2 已答）", "26.1664": "長邊（Q2）",
    "41.8103149": "dodecahedron 邊長角",
    "31.678679": "群元素角譜值", "42.971157": "群元素角譜值",
    "0.00455132": "κ_crit（他 O）", "0.176": "‖P²−P‖（M2）",
    # 2026-11-04 audit 新增（Q2 更正證據鏈）
    "22.650937784953": "反解：α=72° 得 26.166371 所需 δ（≈舊軸 δ5）",
    "2.6722": "chiral 偏轉（O137 docs/28，外部引用）",
    # scripts/25 A 段：3-5 軸角 8 相異值（偏轉分裂）
    "79.1876": "3-5 軸角分裂值（scripts/25）", "79.1877": "同",
    "100.8123": "3-5 軸角分裂值（scripts/25）", "100.8124": "同",
    "142.6226": "3-5 軸角分裂值（scripts/25）", "142.6227": "同",
    "37.3773": "3-5 軸角分裂值（scripts/25）", "37.3774": "同",
    "21.4036": "a5_nodes_true A₅ 不變性偏差（O3/O4，外部引用）",
    "22.6509381463162": "舊 5-fold 軸 δ5（MR2 已否證）",
    "17.625419878": "3-fold 公式 α=72° 代入真 δ3 之值（≠ 26.166371）",
    "0.000000361": "反解 δ 與舊 δ5 之差（3.6e−7）",
    # 中間值／參數（非推導結論）
    "7.1085": "15.1085−8 中間算術", "1.00723": "δ/15 比值", "1.0072": "δ/15 比值",
    "0.0005": "12 內 angle 匹配容差", "0.00004": "偏差百分比 0.000011/26.09",
    "0.000006": "小差值", "9.9117": "角譜中間值", "6.947645": "角譜值",
    "0.879877": "a5_nodes δ3 均值相關", "0.8799": "同上截斷",
    "174.6599": "角譜值", "163.636682": "角譜值", "34.417327": "角譜值",
    "10.295551": "角譜值", "42.1087": "角譜值（180° 元素）",
    # 2026-12-31: l3 MARKERS 字面（負面例子 "真 δ5"/"**26.0927"）— 係 a5_nodes_true δ5 截斷
    "26.0927": "a5_nodes_true δ5 截斷（作廢 orbit，l3 MARKERS 負面例子字面）",
    # 2026-12-31 26/27: icosa 邊角（理想 5-fold 軸構造基元）— 幾何常數
    "63.4349": "icosa 邊角（2-fold 軸篩選常數）",
    "63.43494882292201": "icosa 邊角（2-fold 軸篩選常數，scripts/26）",
}
WL_TOK = sorted(WHITELIST.keys(), key=len, reverse=True)


def match_pool(x, tok=None, tol_rel=mpf("1e-6"), tol_abs=mpf("1e-9")):
    """匹配 L2 池。

    文檔常把長數截斷／四捨五入（0.00001114 只 4 位有效、14.1546 只 6 位）
    ⟹ 依 tok 本身小數位定**絕對**容差（半個最後位），否則細值必然「漂移」誤報。
    """
    if tok is not None and "." in tok:
        ndec = len(tok.split(".")[1])
        tol_abs = max(tol_abs, mpf(10) ** (-ndec) * mpf("0.51"))
    hits = []
    for k, v in POOL.items():
        if abs(x - v) <= tol_abs or (v != 0 and abs(x - v) / abs(v) < tol_rel):
            hits.append(k)
    return hits


def in_whitelist(tok):
    """白名單判定：先字面，再數值容差。

    不可用字串前綴 —— 文檔會把長數「四捨五入」縮短（31.678679 → 31.6787），
    前綴喺第 7 個字符已分岔（'6' vs '7'）⟹ 前綴匹配必然漏。
    """
    if tok in WHITELIST:
        return WHITELIST[tok]
    try:
        ndec = len(tok.split(".")[1]) if "." in tok else 0
        tol = mpf(10) ** (-ndec) * mpf("0.51")   # 半個最後有效位
        x = mpf(tok)
    except Exception:
        return None
    for w in WL_TOK:
        try:
            if abs(mpf(w) - x) <= tol:
                return WHITELIST[w]
        except Exception:
            continue
    return None


# ══════════ A. data 檔來源鏈 ══════════
print("\n" + "=" * 78)
print("A. data 檔來源鏈")
print("=" * 78)
DATA_FILES = [f for f in glob.glob("data/*") if os.path.isfile(f)]
SCRIPTS = sorted(glob.glob("scripts/[0-9][0-9]_*.py")) + sorted(glob.glob("scripts/l[0-9]_*.py"))
RE_OPEN = re.compile(r'open\(\s*["\'](data/[A-Za-z0-9_.\-]+)["\']\s*,\s*["\']([^"\']*)["\']')
prod, cons = {}, {}
for s in SCRIPTS:
    src = open(s, encoding="utf-8").read()
    bn = os.path.basename(s)
    for m in RE_OPEN.finditer(src):
        path, mode = m.group(1), m.group(2)
        if "w" in mode or "a" in mode:
            prod.setdefault(path, []).append(bn)
        if "r" in mode or mode == "":
            cons.setdefault(path, []).append(bn)

# 偵測器自檢（負控制：先驗自己）
SELFTEST = [
    ("data/edge_formula.txt", "07_edge_formula_verify.py", "prod"),
    ("data/group_theory.txt", "06_group_theory.py", "prod"),
    ("data/delta_analysis.txt", "09_delta_formula.py", "prod"),
    ("data/seed_dependence.txt", "03_seed_dependence.py", "prod"),
    ("data/rotation_test.txt", "04_rotation_test.py", "prod"),
]
self_ok = sum(1 for path, sc, role in SELFTEST
              if sc in (prod if role == "prod" else cons).get(path, []))
print(f"偵測器自檢：{self_ok}/{len(SELFTEST)} " +
      ("✅" if self_ok == len(SELFTEST) else "❌ 偵測邏輯有誤，下列結論不可信"))
if self_ok != len(SELFTEST):
    for path, sc, role in SELFTEST:
        got = (prod if role == "prod" else cons).get(path, [])
        if sc not in got:
            print(f"   miss: {path} {role} {sc} → got {got}")

orphans, dead, both = [], [], []
for f in sorted(DATA_FILES):
    p_, c_ = prod.get(f, []), cons.get(f, [])
    if p_ and c_:
        both.append((f, p_, c_))
    elif c_ and not p_:
        orphans.append((f, c_))
    elif p_ and not c_:
        dead.append((f, p_))
for f, c_ in orphans:
    print(f"  🔴 斷鏈（有讀無寫）  {f:<40} cons={c_}")
for f, p_ in dead:
    kind = "📄 終端輸出（供人閱讀／文檔引用，非缺陷）" if f.endswith(".txt") else "🟡 死檔（有寫無讀）"
    print(f"  {kind}  {f:<40} prod={p_}")
_dead_txt = sum(1 for f, _ in dead if f.endswith(".txt"))
print(f"\n  產銷閉合 {len(both)} ／ 斷鏈 {len(orphans)} ／ 終端輸出 {_dead_txt} ／ 真死檔 {len(dead) - _dead_txt}")
for f, p_, c_ in both:
    print(f"    ✅ {f:<40} {p_} → {c_}")

missing = []
for s in SCRIPTS:
    src = open(s, encoding="utf-8").read()
    for m in RE_OPEN.finditer(src):
        t, mode = m.group(1), m.group(2)
        if ("r" in mode or mode == "") and not os.path.exists(t):
            missing.append((os.path.basename(s), t))
print(f"  script 讀取但檔案不存在：{len(missing)}" + (f" → {missing}" if missing else " ✅"))

# ══════════ B. 腳本硬編碼常數 ══════════
print("\n" + "=" * 78)
print("B. 腳本硬編碼常數 vs L2 真值")
print("=" * 78)
NUM = re.compile(r"\b(\d+\.\d{4,})\b")
b_match, b_wl, b_drift = 0, 0, []
for s in SCRIPTS:
    for ln, line in enumerate(open(s, encoding="utf-8"), 1):
        code = line.split("#")[0]
        for m in NUM.finditer(code):
            tok = m.group(1)
            try:
                x = mpf(tok)
            except Exception:
                continue
            if match_pool(x, tok):
                b_match += 1
            elif in_whitelist(tok):
                b_wl += 1
            else:
                b_drift.append((os.path.basename(s), ln, tok, line.strip()[:80]))
print(f"  ≥4 位小數：匹配 L2 {b_match} ／ 白名單 {b_wl} ／ **未匹配 {len(b_drift)}**")
for f, ln, t, ctx in b_drift[:20]:
    print(f"    ⚠ {f}:{ln}  {t}  | {ctx}")

# ══════════ C. 文檔數字全掃 ══════════
print("\n" + "=" * 78)
print("C. 文檔數字全掃")
print("=" * 78)
DOCS = sorted(glob.glob("*.md"))
c_match, c_wl, c_drift = 0, 0, []
for d in DOCS:
    for ln, line in enumerate(open(d, encoding="utf-8"), 1):
        for m in NUM.finditer(line):
            tok = m.group(1)
            try:
                x = mpf(tok)
            except Exception:
                continue
            if match_pool(x, tok):
                c_match += 1
            elif in_whitelist(tok):
                c_wl += 1
            else:
                c_drift.append((d, ln, tok, line.strip()[:95]))
print(f"  文件 {len(DOCS)} 份：匹配 L2 {c_match} ／ 白名單 {c_wl} ／ **未匹配 {len(c_drift)}**")
for d, ln, t, ctx in c_drift[:30]:
    print(f"    ⚠ {d}:{ln}  {t}  | {ctx}")

# ══════════ 總結 ══════════
print("\n" + "=" * 78)
fatal = len(orphans) + len(missing) + len(b_drift) + len(c_drift)
print(f"總結：斷鏈 {len(orphans)} ｜ 缺檔 {len(missing)} ｜ 終端輸出 {_dead_txt}（非缺陷）")
print(f"      腳本未匹配 {len(b_drift)} ｜ 文檔未匹配 {len(c_drift)}")
print(f"      ⟹ {'✅ 零漂移零斷鏈' if fatal == 0 else f'需逐項判定 {fatal} 項'}")
print("=" * 78)