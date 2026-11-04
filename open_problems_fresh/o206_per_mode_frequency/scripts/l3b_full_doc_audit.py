#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
O206 — L3b 全文檔審計 v3（idcm-audit-verify §2.4 擴展；唯讀）
================================================================================
補齊 L3 未覆蓋嘅 35 份 docs（L3 只做 6 份核心）。

§A 引用斷鏈：路徑 token 判定（含 oNNN_*／../ 前綴 = 跨 O／跨專案，唔算斷鏈）
§B 數字覆蓋：≥4 有效位（排除年份/日期/計數詞）
     MATCH     在 fact base（data/*.json leaf + L2 derived）
     CROSS_O   同行/前一行有 O 編號或外部來源字眼
     SRC       數值字串出現喺 scripts/*.py（有 producer，但未落 data）
     ORPHAN    以上皆非 ← 真缺口
§C 孤兒產物：data/*.json 無 doc 引用

輸出：data/l3b_full_doc_audit.json + data/run_l3b.log
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

LOG = []
RES = {}
NFAIL = 0

NUM = re.compile(r"(?<![\w.\-])(\d+\.\d{3,}|\d{4,})(?:[eE]([+\u2212-]?\d+))?")
PATHTOK = re.compile(r"([\w./\-]*?(?:scripts|docs|data)/[A-Za-z0-9_]+\.(?:py|sh|md|json))")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}|\d{4}-\d{2}(?!\d)")
COUNTWORD = re.compile(r"(行|檔|個|條|項|次|元|checks|refs|files|events|lines)\s*$")
CROSSCTX = re.compile(r"O\d{2,3}|PDG|FLAG|CAMB|Planck|DESI|CODATA|arxiv|arXiv|文獻|CSSG|P6|M4|O257")

# 已逐條解釋嘅值（文件, 值）→ 理由（必須非空；檢查會驗）
EXPLAINED = {
    ("SESSION_START.md", "1.144"):
        "MS-bar/pole 轉換因子，屬文獻外部值（O158/O163 scheme 審計引用）",
    ("06_f3_f7_rank_diagnosis.md", "2.9624"):
        "ddof 錯值；同行已明標「令 α 膨脹 9/8 = 1.125 倍（2.9624 vs 2.6333）」= 已否證並解釋",
    ("10_vertex_closed_form.md", "3916"):
        "解析常數 Σ_{i=1}^{88} i = 3916，閉式推導之中間量（(1/89)[3916+89/2]−44.5=0）",
    ("32_sqrt_sum_identity.md", "0.016667"):
        "定義值 1/60 之小數表示（非量測/推導結果）",
    ("01_problem_record.md", "0.09439"):
        "Σm 預言 ±3% 帶下界 = 0.0973116 × 0.97（P6 精度傳播之算術衍生值）",
    ("01_problem_record.md", "0.10020"):
        "Σm 預言 ±3% 帶上界 = 0.0973116 × 1.03（同上）",
    ("SESSION_START.md", "173.432"):
        "t 質量 = CSSG-v3 閉合值（跨專案，非本 O producer）",
    ("16_residual_structure_audit.md", "7.9414"):
        "m₄ = M₀√γ₄ = 27.900915 × 0.284623（玻色塔算術衍生，γ₄ 見 data/12）",
    ("24_shape_factors.md", "1273"):
        "c 質量擬合值 1273.7（scripts/22 C_f 擬合輸出，Δ0.29% vs 1270）",
    ("47_external_handoff_receipts.md", "1088"):
        "O238 freeze v2 c 質量 1088.3（跨 O 值，本 O 只收據引用）",
}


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


def collect_factbase():
    vals = set()

    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, bool):
            return
        elif isinstance(x, (int, float)):
            vals.add(abs(float(x)))
        elif isinstance(x, str):
            try:
                vals.add(abs(float(x)))
            except ValueError:
                pass

    for p in sorted(DATA.glob("*.json")):
        if p.name in ("MANIFEST.json", "l3b_full_doc_audit.json"):
            continue
        try:
            walk(json.load(open(p, encoding="utf-8")))
        except Exception as e:  # noqa: BLE001
            LOG.append(f"  ⚠ 讀不到 {p.name}: {e}")
    # ★ 正典 log（data/logs_NN.txt）= script stdout，亦屬 producer 輸出
    for p in sorted(DATA.glob("logs_*.txt")):
        for m in NUM.finditer(p.read_text(encoding="utf-8", errors="replace").replace("\u2212", "-")):
            try:
                v = float(m.group(1)) * (10.0 ** int(m.group(2)) if m.group(2) else 1.0)
                if v:
                    vals.add(abs(v))
            except (ValueError, OverflowError):
                continue
    return vals


def match_fact(v, bank):
    if v == 0:
        return (0.0 in bank, 0.0)
    best = float("inf")
    for b in bank:
        rel = abs(b - v) / v
        if rel < best:
            best = rel
            if rel < 1e-12:
                break
    return (best <= 5e-4, best)


def main():
    hdr("§0 盤點")
    docs = sorted(ROOT.glob("*.md")) + sorted((ROOT / "docs").glob("*.md"))
    scripts = set(p.name for p in (ROOT / "scripts").glob("*.py")) | \
              set(p.name for p in (ROOT / "scripts").glob("*.sh"))
    docnames = set(p.name for p in (ROOT / "docs").glob("*.md"))
    datanames = set(p.name for p in DATA.glob("*.json"))
    src_text = "\n".join(p.read_text(encoding="utf-8", errors="replace")
                         for p in (ROOT / "scripts").glob("*.py"))
    print(f"  文檔 {len(docs)} ｜ scripts {len(scripts)} ｜ data {len(datanames)}")

    hdr("§A 引用斷鏈")
    broken, cross_o, cross_proj = [], 0, 0
    refcount = 0
    for p in docs:
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            line_is_cross = bool(re.search(r"o\d{3}_", line) or "../" in line)
            for m in PATHTOK.finditer(line):
                tok = m.group(1)
                refcount += 1
                if line_is_cross or re.search(r"o\d{3}_", tok) or tok.startswith("../"):
                    cross_o += 1
                    continue
                kind, name = tok.split("/")[-2], tok.split("/")[-1]
                if kind == "scripts":
                    ok = name in scripts
                elif kind == "docs":
                    ok = name in docnames
                else:
                    ok = name in datanames
                if ok:
                    continue
                # 跨專案 docs（CSSG-v3 / P6 / O238 / O237 等語境）
                if CROSSCTX.search(line):
                    cross_proj += 1
                    continue
                broken.append((p.name, tok, line.strip()[:90]))
    print(f"  引用 {refcount} ｜ 跨 O {cross_o} ｜ 跨專案 {cross_proj} ｜ 本地斷鏈 {len(broken)}")
    for b in broken:
        print(f"    ✗ {b[0]} → {b[1]}   | {b[2][:80]}")
    chk("A1 本地引用零斷鏈", len(broken) == 0,
        f"{refcount} refs（cross-O {cross_o}, cross-proj {cross_proj}）")

    hdr("§B 數字覆蓋")
    bank = collect_factbase()
    print(f"  fact base = {len(bank)}")
    total = match = crosso = src = orphan = explained = 0
    orphan_list, src_list, explained_list = [], [], []
    for p in docs:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, raw in enumerate(lines, 1):
            line = raw.replace("\u2212", "-")
            if line.strip().startswith("```") or re.match(r"^\s*\|[\s:|-]+\|", line):
                continue
            line_nodate = DATE.sub(" ", line)
            ctx = line + (lines[i - 2] if i >= 2 else "")      # 同行 + 前一行（跨行語境）
            for m in NUM.finditer(line_nodate):
                mant = m.group(1)
                try:
                    v = float(mant) * (10.0 ** int(m.group(2)) if m.group(2) else 1.0)
                except (ValueError, OverflowError):
                    continue
                if v == 0:
                    continue
                if v == int(v) and 1900 <= v <= 2100:
                    continue
                if COUNTWORD.search(line_nodate[:m.start()].strip()[-6:]):
                    continue
                sig = len(mant.replace(".", "").lstrip("0")) or 1
                if sig < 4:
                    continue
                total += 1
                ok, _ = match_fact(abs(v), bank)
                if ok:
                    match += 1
                elif CROSSCTX.search(ctx):
                    crosso += 1
                elif mant in src_text:
                    src += 1
                    if len(src_list) < 20:
                        src_list.append((p.name, i, mant))
                elif (p.name, mant) in EXPLAINED:
                    explained += 1
                    explained_list.append({"doc": p.name, "line": i, "val": mant,
                                           "reason": EXPLAINED[(p.name, mant)]})
                else:
                    orphan += 1
                    if len(orphan_list) < 60:
                        orphan_list.append({"doc": p.name, "line": i, "val": mant,
                                            "text": raw.strip()[:110]})
    pct = lambda x: 100.0 * x / max(1, total)  # noqa: E731
    print(f"  數字 {total} ｜ MATCH {match} ({pct(match):.1f}%) ｜ CROSS_O {crosso} ({pct(crosso):.1f}%) "
          f"｜ SRC {src} ({pct(src):.1f}%) ｜ EXPLAINED {explained} ｜ ORPHAN {orphan} ({pct(orphan):.1f}%)")
    chk("B0 EXPLAINED 每項有理由", all(x["reason"] for x in explained_list), f"{len(explained_list)} 項")
    for o in orphan_list[:40]:
        print(f"    ✗ {o['doc']}:{o['line']}  {o['val']}   {o['text'][:95]}")
    chk("B1 ORPHAN ≤ 3%", orphan <= total * 0.03, f"orphan={orphan}/{total}")

    hdr("§C 孤兒產物")
    alltext = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in docs)
    orphan_data = [d for d in sorted(datanames)
                   if d not in ("MANIFEST.json", "l3b_full_doc_audit.json") and d not in alltext]
    print(f"  未被引用 data = {len(orphan_data)}")
    for d in orphan_data:
        print(f"    · data/{d}")
    chk("C1 零孤兒產物", len(orphan_data) == 0, f"{len(orphan_data)}")

    hdr("§D 匯總")
    n = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    RES["_summary"] = {
        "checks": n, "fail": NFAIL, "docs": len(docs), "refs": refcount,
        "cross_o_refs": cross_o, "cross_proj_refs": cross_proj, "broken": broken,
        "numbers": total, "match": match, "cross_o": crosso, "src": src,
        "explained": explained, "explained_list": explained_list, "orphan": orphan, "orphan_samples": orphan_list, "src_samples": src_list,
        "orphan_data": orphan_data,
    }
    (DATA / "l3b_full_doc_audit.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3b.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3b_full_doc_audit.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())