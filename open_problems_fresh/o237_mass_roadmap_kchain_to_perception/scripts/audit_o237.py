#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
O237 全鏈審計（idcm-audit-verify §3.1 六項＋⑦ 反向覆蓋）
只讀 scripts/docs/logs/data；輸出 data/audit_o237.json + data/run_audit_o237.log
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
DOCS = ROOT / "docs"
LOGS = ROOT / "logs"
DATA = ROOT / "data"

LOG, RES, NFAIL, WARN = [], {}, 0, []


def chk(tag, ok, detail=""):
    global NFAIL
    ok = bool(ok)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def warn(tag, detail=""):
    WARN.append({"tag": tag, "detail": detail})
    print(f"[WARN] {tag}  |  {detail}")


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


# ── ① 腳本集對稱：scripts L1 ↔ docs 引用集 ──
hdr("① 腳本集對稱（磁碟 ↔ 文檔引用）")
l1 = sorted(p.name for p in SCRIPTS.glob("[0-9][0-9]_*.py"))
doc_text = "\n".join(p.read_text(encoding="utf-8") for p in DOCS.glob("*.md"))
doc_text += (ROOT / "01_problem_record.md").read_text(encoding="utf-8")
doc_text += (ROOT / "SESSION_START.md").read_text(encoding="utf-8")
refd = set()
for name in l1:
    num = name[:2]
    if re.search(rf"scripts/{num}[_a-z]|scripts/{re.escape(name)}|script[s]? {num}\b|scripts/{num}\b", doc_text):
        refd.add(name)
orphan_scripts = [s for s in l1 if s not in refd]
chk(f"①a 磁碟 L1 腳本 {len(l1)} 支", len(l1) == 22, f"{len(l1)}")
chk("①b 每支 L1 至少被一份記錄文檔引用", not orphan_scripts,
    f"未引用: {orphan_scripts}" if orphan_scripts else "全部有引用")

# ── ② 逆向綁定：headline 數字 → producer script + log 落地 ──
hdr("② 逆向綁定（headline → producer script）")
KCORE = {
    "γ₁=0.005096": ("02", "0.005096"),
    "tick=9.617789e8": ("02", "9.617789e8"),
    "λ_sync=294.881": ("02", "294.881"),
    "p門檻=8.6517": ("02", "8.6517"),
    "C_f(e)=3.5941": ("03", "3.5941"),
    "C_e=18/5=3.6": ("03", "18/5"),
    "m₁=1.991696": ("06", "1.991696"),
    "m₄₄=55.801800": ("06", "55.801800"),
    "δM₀ 0.000500": ("07", "0.000500"),
    "Σγ=90": ("01", "90"),
    "h11=36/h21=98": ("14", "36"),
    "TrG=134": ("14", "134"),
    "λ17=2": ("16", "2.0"),
    "√λ17=√2": ("16", "1.4142"),
    "proj 0.928600": ("15", "0.928600"),
    "dev 0.0016%": ("15", "0.0016"),
    "corr 0.9464": ("19", "0.9464"),
    "slope 1.0634": ("20", "1.0634"),
    "m_e=0.511836": ("21", "0.511836"),
    "MC P=0.8593": ("22", "0.8593"),
}
def _nums(text):
    """抽數值（支援 e 記法，U+2212 歸一）→ [float]"""
    out = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?", text.replace("\u2212", "-")):
        try:
            out.append(float(m.group(1)) * (10 ** int(m.group(2))) if m.group(2) else float(m.group(1)))
        except (ValueError, OverflowError):
            continue
    return out


for label, (num, needle) in KCORE.items():
    cands = sorted(SCRIPTS.glob(f"{num}_*.py"))
    ok = bool(cands)
    logf = sorted(LOGS.glob(f"{num}_*.out"))
    inlog = False
    if logf:
        vals = _nums(logf[0].read_text(encoding="utf-8", errors="ignore"))
        target = None
        try:
            target = float(needle) if re.fullmatch(r"[0-9.eE+\-]+", needle) else None
        except ValueError:
            target = None
        if target is None:  # 非數值 needle（如 "18/5"）用字串
            inlog = needle in logf[0].read_text(encoding="utf-8", errors="ignore")
        else:
            inlog = any(abs(v - target) / abs(target) < 1e-3 for v in vals if target != 0)
    chk(f"② {label} → scripts/{num}* + log 落地", ok and inlog,
        f"script={'Y' if ok else 'N'} log={'Y' if inlog else 'N'}")

# ── ③ 路徑衛生 ──
hdr("③ 路徑衛生（禁 /tmp、cache、scratch）")
BAD = re.compile(r"/tmp/|/var/tmp|\.hermes/cache|\.cache/|~/scratch|scratch/")
viol = []
for p in list(SCRIPTS.glob("[0-9][0-9]_*.py")) + [SCRIPTS / "l2_independent_verify.py", SCRIPTS / "l3_doc_crosscheck.py"]:
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if BAD.search(line) and not line.strip().startswith("#"):
            viol.append(f"{p.name}:{i}")
chk("③ 零禁區路徑（讀或寫）", not viol, f"{viol[:6]}" if viol else "0 命中")

# ── ④ 產物綁定 ──
hdr("④ 產物綁定（data/*.json ↔ producer；log 對稱）")
prod = {"l2_independent_verify.json": "l2_independent_verify.py",
        "l3_doc_crosscheck.json": "l3_doc_crosscheck.py"}
for f, s in prod.items():
    chk(f"④ {f} 存在且 producer 存在", (DATA / f).exists() and (SCRIPTS / s).exists())
missing_logs = [s for s in l1 if not (LOGS / (s[:-3] + ".out")).exists()]
chk("④ 每支 L1 有對應 logs/NN_*.out", not missing_logs, f"缺: {missing_logs}" if missing_logs else "22/22")

# ── ⑤ inline 幽靈推導（docs 數字 vs 落碟池）→ 併入 ⑦ ──
hdr("⑤ inline 幽靈推導（抽樣：L2 headline 必須全部在 L2 JSON）")
l2j = json.loads((DATA / "l2_independent_verify.json").read_text(encoding="utf-8"))
der = l2j.get("_derived", {})
chk("⑤ L2 JSON 有 _derived", bool(der), f"{len(der)} keys")
ghost = [k for k in ("corr_CF_gamma", "loglog_slope", "m_e_calc_MeV", "TrG") if k not in der]
chk("⑤ 關鍵 headline 全部落碟（非 session inline）", not ghost, f"缺: {ghost}" if ghost else "OK")

# ── ⑥ driver 覆蓋 ──
hdr("⑥ driver：run_chain.sh 腳本集 == 宣告集")
rc_txt = (SCRIPTS / "run_chain.sh").read_text(encoding="utf-8")
chk("⑥a run_chain.sh 存在", bool(rc_txt))
auto = ("mapfile -t L1" in rc_txt and "ls scripts/[0-9][0-9]_*.py" in rc_txt
        and "l2_*.py" in rc_txt and "l3_*.py" in rc_txt and "*audit*.py" in rc_txt)
chk("⑥b driver 自動拾取 L1(01-22)+L2+L3+audit（集合同源，零硬編碼）", auto)
out = subprocess.run(["bash", str(SCRIPTS / "run_chain.sh")], capture_output=True, text=True)
dry_set = set(re.findall(r"scripts/([0-9][0-9]_[a-z_0-9]+\.py|l2_[a-z_]+\.py|l3_[a-z_]+\.py|audit_[a-z0-9_]+\.py)", out.stdout))
disk_set = set(l1) | {"l2_independent_verify.py", "l3_doc_crosscheck.py", "audit_o237.py"}
chk("⑥c dry-run 集合 == 磁碟全集", dry_set == disk_set,
    f"缺: {sorted(disk_set - dry_set)} 多: {sorted(dry_set - disk_set)}")

# ── ⑦ 反向覆蓋：docs 4+ 位小數 → 池（logs ∪ data JSON，排除審計自身） ──
hdr("⑦ 反向覆蓋（docs 精確數字 → 落碟池）")
pool_vals = set()
NUMRE = re.compile(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?")
for lg in LOGS.glob("*.out"):
    pool_vals |= {m.group() for m in NUMRE.finditer(lg.read_text(encoding="utf-8", errors="ignore").replace("\u2212", "-"))}
for jf in DATA.glob("*.json"):
    if jf.name.startswith(("l2_", "l3_", "audit_")):
        continue
    pool_vals |= {m.group() for m in NUMRE.finditer(jf.read_text(encoding="utf-8", errors="ignore").replace("\u2212", "-"))}
pool_f = []
for v in pool_vals:
    m = NUMRE.fullmatch(v)
    if not m:
        continue
    try:
        pool_f.append(float(m.group(1)) * (10 ** int(m.group(2))) if m.group(2) else float(m.group(1)))
    except (ValueError, OverflowError):
        pass

allow = {}
ap = DATA / "orphan_allow.json"
if ap.exists():
    allow = json.loads(ap.read_text(encoding="utf-8"))

orphans = []
TOK4 = re.compile(r"(?<![\d.])(\d+\.\d{4,})(?:[eE]([+\u2212-]?\d+))?")
scan_docs = sorted(DOCS.glob("*.md")) + [p for p in (ROOT / "README.md", ROOT / "final_result.md") if p.exists()]
for p in scan_docs:
    txt = p.read_text(encoding="utf-8").replace("\u2212", "-")
    for m in TOK4.finditer(txt):
        tok = m.group()
        try:
            val = float(m.group(1)) * (10 ** int(m.group(2))) if m.group(2) else float(m.group(1))
        except (ValueError, OverflowError):
            continue
        if val == 0:
            continue
        hit = any(abs(pv - val) / abs(val) < 5e-3 for pv in pool_f)
        if not hit:
            key = f"{p.name}:{tok}"
            if key not in allow:
                orphans.append(key)
print(f"  池大小 = {len(pool_f)} 個數值 token")
print(f"  orphan = {len(orphans)}")
for o in orphans[:40]:
    print(f"    {o}")
chk("⑦ 全部 docs 4+ 位小數可追溯（或白名單附理由）", not orphans,
    f"{len(orphans)} orphan" if orphans else "0 orphan")

# ── 匯總 ──
hdr("匯總")
nchk = len([k for k in RES if not k.startswith("_")])
print(f"audit 檢查項 = {nchk}，FAIL = {NFAIL}，WARN = {len(WARN)}")
RES["_summary"] = {"checks": nchk, "fail": NFAIL, "warn": len(WARN),
                   "l1_count": len(l1), "orphans": orphans}
(DATA / "audit_o237.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
(DATA / "run_audit_o237.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
sys.exit(1 if NFAIL else 0)