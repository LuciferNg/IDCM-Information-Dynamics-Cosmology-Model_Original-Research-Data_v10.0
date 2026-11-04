#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L3 — O206 文檔交叉核（idcm-audit-verify §2.4）
================================================================================
R1 唯讀：對 doc／script 只 open 讀，零寫入（只寫 data/ 兩個輸出）
R2 期望值只可來自 L2（_derived）；禁抄 docs 內數字
R3 容差依有效位：≥6 位 1e−4／≥4 位 5e−4／其餘 5e−3
R4 負值以絕對值比
R5 收緊容差要仍分辨真錯（0.5872 vs 0.5 必須 FAIL）
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
L2PATH = DATA / "l2_independent_verify.json"

LOG = []
RES = {}
NFAIL = 0


# 數值 claim：(doc, L2 key, label, 可選 tol)
CLAIMS = [
    {"doc": "01_problem_record.md", "key": "sum_gamma_1_44", "label": "Σγ(1..44)=90", "tol": 1e-6},
    {"doc": "01_problem_record.md", "key": "rms_absdm", "label": "RMS=0.5872", "tol": 1e-4},
    {"doc": "01_problem_record.md", "key": "Cf_gen1", "label": "C_f(gen1)=3.6", "tol": 1e-4},
    {"doc": "docs/14_boson_sector.md", "key": "alpha", "label": "α=2.633254", "tol": 1e-5},
    {"doc": "docs/14_boson_sector.md", "key": "boson_max", "label": "塔頂=55.80183", "tol": 1e-5},
    {"doc": "docs/14_boson_sector.md", "key": "boson_min", "label": "塔底=1.991698", "tol": 5e-4},
    {"doc": "docs/14_boson_sector.md", "key": "m7_MeV", "label": "m₇=13.800155", "tol": 1e-4},
    {"doc": "docs/45_kchain_antiparticle.md", "key": "omega_min", "label": "ω₁=0.071385", "tol": 1e-4},
    {"doc": "docs/45_kchain_antiparticle.md", "key": "omega_max", "label": "ω₄₄=2.0", "tol": 1e-6},
    {"doc": "docs/45_kchain_antiparticle.md", "key": "closure_count", "label": "87=2N_d−1", "tol": 1e-6},
    {"doc": "final_result.md", "key": "alpha", "label": "α=2.633254", "tol": 1e-5},
    {"doc": "final_result.md", "key": "rms_absdm", "label": "RMS=0.5872", "tol": 1e-4},
    {"doc": "final_result.md", "key": "m7_MeV", "label": "m₇=13.8002", "tol": 1e-4},
    {"doc": "docs/49_measurement_bridge.md", "key": "m7_MeV", "label": "m₇=13.800155", "tol": 1e-5},
]

# 分數形式 claim：(doc, L2 分子 key, L2 分母 key, label)
FRAC_CLAIMS = [
    {"doc": "docs/46_experience_layer.md", "num": "kerP_num", "den": "kerP_den", "label": "41/60"},
    {"doc": "final_result.md", "num": "kerP_num", "den": "kerP_den", "label": "41/60"},
    {"doc": "01_problem_record.md", "num": "Cf_num", "den": "Cf_den", "label": "18/5"},
]

# 精確結構短語（純文字，唔參與數值比對）
PHRASE_CLAIMS = [
    {"doc": "docs/45_kchain_antiparticle.md", "phrase": "87 = 2N_d − 1", "label": "87=2N_d−1"},
    {"doc": "01_problem_record.md", "phrase": "γ_n = 4sin²(nπ/88)", "label": "γ 定義"},
    {"doc": "01_problem_record.md", "phrase": "Σγ = 90", "label": "Σγ=90"},
    {"doc": "final_result.md", "phrase": "γ_n = γ_(N−n)", "label": "γ 鏡像"},
    {"doc": "docs/44_reopen_handoffs.md", "phrase": "−ω_n", "label": "−ω_n 收錄"},
]

TOK = re.compile(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?")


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


def main():
    hdr("§0 讀 L2（期望值唯一來源）")
    if not L2PATH.exists():
        print(f"✗ 缺 {L2PATH}")
        return 2
    l2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    der = l2.get("_derived", {})
    chk("E1 L2 有 _derived 且非空", bool(der), f"{len(der)} keys")

    hdr("§1 數值 claim 交叉核（唯讀）")
    cache, by_doc = {}, {}
    for c in CLAIMS:
        doc, key = c["doc"], c["key"]
        label = c.get("label", key)
        p = ROOT / doc
        if not p.exists():
            chk(f"C.{doc} 存在", False, "檔案不存在")
            continue
        if doc not in cache:
            cache[doc] = p.read_text(encoding="utf-8")
        if key not in der:
            chk(f"C.{doc}.{label}（key={key}）", False, "L2 冇此 key")
            continue
        by_doc.setdefault(doc, [0, 0])
        by_doc[doc][1] += 1
        exp = der[key].get("float")
        if exp is None:
            chk(f"C.{label}", False, "L2 值超出 float 範圍")
            continue
        ok, got, rel = match(tokens(cache[doc]), exp, c.get("tol"))
        if ok:
            by_doc[doc][0] += 1
        chk(f"C.{doc.split('/')[-1][:18]}.{label}", ok,
            f"L2 {exp:.6g} ↔ doc {got:.6g}（rel {rel:.1e}）" if ok
            else f"✗ L2 {exp:.6g}，doc 最近 {got if got is None else format(got, '.6g')}")

    hdr("§2 分數形式 claim")
    for c in FRAC_CLAIMS:
        doc = c["doc"]
        p = ROOT / doc
        if not p.exists():
            chk(f"F.{doc} 存在", False, "檔案不存在")
            continue
        if doc not in cache:
            cache[doc] = p.read_text(encoding="utf-8")
        n = der.get(c["num"], {}).get("float")
        d = der.get(c["den"], {}).get("float")
        want = f"{int(n)}/{int(d)}" if n is not None and d is not None else None
        by_doc.setdefault(doc, [0, 0])
        by_doc[doc][1] += 1
        ok = bool(want) and want in cache[doc]
        if ok:
            by_doc[doc][0] += 1
        chk(f"F.{doc.split('/')[-1][:18]}.{c['label']}", ok,
            f"doc 含 {want!r}" if ok else f"✗ doc 冇 {want!r}")

    hdr("§3 精確結構短語")
    for c in PHRASE_CLAIMS:
        doc = c["doc"]
        p = ROOT / doc
        if not p.exists():
            chk(f"P.{doc} 存在", False, "檔案不存在")
            continue
        if doc not in cache:
            cache[doc] = p.read_text(encoding="utf-8")
        hab = cache[doc].replace(" ", "").replace("\u2212", "-")
        needle = c["phrase"].replace(" ", "").replace("\u2212", "-")
        by_doc.setdefault(doc, [0, 0])
        by_doc[doc][1] += 1
        ok = needle in hab
        if ok:
            by_doc[doc][0] += 1
        chk(f"P.{doc.split('/')[-1][:18]}.{c['label']}", ok,
            f"短語 {c['phrase']!r}")

    hdr("§4 逐檔命中率")
    for d, (h, t) in sorted(by_doc.items()):
        print(f"    {d:46s} {h}/{t}")
        chk(f"H.{d} 全命中（{h}/{t}）", h == t)

    hdr("§5 匯總")
    n = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    RES["_summary"] = {"checks": n, "fail": NFAIL, "by_doc": by_doc}

    (DATA / "l3_doc_crosscheck.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3_doc_crosscheck.json'}\n寫出: {DATA / 'run_l3.log'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())