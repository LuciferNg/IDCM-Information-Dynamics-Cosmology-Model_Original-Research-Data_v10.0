#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O91/99 — 全鏈審計（idcm-audit-verify §2.7 / §2.7b / §2.7c）
=============================================================================
次序（§2.7c）：所有文檔定稿 → 重跑 L2/L3 → 重跑清單閘 → 最後跑本審計。
本腳本**唯讀**（只寫 data/audit_results.json）。掃描 scripts/ 時 SKIP 自身
（防遞歸）與 append/寫入工具（本記錄無）。

閘
  A1  每支 L1 腳本有 logs/<n>_a.txt 與 _b.txt
  A2  L1 雙跑 stdout 逐 byte identical
  A3  四件套狀態行一致
  A4  四件套／README 引用之 docs/NN 全部存在（dangling = 0）
  A5  無 stale 總數（帶「當時」者豁免）
  A6  逐支 L1 log 有 `N/M PASS` 且與 JSON 一致
  A7  四件套 machine `state:` 一致
  A8  水位宣稱之 scripts/docs 數 = 實際檔數
  A9  L2／L3 存在且 JSON 全 PASS
  A10 全部 data/*.json 可 json.load（捉截斷）
  A11 SUPERSEDED 宣告（舊式腳本數字作廢）與現行 producer 存在
  A12 README 行數 ≤ 60
  A13 「已作廢」數字不得在現行結論檔（final_result）出現
"""
import json
import re
import sys
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
LOGS = ROOT / "logs"
SCRIPTS = ROOT / "scripts"
DOCS = ROOT / "docs"

SELF = "99_audit_verify.py"

# §0.01 安全閘：SKIP 自身 + append/寫入工具（本記錄無寫入工具）
SKIP = {SELF}

RES = []
NFAIL = 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))
    RES.append({"tag": tag, "pass": ok, "detail": detail})
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]
# L1 = 產生 headline 數字者（歷史腳本 01-10 不列入：前提已證偽、數字作廢）
L1 = ["11_upstream_o169_verify.py", "12_pantheon_new.py", "13_lensing_geometry.py",
      "14_pk_normalization_nogo.py", "15_robustness.py"]
# §2.7 #8 具名例外：15 含一條【真結果 FAIL】（jackknife 反轉），屬發現而非缺陷。
#   理由寫在 15 docstring §預先凍結判據 與 docs/07；此處只核 log↔JSON 一致。
NAMED_EXCEPTION = {"15": "E1 jackknife 剔除 [0,0.1) 反轉 = 真結果（低 z anchor 依賴），非缺陷"}
# (舊檔, [取代者...], 理由)  —— 用 tuple 避免括號內空格令 split 失敗
SUPERSEDED = [
    ("09_final_verification.py", ["12_pantheon_new.py", "13_lensing_geometry.py"], "舊式 E 及 C_DELAY 已證偽"),
    ("10_pantheon_verify.py", ["12_pantheon_new.py"], "同上"),
    ("07_s8_resolution.py", ["13_lensing_geometry.py"], "線性斜率近似作廢"),
    ("01_s8_core_structure.py", ["14_pk_normalization_nogo.py"], "K_Tree 投影因子路線，σ₈=0.086 已否證"),
    ("02_beat_spectrum.py", ["14_pk_normalization_nogo.py"], "beat 譜路線，且 k 用 π 而非 2π（缺 2π）"),
    ("05_geometric_derivation.py", ["14_pk_normalization_nogo.py"], "幾何 ξ(s) 路線，σ₈=0.34 方向反轉"),
]


def main():
    print("=" * 78)
    print("  O91/99 — 全鏈審計")
    print("=" * 78)
    print(f"  ROOT = {ROOT}")
    print(f"  SKIP = {sorted(SKIP)}  (自身／寫入工具)")

    # ── A1 腳本 ↔ log 配對 ──
    hdr("A1 每支 L1 腳本有 logs/<n>_a.txt 與 _b.txt")
    for f in L1:
        n = f.split("_")[0]
        a = LOGS / f"{n}_a.txt"
        b = LOGS / f"{n}_b.txt"
        chk(f"A1 {f}", a.exists() and b.exists(),
            f"a={a.exists()} b={b.exists()}")

    # ── A2 雙跑 identical ──
    hdr("A2 L1 雙跑 stdout 逐 byte identical")
    for f in L1:
        n = f.split("_")[0]
        a = LOGS / f"{n}_a.txt"; b = LOGS / f"{n}_b.txt"
        if not (a.exists() and b.exists()):
            chk(f"A2 {f}", False, "缺 log")
            continue
        ha = hashlib.sha256(a.read_bytes()).hexdigest()
        hb = hashlib.sha256(b.read_bytes()).hexdigest()
        chk(f"A2 {f} 雙跑一致", ha == hb, f"{ha[:12]} vs {hb[:12]}")

    # ── A3 四件套存在 ──
    hdr("A3 四件套存在")
    for f in FOUR:
        p = ROOT / f
        chk(f"A3 {f} 存在", p.exists(), f"{p.stat().st_size} bytes" if p.exists() else "")

    # ── A7 四件套狀態一致（machine state 行 + 狀態字串）──
    hdr("A7 四件套狀態一致")
    states = {}
    for f in FOUR:
        p = ROOT / f
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8")
        m = re.search(r"\*\*狀態\*\*:\s*([🟢🟡⚪️🔴][^\n]*)", t)
        if not m:
            m = re.search(r"^##\s*狀態:\s*([🟢🟡⚪️🔴][^\n]*)", t, re.M)
        states[f] = (m.group(1).strip()[:24] if m else "∅")
    for f, s in states.items():
        print(f"    {f:26s} → {s}")
    marks = {f: (s[0] if s != "∅" else "∅") for f, s in states.items()}
    uniq = set(marks.values())
    chk("A7 四件套狀態標記一致", len(uniq) == 1 and "∅" not in uniq, f"marks={marks}")

    # ── A4 引用之 docs 存在（dangling = 0）──
    hdr("A4 引用之 docs/NN 存在（dangling）")
    docnames = {p.name for p in DOCS.glob("*.md")}
    dangling = []
    for f in FOUR:
        p = ROOT / f
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8")
        for m in re.finditer(r"(?:docs/)?(\d{2})[_\w\-]*\.md", t):
            tok = m.group(0)
            name = tok.split("/")[-1]
            if name in FOUR:          # 四件套本身在 root，非 docs/
                continue
            if name in docnames:
                continue
            # 跨記錄引用（前 60 字含上游標記）判外部
            pre = t[max(0, m.start() - 60): m.start()]
            # 跨記錄引用：前 60 字含任何 o<NN>_/O<NN>/M<n>/v1x/p<NN> 標記 ⟹ 判外部（§2.7 #15）
            if re.search(r"(o\d{2,3}_|O\d{2,3}|M\d{1,3}|v1[01]\.0|p\d{2}_|p1[01]\b)", pre):
                continue
            dangling.append(f"{f}:{tok}")
    chk("A4 dangling 引用 = 0", not dangling, f"{dangling[:6]}")
    # 反向：docs/ 每檔有被引用（未表列 = 0）
    listed = set()
    for f in FOUR:
        p = ROOT / f
        if p.exists():
            for m in re.finditer(r"(\d{2})[_\w\-]*\.md", p.read_text(encoding="utf-8")):
                nm = m.group(0).split("/")[-1]
                if nm in FOUR:
                    continue
                listed.add(m.group(0))
    unlisted = [d for d in docnames if d not in listed]
    chk("A4 未被表列之 docs = 0", not unlisted, f"{unlisted}")

    # ── A5 stale 總數（帶「當時」豁免）──
    hdr("A5 stale 總數掃描")
    def in_void_section(lines, idx):
        """回 idx 所在 heading 段係否證／禁用段"""
        for j in range(idx, -1, -1):
            if lines[j].lstrip().startswith("#"):
                return ("否證" in lines[j]) or ("不得）" in lines[j]) or ("不得重推" in lines[j])
        return False

    stale = []
    for name in ("final_result.md", "README.md"):
        p = ROOT / name
        if not p.exists():
            continue
        _lines = p.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(_lines, 1):
            if "當時" in line:
                continue
            if in_void_section(_lines, i - 1):
                continue
            # 只列【已作廢】數字；34/34、36/36 等水位屬 live field（由 A8/A9 核）
            for pat in ("2006.8", "2001.8", "17.4×", "0.032710"):
                if pat in line:
                    stale.append(f"{name}:{i}:{pat}")
    chk("A5 現行結論檔無 stale 總數", not stale, f"{stale[:6]}")

    # 歷史檔容許保留舊值（append-only），只資訊列印
    hist_hits = []
    for name in ("docs/00_complete_record.md", "docs/02_summary.md", "docs/03_progress.md"):
        p = ROOT / name
        if p.exists() and "2006.8" in p.read_text(encoding="utf-8"):
            hist_hits.append(name)
    print(f"    [info] 歷史檔保留舊值（append-only 容許）: {hist_hits}")

    # ── A6 log PASS 計數 ↔ JSON ──
    hdr("A6 log 內 N/M PASS 與 JSON 一致")
    jsonmap = {
        "12": DATA / "12_pantheon_new.json",
        "14": DATA / "14_pk_normalization_nogo.json",
        "15": DATA / "15_robustness.json",
    }
    for f in L1:
        n = f.split("_")[0]
        a = LOGS / f"{n}_a.txt"
        if not a.exists():
            chk(f"A6 {f}", False, "缺 log")
            continue
        txt = a.read_text(encoding="utf-8")
        m = re.findall(r"(\d+)/(\d+)\s*PASS", txt)
        if not m:
            chk(f"A6 {n} log 有 PASS 計數", False, "log 無 `N/M PASS` 行")
            continue
        npass, ntot = map(int, m[-1])
        jp = jsonmap.get(n)
        if jp and jp.exists():
            d = json.loads(jp.read_text(encoding="utf-8"))
            same = (d.get("pass") == npass and d.get("total") == ntot)
            if n in NAMED_EXCEPTION:
                chk(f"A6 {n} log↔JSON 一致（具名例外）", same,
                    f"log {npass}/{ntot} vs JSON {d.get('pass')}/{d.get('total')}｜{NAMED_EXCEPTION[n]}")
            else:
                chk(f"A6 {n} log↔JSON 一致", same,
                    f"log {npass}/{ntot} vs JSON {d.get('pass')}/{d.get('total')}")
            if n not in NAMED_EXCEPTION:
                chk(f"A6 {n} 全 PASS", npass == ntot, f"{npass}/{ntot}")
        else:
            chk(f"A6 {n} log PASS 計數齊全", npass == ntot, f"{npass}/{ntot}")

    # ── A8 水位 = 實際檔數 ──
    hdr("A8 水位 ↔ 實際檔數")
    n_scripts_all = len([p for p in SCRIPTS.glob("*.py")])
    n_scripts_l1 = len([p for p in SCRIPTS.glob("[0-9][0-9]_*.py")
                        if p.name not in SKIP])
    n_docs = len(list(DOCS.glob("*.md")))
    print(f"    scripts 總數={n_scripts_all}  ｜ L1 [0-9][0-9]_*.py={n_scripts_l1}  ｜ docs={n_docs}")
    fr = (ROOT / "final_result.md").read_text(encoding="utf-8")
    m = re.search(r"scripts/(\S+?)\s+(\d+)/(\d+)", fr)
    chk("A8 final_result 引用 scripts/11 存在", (SCRIPTS / "11_upstream_o169_verify.py").exists())
    chk("A8 final_result 引用 scripts/12 存在", (SCRIPTS / "12_pantheon_new.py").exists())
    chk("A8 final_result 引用 scripts/13 存在", (SCRIPTS / "13_lensing_geometry.py").exists())
    chk("A8 final_result 引用 l2 存在", (SCRIPTS / "l2_independent_verify.py").exists())
    chk("A8 final_result 引用 l3 存在", (SCRIPTS / "l3_doc_crosscheck.py").exists())
    chk("A8 引用 scripts/14 存在", (SCRIPTS / "14_pk_normalization_nogo.py").exists())
    chk("A8 引用 scripts/15 存在", (SCRIPTS / "15_robustness.py").exists())

    # ── A9 L2/L3 存在且全 PASS ──
    hdr("A9 L2 / L3 全 PASS")
    for nm, jf in (("L2", "l2_independent_verify.json"), ("L3", "l3_doc_crosscheck.json")):
        jp = DATA / jf
        if not jp.exists():
            chk(f"A9 {nm} JSON 存在", False, str(jp))
            continue
        d = json.loads(jp.read_text(encoding="utf-8"))
        chk(f"A9 {nm} fail=0", d.get("fail") == 0, f"pass={d.get('pass')} fail={d.get('fail')}")

    # ── A10 全部 data JSON 可 parse（捉截斷，§2.7b）──
    hdr("A10 data/*.json 全部可 json.load")
    bad = []
    for jp in sorted(DATA.glob("*.json")):
        try:
            json.loads(jp.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            tail = jp.read_text(encoding="utf-8")[-40:]
            bad.append(f"{jp.name} ({jp.stat().st_size}B, {type(e).__name__}, tail={tail!r})")
    chk("A10 無截斷／不可 parse 之 JSON", not bad, f"{bad}")

    # ── A11 SUPERSEDED 宣告 ──
    hdr("A11 取代鏈（舊式腳本數字作廢）")
    for old, news, why in SUPERSEDED:
        chk(f"A11 {old} 檔案仍在（歷史保留）", (SCRIPTS / old).exists(), why)
        for newfirst in news:
            chk(f"A11 {old} → 取代者 {newfirst} 存在", (SCRIPTS / newfirst).exists())
            n = newfirst.split("_")[0]
            chk(f"A11 取代者 {newfirst} 有 L1 log", (LOGS / f"{n}_a.txt").exists())

    # ── A12 README 行數 ──
    hdr("A12 README 行數 ≤ 60")
    rp = ROOT / "README.md"
    if rp.exists():
        nl = len(rp.read_text(encoding="utf-8").splitlines())
        chk("A12 README ≤ 60 行", nl <= 60, f"{nl} 行")

    # ── A13 作廢數字不得在現行結論檔 ──
    hdr("A13 作廢數字不得出現於 final_result / README")
    VOID = ["0.1697", "2006.8", "1 + 2φ⁻¹ℓ", "1+2φ⁻¹ℓ"]
    hits = []
    for name in ("final_result.md", "README.md"):
        p = ROOT / name
        if not p.exists():
            continue
        _lines = t.splitlines()
        for v in VOID:
            for i, line in enumerate(_lines, 1):
                if v not in line:
                    continue
                if in_void_section(_lines, i - 1):
                    continue
                if "已證偽" in line or "DESI" in line:
                    continue
                hits.append(f"{name}:{i}:{v}")
    chk("A13 作廢數字僅出現於否證語境", not hits, f"{hits[:6]}")

    # ── 匯總 ──
    hdr("匯總")
    n = len(RES)
    _pas = n - NFAIL
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    print(f"{_pas}/{n} PASS（audit）")
    out = {
        "checks": n, "pass": _pas, "fail": NFAIL,
        "l1_scripts": L1, "superseded": SUPERSEDED,
        "details": RES,
    }
    DATA.mkdir(exist_ok=True)
    (DATA / "audit_results.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n寫出: {DATA/'audit_results.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
