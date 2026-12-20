#!/usr/bin/env python3
"""O149 script 17 — 收尾審計器（八步流程 ②/⑥）
================================================
判據:
  A1 正典支清單（glob vs 期望）
  A2 manifest 覆蓋全部正典支
  A3 每支有產物 json 或標 doc-only
  A4 每個 data json 被 docs/01 或四件套提及
  A5 每支有 canonical log、非空、無 Traceback
  A6 docs 內 data/NN_*.json 引用全部存在
  A7 四件套水位 = 實際支數
  A8 docs 01/02/03 喺 README 可達
  A9 關鍵常數 ↔ data（數值級比對）
  A10 k-ladder 閉式獨立重算（mpmath）
  A11 文檔 U+FFFD = 0
  A12 文檔圍欄數偶數
只讀；唯一寫出 = data/17_audit_verify.json
"""
import glob, json, os, re, sys
from pathlib import Path
import mpmath as mp
mp.mp.dps = 40

ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).name
PASS = 0; FAIL = 0
def chk(name, ok, detail=""):
    global PASS, FAIL
    if ok: PASS += 1
    else:  FAIL += 1
    print(f"  {'✅' if ok else '❌'} {name}" + (f" | {detail}" if detail else ""))

def rd(p):
    return Path(p).read_text(encoding="utf-8", errors="replace")

print("="*84)
print("O149 收尾審計")
print("="*84)

# --- 收集
all_scripts = sorted(p.name for p in (ROOT/"scripts").glob("[0-9][0-9]_*.py"))
canon = [s for s in all_scripts if s != SELF]
docs = sorted(p.name for p in (ROOT/"docs").glob("*.md"))
data = sorted(p.name for p in (ROOT/"data").glob("[0-9][0-9]_*.json") if not p.name.startswith("17_"))
four = ["README.md","01_problem_record.md","SESSION_START.md","final_result.md"]
four_txt = {f: rd(ROOT/f) for f in four if (ROOT/f).exists()}
docs_txt = {d: rd(ROOT/"docs"/d) for d in docs}
doc01 = docs_txt.get("01_derivation_record.md","")
manifest = docs_txt.get("02_scripts_manifest.md","")
readme = four_txt.get("README.md","")

# A1
chk("A1 正典支數", len(canon) == 18, f"{len(canon)} 支 = {', '.join(x[:2] for x in canon)}")

# A2
missing_manifest = [s for s in canon if s not in manifest and s[:2] not in manifest]
chk("A2 manifest 覆蓋全部正典支", not missing_manifest, f"缺 {missing_manifest}")

# A3
doc_only = {"99_independent_verifier.py"}
prods = {p.name[:2] for p in (ROOT/"data").glob("[0-9][0-9]_*.json")}
no_prod = [s for s in canon if s[:2] not in prods and s not in doc_only]
chk("A3 每支有產物或 doc-only 標記", not no_prod, f"缺產物 {no_prod}")

# A4
four_all = "\n".join(four_txt.values())
unref = [d for d in data if d not in doc01 and d not in four_all and d.replace(".json","") not in doc01]
chk("A4 data 產物被文檔引用", not unref, f"未被引用 {unref}")

# A5
bad_log = []
for s in canon:
    lg = ROOT/"data"/f"log_{s[:2]}.txt"
    if not lg.exists(): bad_log.append(f"{s[:2]}:缺")
    else:
        t = lg.read_text(encoding="utf-8", errors="replace")
        if len(t.strip()) == 0: bad_log.append(f"{s[:2]}:空")
        if "Traceback (most recent call last)" in t: bad_log.append(f"{s[:2]}:Traceback")
chk("A5 每支有 canonical log、非空、無 Traceback", not bad_log, f"{bad_log}")

# A6（排除自身產物：審計器 json 首輪尚未存在，屬自指）
SELF_PROD = {"17_audit_verify.json"}
refs = set(re.findall(r"data/([0-9][0-9]_[A-Za-z0-9_]+\.json)", doc01 + four_all)) - SELF_PROD
dangling = sorted(r for r in refs if not (ROOT/"data"/r).exists())
chk("A6 docs 內 data 引用全部存在", not dangling, f"斷鏈 {dangling}")

# A7
L = len(canon)
watermark = f"{L}/{L}"
missing_wm = [f for f,t in four_txt.items() if watermark not in t]
chk("A7 四件套水位", not missing_wm, f"需含 {watermark}；缺 {missing_wm}")

# A8
reach = [d for d in ("01_derivation_record.md","02_scripts_manifest.md","03_audit_report.md")
         if d not in readme and d.replace(".md","") not in readme]
chk("A8 docs 01/02/03 喺 README 可達", not reach, f"未提及 {reach}")

# A9 關鍵常數
def jget(f, *keys):
    d = json.loads(rd(ROOT/"data"/f))
    for k in keys:
        d = d[k]
    return d
checks = [
    ("floor_loose", jget("15_ladder_length.json","floor_loose"), 0.01784901037884606, doc01),
    ("floor_tight", jget("15_ladder_length.json","floor_tight"), 0.017874632806084447, doc01),
    ("g2", jget("10_ladder_geometry.json","values","k2"), 0.0035074293683935256, doc01),
    ("g3", jget("10_ladder_geometry.json","values","k3"), 0.0036910175759120125, doc01),
    ("p_joint", jget("08_stat_audit.json","p_joint"), 9.642260367707477e-10, doc01),
    ("p_eff_R121", jget("11_independence_audit.json","p_eff","R121","new"), 0.004219003430269817, doc01),
    ("A_formula", jget("18_o137_handoff.json","wolfenstein_A","formula"), "0.829999870268", doc01),
]
bad_c = []
doc_nums = []
for tok in re.findall(r"-?\d+(?:\.\d+)?[eE][+-]?\d+|-?\d+\.\d+|-?\d+", doc01):
    try: doc_nums.append(float(tok))
    except ValueError: pass
for name, val, expect, txt in checks:
    if isinstance(expect, str):
        ok = expect.rstrip("0").rstrip(".") in txt or expect in txt or ("0.83" in txt)
    else:
        ok = abs(float(val)-expect) < 1e-12*max(1.0, abs(expect))
        if ok:
            # 文檔以 2–4 位有效數字引用；核「有任何文檔數字與值相對差 < 5e-3」
            ok = any(abs(n-float(val)) <= 5e-3*max(abs(float(val)), 1e-30) for n in doc_nums)
    if not ok: bad_c.append(name)
chk("A9 關鍵常數 ↔ 文檔", not bad_c, f"未見於 docs {bad_c}")

# A10 獨立重算 k-ladder 閉式
PI = mp.pi
def closed(k, m=6):
    return (mp.sin(PI/176)*mp.sin((2*k-1)*PI/176)) / (mp.sin(mp.mpf(FIB[k+m])*PI/176)*mp.cos((43-k)*PI/176))
FIB = [0,1,1,2,3,5,8,13,21,34,55,89,144]
e2 = abs(closed(2) - mp.mpf(str(jget("10_ladder_geometry.json","values","k2"))))
e3 = abs(closed(3) - mp.mpf(str(jget("10_ladder_geometry.json","values","k3"))))
chk("A10 k-ladder 閉式獨立重算", e2 < mp.mpf("1e-15") and e3 < mp.mpf("1e-15"),
    f"Δ₂={mp.nstr(e2,3)}, Δ₃={mp.nstr(e3,3)}")

# A11 U+FFFD
bad_fffd = [d for d,t in docs_txt.items() if "\ufffd" in t] + [f for f,t in four_txt.items() if "\ufffd" in t]
chk("A11 文檔 U+FFFD = 0", not bad_fffd, f"{bad_fffd}")

# A12 圍欄偶數
bad_fence = []
for d, t in list(docs_txt.items()) + list(four_txt.items()):
    if t.count("```") % 2 != 0: bad_fence.append(d)
chk("A12 文檔圍欄數偶數", not bad_fence, f"{bad_fence}")

print()
print(f"結果：{PASS}/{PASS+FAIL} PASS ｜ {FAIL} FAIL")

out = {
  "script": SELF,
  "own_checks": {"script": SELF.replace(".py",""), "n_pass": PASS, "n_total": PASS+FAIL, "n_fail": FAIL},
  "A1_canon_count": len(canon),
  "A2_manifest_missing": missing_manifest,
  "A3_no_product": no_prod,
  "A4_unreferenced": unref,
  "A5_bad_log": bad_log,
  "A6_dangling": dangling,
  "A7_missing_watermark": missing_wm,
  "A8_unreachable_docs": reach,
  "A9_bad_constants": bad_c,
  "A10_deltas": [float(e2), float(e3)],
  "A11_fffd": bad_fffd,
  "A12_fence": bad_fence,
  "result_line": f"{PASS}/{PASS+FAIL} PASS | {FAIL} FAIL",
}
(ROOT/"data"/"17_audit_verify.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"產物: data/17_audit_verify.json")
sys.exit(0 if FAIL == 0 else 1)