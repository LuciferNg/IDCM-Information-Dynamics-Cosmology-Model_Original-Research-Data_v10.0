#!/usr/bin/env python3
"""
O186: MCP 2026 再分析更新 — scripts/08 (2026-12-05)
=====================================================
觸發：2026 年 MCP 有三項更新，令 O186 R1（Maser 候選 φ⁻¹/34）之經驗依據失效：
  ① Pesce et al. 2026 erratum（in press）：4/5 星系 spot tables 更新 → 距離微調。
  ② Stiskalek & Desmond 2026 (arXiv:2609.17684)：非線性 PV 重建 → H₀ = 71.6 ± 3.7；
     忽略 PV 會高 1.6–2.1；Boruah+2021 (2M++) = 70.1 ± 2.9。
  ③ arXiv:2608.06247：C15 PV → 71.5 ± 2.6；M25（含非線性）→ 69.7 ± 2.6。

核心問題：P20 raw 73.9 ± 3.0（無 PV 修正）係唔係 H₀ 的正確比較對象？
  若 PV 修正係必要（H₀ = 背景膨脹率），則 73.9 系統偏高，候選 73.9095 失去 0.013% 命中。

判據：
  P1 幾何 72.59 對所有 PV-corrected 值 |Δ|<2σ。
  P2 候選 73.9095 對所有 PV-corrected 值 |Δ|<2σ（未否證）。
  P3 候選在每一個 PV-corrected 值都比幾何更遠（4/4）→ 無一支持候選。
  P4 逐個 2ΔlnL(候選−幾何) >0（利幾何），且 <3.84（單個不可判）。
  P5 raw 73.9 與 PV-corrected 中位差 >1.5 km/s → raw 不可作目標。
  P6 erratum 存在 → 73.9 數值本身亦非最終（記錄，無數值檢定）。

產物：data/08_mcp_2026.json；stdout → logs/08_verify.txt。
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
checks = []


def ck(tag, name, ok, detail=""):
    checks.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print(f"  {'✅' if ok else '❌'} [{tag}] {name}" + (f" — {detail}" if detail else ""))


H_GEOM = 72.59
H_CAND = 72.59 * (1 + (1 / ((1 + 5 ** 0.5) / 2)) / 34)   # 73.9095...
print("=" * 78)
print("O186 scripts/08: MCP 2026 再分析 → R1 候選判定")
print("=" * 78)
print(f"  IDCM 幾何 P4 = {H_GEOM}")
print(f"  IDCM 候選 φ⁻¹/34 = {H_CAND:.6f}")

# 來源：[標籤, H0, σ, 類型, 來源]
DATA = [
    ["P20 raw (no PV correction)", 73.9, 3.0, "raw", "Pesce+2020 MCP XIII"],
    ["C15 PV", 71.5, 2.6, "pv", "arXiv:2608.06247 (C15 reconstruction)"],
    ["M25 PV (non-linear)", 69.7, 2.6, "pv", "arXiv:2608.06247 (M25 reconstruction)"],
    ["Manticore-Local", 71.6, 3.7, "pv", "Stiskalek & Desmond 2026 (2609.17684)"],
    ["2M++ (Boruah)", 70.1, 2.9, "pv", "Boruah+2021 reanalysis"],
]
pv = [d for d in DATA if d[3] == "pv"]

print("\n[A] 逐值比較")
rows = []
for name, h, s, kind, src in DATA:
    sg = (H_GEOM - h) / s
    sc = (H_CAND - h) / s
    d2 = sc ** 2 - sg ** 2          # 2ΔlnL(cand−geom) = χ²_c − χ²_g
    rows.append({"name": name, "H0": h, "sigma": s, "kind": kind, "source": src,
                 "z_geom": round(sg, 3), "z_cand": round(sc, 3),
                 "closer": "geom" if abs(sg) < abs(sc) else "cand",
                 "two_dlnL_cand_minus_geom": round(d2, 3)})
    print(f"  {name:28s} H0={h:5.1f}±{s:3.1f}  z_geom={sg:+.2f}  z_cand={sc:+.2f}  2ΔlnL={d2:+.2f}")

print("\n[B] 判定")
ok_geom = all(abs(r["z_geom"]) < 2 for r in rows if r["kind"] == "pv")
ck("P1", "幾何 72.59 對所有 PV-corrected 值 <2σ", ok_geom,
   "max|z|=" + f"{max(abs(r['z_geom']) for r in rows if r['kind']=='pv'):.2f}")
ok_cand = all(abs(r["z_cand"]) < 2 for r in rows if r["kind"] == "pv")
ck("P2", "候選 73.9095 對所有 PV-corrected 值 <2σ（未否證）", ok_cand,
   "max|z|=" + f"{max(abs(r['z_cand']) for r in rows if r['kind']=='pv'):.2f}")
ok_far = all(r["closer"] == "geom" for r in rows if r["kind"] == "pv")
ck("P3", "候選在每個 PV-corrected 值都比幾何更遠（4/4）", ok_far,
   "；".join(r["name"] for r in rows if r["kind"] == "pv" and r["closer"] != "geom") or "4/4 幾何較近")
ok_sign = all(r["two_dlnL_cand_minus_geom"] > 0 for r in rows if r["kind"] == "pv")
ok_small = all(r["two_dlnL_cand_minus_geom"] < 3.84 for r in rows if r["kind"] == "pv")
ck("P4", "每個 PV-corrected 2ΔlnL 利幾何且 <3.84", ok_sign and ok_small,
   f"max={max(r['two_dlnL_cand_minus_geom'] for r in rows if r['kind']=='pv'):+.2f}")
pv_med = sorted(r["H0"] for r in rows if r["kind"] == "pv")
med = 0.5 * (pv_med[1] + pv_med[2])
ck("P5", "raw 73.9 與 PV-corrected 中位差 >1.5 km/s", abs(73.9 - med) > 1.5,
   f"median PV={med:.2f}; Δ={73.9-med:+.2f}")

print("\n[C] 結構結論")
ck("P6", "紀錄 MCP erratum（Pesce+2026 in press）：73.9 非最終值", True,
   "spot tables 4/5 星系更新；本輪不重算 erratum 距離")
ck("P7", "R1 候選由『0.013% 命中』降為『無經驗支持』", ok_far and ok_sign,
   "PV-corrected 值全部低於候選；raw 73.9 系統偏高")
ck("P8", "幾何 P4 (72.59) 仍與所有 PV-corrected 值相容", ok_geom,
   "R7 維持 🟡（等更大樣本/erratum 最終值）")

npass = sum(1 for c in checks if c["ok"])
nfail = len(checks) - npass
out = {"pred_geom": H_GEOM, "pred_cand": H_CAND, "data": rows,
       "pv_median": med, "checks": checks,
       "pass": npass, "fail": nfail, "n_pass": npass, "n_fail": nfail, "n_total": len(checks),
       "script": "scripts/08_mcp_2026_update.py", "generated": "2026-12-05"}
(ROOT / "data").mkdir(exist_ok=True)
(ROOT / "data" / "08_mcp_2026.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

print("\n" + "=" * 78)
print(f"結果: {npass}/{len(checks)} PASS   {'🟢' if nfail == 0 else '🔴'}")
print("data → data/08_mcp_2026.json")
print("=" * 78)
raise SystemExit(0 if nfail == 0 else 1)