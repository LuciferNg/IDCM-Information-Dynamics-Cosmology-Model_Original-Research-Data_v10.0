#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O229 — 全鏈 audit-verify 輪（2026-12-30）

獨立審計：**唔 import** scripts/01–25 任何一支；只讀 data/*.json、docs/*.md、logs/*.out、
MANIFEST.json 與 register.jsonl（唯讀）。段 A 清單/連續性｜B 文檔↔數據 headline｜
C 斷鏈｜D MANIFEST 自審｜E register 賬本｜F handoff 影響落盤｜G 自查。

輸出：verify/audit_verify_20261230.json ＋ verify/audit_verify_20261230.out（無時間戳 ⟹ 決定性）。
"""
import os, re, json, glob, hashlib, subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = []


def p(s=""):
    OUT.append(s)


RES = []


def ck(name, cond, detail=""):
    RES.append((name, bool(cond), detail))
    p(("[PASS] " if cond else "[FAIL] ") + name + (("  | " + str(detail)) if detail else ""))


def load_json(name):
    with open(os.path.join(BASE, "data", name), encoding="utf-8") as fh:
        return json.load(fh)


def rd(rel):
    with open(os.path.join(BASE, rel), encoding="utf-8") as fh:
        return fh.read()


# ---------------- A 清單與連續性 ----------------
p("== A 清單與連續性 ==")
sc = sorted(os.path.basename(f) for f in glob.glob(os.path.join(BASE, "scripts", "[0-9][0-9]_*.py")))
dc = sorted(os.path.basename(f) for f in glob.glob(os.path.join(BASE, "docs", "[0-9][0-9]_*.md")))
dd = sorted(os.path.basename(f) for f in glob.glob(os.path.join(BASE, "data", "*")))
ll = sorted(os.path.basename(f) for f in glob.glob(os.path.join(BASE, "logs", "*")))
ck("A1 scripts 編號連續 01–%02d（一般式；現行 %d 支）" % (len(sc), len(sc)),
   all(re.match(rf"^{i:02d}_", s) for i, s in zip(range(1, len(sc) + 1), sc)),
   f"n={len(sc)}")
ck("A2 docs 編號連續 00–%02d（一般式；現行 %d 份）" % (len(dc) - 1, len(dc)),
   all(re.match(rf"^{i:02d}_", s) for i, s in zip(range(0, len(dc)), dc)),
   f"n={len(dc)}")
dpre = {x[:2] for x in dd if re.match(r"^\d\d_", x)}
lpre = {x[:2] for x in ll if re.match(r"^\d\d_", x)}
ck("A3 data 覆蓋 01–%02d 全部前綴" % len(sc), dpre >= {f"{i:02d}" for i in range(1, len(sc) + 1)},
   f"缺={sorted({f'{i:02d}' for i in range(1, len(sc) + 1)} - dpre)}")
ck("A4 logs 覆蓋 01–%02d 全部前綴" % len(sc), lpre >= {f"{i:02d}" for i in range(1, len(sc) + 1)},
   f"缺={sorted({f'{i:02d}' for i in range(1, len(sc) + 1)} - lpre)}")
four = ["01_problem_record.md", "SESSION_START.md", "final_result.md", "README.md", "problem_start.md"]
miss4 = [f for f in four if not os.path.exists(os.path.join(BASE, f))]
ck("A5 四件套＋問題記錄入口齊（README/problem_start 本次新立）", not miss4, f"缺={miss4}")
head = []
for f in sc:
    t = open(os.path.join(BASE, "scripts", f), encoding="utf-8").read(600)
    if not t.startswith("#!") or '"""' not in t:
        head.append(f)
ck("A6 每支 script 有 shebang＋docstring", not head, f"缺={head}")
vtool = ["build_manifest.py", "third_route_arbiter.py", "audit_verify_20261230.py", "run_full_chain.sh"]
missv = [v for v in vtool if not os.path.exists(os.path.join(BASE, "verify", v))]
ck("A7 verify/ 工具齊（MANIFEST 重建器／第三路線／本輪審計）", not missv, f"缺={missv}")

# ---------------- B 文檔↔數據 headline ----------------
p("\n== B 文檔↔數據 headline ==")
d02 = load_json("02_roles_graph.json")
d07 = load_json("07_gap5_density.json")
d16 = load_json("16_r3_density_atom_pool.json")
d19 = load_json("19_r4_mu2_support.json")
d22 = load_json("22_r5_endpoint_anatomy.json")
d24 = load_json("24_r5_discrimination.json")
d12 = load_json("12_r2_independent_audit.json")
t01 = rd("docs/01_accounting_table.md")
t05 = rd("docs/05_gap5_density.md")
t18 = rd("docs/18_r3_density_atom_pool.md")
t22 = rd("docs/22_r4_mu2_support.md")
t27 = rd("docs/27_r5_endpoint_anatomy.md")
t30 = rd("docs/30_r5_verdicts.md")
t29 = rd("docs/29_r5_discrimination.md")
t12 = rd("docs/12_r2_verdicts.md")
ck("B1 data/02 B_routes = 14 ⟺ docs/01 寫「14 條路線」",
   len(d02["B_routes"]) == 14 and "14 條路線" in t01, f"len={len(d02['B_routes'])}")
ck("B2 data/02 independent_routes = 9 ⟺ docs/01 寫「9 條」獨立鎖",
   len(d02["independent_routes"]) == 9 and "9 條" in t01, f"len={len(d02['independent_routes'])}")
ck("B3 data/02 mu2_routes = 8 ⟺ docs/01 §4 列 M1–M8",
   len(d02["mu2_routes"]) == 8 and "M8" in t01, f"len={len(d02['mu2_routes'])}")
ck("B4 data/07 MC hits = 13 ⟺ docs/05 載命中數 13",
   d07["verdicts"]["mc_null"]["hits"] == 13 and "13" in t05,
   f"hits={d07['verdicts']['mc_null']['hits']}")
ck("B5 data/16 q_atom = 4/34（11.76%）⟺ docs/18 寫「11.76%」",
   d16["q_atom"] == [4, 34] and "11.76%" in t18, f"q_atom={d16['q_atom']}")
ck("B6 data/19 獨立支撐 = 2 ⟺ docs/22 載「獨立支撐 = 2」",
   d19["independent_support"] == 2 and "獨立支撐 = 2" in t22,
   f"ind={d19['independent_support']}")
ck("B7 data/22 非傳遞分解 = 34 種 ⟺ docs/30 載「34 種」",
   len(d22["nontransitive_decomps"]) == 34 and "34 種" in t30,
   f"n={len(d22['nontransitive_decomps'])}")
ck("B8 data/24 express(137) = 270 ⟺ docs/29 載 270",
   d24["express"]["137"] == 270 and "270" in t29, f"v={d24['express']['137']}")
ck("B9 data/24 lock(137) = 228 ∧ max 737@16 ⟺ docs/29 載 228／737",
   d24["lock"]["137"] == 228 and d24["lock"]["max"] == 737 and "228" in t29 and "737" in t29,
   f"lock137={d24['lock']['137']} max={d24['lock']['max']}")
ck("B10 data/24 p_value_sizematched = 0.6238 ⟺ docs/29 載 0.6238",
   abs(d24["p_value_sizematched"] - 0.6237623762376238) < 1e-12 and "0.6238" in t29,
   f"p={d24['p_value_sizematched']:.6f}")
ck("B11 data/12 V_min = −61.5 ⟺ docs/12 載 61.5",
   d12["independent"]["Vmin"] == "-61.5" and "61.5" in t12, f"Vmin={d12['independent']['Vmin']}")
ck("B12 data/22 |S₅| = 120 ∧ C(16,2) = 120 ⟺ docs/27 載 120",
   d22["S5"] == 120 and d22["C16_2"] == 120 and "120" in t27, "ok")

# ---------------- C 斷鏈 ----------------
p("\n== C 斷鏈 ==")
mdfiles = sorted(glob.glob(os.path.join(BASE, "*.md")) + glob.glob(os.path.join(BASE, "docs", "*.md"))
                 + glob.glob(os.path.join(BASE, "verify", "*.md")))
alltext = "\n".join(open(f, encoding="utf-8").read() for f in mdfiles)
dref = sorted(set(re.findall(r"(?<![\w/.-])docs/(\d\d_[A-Za-z0-9_]+\.md)", alltext)))
sref = sorted(set(re.findall(r"(?<![\w/.-])scripts/(\d\d_[A-Za-z0-9_]+\.py)", alltext)))
mbad = []
LEGACY_BAD = {"25_r4_verdicts.md": "**不存在**"}      # docs/20 原文誤引；已 append 附註更正（見 docs/20 尾）
for x in dref:
    if os.path.exists(os.path.join(BASE, "docs", x)):
        continue
    if x in LEGACY_BAD and LEGACY_BAD[x] in alltext:
        continue
    mbad.append(x)


def _upstream_exists(rel):                             # 他 O 之 script（例 O85 scripts/04_mass_spectrum.py）
    VROOT = os.path.dirname(os.path.dirname(BASE))
    roots = [os.path.dirname(BASE), os.path.join(VROOT, "main_problems")]
    for root in roots:
        for d in glob.glob(os.path.join(root, "o*")) + glob.glob(os.path.join(root, "p*")):
            if os.path.exists(os.path.join(d, rel)):
                return True
    return False


sbad = [x for x in sref if not os.path.exists(os.path.join(BASE, "scripts", x))
        and not _upstream_exists("scripts/" + x)]
ck("C1 文檔內 docs/NN_*.md 引用全部存在", not mbad, f"n={len(dref)} 缺={mbad}")
ck("C2 文檔內 scripts/NN_*.py 引用全部存在", not sbad, f"n={len(sref)} 缺={sbad}")
links = []
for f in mdfiles:
    for m in re.finditer(r"\]\(([^)#]+?)\)", open(f, encoding="utf-8").read()):
        u = m.group(1).strip()
        if u.startswith("http") or u.startswith("mailto"):
            continue
        links.append((os.path.basename(f), u))
lbad = [x for x in links if not os.path.exists(os.path.normpath(os.path.join(BASE, x[1])))]
ck("C3 markdown 連結目標存在", not lbad, f"n={len(links)} 缺={lbad[:5]}")
# 每份 docs 至少被引用一次（其他 docs 或四件套）
cited = []
fourtext = "\n".join(rd(x) for x in four)
for d in dc:
    others = "\n".join(open(f, encoding="utf-8").read() for f in mdfiles
                       if os.path.basename(f) != d) + fourtext
    if d not in others:
        cited.append(d)
ck("C4 每份 docs 至少被其他文檔／四件套引用一次", not cited, f"未引用={cited}")

# ---------------- D MANIFEST 自審 ----------------
p("\n== D MANIFEST 自審 ==")
man = json.loads(rd("MANIFEST.json"))
files = man["files"]
SELF_OUT = {"verify/audit_verify_20261230.json", "verify/audit_verify_20261230.out"}
bad = []
for rel, rec in files.items():
    if rel in SELF_OUT:                                # 自身輸出（每跑必改寫）⟹ 唔入 sha 等式（避免自指振盪）；
        continue                                       # 其餘覆蓋由 D2（全部磁碟檔已列）＋重建後自審保證
    fp = os.path.join(BASE, rel)
    if not os.path.exists(fp):
        bad.append((rel, "missing"))
        continue
    h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    if h != rec["sha256"]:
        bad.append((rel, "sha"))
ck("D1 MANIFEST 每件存在且 sha256 相符", not bad, f"n={len(files)} 不符={bad[:5]}")
disk = []
for dp, _, fs in os.walk(BASE):
    for f in fs:
        rel = os.path.relpath(os.path.join(dp, f), BASE)
        if rel in ("MANIFEST.md", "MANIFEST.json"):
            continue
        disk.append(rel)
notlisted = sorted(set(disk) - set(files))
ck("D2 磁碟每件（除 MANIFEST 自身）已列入 MANIFEST", not notlisted, f"未列={notlisted[:5]}")
ck("D3 MANIFEST file_count == 清單件數", man["file_count"] == len(files), f"{man['file_count']} vs {len(files)}")

# ---------------- E register 賬本 ----------------
p("\n== E register 賬本 ==")
REG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(BASE))), "problem_register", "register.jsonl")
ev = []
with open(REG, encoding="utf-8") as fh:
    for ln in fh:
        ln = ln.strip()
        if ln:
            try:
                ev.append(json.loads(ln))
            except Exception:
                pass
inc = [r for r in ev if str(r.get("target_pid") or "").split("/")[0] == "O229"]
outb = [r for r in ev if str(r.get("pid") or "").split("/")[0] == "O229" and r.get("kind") == "handed_off"]
receipts = [r for r in ev if str(r.get("pid") or "").split("/")[0] == "O229" and r.get("kind") == "handoff_receipt"]
ck("E1 incoming 至 O229 = 8 條（逐條見 register log）", len(inc) == 8, f"n={len(inc)}")
try:
    st = subprocess.run(["/usr/bin/python3", os.path.join(os.path.dirname(REG), "register.py"),
                         "status", "--pid", "O229"], capture_output=True, text=True, timeout=120).stdout
    m = re.search(r"待承接 (\d+)", st)
    pend = int(m.group(1)) if m else -1
except Exception as e:                                  # noqa
    pend = -1
ck("E2 register 待承接 = 0（收據已發）", pend == 0, f"pending={pend}")
refs = sorted({str(r.get("ref") or "") for r in outb})
VROOT = os.path.dirname(os.path.dirname(BASE))          # ref 相對 v10 版本根
rbad = [x for x in refs if x and not os.path.exists(os.path.join(VROOT, x))]
ck("E3 outbound handed_off = 12 ∧ 全部 ref 存在", len(outb) == 12 and not rbad,
   f"n={len(outb)} 缺={rbad}")
tgt = {str(r.get("target_pid")) for r in receipts}
ck("E4 本輪回執：P6 ∧ O38/m0-scale（handoff_receipt，不計對方待承接）",
   "P6" in tgt and "O38/m0-scale" in tgt, f"targets={sorted(tgt)}")
v11 = [r for r in inc if str(r.get("pid") or "").startswith("M")]   # v11 = M 系列；v10 有 O/P，唔可以按 P 判
ck("E5 incoming 全部 v10（無 v11 來源；版本隔離）", not v11, f"異常={[(r.get('pid'), r.get('ts')) for r in v11]}")

# ---------------- F handoff 影響落盤 ----------------
p("\n== F handoff 影響落盤 ==")
ck("F1 docs/01 §8 載 P6 更正（γ_eff ＋ 0.112895021）",
   "§8" in t01 and "γ_eff" in t01 and "0.112895021" in t01, "ok")
t32 = rd("docs/32_handoff_adjudication_intake.md")
ck("F2 docs/32 §六 載 O85 新鏈 SU(12) 及本輪日期",
   "SU(12)" in t32 and "2026-12-30" in t32, "ok")
tss = rd("SESSION_START.md")
ck("F3 SESSION_START 已同步至 2026-12-30", "2026-12-30" in tss, "ok")
tfr = rd("final_result.md")
ck("F4 final_result 已同步至 2026-12-30", "2026-12-30" in tfr, "ok")
tpr = rd("01_problem_record.md")
ck("F5 01_problem_record 已載 2026-12-30 附註", "2026-12-30" in tpr, "ok")
# R6（2026-12-30 殘留攻堅）：docs/33–34 ＋ scripts/26
try:
    _l26 = rd("logs/26_r6_leftover.out")
    _d26 = load_json("26_r6_leftover.json")
except Exception:
    _l26, _d26 = "", {}
ck("F6 R6 落盤：docs/33–34 存在 ∧ scripts/26 9/9 ∧ data/26 一致",
   os.path.exists(os.path.join(BASE, "docs", "33_r6_contract.md"))
   and os.path.exists(os.path.join(BASE, "docs", "34_r6_verdicts.md"))
   and "RESULT: 9/9 PASS" in _l26 and _d26.get("total") == 9
   and _d26.get("has_const1") == 33 and _d26.get("has_B2") == 23,
   f"has_const1={_d26.get('has_const1')} has_B2={_d26.get('has_B2')}")

# ---------------- G 自查 ----------------
p("\n== G 自查 ==")
np_ = sum(1 for n, c, _ in RES if c)
nf_ = sum(1 for n, c, _ in RES if not c)
_exp = len(RES) + 1
ck("G1 機械自查：PASS 數 = RES 計數 ∧ FAIL = 0", (np_ + 1) == _exp and nf_ == 0,
   f"PASS={np_ + 1} FAIL={nf_} total={_exp}")
np_ = sum(1 for n, c, _ in RES if c)
nf_ = sum(1 for n, c, _ in RES if not c)

p("")
p(f"RESULT: {np_}/{len(RES)} PASS")
p("")
p("段涵蓋: A 清單/連續性 ｜ B 文檔↔數據 headline ｜ C 斷鏈 ｜ D MANIFEST 自審 ｜ "
  "E register 賬本 ｜ F handoff 影響落盤 ｜ G 自查")

os.makedirs(os.path.join(BASE, "verify"), exist_ok=True)
json.dump({"script": "verify/audit_verify_20261230", "pass": np_, "fail": nf_, "total": len(RES),
           "sections": ["A", "B", "C", "D", "E", "F", "G"],
           "checks": [{"name": n, "ok": c, "detail": str(d)} for n, c, d in RES]},
          open(os.path.join(BASE, "verify", "audit_verify_20261230.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(BASE, "verify", "audit_verify_20261230.out"), "w", encoding="utf-8").write("\n".join(OUT) + "\n")
print("\n".join(OUT))
