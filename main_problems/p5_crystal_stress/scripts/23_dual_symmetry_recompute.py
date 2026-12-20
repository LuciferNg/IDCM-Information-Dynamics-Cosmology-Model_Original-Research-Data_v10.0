#!/usr/bin/env python3
"""
P5 殘留攻堅 — 雙重對稱性分裂 Fisher 精確重算 (2026-11-12)
==========================================================
輸入（外部引用，附出處）:
  - cluster leg: P5 審計 LEE p=0.0178 (scripts/20; 原 naive 3.43σ → p=3.0e-4)
  - LRD leg:     P11 records/02 §: p_lrd=0.051 (更正後; 原 0.044) — 跨記錄引用, 只讀
輸出: data/dual_symmetry_recompute_20261114.json
"""
import os, json, math
from scipy.stats import chi2, norm

HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.dirname(HERE)
DATA = os.path.join(CS, 'data')

def comb(p1, p2):
    c = -2.0 * (math.log(p1) + math.log(p2))
    p = float(chi2.sf(c, 4))
    z = float(norm.isf(p))
    return {"chi2": round(c, 3), "p": p, "z": round(z, 3)}

CASES = {
    "original_docs":        {"cluster_p": 3.0e-4,  "lrd_p": 0.044,
                             "label": "原文 p=0.00016=3.6σ (cluster 3.43σ + LRD .044)"},
    "p11_corrected":        {"cluster_p": 3.0e-4,  "lrd_p": 0.051,
                             "label": "P11 更正 (LRD .051) → 3.55σ"},
    "p5_lee":               {"cluster_p": 0.0178,  "lrd_p": 0.051,
                             "label": "本次 LEE (cluster .0178) + P11 .051"},
    "p5_lee_lrd_orig":      {"cluster_p": 0.0178,  "lrd_p": 0.044,
                             "label": "本次 LEE + LRD 原 .044"},
}
out = {"p5_dual_symmetry_20261112": {
    "method": "Fisher 合併兩獨立現象 (2 tests, df=4); z=norm.isf(p)",
    "sources": {"cluster_lee_p": "P5 scripts/20_reaudit_statistics.py → data/reaudit_statistics_20261112.json",
                "lrd_p": "P11 records/02_lrd_record.md L451 (更正 p=0.051; 原 0.044)"},
    "cases": {}}}
for k, c in CASES.items():
    r = comb(c["cluster_p"], c["lrd_p"])
    r["label"] = c["label"]; r["cluster_p"] = c["cluster_p"]; r["lrd_p"] = c["lrd_p"]
    out["p5_dual_symmetry_20261112"]["cases"][k] = r
    print(f"{k:18s} cluster={c['cluster_p']:.4f} lrd={c['lrd_p']:.3f} → chi2={r['chi2']:6.2f} p={r['p']:.5f} z={r['z']:.2f}σ")

json.dump(out, open(os.path.join(DATA, 'dual_symmetry_recompute_20261114.json'), 'w'), indent=2)
print(f"\n已存 data/dual_symmetry_recompute_20261114.json")