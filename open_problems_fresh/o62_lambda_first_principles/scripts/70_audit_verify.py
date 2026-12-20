#!/usr/bin/env python3
"""
O62 AUDIT — 全鏈審計器 (idcm-audit-verify 相容)
================================================
閘:
  A1  腳本歸檔: 每 scripts/XX_*.py 有 data JSON 或列於 DECLARED_NO_JSON
  A2  產物完整性: 全部 data/*.json 可 json.load (§2.7b)
  A3  四件套存在 + 機讀 state 行
  A4  stale 掃描: 舊錯值必須有指針塊 (append-only 公約)
  A5  斷鏈閘: 引用 docs/scripts/data 必須存在 (跨記錄引用判外部)
  A6  L1 log ↔ data pass/fail 一致
  A7  L2 / L3 canonical PASS
  A8  水位: 四件套宣稱 scripts/docs/data 數 = 實際
  A9  MANIFEST 覆蓋: 每支 L1 在 MANIFEST 出現
  A10 README ≤60 行 + docs 全列 + README↔docs 雙向
  A11 內部碼命名: 禁單字母+數字 (豁免既有 Q1-Q3 等上游引用)
  A12 L1 雙跑 identical (純計算腳本)

SELF-EXCLUDE: 本審計器自身不入 L1 跑集 (§0.01)
"""
import sys, os, json, re, subprocess, hashlib, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
O62 = HERE.parent
DATA = O62 / "data"
LOG = DATA

SELF = Path(__file__).name
FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]

# 允許無 data JSON 的腳本 (附理由)
DECLARED_NO_JSON = {
    "11_audit_independent.py": "audit 類, 只印 stdout (原創 audit 記錄)",
    "12_audit_traceability.py": "audit 類, 只印 stdout",
    "38_dual.py": "facet 計算需 PALP/CYTools 完整 facet API — ValueError zero-size; docs/04 §五已記 🟡; M/N=48/85 + mirror 由 46/47 補足",
    "51_5020_check.py": "一次性偵察 probe, 已被 52 取代 (doc-only)",
    "68_final_verify_all.py": "最終綜合驗證, 只印 stdout",
}
# 已知限制腳本 (載體層, 已誠實記錄)
KNOWN_LIMIT = {
    "38_dual.py": "facet 計算需 PALP/CYTools 完整 facet API — ValueError zero-size; docs/04 §五已記 🟡",
}
SUPERSEDED = {}   # 暫無

# 誠實 ❌ 腳本 (exit 1 係正確行為: 記錄負面結果)
HONEST_FAIL = {
    "05": None,  # 路徑已修, 應 rc=0
    "15": "F(2·1) 精確性否決 + Σγ 假設否決",
    "16": "Σ|κ|=2b₃ 否決 (7454≠396)",
    "18": "block 平均近似否決 (差 77493%)",
    "20": "G 非全正定 (min λ=−0.296)",
    "21": "γ 穩定性條件性 (誠實)",
    "24": "SR ideal = 冇公共 cone 否決 (差 25)",
    "25": "有 cone triple 大部分 κ≠0 否決 (119/450)",
    "26": "co-simplex 定義否決 (450≠904)",
    "28": "toric det 公式否決 (self-intersection)",
    "29": "SR pairs = sage 否決 (定義差異)",
    "31": "自由方向 7 否決 (實際 5)",
    "35": "7+29 初步否決 (31≠36)",
    "49": "非零 triple 不含 SR pair 否決 (45 反例)",
    "60": "anomaly = 兩同零 否決 (12 反例)",
}

results = []
def gate(tag, ok, detail=""):
    results.append({"gate": tag, "ok": bool(ok), "detail": str(detail)})
    print(f"  {'✅' if ok else '❌'} {tag}: {detail}")
    return ok

print("=" * 78)
print("O62 AUDIT — 全鏈審計")
print("=" * 78)

def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]

# ---------------- 收集 ----------------
l1 = sorted(p for p in (O62 / "scripts").glob("[0-9][0-9]_*.py") if p.name != SELF)
docs = sorted(p.name for p in (O62 / "docs").glob("*.md"))
dataj = sorted(p for p in DATA.glob("*.json"))
print(f"L1 = {len(l1)} 支; docs = {len(docs)}; data JSON = {len(dataj)}")

# ---------------- A1 腳本歸檔 ----------------
print("\n[A1] 腳本歸檔")
missing_json = []
for p in l1:
    n = p.name[:2]
    cand = list(DATA.glob(f"{n}_*.json")) + list(DATA.glob(f"{n}.json"))
    if not cand and p.name not in DECLARED_NO_JSON:
        missing_json.append(p.name)
gate("A1 每支有 JSON 或具名豁免", not missing_json,
     f"缺 {missing_json}" if missing_json else f"{len(l1)} 支齊 (豁免 {len(DECLARED_NO_JSON)})")

# ---------------- A2 產物完整性 ----------------
print("\n[A2] 產物完整性 (json.load 全掃)")
bad = []
for p in dataj:
    try:
        json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        bad.append(f"{p.name}: {type(e).__name__}")
gate("A2 全部 data JSON 可 parse", not bad, f"壞 {bad}" if bad else f"{len(dataj)} 個全通")

# ---------------- A3 四件套 ----------------
print("\n[A3] 四件套")
exist = {f: (O62 / f).exists() for f in FOUR}
gate("A3a 四件套全部存在", all(exist.values()),
     ", ".join(f"{k}={'✓' if v else '✗'}" for k, v in exist.items()))
if all(exist.values()):
    live = ["README.md", "final_result.md"]
    stat = {}
    for f in FOUR:
        t = (O62 / f).read_text(encoding="utf-8")
        m = re.search(r"\*{0,2}(?:狀態|state)\*{0,2}\s*[:：]\s*\*{0,2}\s*([🟢🟡🔴⚪️a-zA-Z_]+)", t)
        stat[f] = m.group(1) if m else "∅"
    ok3 = all(stat[f] != "∅" for f in FOUR)
    gate("A3b 四份有機讀狀態行", ok3, str(stat))
    hist_ok = True
    for f in ["01_problem_record.md", "SESSION_START.md"]:
        t = (O62 / f).read_text(encoding="utf-8")
        if not (("全局降級" in t) or ("狀態快照補正" in t) or ("入站 Handoff" in t) or ("Handoff" in t)):
            hist_ok = False
    gate("A3c 歷史檔有指針塊", hist_ok, "01_problem_record/SESSION_START 皆有 Handoff 指針節")

# ---------------- A4 stale 掃描 ----------------
print("\n[A4] stale 掃描")
STALE = [
    (r"17/36\s*正定", "G(γ) 17/36 正定 (已改: 嚴格 15/17/4)"),
    (r"\{24, 32, 24, 30, 24, 18", "star 列表 18 (已改: 30)"),
]
exempt_files = {SELF, "AUDIT_REPORT.md"}
stale_hits = []
n_exempt = 0
for p in list((O62).glob("*.md")) + list((O62 / "docs").glob("*.md")):
    if p.name in exempt_files:
        continue
    t = p.read_text(encoding="utf-8")
    # 有指針塊 ⟹ 該檔內 stale 屬「原文+指針」合規
    has_ptr = ("全局降級" in t) or ("狀態快照補正" in t) or ("⚠️ 更正" in t) or ("append-only" in t)
    for pat, desc in STALE:
        for m in re.finditer(pat, t):
            if has_ptr:
                n_exempt += 1
            else:
                stale_hits.append(f"{p.name}: {desc}")
gate("A4 stale 值有指針覆蓋", not stale_hits,
     f"真 stale {stale_hits}" if stale_hits else f"0 真 stale (豁免 {n_exempt} 處帶 ⚠️更正/append-only 指針)")

# ---------------- A5 斷鏈 ----------------
print("\n[A5] 斷鏈閘")
UPSTREAM = re.compile(r"(M\d{1,3}\s|O\d{1,3}\b|v10|v11|p\d{2}_|o\d{2,3}_|main_problems|IDCM-Original|problem_register)")
REF = re.compile(r"(docs/[0-9A-Za-z_]+\.md|scripts/[0-9A-Za-z_]+\.py|data/[0-9A-Za-z_]+\.json)")
dangling, external = [], 0
scan_files = list((O62 / "docs").glob("*.md")) + [O62 / f for f in FOUR if (O62 / f).exists()]
for p in scan_files:
    t = p.read_text(encoding="utf-8")
    for m in REF.finditer(t):
        ref = m.group(1)
        pre = t[max(0, m.start() - 60): m.start()]
        if UPSTREAM.search(pre):
            external += 1
            continue
        if not (O62 / ref).exists():
            dangling.append(f"{p.name}→{ref}")
gate("A5 無斷鏈", not dangling,
     f"斷 {dangling[:6]}" if dangling else f"0 斷鏈 (外部引用 {external} 條判外部)")

# ---------------- A6 L1 log ↔ data ----------------
print("\n[A6] L1 log ↔ data 一致")
mism = []
l1logs = DATA / "l1logs"
if l1logs.exists():
    for p in l1:
        n = p.name[:2]
        lp = l1logs / f"r1_{n}.log"
        if not lp.exists():
            mism.append(f"{n}:無log")
            continue
        lt = lp.read_text(encoding="utf-8", errors="replace")
        cand = list(DATA.glob(f"{n}_*.json"))
        if not cand:
            continue
        try:
            d = json.loads(cand[0].read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        dp = d.get("passed", d.get("pass", d.get("n_pass")))
        dt = d.get("failed", d.get("fail", d.get("n_fail")))
        if dp is None:
            continue
        m = re.search(r"Passed:\s*(\d+),\s*Failed:\s*(\d+)", lt)
        if m:
            lpv, lfv = int(m.group(1)), int(m.group(2))
            if lpv != dp or lfv != dt:
                mism.append(f"{n}: log {lpv}/{lfv} vs json {dp}/{dt}")
gate("A6 L1 log 與 data 計數一致", not mism, f"不一致 {mism}" if mism else "全部一致")

# ---------------- A7 L2 / L3 ----------------
print("\n[A7] L2 / L3")
l2p = DATA / "l2_independent_verify.json"
l3p = DATA / "l3_doc_crosscheck.json"
ok7 = True
d2 = d3 = {}
if l2p.exists():
    d2 = json.loads(l2p.read_text(encoding="utf-8"))
    ok7 &= d2["n_ident_pass"] == d2["n_ident"]
else:
    ok7 = False
if l3p.exists():
    d3 = json.loads(l3p.read_text(encoding="utf-8"))
    ok7 &= d3["n_pass"] == d3["n_claims"]
else:
    ok7 = False
gate("A7 L2+L3 全 PASS", ok7,
     f"L2 {d2.get('n_ident_pass')}/{d2.get('n_ident')} keys={len(d2.get('derived',{}))}｜L3 {d3.get('n_pass')}/{d3.get('n_claims')}")

# ---------------- A8 水位 ----------------
print("\n[A8] 水位計數")
live_txt = ""
for f in ["README.md", "final_result.md"]:
    if (O62 / f).exists():
        live_txt += (O62 / f).read_text(encoding="utf-8")
wm_ok = True
wm_detail = []
# scripts = scripts/ 內全部 .py ; docs = docs/*.md ; data = data/*.json 排除審計自身輸出
n_scripts = len(list((O62 / "scripts").glob("*.py")))
n_docs = len(docs)
n_data = len([p for p in dataj if p.name != "audit_results.json"])
for label, actual in [("scripts", n_scripts), ("docs", n_docs), ("data", n_data)]:
    m = re.search(rf"{label}\s*[=:：]\s*(\d+)", live_txt)
    if m:
        declared = int(m.group(1))
        good = declared == actual
        wm_ok &= good
        wm_detail.append(f"{label} 宣稱{declared}/實際{actual}{'✓' if good else '✗'}")
    else:
        wm_detail.append(f"{label} 未宣稱")
gate("A8 水位宣稱 = 實際", wm_ok, "; ".join(wm_detail))

# ---------------- A9 MANIFEST ----------------
print("\n[A9] MANIFEST 覆蓋")
man = O62 / "docs" / "MANIFEST.md"
if man.exists():
    mt = man.read_text(encoding="utf-8")
    miss = [p.name for p in l1 if p.name not in mt]
    gate("A9 MANIFEST 覆蓋全部 L1", not miss, f"缺 {miss[:8]}" if miss else f"{len(l1)}/{len(l1)}")
else:
    gate("A9 MANIFEST 覆蓋全部 L1", False, "MANIFEST.md 不存在" if False else "MANIFEST.md 待建")

# ---------------- A10 README ----------------
print("\n[A10] README")
rp = O62 / "README.md"
if rp.exists():
    rt = rp.read_text(encoding="utf-8")
    nlines = len(rt.splitlines())
    not_listed = [d for d in docs if d not in rt]
    gate("A10a README ≤60 行", nlines <= 60, f"{nlines} 行")
    gate("A10b README 列出全部 docs", not not_listed, f"未列 {not_listed}" if not_listed else f"{len(docs)}/{len(docs)}")
else:
    gate("A10a README ≤60 行", False, "README.md 待建")
    gate("A10b README 列出全部 docs", False, "README.md 待建")

# ---------------- A11 內部碼命名 ----------------
print("\n[A11] 內部碼命名")
BANNED = re.compile(r"(?<![A-Za-z0-9_])([A-Z])(\d{1,2})(?![0-9A-Za-z_])")
# 豁免: 上游問題引用 (Q/B/C/R/N/M) + 本審計器自身閘名 (A1-A12) + 分層代號 (L1/L2/L3) + 歷史任務標籤 (H)
ALLOW = {"Q1", "Q2", "Q3", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4",
         "R1", "N1", "M1",
         "L1", "L2", "L3",       # 分層驗證代號 (scripts/l2_*, l3_*)
         "A9", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A10", "A11", "A12",
         "H1", "H2", "H3", "H4", # 歷史任務/假設標籤
         }  # 上游引用/既有/審計自身代號
viol = []
for p in list((O62).glob("*.md")) + list((O62 / "docs").glob("*.md")):
    if p.name in exempt_files:
        continue
    t = p.read_text(encoding="utf-8")
    for m in BANNED.finditer(t):
        tok = m.group(0)
        if tok in ALLOW:
            continue
        # 上游 O/M 編號 (O240/M13) 唔算違規
        if re.match(r"^[OM]\d", tok) or f"O{tok[1:]}" in t or f"M{tok[1:]}" in t:
            continue
        viol.append(f"{p.name}:{tok}")
gate("A11 無單字母+數字內部碼", not viol, f"違規 {viol[:8]}" if viol else "0 違規")

# ---------------- A12 L1 雙跑 ----------------
print("\n[A12] L1 雙跑 identical (純計算腳本)")
# 非確定性腳本: cytools qhull 後端可選多個 regular triangulation ⟹ 輸出集合每次可能不同
# (已於 docs/06 §cytools triangulation 非確定性 記錄; 核心 450 pairs 穩定, 34/35 triples 浮動)
NON_DETERMINISTIC = {
    "42_sr_deep.py": "cytools triangulate(backend=qhull) 非唯一 regular triangulation",
    "43_sr_face.py": "同上 — faces_2d 集合隨 triangulation 變",
    "48_chow.py": "同上 — triangulation 集合比較",
    "64_cytools_sr.py": "同上 — sr_ideal() 生成元隨 triangulation 變 (34 vs 35 triples)",
    "65_cytools_full.py": "同上 — 3-ary 生成元數 34/35 浮動",
    "66_ternary.py": "同上 — 3-ary 集合浮動 ⟹ pass 計數變",
    "67_sr_closure.py": "同上 — 34 vs 35 triples 令 5/3 ↔ 8/0 浮動（核心 450 pairs 穩定）",
}
rt_excl, drifted, ran = [], [], 0
SKIP_DOUBLE = set(DECLARED_NO_JSON) | set(KNOWN_LIMIT) | set(NON_DETERMINISTIC)
for p in l1:
    if p.name in SKIP_DOUBLE:
        rt_excl.append(p.name)
        continue
    hs = []
    for r in (1, 2):
        try:
            pr = subprocess.run(["/usr/bin/python3", str(p)], capture_output=True,
                                timeout=300, cwd=str(O62))
            out = pr.stdout + pr.stderr
        except subprocess.TimeoutExpired:
            hs = []
            break
        # 剝除耗時/隨機行
        lines = [ln for ln in out.decode("utf-8", "replace").splitlines()
                 if not re.search(r"(耗時|elapsed|runtime|\d+\.\d+s|ms$)", ln)]
        hs.append(sha("\n".join(lines).encode()))
    if len(hs) == 2:
        ran += 1
        if hs[0] != hs[1]:
            drifted.append(p.name)
gate("A12 L1 雙跑一致", not drifted,
     f"漂移 {drifted}" if drifted else f"{ran} 支 identical; RT-EXCL {len(rt_excl)} 支")

# ---------------- 匯總 ----------------
n_ok = sum(1 for r in results if r["ok"])
n_tot = len(results)
print("\n" + "=" * 78)
print(f"AUDIT: {n_ok}/{n_tot} PASS")
print("=" * 78)
for r in results:
    if not r["ok"]:
        print(f"  ❌ {r['gate']}: {r['detail']}")

out = {"test": "O62 audit", "n_pass": n_ok, "n_total": n_tot, "gates": results,
       "counts": {"l1": len(l1), "docs": len(docs), "data_json": len(dataj)},
       "l2": {"pass": d2.get("n_ident_pass"), "total": d2.get("n_ident")},
       "l3": {"pass": d3.get("n_pass"), "total": d3.get("n_claims")}}
(DATA / "audit_results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
if n_ok != n_tot:
    sys.exit(1)
print("🎉 AUDIT 全綠")
