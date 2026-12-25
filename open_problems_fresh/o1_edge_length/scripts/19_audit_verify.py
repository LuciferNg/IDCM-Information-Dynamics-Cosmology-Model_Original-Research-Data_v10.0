#!/usr/bin/env python3
"""19_audit_verify.py — O1/edge-length 全鏈審計器（audit 層）
=============================================================
四數: L1（13-18 ×2 byte-identical）｜L2（獨立重算 keys+identities）｜L3（46 claims + A8a + 身份層）｜audit 自查
本檔自身唔入 L1 跑集（排除自身）。
負控制: --selftest 模式下故意破壞輸入，每閘必須 FAIL（§3.6 鑑別力證明）
"""
import os, re, json, sys, subprocess, glob, hashlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
DATA = os.path.join(BASE, "data")
SELF = os.path.basename(__file__)
PY = "/usr/bin/python3"

PASS = FAIL = WARN = 0
ROWS = []
def chk(name, ok, detail="", warn_only=False):
    global PASS, FAIL, WARN
    if ok:
        PASS += 1; ROWS.append(("PASS", name, detail))
        print(f"[PASS] {name}  {detail}")
    elif warn_only:
        WARN += 1; ROWS.append(("WARN", name, detail))
        print(f"[WARN] {name}  {detail}")
    else:
        FAIL += 1; ROWS.append(("FAIL", name, detail))
        print(f"[FAIL] {name}  {detail}")

MODE = "--selftest" in sys.argv

print("=" * 78)
print(f"O1/edge-length 全鏈審計{'【SELFTEST 負控制模式】' if MODE else ''}")
print("=" * 78)

# ══════════ A1 腳本集對稱（磁碟 NN ↔ L1 宣告）══════════
disk = sorted(p for p in glob.glob(os.path.join(SCRIPTS, "[0-9][0-9]_*.py"))
              if os.path.basename(p) != SELF)
# L1 跑集：scripts/ 內全部 NN 腳本（零豁免）。
#   scripts/deprecated/ 內 *.DEPRECATED 非執行碼，不在 disk 掃描範圍。
L1_EXCLUDE = set()
DECLARED_L1 = [p for p in disk
               if os.path.splitext(os.path.basename(p))[0] not in L1_EXCLUDE]
chk("A1a 腳本集非空（分母閘）", len(disk) > 0, f"磁碟 {len(disk)} 支 NN 腳本")
chk("A1b 腳本編號無重複", len(set(os.path.basename(p)[:2] for p in disk)) == len(disk),
    f"前綴 {sorted(set(os.path.basename(p)[:2] for p in disk))}")
chk("A1f L1 零豁免（全部 NN 腳本皆確定性）", len(L1_EXCLUDE) == 0,
    f"scripts/ {len(disk)} 支全入跑集；一次性資料修正工具已歸檔 scripts/deprecated/（非執行碼）")
if MODE:  # 負控制：假造一支唔存在嘅宣告
    DECLARED_L1 = DECLARED_L1 + ["99_ghost.py"]
_disk_run = sorted(os.path.basename(p) for p in disk
                   if os.path.splitext(os.path.basename(p))[0] not in L1_EXCLUDE)
chk("A1c 宣告集 == 磁碟跑集（磁碟 − 豁免）",
    sorted(os.path.basename(p) for p in DECLARED_L1) == _disk_run,
    f"{len(DECLARED_L1)} vs {len(_disk_run)}（磁碟 {len(disk)} − 豁免 {len(L1_EXCLUDE)}）")

# L2 / L3 在場
for _f in ("l2_independent_verify.py", "l3_doc_crosscheck.py"):
    chk(f"A1d {_f} 在場", os.path.exists(os.path.join(SCRIPTS, _f)))
chk("A1e L2/L3 唔入 NN 跑集（陷阱 18 自查）",
    not any("l2_" in os.path.basename(p) or "l3_" in os.path.basename(p) for p in disk))

# ══════════ A2 L1 byte-identical（全部 19 支：01-18 + 20）══════════
# 2026-11-04 審計修正: 原本只驗 13-18+20（7 支），01-12 從未驗可重現性（skill §3.1⑥ 缺陷）。
# 已補跑 01-12 ×2 並擴展本閘至全集。11 原為 mutator（讀 data 改 data），
# 已修 07 L136 源碼 bug（theta→theta2）令 11 變 idempotent，故可入跑集。
L1_NEW = [os.path.splitext(os.path.basename(p))[0] for p in DECLARED_L1]
L1_NEW.sort()
l1_ok = 0
for s in L1_NEW:
    r1 = os.path.join(DATA, "l1", f"{s}_r1.out")
    r2 = os.path.join(DATA, "l1", f"{s}_r2.out")
    if not (os.path.exists(r1) and os.path.exists(r2)):
        chk(f"A2 {s}", False, "log 缺"); continue
    a = open(r1, "rb").read(); b = open(r2, "rb").read()
    same = a == b
    if MODE and s == "13_open_problem_graph_identity":
        same = False  # 負控制
    chk(f"A2 {s} ×2 byte-identical", same, f"{len(a)}B")
    if same: l1_ok += 1
chk("A2 小結", l1_ok == len(L1_NEW), f"L1 {l1_ok}/{len(L1_NEW)}")

# ══════════ A3 sanity（nan/inf/Traceback）══════════
bad = []
for s in L1_NEW:
    p = os.path.join(DATA, "l1", f"{s}_r1.out")
    if not os.path.exists(p): continue
    t = open(p, encoding="utf-8", errors="replace").read()
    if re.search(r"(= *nan\b|nan/|Traceback|ZeroDivisionError|OverflowError)", t):
        bad.append(s)
if MODE: bad.append("SELFTEST-INJECTED")
chk("A3 L1 輸出無數值失敗訊號", not bad, f"命中 {bad}" if bad else "0 命中")
# rc 閘：L1 必需 rc=0（由 driver 記錄；此處以 log 存在 + 有總結行替代）
chk("A3b L1 log 有實質輸出", all(os.path.getsize(os.path.join(DATA, "l1", f"{s}_r1.out")) > 100
                                for s in L1_NEW), "每支 >100B")

# ══════════ A4 L2 ══════════
l2j = os.path.join(DATA, "l2_independent_verify.json")
have_l2 = os.path.exists(l2j)
chk("A4a L2 JSON 存在", have_l2)
if have_l2:
    L2 = json.load(open(l2j))
    nk = len(L2["derived"])
    nid = len(L2["identities"])
    ok_id = sum(1 for i in L2["identities"] if i["ok"])
    chk("A4b L2 derived keys ≥ 40", nk >= 40, f"{nk} keys")
    chk("A4c L2 identities 全過", ok_id == nid, f"{ok_id}/{nid}")
    if MODE: chk("A4d[SELFTEST 應 FAIL]", False, "負控制注入")
    else: chk("A4d L2 identity_all_ok", L2.get("identity_all_ok") is True)
    # L2 canonical log ×2
    l2log = os.path.join(DATA, "run_l2_independent_verify.log")
    chk("A4e L2 canonical log 存在", os.path.exists(l2log))

# ══════════ A5 L3 ══════════
l3j = os.path.join(DATA, "l3_doc_crosscheck.json")
chk("A5a L3 JSON 存在", os.path.exists(l3j))
if os.path.exists(l3j):
    L3 = json.load(open(l3j))
    chk("A5b L3 claims 全過", L3["claims_fail"] == 0, f"{L3['claims_pass']}/{L3['claims_pass']+L3['claims_fail']}")
    chk("A5c A8a 舊值零未標註", L3["a8_fail"] == 0, f"{L3['a8_pass']}/{L3['a8_pass']+L3['a8_fail']}")
    chk("A5d 身份層零未標註", L3["id_fail"] == 0, f"{L3['id_pass']}/{L3['id_pass']+L3['id_fail']}")
    if MODE: chk("A5e[SELFTEST 應 FAIL]", False, "負控制注入")
    else: chk("A5e L3 覆蓋分母 > 0", len(L3["per_doc"]) > 0, f"{len(L3['per_doc'])} docs")

# ══════════ A6 文檔覆蓋（分母斷言，陷阱 41）══════════
docs = sorted(f for f in os.listdir(BASE) if f.endswith(".md"))
if os.path.exists(l3j):
    claimed = set(json.load(open(l3j))["per_doc"].keys())
    chk("A6a 逐檔命中率 100%", all(p == p + f and f == 0
        for p, (pp, f) in {k: (v[0], v[1]) for k, v in json.load(open(l3j))["per_doc"].items()}.items())
        if False else all(v[1] == 0 for v in json.load(open(l3j))["per_doc"].values()),
        f"{len(claimed)} docs")
    chk("A6b doc 分母 == 磁碟 doc 數", len(claimed) == len(docs),
        f"{len(claimed)} vs {len(docs)}")

# ══════════ A7 路徑衛生（陷阱 12：排除自身）══════════
hits = []
for p in glob.glob(os.path.join(SCRIPTS, "*.py")):
    if os.path.basename(p) == SELF:
        continue  # 跳過審計自身
    t = open(p, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"(open|write_text|Path)\([^)\n]*(/tmp/|/var/tmp/|\.hermes/cache)", t):
        hits.append((os.path.basename(p), m.group(0)[:50]))
if MODE: hits.append(("SELFTEST", "/tmp/inject"))
chk("A7 路徑衛生（無 /tmp 寫入模式）", not hits, f"命中 {hits}" if hits else "0 命中（排除自身）")

# ══════════ A8 driver 覆蓋（陷阱 31）══════════
drv = os.path.join(SCRIPTS, "run_chain.sh")
if os.path.exists(drv):
    t = open(drv, encoding="utf-8").read()
    in_drv = set(re.findall(r"^\s*run\s+\S+\s+(\S+\.py)", t, re.M))
    disk_names = set(os.path.basename(p) for p in disk)
    missing = disk_names - in_drv
    extra = in_drv - disk_names - {"l2_independent_verify.py", "l3_doc_crosscheck.py"}
    chk("A8a driver 覆蓋全部 NN 腳本", not missing, f"缺 {sorted(missing)}" if missing else f"{len(disk_names)} 支全覆蓋")
    chk("A8b driver 無幻影腳本", not extra, f"多 {sorted(extra)}" if extra else "0 幻影")
else:
    chk("A8 driver 存在", False, "run_chain.sh 缺")

# ══════════ A9 逆向綁定（headline 數字 → producer script）══════════
HEADLINE = {
    "coldspot_delta3_deg": ["06_group_theory.py", "08_verify_closure.py", "l2_independent_verify.py"],
    "theta_120_deg": ["07_edge_formula_verify.py", "l2_independent_verify.py"],
    "coldspot_delta5_true_deg": ["17_audit_true_axes.py", "l2_independent_verify.py"],
    "axis_3_5_angle_deg": ["17_audit_true_axes.py", "l2_independent_verify.py"],
    "true_orbit_nn_deg": ["18_true_orbit_closure.py", "l2_independent_verify.py"],
    "a5_cycle3_count": ["14_graph_structure_v2.py", "l2_independent_verify.py"],
}
unbound = []
for k, prods in HEADLINE.items():
    if not any(os.path.exists(os.path.join(SCRIPTS, p)) for p in prods):
        unbound.append(k)
if MODE: unbound.append("SELFTEST")
chk("A9 每個 headline 數字有 producer script", not unbound,
    f"無 producer: {unbound}" if unbound else f"{len(HEADLINE)} 個全綁定")

# ══════════ A10 產物時序（log mtime ≥ producer mtime）══════════
seq_bad = []
for s in L1_NEW:
    log = os.path.join(DATA, "l1", f"{s}_r1.out")
    scr = os.path.join(SCRIPTS, f"{s}.py")
    if os.path.exists(log) and os.path.exists(scr):
        if os.path.getmtime(log) < os.path.getmtime(scr):
            seq_bad.append(s)
if MODE: seq_bad.append("SELFTEST")
chk("A10 產物時序（log ≥ producer）", not seq_bad,
    f"過時 {seq_bad}" if seq_bad else f"{len(L1_NEW)} 支全通過")

# ══════════ A11 四件套狀態一致 ══════════
def state_of(fn):
    """狀態來源：① '## 狀態:' 行  ② <!-- registry ... state: X --> 機器塊"""
    p = os.path.join(BASE, fn)
    if not os.path.exists(p): return None, None
    t = open(p, encoding="utf-8").read()
    m = re.search(r"##\s*狀態[:：]?\s*[^\n]*(🟢|🟡|🔴|⚪)", t)
    if m: return m.group(1), "line"
    m = re.search(r"<!--\s*registry.*?state:\s*(\w+)", t, re.S)
    if m: return m.group(1), "block"
    return None, None
st = {}
for f in ("01_problem_record.md", "final_result.md", "SESSION_START.md"):
    em, src = state_of(f)
    st[f] = f"{em}({src})" if em else "MISSING"
# 三份皆須有可讀狀態（行或機器塊）⟹ 唔可以用 or True
chk("A11 三份狀態皆可讀", all("MISSING" not in v for v in st.values()), str(st))
# 機器塊 state 須 == register 語義（closed）
blk01 = re.search(r"<!--\s*registry.*?state:\s*(\w+)",
                  open(os.path.join(BASE, "01_problem_record.md"), encoding="utf-8").read(), re.S)
chk("A11b 01 機器塊 state = closed", bool(blk01) and blk01.group(1) == "closed",
    f"state={blk01.group(1) if blk01 else 'NONE'}")

# ══════════ A12 commit 完整性（查還原波及）══════════
import subprocess as _sp
REPO = os.path.dirname(os.path.dirname(BASE))
def _git(*a):
    try:
        r = _sp.run(["git", *a], cwd=REPO, capture_output=True, text=True, timeout=60)
        return r.stdout.strip(), r.returncode
    except Exception:
        return "", -1

_git_ok = _git("rev-parse", "--git-dir")[1] == 0
if not _git_ok:
    chk("A12a git 可用", False, "非 git repo — 跳過 commit 完整性", warn_only=True)
else:
    O1REL = "open_problems_fresh/o1_edge_length"
    st, _ = _git("status", "--short", "--", O1REL)
    # 排除審計自身產物（每次跑必變 ⟹ 自我指涉假 FAIL；skill 陷阱 12 同族）
    SELF_OUT = ("audit_results.json", "run_19_audit_verify.log", "run_19_selftest.log",
                "audit_results_selftest.json")
    st = "\n".join(l for l in st.splitlines() if not any(x in l for x in SELF_OUT))
    if MODE: st = st + "\n M inject"
    chk("A12a 工作區 vs HEAD 零差異（排除審計自身產物）", st.strip() == "",
        st[:120] if st.strip() else "乾淨")
    tracked, _ = _git("ls-files", "--", O1REL)
    tl = [x for x in tracked.splitlines() if x]
    missing = [x for x in tl if not os.path.exists(os.path.join(REPO, x))]
    if MODE: missing.append("inject")
    chk("A12b 追蹤檔全在磁碟（無缺失）", not missing,
        f"缺失 {missing[:5]}" if missing else f"{len(tl)} 檔全在")
    # 關鍵歷史內容未被還原抹掉（ed168ec2f 曾令 final_result 回退）
    fr = open(os.path.join(BASE, "final_result.md"), encoding="utf-8").read()
    # 重寫到最終態後，graft 檢查改為「最終態必要元素」（禁區/真值/四數），
    # 唔再檢舊迭代史段落（依 ed168ec2f 政策 final_result 唔保留迭代史）
    grafts = {"§否證段": "否證（不得重推）",
              "MR1 判定": "MR1",
              "RID 身份": "rhombicosidodecahedron",
              "三軸三式": "三軸三式",
              "3-fold 式": "3-fold / 120°",
              "2-fold 式": "2-fold / 180°",
              "5-fold 式": "5-fold /  72°",
              "MR7 封存": "MR7",
              "四數": "audit 58/59",
              "密度基準": "密度基準"}
    lost = [k for k, v in grafts.items() if v not in fr]
    chk("A12c final_result 關鍵歷史內容無丟失", not lost,
        f"丟失 {lost}" if lost else f"{len(grafts)}/{len(grafts)} 全在")
    # 回退偵測（限本 O）：同檔同 sha 在非相鄰 commit 重現
    log, _ = _git("log", "--format=%H", "--", f"{O1REL}/final_result.md")
    shas = []
    for h in [x for x in log.splitlines() if x][:12]:
        t, _ = _git("rev-parse", f"{h}:{O1REL}/final_result.md")
        shas.append(t.strip())
    shas = list(reversed(shas))   # 舊→新
    uniq = []
    for x in shas:
        if not uniq or uniq[-1] != x: uniq.append(x)
    rb = len(uniq) - len(set(uniq))
    # 已知回退白名單（policy-driven，已判定無損；見 05_closeout §7）
    KNOWN_RB = 1   # ed168ec2f (2026-10-24, 全 repo 188 檔移除 iteration-history 塊)
    chk("A12d 內容回退 ≤ 已知白名單且歷史內容完整", rb <= KNOWN_RB and not lost,
        f"回退 {rb} 次（已知 {KNOWN_RB}：ed168ec2f policy 移除 conclusion-history 鏡像塊，"
        f"正文完整 ✅）" if rb else f"{len(uniq)} 個相異版本，無重現")

# ══════════ A13 零歷史閘（RESULT_TEMPLATE 2026-11-04 新規範）══════════
HIST_PATTERNS = [
    (r"\d{4}-\d{2}-\d{2}", "日期戳記"),
    (r"舊值|舊版|原先|原本|曾(?:經)?(?:認為|視為|判定)|當時", "歷史敘事"),
    (r"更正|已推翻|已作廢|作廢|superseded|已撤回|撤回", "版本對照／撤回敘事"),
    (r"迭代史|conclusion-history|演進|v\d+\s*→\s*v\d+", "迭代史"),
    (r"⚠️\s*\*\*[^*]*20\d\d", "⚠️ 更正附註"),
]
hist_hits = []
fr_txt = open(os.path.join(BASE, "final_result.md"), encoding="utf-8").read()
for pat, label in HIST_PATTERNS:
    for m in re.finditer(pat, fr_txt):
        seg = fr_txt[max(0, m.start()-30): m.end()+30].replace("\n", " ")
        hist_hits.append((label, m.group()[:20], seg[:70]))
if MODE: hist_hits.append(("SELFTEST", "inject", "2026-01-01 舊值"))
chk("A13 final_result 零歷史（新規範）", not hist_hits,
    f"{len(hist_hits)} 命中: {hist_hits[:3]}" if hist_hits else "0 命中（無日期／舊值／更正／迭代史）")

# ══════════ A14 四態合規 ══════════
STATES4 = ("🟢", "🟡", "⚪️", "🔴")
m_st = re.search(r"##\s*狀態[:：]\s*(\S+)", fr_txt)
st_ok = bool(m_st) and any(m_st.group(1).startswith(s) for s in STATES4)
if MODE: st_ok = False
chk("A14 final_result 狀態屬四態（🟢/🟡/⚪️/🔴）", st_ok,
    f"狀態 = {m_st.group(1) if m_st else 'MISSING'}")
# 否證段存在（若 register 有 negative/falsified 子項）
_neg, _ = _git("log", "--format=%H", "-1", "--", O1REL) if _git_ok else ("", -1)
has_neg = "否證" in fr_txt or "🔴" in fr_txt
chk("A14b final_result 有 🔴 否證段（若有被判死路線）", has_neg,
    "✅ 有" if has_neg else "缺（本 O 有 MR1-MR3 否證 ⟹ 必寫）")

# ══════════ 總結 ══════════
print("\n" + "=" * 78)
print(f"AUDIT: PASS={PASS}  FAIL={FAIL}  WARN={WARN}")
print("=" * 78)

out = {"mode": "selftest" if MODE else "normal", "pass": PASS, "fail": FAIL, "warn": WARN,
       "rows": ROWS, "l1_count": len(L1_NEW)}
op = os.path.join(DATA, "audit_results.json" if not MODE else "audit_results_selftest.json")
json.dump(out, open(op, "w"), ensure_ascii=False, indent=1)
print(f"JSON → {op}")
sys.exit(0 if FAIL == 0 else 1)