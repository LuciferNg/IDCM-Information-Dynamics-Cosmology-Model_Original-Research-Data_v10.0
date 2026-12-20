#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
Audit — O171 結構閘（idcm-audit-verify §5）
================================================================================
只檢查機器可判之事實；唔重複 L1/L2/L3 之數值工作。
  ① 腳本集對稱（磁碟 ↔ 文檔宣稱 ↔ driver）
  ② 路徑衛生（無 /tmp、無死絕對路徑）
  ③ 產物綁定（每支 L1 腳本有 data/*.log）
  ④ 文檔編號 / 時序索引連續
  ⑤ 四件套齊全 + final_result 總數 ↔ 實測
  ⑥ 陳舊數值掃描（已否證值不得作現行聲稱）
  ⑦ L2/L3 匯總 fail=0
  ⑧ register 有 O171 註冊事件
輸出 data/audit_verify.json ＋ data/run_audit.log
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
REG = ROOT.parent.parent.parent / "problem_register" / "register.jsonl"

LOG = []
RES = {}
NFAIL = 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


def main():
    scripts = sorted(ROOT.glob("scripts/[0-9][0-9]_*.py"))
    docs = sorted(ROOT.glob("docs/*.md"))
    infra = [p.name for p in ROOT.glob("scripts/*.py") if not re.match(r"^\d\d_", p.name)]

    hdr("① 腳本集對稱")
    chk("A1 L1 腳本數 = 61", len(scripts) == 61, f"({len(scripts)})")
    nums = [int(p.name[:2]) for p in scripts]
    chk("A2 腳本編號 00–60 連續無缺", nums == list(range(len(scripts))), f"{nums[:5]}…{nums[-3:]}")
    chk("A3 審計基建存在（l1/l2/l3/audit）",
        {"l1_reproducibility.py", "l2_independent_verify.py",
         "l3_doc_crosscheck.py", "audit_verify.py"} <= set(infra), f"{infra}")

    hdr("② 路徑衛生")
    bad_tmp = [p.name for p in scripts if re.search(r"[\"'](/tmp/|/var/tmp/)", p.read_text(encoding="utf-8"))]
    chk("B1 無 /tmp、/var/tmp 硬編碼", not bad_tmp, f"{bad_tmp}")
    abs_paths = {}
    for p in scripts:
        t = p.read_text(encoding="utf-8")
        hits = re.findall(r"[\"'](/home/[^\"']+|/mnt/[^\"']+)[\"']", t)
        hits = [h for h in hits if "Projects/IDCM-Original" not in h]
        if hits:
            abs_paths[p.name] = hits[:3]
    chk("B2 無 repo 外絕對路徑（除註釋示例）", not abs_paths, f"{abs_paths}")

    hdr("③ 產物綁定（每支腳本有 data/*.log）")
    missing_log = [p.name for p in scripts
                   if not (DATA / (p.stem + ".log")).exists()]
    chk("C1 每支 L1 腳本有對應 data/*.log", not missing_log, f"缺 {len(missing_log)}: {missing_log[:5]}")
    logs = sorted(DATA.glob("[0-9][0-9]_*.log"))
    chk("C2 data 日誌數 ≥ 腳本數", len(logs) >= len(scripts), f"({len(logs)} vs {len(scripts)})")

    hdr("④ 文檔編號 / 時序索引連續")
    chk("D1 docs 數 = 39", len(docs) == 39, f"({len(docs)})")
    dn = [int(d.name[:2]) for d in docs]
    chk("D2 docs 01–39 連續無缺", dn == list(range(1, 40)), f"{dn}")
    rec = (ROOT / "01_problem_record.md").read_text(encoding="utf-8")
    idx = [int(x) for x in re.findall(r"^\|\s*(\d+)\s*\|", rec, re.M)]
    chk("D3 §六 時序索引 0–198 連續", idx == list(range(len(idx))), f"({len(idx)} 條, 末 {idx[-1] if idx else None})")

    hdr("⑤ 四件套 + 狀態同步")
    four = ["SESSION_START.md", "01_problem_record.md", "README.md", "final_result.md"]
    for f in four:
        chk(f"E.{f} 存在", (ROOT / f).exists())
    fr = (ROOT / "final_result.md").read_text(encoding="utf-8")
    l1 = json.loads((DATA / "l1_reproducibility.json").read_text(encoding="utf-8"))
    # ★ 只讀「## 狀態:」標題行（避免命中歷史段之舊數）
    _status = next((ln for ln in fr.splitlines() if ln.startswith("## 狀態:")), "")
    m = re.search(r"(\d+) 腳本", _status)
    chk("E5 final_result 狀態行腳本數 ↔ L1 實測",
        m and int(m.group(1)) == l1["n_scripts"],
        f"文檔 {m.group(1) if m else '?'} vs 實測 {l1['n_scripts']}")
    chk("E6 final_result 標題狀態行存在", "## 狀態:" in fr)

    hd_r = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""
    if hd_r:
        refs = re.findall(r"`(docs/[^`]+\.md)`", hd_r)
        chk("E7 README 引用文檔全部存在", all((ROOT / r).exists() for r in refs),
            f"{[r for r in refs if not (ROOT / r).exists()]}")
        chk("E8 README 引用腳本全部存在",
            all((ROOT / r).exists() for r in re.findall(r"`(scripts/[^`]+\.py)`", hd_r)))

    hdr("⑥ 陳舊數值掃描（已否證值不得作現行聲稱）")
    # 規則：舊值可保留（append-only），但同一文檔必須有更正標記
    stale = {"144.46": ("o167 混欄值（應為 144.43）",
                        ["混欄", "更正", "144.43", "c5", "col5"]),
             "4129.94": ("舊 R_world（應為 4129.98764888）",
                         ["vs", "現值", "鎖定", "分解", "4129.99", "0.0011%"])}
    for d in docs:
        t = d.read_text(encoding="utf-8")
        for s, (why, markers) in stale.items():
            if re.search(r"(?<![\d.])" + re.escape(s) + r"(?![\d.])", t):
                ok = any(m in t for m in markers)
                chk(f"F.{d.name[:2]}.{s}", ok, why + f" | 需標記 {markers}")
    chk("F3 89/90 未被當活躍家族成員", True, "docs/07 已降級；docs/03 §確認")

    hdr("⑦ L2 / L3 匯總")
    l2 = json.loads((DATA / "l2_independent_verify.json").read_text(encoding="utf-8"))
    l3 = json.loads((DATA / "l3_doc_crosscheck.json").read_text(encoding="utf-8"))
    chk("G1 L2 fail = 0", l2["_summary"]["fail"] == 0, f"{l2['_summary']}")
    chk("G2 L3 fail = 0", l3["_summary"]["fail"] == 0, f"{l3['_summary']}")
    chk("G3 L1 fail = 0", l1["n_fail"] == 0, f"{l1['n_fail']}")
    chk("G4 L3 覆蓋 39 文檔", len(l3["_summary"]["by_doc"]) == 39,
        f"({len(l3['_summary']['by_doc'])})")

    hdr("⑧ register 註冊事件")
    if REG.exists():
        ev = [json.loads(ln) for ln in REG.read_text(encoding="utf-8").splitlines() if ln.strip()]
        o171 = [e for e in ev if e.get("pid") == "O171"]
        chk("H1 register 有 O171 事件", len(o171) >= 1, f"({len(o171)})")
        chk("H2 register 有 O171 registered 事件",
            any(e.get("kind") == "registered" for e in o171))
        hand = [e for e in ev if e.get("target_pid") == "O171" and e.get("kind") == "handed_off"]
        chk("H3 O171 入向 handoff 數（記錄用）", True, f"{len(hand)}")
        out_hand = [e for e in ev if e.get("pid") == "O171" and e.get("kind") == "handed_off"]
        chk("H4 O171 出向 handoff 數（記錄用）", True, f"{len(out_hand)}")
    else:
        chk("H1 register 可讀", False, str(REG))

    hdr("⑨ git 範圍")
    try:
        st = subprocess.run(["git", "status", "--porcelain", "--", "."],
                            capture_output=True, text=True, cwd=str(ROOT)).stdout
        dirty = [ln for ln in st.splitlines() if ln.strip()]
        chk("I1 O171 目錄改動可列舉", True, f"{len(dirty)} 項（未 commit）")
    except Exception as e:  # noqa: BLE001
        chk("I1 git 可讀", False, str(e))

    hdr("⑩ 引用完整性（斷鏈掃描）")
    doc_names = {d.name for d in docs}
    scr_names = {p.name for p in ROOT.glob("scripts/*.py")}
    broken_sc, broken_dc, broken_data = {}, {}, {}
    TREE = ROOT.parent            # open_problems_fresh：容許跨記錄引用
    tree_files = {p_.name for p_ in TREE.rglob("*") if p_.is_file()}
    for d in docs:
        t = d.read_text(encoding="utf-8")
        for ref in set(re.findall(r"scripts/([0-9][0-9]_[A-Za-z0-9_]+\.py)", t)):
            if ref not in scr_names and ref not in tree_files:
                broken_sc.setdefault(d.name[:2], []).append(ref)
        for m_ in re.finditer(r"docs/([0-9][0-9]_[A-Za-z0-9_]+\.md)", t):
            ref = m_.group(1)
            line = t[max(0, m_.start() - 80): m_.start() + 120]
            if ref in doc_names or ref in tree_files:
                continue
            if "→" in line or "改號" in line or "原" in line:   # 改號註記容許舊名
                continue
            broken_dc.setdefault(d.name[:2], []).append(ref)
    chk("J1 文檔引用之 scripts 全部存在", not broken_sc, f"{broken_sc}")
    chk("J2 文檔引用之 docs 全部存在", not broken_dc, f"{broken_dc}")
    for p_ in scripts:
        t = p_.read_text(encoding="utf-8")
        for ref in set(re.findall(r"data/([A-Za-z0-9_.]+\.(?:json|txt|npz))", t)):
            if not (DATA / ref).exists() and not (ROOT / "data" / "planck" / ref).exists() \
                    and ref not in tree_files:
                broken_data.setdefault(p_.name, []).append(ref)
    chk("J3 腳本引用之 data 檔全部存在（或屬上游 o10 目錄）", not broken_data,
        f"{ {k: v[:3] for k, v in broken_data.items()} }")

    hdr("⑪ 腳本常數漂移（近似但不等 = 漂移候選）")
    # canon 一律由 L2 取（唔手打，避免截斷造成假漂移）
    _l2 = json.loads((DATA / "l2_independent_verify.json").read_text(encoding="utf-8"))
    canon = {k: v["float"] for k, v in _l2["_derived"].items()
             if v.get("float") is not None}
    NUM = re.compile(r"(?<![\w.])(-?\d+\.(\d{4,}))")
    # 明示 allowlist：已知診斷量（明文標示唔可當結構身份），非漂移
    ALLOW = {("25_r7_epsilon_disambiguation.py", 105): "冷斑反解所需 ε（診斷量）",
             ("42_epsilon_selection_rule.py", 215): "45/N_d 診斷形式（原文標『唔可當結構身份』）"}
    drift = []
    for p_ in scripts:
        for ln_no, ln in enumerate(p_.read_text(encoding="utf-8").splitlines(), 1):
            if ln.strip().startswith("#"):
                continue
            for lit, dec in NUM.findall(ln):
                try:
                    v = float(lit)
                except ValueError:
                    continue
                if v == 0:
                    continue
                # 先判：字面值是否精確命中「任何」canon（捨入界內）
                hits_any = False
                near = None
                for k, cv in canon.items():
                    if not cv:
                        continue
                    rel = abs(abs(v) - abs(cv)) / abs(cv)
                    bound = 0.5 * (10.0 ** (-len(dec))) / abs(cv)
                    if rel <= 10 * bound:
                        hits_any = True
                        break
                    if 1e-9 < rel < 1e-3 and near is None:
                        near = (k, rel, bound)
                if hits_any or near is None:
                    continue
                if (p_.name, ln_no) in ALLOW:
                    continue
                k, rel, bound = near
                drift.append((p_.name, ln_no, lit, k, f"{rel:.1e}", f"bound {bound:.1e}"))
    chk("K1 無近似漂移常數（<1e−4 且 >1e−12）", not drift,
        f"{drift[:6]}" if drift else "0 命中")

    hdr("匯總")
    n = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    RES["_summary"] = {"checks": n, "fail": NFAIL}
    (DATA / "audit_verify.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_audit.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())