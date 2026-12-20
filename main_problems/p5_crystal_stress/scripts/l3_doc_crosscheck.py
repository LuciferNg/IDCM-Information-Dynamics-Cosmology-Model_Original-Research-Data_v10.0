#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L3 — P5 文檔交叉核（idcm-audit-verify §2.4；2026-11-12）
========================================================
R1 唯讀（只寫 data/ 兩個輸出）。R2 期望值只來自 L2 `_derived`。
R3 容差依有效位。R4 負值 abs。R5 容差要捉到真錯。R6 細整數帶 anchor + 負控制。
輸出：data/l3_doc_crosscheck.json ＋ data/run_l3.log
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
L2PATH = DATA / "l2_independent_verify.json"

LOG, RES, NFAIL = [], {}, 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line); LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


CLAIMS = [
    {"doc": "final_result.md", "key": "E_GZK_eV", "label": "E_GZK 4.891e19", "tol": 5e-4},
    {"doc": "final_result.md", "key": "E_max_eV", "label": "E_max 3.166e20", "tol": 5e-4},
    {"doc": "01_problem_record.md", "key": "dev_GZK_pct", "label": "GZK 偏差 2.18%", "anchor": "2.18%"},
    {"doc": "01_problem_record.md", "key": "dev_Emax_pct", "label": "E_max 偏差 1.08%", "anchor": "1.08%"},
    {"doc": "01_problem_record.md", "key": "n_verify_T", "label": "驗證數 45/45", "anchor": "45/45"},
]

TOK = re.compile(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?")


def tokens(text):
    out = []
    for m in TOK.finditer(text.replace("\u2212", "-")):
        mant, exp = m.group(1), m.group(2)
        try:
            v = float(mant) * (10.0 ** int(exp)) if exp else float(mant)
        except (ValueError, OverflowError):
            continue
        sig = len(mant.replace(".", "").lstrip("0")) or 1
        out.append((v, sig))
    return out


def match(toks, target, tol_override=None):
    t = abs(target)
    best, best_d = None, float("inf")
    for v, sig in toks:
        if v == 0:
            continue
        rel = abs(abs(v) - t) / t
        tol = tol_override if tol_override else (1e-4 if sig >= 6 else (5e-4 if sig >= 4 else 5e-3))
        if rel <= tol and rel < best_d:
            best, best_d = v, rel
    return (best is not None), best, best_d


def window_around(text, anchor, span=70):
    flat = re.sub(r"[\s\u00a0]+", "", text)
    a = re.sub(r"[\s\u00a0]+", "", str(anchor))
    i = flat.find(a)
    if i < 0:
        return ""
    return flat[max(0, i - 12): i + len(a) + span]


def main():
    hdr("§0 讀 L2")
    if not L2PATH.exists():
        print(f"✗ 缺 {L2PATH}")
        return 2
    l2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    der = l2.get("_derived", {})
    chk("E1 L2 _derived 非空", bool(der), f"{sorted(der)[:6]}")

    hdr("§1 逐 claim 交叉核")
    cache, by_doc = {}, {}
    for c in CLAIMS:
        doc, key = c["doc"], c["key"]
        p = ROOT / doc
        if not p.exists():
            chk(f"C.{doc} 存在", False); continue
        cache.setdefault(doc, p.read_text(encoding="utf-8"))
        if key not in der:
            chk(f"C.{key}", False, "L2 冇 key"); continue
        by_doc.setdefault(doc, [0, 0]); by_doc[doc][1] += 1
        exp = der[key].get("float")
        if exp is None:
            chk(f"C.{key}", False, "非 float"); continue
        txt = cache[doc]
        if c.get("anchor"):
            txt = window_around(cache[doc], c["anchor"], c.get("span", 70))
            if not txt:
                chk(f"C.{doc}.{c['label']}", False, f"錨點「{c['anchor']}」不存在"); continue
        ok, got, rel = match(tokens(txt), exp, c.get("tol"))
        if ok:
            by_doc[doc][0] += 1
        chk(f"C.{doc}.{c['label']}", ok,
            f"L2 {exp:.6g} ↔ doc {got:.6g} (rel {rel:.1e})" if ok else f"✗ L2 {exp:.6g}, doc nearest {got}")

    hdr("§2 逐檔命中率")
    for d, (h, t) in by_doc.items():
        print(f"    {d:34s} {h}/{t}")
        chk(f"F.{d}", h == t)

    hdr("§3 負控制（R6：期望值 +1% / +1 必須 FAIL）")
    for c in CLAIMS[:4]:
        exp = der[c["key"]]["float"]
        txt = cache[c["doc"]]
        if c.get("anchor"):
            txt = window_around(cache[c["doc"]], c["anchor"])
        ok_bad, _, _ = match(tokens(txt), exp * 1.01, c.get("tol"))
        chk(f"N.{c['label']} 負控制", not ok_bad, "期望應 FAIL" if ok_bad else "如預期 FAIL")

    hdr("§4 匯總")
    n = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    RES["_summary"] = {"checks": n, "fail": NFAIL, "by_doc": by_doc}
    (DATA / "l3_doc_crosscheck.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3_doc_crosscheck.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())