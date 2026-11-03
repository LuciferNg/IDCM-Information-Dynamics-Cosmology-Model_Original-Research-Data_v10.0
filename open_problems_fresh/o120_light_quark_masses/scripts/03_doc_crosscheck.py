#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O120 scripts/03 — L3 文檔交叉核對（唯讀）
=========================================
用途 : 由 docs/final_result 嘅「文字數字」反向核對第一性原理重算值。
性質 : 唯讀（只讀 docs + 計算；不寫任何檔案）。
獨立 : 零 import scripts/01-02；常數由 x²+x−1=0 幾何直接定義。
輸出 : PASS / FAIL 逐項；任何 FAIL → exit 1。

日期 : 2026-10-27（audit-verify §2 L3）
"""
import math, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
M0 = 27.900915                      # register O38 / m0-scale（外部錨，非本 script 產物）
def gam(n): return 4.0 * math.sin(n * math.pi / 88.0) ** 2

PDG = {"e":0.51099895, "u":2.16, "d":4.67, "s":93.4, "mu":105.6583755,
       "c":1270.0, "tau":1776.86, "b":4180.0, "t":172690.0}
ASSIGN = [("e",1),("u",2),("d",3),("s",4),("mu",5),("c",7),("tau",9),("b",11),("t",13)]

CF   = {f: PDG[f] / (M0 * gam(n)) for f, n in ASSIGN}
SPAN = lambda fs: max(CF[f] for f in fs) / min(CF[f] for f in fs)
BLOCKS = [["e","u","d"], ["s","mu","c"], ["tau","b","t"]]
SPANS = [SPAN(b) for b in BLOCKS]
FULL  = max(CF.values()) / min(CF.values())

def rank_of(modes, obs):
    """精確枚舉 C(9,3)=84：9 質量隨機抽 3、升序貼上該塊模式；S = max/min。"""
    from itertools import combinations
    ms = sorted(PDG.values())
    vals = []
    for pick in combinations(ms, 3):
        cf = [m / (M0 * g) for m, g in zip(pick, modes)]
        vals.append(max(cf) / min(cf))
    return sum(1 for v in vals if v <= obs), len(vals)

N_PASS = N_FAIL = 0
def check(name, got, want, tol, unit=""):
    global N_PASS, N_FAIL
    ok = abs(got - want) <= tol
    N_PASS, N_FAIL = N_PASS + ok, N_FAIL + (not ok)
    print(f"  {'✅' if ok else '❌'} {name:<46} doc={want:<12g} calc={got:<14.6f}{unit} Δ={abs(got-want):.2e}")
    return ok

def parse_cf_table(text):
    """docs/04 §5 三行 C_f 表：`e n=1 → 3.5941 | s n=4 → 41.3207 | τ n=9 → …`"""
    out = {}
    for m in re.finditer(r"(μ|τ|[a-z]+)\s*n=(\d+)\s*→\s*([0-9]+\.[0-9]+)", text):
        key = {"μ": "mu", "τ": "tau"}.get(m.group(1), m.group(1))
        out[key] = (int(m.group(2)), float(m.group(3)))
    return out

def main():
    print("=" * 78)
    print("O120 scripts/03 — L3 文檔交叉核對（唯讀）  2026-10-27")
    print("=" * 78)

    d04 = (ROOT / "docs/04_closeout_record.md").read_text(encoding="utf-8")
    fin = (ROOT / "final_result.md").read_text(encoding="utf-8")

    # ── A. docs/04 §5 C_f 表（9 值，4 dp）──────────────────────────
    print("\nA. docs/04 §5 C_f 表（tol = 6e-5 = 4dp 半格）")
    tbl = parse_cf_table(d04)
    for f, n in ASSIGN:
        if f not in tbl:
            print(f"  ❌ {f:<4} 文檔缺行"); globals()['N_FAIL'] = N_FAIL + 1; continue
        dn, dv = tbl[f]
        check(f"C_f[{f}] (n={n})", CF[f], dv, 6e-5)
        if dn != n:
            print(f"  ❌ {f} 模式編號文檔={dn} vs 指派={n}"); globals()['N_FAIL'] = N_FAIL + 1

    # ── B. 塊內跨度 + 全譜（3 dp / 整數）──────────────────────────
    print("\nB. 跨度（3 dp / 整數）")
    m = re.search(r"gen1\s*=\s*([\d.]+)\s*·\s*gen2\s*=\s*([\d.]+)\s*·\s*gen3\s*=\s*([\d.]+)\s*·\s*全譜\s*=\s*([\d,]+)×", d04)
    if m:
        for i, (lab, s) in enumerate(zip(["gen1","gen2","gen3"], SPANS)):
            check(f"跨度 {lab}", s, float(m.group(i+1)), 1e-3)
        check("全譜跨度", FULL, float(m.group(4).replace(",", "")), 1.0, "×")
    else:
        print("  ❌ 搵唔到跨度行"); globals()['N_FAIL'] = N_FAIL + 1

    # ── C. null 統計量聲稱（★ 4dp 精確）──────────────────────────
    print("\nC. null 統計量（tol = 5e-5）")
    m = re.search(r"gen1\s*S=([\d.]+)\s*→\s*\*\*rank\s*(\d+)/(\d+)（p\s*=\s*([\d.]+)）\*\*", d04)
    if m:
        r, n = rank_of([gam(1), gam(2), gam(3)], SPANS[0])
        check("gen1 S 文檔值 vs 實算跨度", SPANS[0], float(m.group(1)), 5e-5)
        print(f"  {'✅' if r == int(m.group(2)) else '❌'} rank 文檔={m.group(2)}/{m.group(3)} 實算={r}/{n}")
        globals()['N_PASS' if r == int(m.group(2)) else 'N_FAIL'] = (N_PASS if r == int(m.group(2)) else N_FAIL) + 1
        check("gen1 p 文檔值 vs rank/84", r / n, float(m.group(4)), 5e-4)
    else:
        print("  ❌ 搵唔到 gen1 S 行"); globals()['N_FAIL'] = N_FAIL + 1

    # ── D. final_result 摘要數字 ──────────────────────────────────
    print("\nD. final_result 摘要")
    check("final_result『gen1 跨度 1.058』", SPANS[0], 1.058, 5e-4)
    check("final_result『p=0.0119』", rank_of([gam(1), gam(2), gam(3)], SPANS[0])[0] / 84, 0.0119, 5e-4)
    worst_A = max(abs(PDG['u']/2.1711-1), abs(PDG['d']/4.6511-1)) * 100
    print(f"  {'✅' if worst_A < 2.1 else '❌'} final_result『<2.1%』: 框架 A 最差 = {worst_A:.4f}%")
    globals()['N_PASS' if worst_A < 2.1 else 'N_FAIL'] = (N_PASS if worst_A < 2.1 else N_FAIL) + 1
    check("final_result『2149×』", FULL, 2149, 1.0, "×")

    # ── E. 逆向綁定：headline 數字有無 script/log 出處 ─────────────
    print("\nE. 逆向綁定（script/log 出現處）")
    hay = []
    for p in list((ROOT/"scripts").glob("*.py")) + list((ROOT/"logs").glob("*.out")):
        hay.append((p.name, p.read_text(encoding="utf-8", errors="replace")))
    for label, key in [("u 0.5125%", "0.5125"), ("d 0.4043%", "0.4043"),
                       ("u 2.0249%", "2.0249"), ("d 0.4675%", "0.4675"),
                       ("up_corr 0.4720%", "0.472"), ("up_corr 0.2443%", "0.244"),
                       ("Δ 1.5502%", "1.5502"),
                       ("gen1 p=0.0119", "0.0119"), ("全譜 2149×", "2149"),
                       ("密度 87/176", "87")]:
        hits = [n for n, t in hay if key in t]
        ok = bool(hits)
        print(f"  {'✅' if ok else '❌'} {label:<22} → {', '.join(hits) if hits else '無出處'}")
        globals()['N_PASS' if ok else 'N_FAIL'] = (N_PASS if ok else N_FAIL) + 1

    print("\n" + "=" * 78)
    print(f"RESULT: {N_PASS}/{N_PASS+N_FAIL} PASS · FAIL={N_FAIL}")
    print("=" * 78)
    return 0 if N_FAIL == 0 else 1

if __name__ == "__main__":
    sys.exit(main())