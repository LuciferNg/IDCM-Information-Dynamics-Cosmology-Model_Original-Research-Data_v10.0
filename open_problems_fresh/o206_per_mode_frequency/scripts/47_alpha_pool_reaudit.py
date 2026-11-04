#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
O206 scripts/47 — α 池子 null 重算（O171 恆等更正後）
================================================================================
觸發：O171 → O206 handoff（2026-11-04）證 Σγ(1..N)=2N+2 係 2N-環半譜恆等
      （N=2..200 違例 0；L2 C16 已獨立重現）⟹ 「SumG=90」唔係獨立結構常數。

處置：由 scripts/10 之 36 常數池**移除 SumG=90**（與 N_d 重複），重跑同一池子 null。
      ★ 唔改 scripts/10（歷史）；本檔為新增輪次，結果寫 data/47_*。

方法（逐字沿用 scripts/10 §C）：
  表達式族 {a, a/b, a*b, a^b (a≤4,|b|<12), a+b, a−b (i<j)}
  篩 0.5 ≤ v ≤ 5；hits1 = |v − α| < σ_α
  null: 2000 × α_rand ~ U(1,4)，P = P(null_hits ≥ obs_hits)
INPUTS（上游已封，非本檔推導）：α_fit, σ_α ← data/10_alpha_structure.json
"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

# ── 原池（scripts/10 逐字） ──────────────────────────────────────────────
POOL = {
    "N_d": 44, "N_gen": 3, "B": 4, "SumG": 90, "mu2": 2, "L4": 7, "L5": 11, "L6": 18,
    "L7": 29, "F5": 5, "F6": 8, "F7": 13, "F9": 34, "F10": 55, "F11": 89, "F12": 144,
    "K_tree": 33, "dimC": 3, "h11": 36, "h21": 98, "chi": 124, "CY3": 134, "m45": 45,
    "E_J": 123, "N88": 88, "N176": 176, "N264": 264, "N421": 421, "N528": 528,
    "N2025": 2025, "phi": 1.6180339887, "phi2": 2.6180339887, "pi": math.pi,
    "e": math.e, "sqrt2": math.sqrt(2), "sqrt5": math.sqrt(5), "sqrt3": math.sqrt(3),
}
POOL_FIXED = {k: v for k, v in POOL.items() if k != "SumG"}


def build(pool):
    vals, names = list(pool.values()), list(pool.keys())
    cands = {}
    for i, (na, a) in enumerate(zip(names, vals)):
        cands[na] = a
        for j, (nb, b) in enumerate(zip(names, vals)):
            if i != j and b != 0:
                cands[f"{na}/{nb}"] = a / b
                cands[f"{na}*{nb}"] = a * b
                if 0 < a <= 4:
                    cands[f"{na}^({nb})"] = a ** b if abs(b) < 12 else float("nan")
            if i < j:
                cands[f"{na}+{nb}"] = a + b
                cands[f"{na}-{nb}"] = a - b
    return {k: v for k, v in cands.items() if np.isfinite(v) and 0.5 <= v <= 5.0}


d10 = json.load(open(DATA / "10_alpha_structure.json", encoding="utf-8"))
alpha = float(d10["alpha_fit"])
sd = float(d10["sigma_alpha"])

out = {"alpha_fit": alpha, "sigma_alpha": sd, "variants": {}}
_NP, _NF = 0, 0


def chk(tag, cond, detail=""):
    global _NP, _NF
    ok = bool(cond)
    if ok:
        _NP += 1
    else:
        _NF += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))
print("=" * 78)
print("O206/47 — α 池子 null 重算（移除 SumG=90）")
print("=" * 78)
print(f"  α = {alpha:.10f} ± {sd:.10f}")

for label, pool in [("orig36", POOL), ("fixed35", POOL_FIXED)]:
    cands = build(pool)
    hits1 = [k for k, v in cands.items() if abs(v - alpha) < sd]
    hits2 = [k for k, v in cands.items() if abs(v - alpha) < 2 * sd]

    rng = np.random.default_rng(7)          # 同 scripts/10 seed
    null = []
    for _ in range(2000):
        a_rand = rng.uniform(1.0, 4.0)      # ★ 每次迭代只抽一個 α（修正：原本誤在 generator 內抽）
        null.append(sum(1 for v in cands.values() if abs(v - a_rand) < sd))
    null = np.array(null)
    p = float((null >= len(hits1)).mean())

    print(f"\n  [{label}] 池 {len(pool)} 常數 → {len(cands)} 表達式")
    print(f"          1σ 命中 {len(hits1)} ｜ 2σ 命中 {len(hits2)}")
    print(f"          null 中位 {np.median(null):.0f} ｜ P = {p:.4f}")
    out["variants"][label] = {
        "pool_constants": len(pool), "candidates": len(cands),
        "hits1": len(hits1), "hits2": len(hits2),
        "null_median": float(np.median(null)), "p_value": p,
        "hits1_sample": hits1[:12],
    }

o, f = out["variants"]["orig36"], out["variants"]["fixed35"]
chk("C1 原版復現：607 表達式 / 1σ 33 / P 0.4175",
    o["candidates"] == 607 and o["hits1"] == 33 and abs(o["p_value"] - 0.4175) < 5e-4,
    f'{o["candidates"]}/{o["hits1"]}/{o["p_value"]:.4f}')
chk("C2 移除 SumG 後池縮小（577 < 607）", f["candidates"] < o["candidates"],
    f'{o["candidates"]} → {f["candidates"]}')
chk("C3 更正版 P 仍 > 0.05 ⟹『α 不可辨識』不變", f["p_value"] > 0.05, f'P = {f["p_value"]:.4f}')
print("\n" + "=" * 78)
print(f"  驗證原版可復現：池 {o['candidates']} vs 記錄 607 ｜ 1σ {o['hits1']} vs 33 ｜ P {o['p_value']:.4f} vs 0.4175")
print(f"  更正版：池 {f['candidates']} ｜ 1σ {f['hits1']} ｜ P {f['p_value']:.4f}")
verdict = ("P 仍 ≫0.05 ⟹ 結論「α 數值身份不可辨識」不變"
           if f["p_value"] > 0.05 else "P 跌入顯著區 ⟹ 結論需重審")
print(f"  ⟹ {verdict}")

out["verdict"] = verdict
out["note"] = "SumG=90 已由 O171 證為恆等（2N_d+2），非獨立常數；移除後重跑同一 null。scripts/10 原文不變。"
(DATA / "47_alpha_pool_reaudit.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\n檢查項 = {_NP + _NF}，FAIL = {_NF}")
print(f"RESULT: {_NP}/{_NP + _NF} PASS")
out["checks_pass"] = _NP
out["checks_total"] = _NP + _NF
(DATA / "47_alpha_pool_reaudit.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\n寫出: {DATA/'47_alpha_pool_reaudit.json'}")