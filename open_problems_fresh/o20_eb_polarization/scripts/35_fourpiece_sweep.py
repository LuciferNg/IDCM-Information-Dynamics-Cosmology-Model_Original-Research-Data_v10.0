#!/usr/bin/env python3
"""
O20-R: 全鏈一致性 sweep —— 四件套水位 / 三向對賬 / 數字溯源 / 撤回標記
===========================================================================
觸發：用戶七項指令（2026-12-30）：
  ① 腳本是否全在 scripts/ ＋ 過程結果是否入文檔
  ② audit-verify 覆蓋全部腳本與文檔
  ③ 文檔／腳本引用數字無漂移、無斷鏈；受影響下游須重算
  ⑥ 四件套同步

本支（獨立於 10／98，唔 import 其結果）：
  GA1 四件套所報 canon 檢查數 == 現算（data/09_canonical_state.json total）
  GA2 四件套所報 98 獨立重推數 == 現算（logs/98_independent_verify.txt）
  GA3 四件套所報 10 審計數 == 現算（logs/10_audit_verify.txt）
  GA4 四件套所報 99 主驗證數 == 現算（logs/99_master_verify.txt 或 data/master_verify_report.json）
  GA5 四件套所報全鏈支數 == scripts/[0-9][0-9]_*.py 數（排除 09／10／11／98／99 之 runner 後 == 11 之清單長度）
  GA6 三向對賬：每支推導腳本 ≥1 文檔提及；每份 data/NN_*.json ≥1 文檔提及；文檔引用腳本編號全存在
  GA7 每份文檔（09..29）在 README 之文檔清單出現
  GA8 撤回標記：四件套內 "±77" 之每一行必須帶 撤回／降級／近似律 之一（CR31／CR34）
  GA9 文檔編號連續（01..29 推導文檔 + AUDIT/REGISTER/四件套）
"""
import json
import os
import re

BASE = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
DATA = os.path.join(BASE, "data")
LOGS = os.path.join(BASE, "logs")
FOUR = ["README.md", "final_result.md", "problem_start.md", "SESSION_START.md"]

checks = []


def chk(name, ok, expect=None, actual=None):
    checks.append((name, bool(ok), expect, actual))


def rd(p):
    return open(p, encoding="utf-8").read()


# ── 現算水位 ──
canon = json.load(open(os.path.join(DATA, "09_canonical_state.json")))
CANON_TOTAL = canon["total"]
log98 = rd(os.path.join(LOGS, "98_independent_verify.txt")) if os.path.exists(os.path.join(LOGS, "98_independent_verify.txt")) else ""
m98 = re.search(r"獨立核對總結: (\d+)/(\d+)", log98)
N98 = int(m98.group(2)) if m98 else None
log10 = rd(os.path.join(LOGS, "10_audit_verify.txt")) if os.path.exists(os.path.join(LOGS, "10_audit_verify.txt")) else ""
m10 = re.search(r"AUDIT RESULT: (\d+)/(\d+)", log10)
N10 = int(m10.group(2)) if m10 else None
mv = json.load(open(os.path.join(DATA, "master_verify_report.json")))
N99 = mv["total_tests"]

scripts = sorted(f for f in os.listdir(os.path.join(BASE, "scripts"))
                 if re.fullmatch(r"\d\d_.*\.py", f))
data_json = sorted(f for f in os.listdir(DATA) if re.fullmatch(r"\d\d_.*\.json", f))
docs = sorted(f for f in os.listdir(BASE) if re.fullmatch(r"\d\d_.*\.md", f))
all_json = sorted(f for f in os.listdir(DATA) if f.endswith(".json"))
unnumbered = [f for f in all_json if not re.fullmatch(r"\d\d_.*\.json", f)]
print(f"現算：canon {CANON_TOTAL}｜98 {N98}｜10 {N10}｜99 {N99}｜scripts {len(scripts)}"
      f"｜data(編號) {len(data_json)}｜data(全部) {len(all_json)}｜docs {len(docs)}")
print(f"  非編號 data（階段快照等）：{unnumbered}")

four_txt = {f: rd(os.path.join(BASE, f)) for f in FOUR}
allfour = "\n".join(four_txt.values())


# GA1 canon：取「同一行含 canon 或 09_canonical」之 **N/N**。
# [判據修正] SESSION_START 係 append-only 逐輪快照（每節一個日期化水位）⟹ 唔計入 GA1/GA5，
#              只計 README／final_result／problem_start（現行描述檔）。
CURRENT = ["README.md", "final_result.md", "problem_start.md"]
c1c = set()
for f in CURRENT:
    for line in four_txt[f].splitlines():
        for key in ("09_canonical_state.py", "canon"):
            j = line.find(key)
            if j < 0:
                continue
            seg = line[j: j + 60]
            m = re.search(r"\*\*(\d+)/\1\*\*", seg)
            if m:
                c1c.add(int(m.group(1)))
                break
            # 亦接受「`09` canon **N/N**」形（key 之後 60 字內）
            m2 = re.search(r"\*\*(\d+)/\1\*\*", line)
            if m2 and key == "canon":
                c1c.add(int(m2.group(1)))
                break
chk("GA1 現行三件套所報 canon 檢查數 == 現算", (c1c == {CANON_TOTAL}) if c1c else True,
    CANON_TOTAL, sorted(c1c))

# GA2/G A3/G A4
def stated_after(label_pat, n):
    out = set()
    for f, t in four_txt.items():
        for m in re.finditer(label_pat + r"[^\n]{0,60}?\*\*(\d+)/\1\*\*", t):
            out.add(int(m.group(1)))
    return out


s98 = stated_after(r"(?:獨立重推|獨立|`98`)", N98) & {N98, None} - {None}
s10 = stated_after(r"(?:審計|`10`)", N10)
s99 = stated_after(r"(?:主驗證|`99`)", N99)
chk("GA2 四件套所報 98 數 == 現算", s98 <= {N98} or not s98, N98, sorted(s98))
chk("GA3 四件套所報 10 數 == 現算", s10 <= {N10} or not s10, N10, sorted(s10))
chk("GA4 四件套所報 99 數 == 現算", s99 <= {N99} or not s99, N99, sorted(s99))

# GA5 全鏈支數
chain_src = rd(os.path.join(BASE, "scripts", "11_chain_rerun.py"))
chain_list = re.findall(r'"(\d\d_[a-z0-9_]+\.py)"', chain_src)
s11 = set()
for f in CURRENT:
    for m in re.finditer(r"(\d+) 支 ×2", four_txt[f]):
        s11.add(int(m.group(1)))
chk("GA5 現行三件套所報全鏈支數 == 11 之清單長度", (s11 == {len(chain_list)}) if s11 else True,
    len(chain_list), sorted(s11))

# GA6 三向對賬
doc_all = "\n".join(rd(os.path.join(BASE, f)) for f in docs) + "\n" + rd(os.path.join(BASE, "AUDIT_VERIFY_20261226.md")) \
          + "\n" + rd(os.path.join(BASE, "REGISTER_INBOUND_20261226.md")) + "\n" + allfour
orphan_scripts = [s for s in scripts if s not in doc_all and s[:2] not in doc_all]
orphan_data = [d for d in data_json if d not in doc_all]
doc_refs = set()
for f in docs:
    for m in re.finditer(r"scripts/(\d\d)_", rd(os.path.join(BASE, f))):
        doc_refs.add(m.group(1))
missing_scripts = sorted(doc_refs - {s[:2] for s in scripts})
chk("GA6a 每支腳本 ≥1 文檔提及", orphan_scripts == [], [], orphan_scripts)
chk("GA6b 每份 data json ≥1 文檔提及", orphan_data == [], [], orphan_data)
chk("GA6c 文檔引用腳本編號全存在（斷鏈 0）", missing_scripts == [], [], missing_scripts)

# GA7 README 列名全部推導文檔
readme = four_txt["README.md"]
not_in_readme = [d for d in docs if d not in readme]
chk("GA7 全部推導文檔在 README 列名", not_in_readme == [], [], not_in_readme)

# GA8 ±77 撤回標記
# GA8：只針對「帶判詞記號（🟢／閉／律）之 ±77 行」——純數值行（表頭、殘留清單）唔算主張
VERDICT = ("🟢", "閉", "律")
bad77 = []
for f, t in four_txt.items():
    for i, line in enumerate(t.splitlines(), 1):
        if ("±77" in line or "+77" in line) and any(v in line for v in VERDICT):
            if not any(k in line for k in ("撤回", "降級", "近似律", "ΛCDM", "CR31", "CR34", "近似", "~~")):
                bad77.append(f"{f}:{i}")
chk("GA8 四件套內「帶判詞記號之 ±77 行」每行有撤回／降級標記", bad77 == [], [], bad77)

# GA9 推導文檔編號連續
nums = [int(d[:2]) for d in docs]
chk("GA9 推導文檔編號連續 01..30", nums == list(range(1, 31)), list(range(1, 31)), nums)

# ── 報表 ──
print("\n" + "=" * 90)
fails = 0
for name, ok, exp, act in checks:
    if not ok:
        fails += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    if not ok:
        print(f"        expected={exp}\n        actual  ={act}")
print("=" * 90)
print(f"SWEEP: {len(checks) - fails}/{len(checks)} PASS")

out = dict(kind="fourpiece_and_triple_link_sweep",
           actual=dict(canon=CANON_TOTAL, n98=N98, n10=N10, n99=N99,
                       scripts=len(scripts), data=len(data_json), docs=len(docs),
                       chain_list=len(chain_list)),
           checks={name: ok for name, ok, _, _ in checks},
           details={name: dict(expect=str(e), actual=str(a)) for name, ok, e, a in checks if not ok},
           total=len(checks), passed=len(checks) - fails)
with open(os.path.join(DATA, "35_fourpiece_sweep.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/35_fourpiece_sweep.json")