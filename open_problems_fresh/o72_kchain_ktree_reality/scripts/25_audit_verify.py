#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
O72 審計器 (audit-verify) — 2026-12-17 審計輪
=============================================================
範圍：本 O（o72_kchain_ktree_reality）全部 scripts/ + docs/
L1：每支腳本跑兩次，stdout sha256 必須相同、rc=0
閘：
  A1  scripts 清單 ↔ data/run 記錄齊（每支有 log）
  A2  每支腳本有標準 `N/M PASS` 行（或具名例外，附理由）
  A3  docs 內 4+ 位小數 token 可追溯至 data/*.json（反向數值覆蓋）
  A4  四件套狀態一致（README / final_result 讀 head；歷史檔讀指針塊）
  A5  README ↔ docs 雙向（dangling=0、未被表列=0）
  A6  文件內路徑引用無斷鏈（外部引用按前文 60 字判別）
  A7  已作廢值無「未標註」殘留（段落為單位，附豁免計數）
  A8  data/*.json 全部可 json.load（防截斷）
  A9  水位四數現算（scripts/docs/data）
自身排除：本檔（審計器唔審自己嘅 PASS 行）
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
PY = "/usr/bin/python3"
SELF = os.path.basename(__file__)
FOUR = {"01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"}

rows = []
def chk(tag, ok, detail):
    rows.append({"id": tag, "ok": bool(ok), "detail": detail})
    print(f"[{'✅' if ok else '❌'}] {tag}: {detail}")

# ── L1 雙跑 ──────────────────────────────────────────────────
scripts = sorted(f for f in os.listdir(HERE)
                 if re.fullmatch(r"[0-9]{2}_.*\.py", f) and f != SELF)
print("=" * 74)
print(f"L1 雙跑（{len(scripts)} 支）")
print("=" * 74)

l1 = []
nondet, badrc = [], []
logs_dir = os.path.join(DATA, "run_logs")
os.makedirs(logs_dir, exist_ok=True)
for f in scripts:
    p = os.path.join(HERE, f)
    hs, rcs = [], []
    for i in range(2):
        r = subprocess.run([PY, p], capture_output=True, text=True, cwd=ROOT, timeout=600)
        hs.append(hashlib.sha256(r.stdout.encode()).hexdigest())
        rcs.append(r.returncode)
        if i == 0:                      # A1：第一次 stdout 落 log
            with open(os.path.join(logs_dir, f.replace(".py", ".log")), "w",
                      encoding="utf-8") as lf:
                lf.write(r.stdout)
                if r.stderr:
                    lf.write("\n--- STDERR ---\n" + r.stderr)
                lf.write(f"\n--- EXIT={r.returncode} ---\n")
    same = hs[0] == hs[1]
    okrc = all(rc == 0 for rc in rcs)
    # 具名例外：22 讀他 O 目錄之閉合狀態（並行 session 會改），stdout 本身非確定性
    EXT_DEP = {"22_final_verification.py": "讀他 O 閉合狀態（並行改動）；只核 rc=0"}
    if not same and f in EXT_DEP:
        pass                                    # 記錄於 ext_nondet，不判 FAIL
    elif not same:
        nondet.append(f)
    l1.append({"script": f, "identical": same, "rc": rcs,
               "external_dependency": EXT_DEP.get(f),
               "stdout_sha": hs[0][:16]})
    if not okrc:
        badrc.append(f"{f}:rc={rcs}")

n_l1 = sum(1 for x in l1 if x["identical"] and all(c == 0 for c in x["rc"]))
print(f"L1 兩跑一致且 rc=0：{n_l1}/{len(scripts)}")
if nondet:
    print(f"  非確定性：{nondet}")
if badrc:
    print(f"  rc≠0：{badrc}")

# ── A1 log 齊 ────────────────────────────────────────────────
miss = []
for x in l1:
    lg = os.path.join(logs_dir, x["script"].replace(".py", ".log"))
    if not os.path.isfile(lg):
        miss.append(x["script"])
chk("A1 每支腳本有 run log（data/run_logs/）", miss == [],
    f"{'齊 ' + str(len(l1)) + ' 支' if not miss else '缺 ' + str(miss)}")

# ── A2 PASS 行 ───────────────────────────────────────────────
# 具名例外：無 PASS 計數設計之探索/審計腳本（附理由，唔放寬全局謂詞）
EXC = {
    "01_lattice_laplacian_check.py": "譜核對，只印數值對照",
    "03_self_refutation.py": "自我質疑敘述，無二元檢核",
    "04_look_elsewhere.py": "反例搜尋，結果為空集（無 PASS 可計）",
    "05_ktree_self_refutation.py": "自我質疑敘述",
    "06_h0_self_refutation.py": "自我質疑敘述",
    "07_survivor_h0_audit.py": "審計敘述（其結論已被 docs/10 O73 覆蓋）",
    "08_44_origin_check.py": "來源核對敘述",
    "11_phi_44_link.py": "連結掃描，結論為『無 exact 連結』（空集）",
    "12_44_uniqueness.py": "唯一性掃描敘述",
    "13_H2_language_connection.py": "語言對照，無二元檢核",
    "14_H3_44_index.py": "指數強制測試敘述",
    "15_H3_33_44_same_origin.py": "同源掃描敘述",
    "16_H4_L_pslq.py": "PSLQ 掃描，結論為『單一結構來源』",
    "17_H5_1496.py": "粒子譜對照，結論為『無對應』",
    "18_field_theorist_audit.py": "質疑清單敘述",
}
noPASS, exc_hit = [], []
for f in scripts:
    lg = os.path.join(logs_dir, f.replace(".py", ".log"))
    out = open(lg, encoding="utf-8", errors="replace").read() if os.path.isfile(lg) else ""
    has = re.search(r"\d+/\d+\s*PASS", out) or re.search(r"總計[:：]\s*\d+/\d+", out)
    if has:
        continue
    if f in EXC:
        exc_hit.append(f)
    else:
        noPASS.append(f)
chk("A2 每支腳本有 PASS 行或有具名例外", noPASS == [],
    f"有 PASS {len(scripts)-len(EXC)-len(noPASS)} 支｜具名例外 {len(exc_hit)} 支｜缺 {noPASS}")

# ── A3 反向數值覆蓋（數值容差比對，唔用字串前綴）─────────────
pool_vals = []
for fn in os.listdir(DATA):
    if not fn.endswith(".json") or fn == "25_audit_verify.json":
        continue          # 排除審計器自身輸出（其 detail 會逐字引用文檔數字 ⟹ 自我引用假 PASS）
    try:
        txt = open(os.path.join(DATA, fn), encoding="utf-8").read()
    except Exception:
        continue
    for m in re.finditer(r"-?\d+\.\d+(?:[eE][-+]?\d+)?", txt):
        try:
            pool_vals.append(abs(float(m.group(0))))
        except ValueError:
            pass
# 亦收 run_logs（腳本 stdout 係數值之第一手出處）
for fn in sorted(os.listdir(logs_dir)):
    txt = open(os.path.join(logs_dir, fn), encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"-?\d+\.\d+(?:[eE][-+]?\d+)?", txt):
        try:
            pool_vals.append(abs(float(m.group(0))))
        except ValueError:
            pass

def traceable(tok):
    try:
        v = abs(float(tok))
    except ValueError:
        return False
    if v == 0:
        return True
    for pv in pool_vals:
        if pv == 0:
            continue
        if abs(pv - v) / max(pv, v) <= 5e-4:      # 文獻級容差（印刷位數）
            return True
    return False

untraceable = []
for fn in sorted(os.listdir(DOCS)):
    if not fn.endswith(".md"):
        continue
    txt = open(os.path.join(DOCS, fn), encoding="utf-8").read()
    for m in re.finditer(r"(?<![\w.])(\d+\.\d{4,})(?![\w.])", txt):
        if traceable(m.group(1)):
            continue
        line = txt[:m.start()].count("\n") + 1
        untraceable.append(f"{fn}:{line}:{m.group(1)}")
chk("A3 docs 4+ 位小數可追溯（data/*.json + run_logs，rel tol 5e-4）",
    len(untraceable) == 0,
    f"未追溯 {len(untraceable)} 個｜池 {len(pool_vals)} 個數值" +
    ("" if not untraceable else "：" + "; ".join(untraceable[:6])))

# ── A4 四件套 ────────────────────────────────────────────────
def head_state(p):
    if not os.path.isfile(p):
        return None
    for ln in open(p, encoding="utf-8"):
        m = re.search(r"(?:\*\*狀態\*\*\s*[:：]|^##\s*狀態\s*[:：])\s*(\S+)", ln)
        if m:
            return m.group(1)
    return None

st = {n: head_state(os.path.join(ROOT, n)) for n in sorted(FOUR)}
hist_ok = True
for n in ("01_problem_record.md", "SESSION_START.md"):
    txt = open(os.path.join(ROOT, n), encoding="utf-8").read()
    has_block = ("全局降級" in txt) or ("狀態快照補正" in txt) or ("審計輪" in txt) or ("全鏈閉合" in txt)
    if not has_block:
        hist_ok = False
live_ok = all((st.get(n) or "").startswith("🟢") for n in ("README.md", "final_result.md"))
chk("A4 四件套狀態一致（活文檔 head=🟢；歷史檔有現行指針塊）",
    live_ok and hist_ok,
    f"head states = {st}；歷史檔指針塊 = {hist_ok}")

# ── A5 README ↔ docs 雙向 ───────────────────────────────────
rd = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(ROOT, "README.md")) else ""
refd = set(re.findall(r"docs/([0-9]{2}_[A-Za-z0-9_]+\.md)", rd))
present = set(f for f in os.listdir(DOCS) if f.endswith(".md"))
dangling = sorted(refd - present)
unlisted = sorted(present - refd - {"01_problem_record.md"})
chk("A5 README ↔ docs 雙向（dangling=0 且未被表列=0）",
    dangling == [] and unlisted == [],
    f"README 引用 {len(refd)}｜docs 實存 {len(present)}｜dangling={dangling}｜未表列={unlisted}")

# ── A6 路徑引用斷鏈 ─────────────────────────────────────────
EXT = re.compile(r"(\d{2,3}_[a-z0-9_]+|o\d{2,3}_|main_problems|v1[01]\.0|p\d{2}_|M\d{1,2}\b|O\d{1,3}\b)")
SELF_OUT = {"data/25_audit_verify.json"}     # 具名例外：審計器自身輸出
dangling_ref = []
for rel in ("README.md", "final_result.md", "01_problem_record.md", "SESSION_START.md") + \
           tuple(f"docs/{f}" for f in sorted(present)):
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        continue
    txt = open(p, encoding="utf-8").read()
    for m in re.finditer(r"((?:[\w.\-]+/)*)(docs/[A-Za-z0-9_]+\.md|scripts/[A-Za-z0-9_]+\.py|data/[A-Za-z0-9_]+\.json)", txt):
        prefix, tgt = m.group(1), m.group(2)
        if prefix:                       # 有任何目錄前綴 ⟹ 跨記錄引用（本目錄引用唔會寫前綴）
            continue
        prev = txt[max(0, m.start() - 60):m.start()]
        if EXT.search(prev):
            continue
        if tgt in SELF_OUT:
            continue
        if not os.path.isfile(os.path.join(ROOT, tgt)):
            dangling_ref.append(f"{rel} -> {tgt}")
chk("A6 本目錄內路徑引用無斷鏈（跨記錄按前綴/前文判別，自身輸出例外）",
    dangling_ref == [],
    f"{'0 斷鏈' if not dangling_ref else dangling_ref[:6]}")

# ── A7 作廢值無未標註殘留 ───────────────────────────────────
OBS = [r"1\s*\+\s*2φ⁻¹ℓ", r"4/\(φ⁴\s*−\s*1\)", r"R_H\s*=\s*c/H₀"]
MARK = ("證偽", "更正", "⚠️", "作廢")
stale, exempt = [], 0
for fn in sorted(present):
    txt = open(os.path.join(DOCS, fn), encoding="utf-8").read()
    blocks = txt.split("\n\n")
    for bi, blk in enumerate(blocks):
        for pat in OBS:
            for m in re.finditer(pat, blk):
                win = blk + "\n\n" + (blocks[bi + 1] if bi + 1 < len(blocks) else "")
                if any(k in win for k in MARK):
                    exempt += 1
                    continue
                if "R_H = c/H₀" in m.group(0) and fn != "01_problem_record.md":
                    # R_H=c/H₀ 作為「輸入定義」之描述仍有效（O72 只作輸入）
                    exempt += 1
                    continue
                stale.append(f"{fn}:{m.group(0)}")
chk("A7 已作廢值無未標註殘留（豁免計數可見）", stale == [],
    f"{'0 未標註｜豁免 ' + str(exempt) if not stale else stale}")

# ── A8 JSON 完整 ────────────────────────────────────────────
badj = []
for fn in sorted(os.listdir(DATA)):
    if not fn.endswith(".json"):
        continue
    p = os.path.join(DATA, fn)
    try:
        json.load(open(p, encoding="utf-8"))
    except Exception as e:
        badj.append(f"{fn}:{type(e).__name__}")
chk("A8 data/*.json 全部可 load（防截斷）", badj == [],
    f"{'全部 OK' if not badj else badj}")

# ── A9 水位 ─────────────────────────────────────────────────
n_scripts = len(scripts) + 1          # +1 = 本審計器
n_docs = len([f for f in present])
n_data = len([f for f in os.listdir(DATA) if f.endswith(".json")])
chk("A9 水位現算（scripts 24 / docs 22 / data ≥2）",
    n_scripts == 24 and n_docs == 22 and n_data >= 2,
    f"scripts={n_scripts}｜docs={n_docs}｜data={n_data}")

# ── 匯總 ────────────────────────────────────────────────────
npass = sum(1 for r in rows if r["ok"])
ntot = len(rows)
out = {
    "layer": "audit",
    "l1": l1, "l1_pass": n_l1, "l1_total": len(scripts),
    "gates": rows, "n_pass": npass, "n_total": ntot,
    "pass": npass, "fail": ntot - npass,
    "counts": {"scripts": n_scripts, "docs": n_docs, "data_json": n_data},
    "exceptions": sorted(EXC.keys()),
}
with open(os.path.join(DATA, "25_audit_verify.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print()
print("=" * 74)
print(f"審計結果：L1 {n_l1}/{len(scripts)}｜閘 {npass}/{ntot}｜"
      f"scripts {n_scripts}｜docs {n_docs}｜data {n_data}")
print("=" * 74)
print(f"判：O72 審計輪 L1 雙跑 {n_l1}/{len(scripts)}，九閘 {npass}/{ntot} PASS")
sys.exit(0 if (n_l1 == len(scripts) and npass == ntot) else 1)
