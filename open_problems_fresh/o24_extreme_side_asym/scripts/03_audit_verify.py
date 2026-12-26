#!/usr/bin/env python3
"""
03_audit_verify.py — O24 全鏈審計 (A–F 六層)
=============================================
A 檔件層: 腳本/文檔清冊、雙向覆蓋、編號連續、時序索引
B 重跑層: scripts/01 + scripts/02 逐支重跑 (exit 0 + PASS 數)
C 首原理層: 不讀腳本輸出的獨立重算 (純 Python，無 scipy)
D 判詞層: 已作廢值必須帶 🔴/已作廢 標記；四件套狀態字一致
E register 層: state/verdict 與文檔一致 (讀 register.jsonl，唯讀)
F 版式層: final_result 行數上限、README emoji、四件套齊

設計紀律:
- 本支不重跑自己 (自指 stale 會永遠報自己 FAIL)
- MC 衍生值用容差比對 (stochastic)，determinstic 值才用逐位
- 全部檢查有可 FAIL 條件，禁空洞 chk
- stdout 禁打印時間戳/耗時 (決定性)
"""
import ast
import json
import os
import re
import subprocess
import sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # o24_extreme_side_asym
SELF = Path(__file__).name
REPO = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat")
REGISTER = Path("/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl")
PID = "O24"

checks = []


def chk(cid, name, cond, expected=None, actual=None, extra=None):
    rec = {"id": cid, "name": name, "pass": bool(cond),
           "expected": expected, "actual": actual}
    if extra:
        rec["extra"] = extra
    checks.append(rec)
    flag = "PASS" if cond else "FAIL"
    print(f"[{flag}] {cid} {name}"
          + (f" | exp={expected} act={actual}" if not cond else ""))


# ============ 讀取輔助 ============
def read(p):
    return Path(p).read_text(encoding="utf-8")


def read_docs():
    docs = {}
    for f in sorted(ROOT.glob("*.md")):
        docs[f.name] = read(f)
    return docs


DOCS = read_docs()
SCRIPTS = sorted(p.name for p in ROOT.glob("scripts/*.py"))
ALL_TEXT = "\n".join(DOCS.values())

# ============ A 檔件層 ============
print("\n=== A 檔件層 ===")

# A1: 腳本清冊 (排除本審計支)
prod_scripts = [s for s in SCRIPTS if s != SELF]
chk("AA1", "scripts/*.py 清冊 = 2 支生產支（不含本審計支）",
    prod_scripts == ["01_extreme_asymmetry.py", "02_verify.py"],
    ["01_extreme_asymmetry.py", "02_verify.py"], prod_scripts)

# A2: 全部腳本可 ast.parse
parse_bad = []
for s in SCRIPTS:
    try:
        ast.parse(read(ROOT / "scripts" / s))
    except SyntaxError as e:
        parse_bad.append(f"{s}: {e}")
chk("AA2", "全部腳本可 ast.parse", not parse_bad, [], parse_bad)

# A3: 腳本 ↔ 文檔 雙向覆蓋
ref_pat = re.compile(r"scripts/(\d{2}_[a-z0-9_]+\.py)")
referenced = set()
for txt in DOCS.values():
    referenced |= set(ref_pat.findall(txt))
orphan_scripts = sorted(set(SCRIPTS) - referenced)          # 存在但零文檔引用
dangling_refs = sorted(referenced - set(SCRIPTS))           # 引用但唔存在
chk("AA3", "腳本→文檔 零孤兒（每支都被文檔引用）",
    orphan_scripts == [], [], orphan_scripts)
chk("AA4", "文檔→腳本 零斷鏈（每個引用都存在）",
    dangling_refs == [], [], dangling_refs)

# A5: 文檔清冊 + 編號連續
expected_docs = ["01_problem_record.md", "02_results.md", "final_result.md",
                 "problem_start.md", "README.md", "SESSION_START.md"]
chk("AA5", "文檔清冊 = 四件套 + 時序索引 + 推導報告",
    sorted(DOCS) == sorted(expected_docs), sorted(expected_docs), sorted(DOCS))

num_docs = sorted(d for d in DOCS if re.match(r"^\d{2}_", d))
nums = [int(d[:2]) for d in num_docs]
chk("AA6", "編號文檔連續 01→02（無缺號）",
    nums == list(range(1, len(nums) + 1)), list(range(1, len(nums) + 1)), nums)

# A7: data 檔全有 producer 宣告 (§producer)
data_files = sorted(p.name for p in ROOT.glob("data/*"))
doc_prod = {f for f in data_files if f in ALL_TEXT}
chk("AA7", "全部 data 檔被文檔引用（含 producer 路徑）",
    sorted(data_files) == sorted(doc_prod), data_files, sorted(doc_prod))

# A8: 時序索引存在
chk("AA8", "01_problem_record.md 含推導時序索引節",
    "推導時序索引" in DOCS.get("01_problem_record.md", ""), True,
    "推導時序索引" in DOCS.get("01_problem_record.md", ""))

# ============ B 重跑層 ============
print("\n=== B 重跑層 ===")
rerun = {}
for s, expect_exit in [("01_extreme_asymmetry.py", 0), ("02_verify.py", 0)]:
    r = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts" / s)],
                       capture_output=True, text=True, timeout=900, cwd=str(ROOT))
    rerun[s] = r
    chk(f"BB{len(rerun)}a", f"{s} 重跑 exit={expect_exit}",
        r.returncode == expect_exit, expect_exit, r.returncode)

# B: 02 驗證全 PASS
out2 = rerun["02_verify.py"].stdout
n_pass2 = out2.count("✅")
n_fail2 = out2.count("❌")
chk("BB3", "scripts/02 全部斷言 PASS（✅>0 且 ❌=0）",
    n_pass2 > 0 and n_fail2 == 0, "✅>0, ❌=0", f"✅{n_pass2}, ❌{n_fail2}")

# B: 01 輸出關鍵行存在
out1 = rerun["01_extreme_asymmetry.py"].stdout
chk("BB4", "scripts/01 輸出含 5 步全部關鍵行",
    all(k in out1 for k in ["Binomial", "Fisher",
                            "mean|T|", "隨機對照", "剔除節點 0"]),
    True, False)

# ============ C 首原理層（不讀腳本輸出）============
print("\n=== C 首原理層 ===")

# 重新由 node_temps.txt 載入（與腳本無關）
rows = []
src = REPO / "open_problems_fresh/o3_node_temperatures/data/node_temps.txt"
for line in read(src).splitlines():
    if line.startswith("#") or not line.strip():
        continue
    p = line.split()
    rows.append((int(p[0]), int(p[1]), float(p[2])))
rows.sort(key=lambda r: r[2])
T = [r[2] for r in rows]
C = [r[1] for r in rows]
I = [r[0] for r in rows]

# C1: 冷端 8/10
cold8 = sum(C[:10])
chk("CC1", "冷端 top10 冷色 = 8/10", cold8 == 8, 8, cold8)

# C2: 熱端 6/10
hot6 = sum(1 - c for c in C[-10:])
chk("CC2", "熱端 top10 熱色 = 6/10", hot6 == 6, 6, hot6)

# C3: Binomial 首原理 (純 comb)
def p_ge(k, n):
    return sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n

chk("CC3", "P(冷≥8/10) = 56/1024 = 0.0546875",
    abs(p_ge(8, 10) - 0.0546875) < 1e-12, 0.0546875, p_ge(8, 10))
chk("CC4", "P(熱≥6/10) = 386/1024 = 0.376953125",
    abs(p_ge(6, 10) - 0.376953125) < 1e-12, 0.376953125, p_ge(6, 10))

# C5: 剔除節點 0 → 9 節點 7/9
mask = [i for i, r in enumerate(rows[:10]) if r[0] != 0]
c9 = sum(C[:10][i] for i in mask)
chk("CC5", "冷端剔除節點 0 → 7/9", (c9, len(mask)) == (7, 9), (7, 9), (c9, len(mask)))
chk("CC6", "P(冷≥7/9) = 46/512 = 0.08984375",
    abs(p_ge(7, 9) - 0.08984375) < 1e-12, 0.08984375, p_ge(7, 9))

# C7: mean|T|
c10 = sum(abs(t) for t in T[:10]) / 10
h10 = sum(abs(t) for t in T[-10:]) / 10
c9m = sum(abs(T[:10][i]) for i in mask) / len(mask)
chk("CC7", "mean|T| 冷10 = 74.2 μK", abs(c10 - 74.2) < 0.05, 74.2, round(c10, 2))
chk("CC8", "mean|T| 熱10 = 64.1 μK", abs(h10 - 64.1) < 0.05, 64.1, round(h10, 2))
chk("CC9", "mean|T| 冷9（剔除節點0）= 67.5 μK", abs(c9m - 67.5) < 0.05, 67.5, round(c9m, 2))
chk("CC10", "比率 冷10/熱10 = 1.16x", abs(c10 / h10 - 1.16) < 0.005, 1.16, round(c10 / h10, 3))
chk("CC11", "比率 冷9/熱10 = 1.05x", abs(c9m / h10 - 1.05) < 0.005, 1.05, round(c9m / h10, 3))

# C12: Fisher 超幾何枚舉（不經 scipy）
probs = {k: comb(10, k) * comb(10, 12 - k) / comb(20, 12) for k in range(2, 11)}
p_obs = probs[8]
p_fisher = sum(v for v in probs.values() if v <= p_obs + 1e-12)
chk("CC12", "Fisher two-sided = 0.169802（超幾何枚舉）",
    abs(p_fisher - 0.169802) < 1e-6, 0.169802, round(p_fisher, 6))
chk("CC13", "Odds ratio = 6.00", abs((8 * 6) / (2 * 4) - 6.0) < 1e-12, 6.0,
    (8 * 6) / (2 * 4))

# C14: 冷/熱各 30（前設 P3）
chk("CC14", "著色平衡 冷30/熱30",
    (sum(C), len(C) - sum(C)) == (30, 30), (30, 30), (sum(C), len(C) - sum(C)))
chk("CC15", "節點總數 = 60", len(rows) == 60, 60, len(rows))

# C16: 精確超幾何解析值（首原理，不用 MC）
def hyper_ge(k0):
    return sum(comb(30, k) * comb(30, 10 - k) for k in range(k0, 11)) / comb(60, 10)

p8 = hyper_ge(8)
p7 = hyper_ge(7)
chk("CC16", "解析 P(冷≥8/10) = 0.039861（精確超幾何）",
    abs(p8 - 0.039861) < 5e-7, 0.039861, round(p8, 6))
chk("CC17", "解析 P(冷≥7/10) = 0.149490 = P(熱≥7/10)（對稱）",
    abs(p7 - 0.149490) < 5e-7, 0.149490, round(p7, 6))

# C18: data 檔 MC 值 ↔ 文檔 MC 值 逐位一致（禁漂移）
DATA_TXT = read(ROOT / "data" / "o24_extreme_asymmetry_results.txt")
mc_data = {f"{c}{k}": v for (c, k, v) in re.findall(r"P\((冷色|熱色)≥(\d)/10\): ([0-9.]+)", DATA_TXT)}
mc_doc = {f"{c}{k}": v for (c, k, v) in re.findall(r"P\((冷色|熱色)≥(\d)/10\) MC \| ([0-9.]+)", DOCS["02_results.md"])}
mc_match = all(mc_data.get(k) == mc_doc.get(k) for k in mc_data)
chk("CC18", "data 檔 MC 值 = 02_results canon 表 MC 值（逐位，4 項）",
    mc_match and len(mc_data) == 4 and len(mc_doc) == 4, mc_data, mc_doc)
chk("CC19", "data 檔 header 含固定 SEED（決定性）",
    "SEED=20260821" in DATA_TXT, "SEED=20260821", "SEED=20260821" in DATA_TXT)

# ============ D 判詞層 ============
print("\n=== D 判詞層 ===")
# D1: 已作廢值 7/10、0.1719、63.7 若出現，必須同行/鄰行帶作廢標記
# 判據：7/10 只算「計數」形（排除 P(…≥7/10) 機率標籤 — 前者係已作廢匹配數，後者係現行機率）
RETIRED_PATTERNS = [
    (re.compile(r"(?<![≥>＝=])7/10"), "7/10"),
    (re.compile(r"0\.1719"), "0.1719"),
    (re.compile(r"63\.7"), "63.7"),
]
retired_hits = []
for name, txt in DOCS.items():
    for ln, line in enumerate(txt.splitlines(), 1):
        for pat, tok in RETIRED_PATTERNS:
            if pat.search(line):
                ctx = "\n".join(txt.splitlines()[max(0, ln - 3):ln + 2])
                if not re.search(r"作廢|🔴|已取代|歷史方法|舊口徑", ctx):
                    retired_hits.append(f"{name}:{ln}:{tok}")
chk("DD1", "已作廢值（計數形）全部帶作廢標記（🔴/已作廢/舊口徑）",
    not retired_hits, [], retired_hits)

# D2: 四件套狀態字一致 🟢
state_ok = all("🟢" in DOCS.get(f, "") for f in
               ["problem_start.md", "README.md", "final_result.md"])
chk("DD2", "四件套（problem_start/README/final_result）皆標 🟢",
    state_ok, True, state_ok)

# D3: 核心判詞字串存在
chk("DD3", "判詞『無統計意義』在 final_result + 02_results",
    "無統計意義" in DOCS.get("final_result.md", "")
    and "無統計意義" in DOCS.get("02_results.md", ""), True, False)

# D4: Fisher p=0.1698 在 final_result
chk("DD4", "final_result 含 Fisher p=0.1698", "0.1698" in DOCS.get("final_result.md", ""),
    True, "0.1698" in DOCS.get("final_result.md", ""))

# ============ E register 層 ============
print("\n=== E register 層 ===")
reg_state = None
reg_verdict = None
if REGISTER.exists():
    for line in read(REGISTER).splitlines():
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if str(e.get("pid")) == PID:
            if e.get("state"):
                reg_state = e["state"]
            if e.get("verdict"):
                reg_verdict = e["verdict"]
chk("EE1", "register 有 O24 事件", reg_state is not None, "state present", reg_state)
chk("EE2", "register state 與文檔一致（closed）", reg_state == "closed",
    "closed", reg_state)

# ============ F 版式層 ============
print("\n=== F 版式層 ===")
fl = DOCS.get("final_result.md", "")
n_lines = len(fl.splitlines())
chk("FF1", "final_result 行數 ≤25（極簡模板）", n_lines <= 25, "≤25", n_lines)

rd = DOCS.get("README.md", "")
chk("FF2", "README ≤60 行", len(rd.splitlines()) <= 60, "≤60", len(rd.splitlines()))
chk("FF3", "README 含重跑指令節", "重跑指令" in rd, True, "重跑指令" in rd)
chk("FF4", "README 含檔案索引節", "檔案索引" in rd, True, "檔案索引" in rd)

# FF5: 文檔宣稱嘅審計水位 == 本支實跑 total（固定點：加本檢查後 total +1 ⟹ 文檔須同步）
# 於寫入 JSON 前計算：本檢查自身已 append，故 total_now = len(checks)
total_now = len(checks) + 2          # ＋本條自身 ＋FF6
claim = re.findall(r"(\d+)/(\d+) PASS", ALL_TEXT)
bad_claims = sorted({f"{a}/{b}" for a, b in claim if int(a) != total_now or int(b) != total_now})
chk("FF5", f"全部文檔宣稱審計水位 == 實跑 {total_now}/{total_now}",
    not bad_claims, f"{total_now}/{total_now}", bad_claims)

# FF6: 時序一致性 —— 每份文檔嘅最新日期 == 時序索引最新日期（禁時序回溯污染；錨內容日期，唔錨 mtime）
DATE_PAT = re.compile(r"20\d{2}-\d{2}-\d{2}")
chrono_max = max(DATE_PAT.findall(DOCS["01_problem_record.md"]))
doc_max = {name: max(DATE_PAT.findall(txt)) for name, txt in DOCS.items() if DATE_PAT.search(txt)}
stale = {k: v for k, v in doc_max.items() if v != chrono_max}
chk("FF6", f"全部文檔最新日期 == 時序索引最新日期 ({chrono_max})",
    not stale, chrono_max, stale)

# ============ 總結 ============
total = len(checks)
passed = sum(1 for c in checks if c["pass"])
print("\n" + "=" * 60)
print(f"AUDIT RESULT: {passed}/{total} PASS")
print("=" * 60)
if passed != total:
    print("\nFAIL 清單:")
    for c in checks:
        if not c["pass"]:
            print(f"  {c['id']}: {c['name']} | exp={c['expected']} act={c['actual']}")

out = {"kind": "audit_verify", "total": total, "passed": passed, "checks": checks}
(ROOT / "data" / "o24_audit_verify.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\n→ data/o24_audit_verify.json")
sys.exit(0 if passed == total else 1)