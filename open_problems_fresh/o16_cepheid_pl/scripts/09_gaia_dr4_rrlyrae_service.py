#!/usr/bin/env python3
"""
O16 × Gaia DR4 — RRab/RRc 獨立零點 fit（服務量度，回應 O186 R6）
==================================================================
背景: 2026-12-27 歸檔。原本只在 /tmp 跑（/tmp 被清 ⟹ 腳本與數據散失，
      只剩 01_problem_record §9.2 之數字），本輪補歸檔為正典腳本。

用途: 為 O186 R6（RRab/RRc 零點差）提供獨立 fit；判詞 = **無鑑別力**（見下）。
      數據: data/gaia_dr4_rrlyrae_sample.csv（本腳本 --fetch 可取）

ADQL (取樣 2026-12-27, **全量 + ORDER BY** — 修正首輪 TOP 6000 非確定性缺陷):
  SELECT r.source_id, r.pf, r.p1_o, r.best_classification,
         r.int_average_g, r.int_average_bp, r.int_average_rp,
         g.parallax, g.parallax_error, g.parallax_over_error
  FROM gaiadr4.vari_rrlyrae AS r
  JOIN gaiadr4.gaia_source  AS g ON r.source_id = g.source_id
  WHERE g.parallax_over_error > 3
    AND r.int_average_g IS NOT NULL AND r.int_average_bp IS NOT NULL
    AND (r.best_classification = 'RRab' OR r.best_classification = 'RRc')
  ORDER BY r.source_id
  ⟹ 33,847 條 (RRab 22,532 / RRc 11,315) — 完備且確定性

量度: W = G − 1.89(BP−RP);  M_W = W + 5log₁₀ϖ − 10;  M = −α·logP + β
週期: RRab → pf (基頻);  RRc → p1_o (一階泛音)
用法: --fetch（重新向 DR4 TAP 取數）| 無參數（用已存 CSV 重算）
"""
import csv
import math
import os
import sys

CSV = "data/gaia_dr4_rrlyrae_sample.csv"
R_W = 1.89
P_RATIO = 0.745  # 標準 RRc 基頻化比 P_1O/P_F
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
ADQL = ("SELECT r.source_id, r.pf, r.p1_o, r.best_classification, "
        "r.int_average_g, r.int_average_bp, r.int_average_rp, "
        "g.parallax, g.parallax_error, g.parallax_over_error "
        "FROM gaiadr4.vari_rrlyrae AS r "
        "JOIN gaiadr4.gaia_source AS g ON r.source_id = g.source_id "
        "WHERE g.parallax_over_error > 3 "
        "AND r.int_average_g IS NOT NULL AND r.int_average_bp IS NOT NULL "
        "AND (r.best_classification = 'RRab' OR r.best_classification = 'RRc') "
        "ORDER BY r.source_id")


def fetch():
    import subprocess
    import time

    os.makedirs("data", exist_ok=True)
    for attempt in range(1, 7):
        subprocess.run(["curl", "-s", "--max-time", "400", "-G", TAP,
                        "--data-urlencode", "REQUEST=doQuery",
                        "--data-urlencode", "LANG=ADQL",
                        "--data-urlencode", "FORMAT=csv",
                        "--data-urlencode", f"QUERY={ADQL}",
                        "-o", CSV], check=False)
        head = open(CSV, encoding="utf-8", errors="replace").read(200)
        if "<html" not in head.lower():
            print(f"[fetch] OK (attempt {attempt}), {sum(1 for _ in open(CSV, encoding='utf-8')) - 1} rows")
            return True
        msg = [ln for ln in head.splitlines() if "Message:" in ln]
        print(f"[fetch] attempt {attempt} failed: {msg[:1]}")
        time.sleep(attempt * 10)
    print("[fetch] ALL RETRIES FAILED")
    return False


def ols(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    resid = [y - (b * x + a) for x, y in zip(xs, ys)]
    se = math.sqrt((sum(r * r for r in resid) / (n - 2)) / sxx)
    return b, a, se, resid


def fit(xs, ys, clip=3.0, iters=6):
    xs, ys = list(xs), list(ys)
    for _ in range(iters):
        b, a, se, resid = ols(xs, ys)
        sd = math.sqrt(sum(v * v for v in resid) / len(resid))
        keep = [(x, y) for x, y, rv in zip(xs, ys, resid) if abs(rv) < clip * sd]
        if len(keep) == len(xs) or len(keep) < 12:
            break
        xs = [k[0] for k in keep]
        ys = [k[1] for k in keep]
    return ols(xs, ys), len(xs)


if "--fetch" in sys.argv:
    if not fetch():
        raise SystemExit(1)

if not os.path.exists(CSV):
    print(f"缺 {CSV} — 先跑 --fetch（需 DR4 TAP 連線）")
    raise SystemExit(1)

rows = []
for r in csv.DictReader(open(CSV, encoding="utf-8")):
    cls = r["best_classification"]
    p_raw = r["pf"] if cls == "RRab" else r["p1_o"]
    try:
        P = float(p_raw)
        g = float(r["int_average_g"]); bp = float(r["int_average_bp"])
        rp = float(r["int_average_rp"]); px = float(r["parallax"])
    except (TypeError, ValueError):
        continue
    if P <= 0 or px <= 0:
        continue
    W = g - R_W * (bp - rp)
    rows.append(dict(cls=cls, P=P, logP=math.log10(P),
                     MW=W + 5 * math.log10(px) - 10, px=px))

print("=" * 74)
print("O16 × Gaia DR4 — RRab/RRc 獨立零點 fit（服務 O186 R6）")
print("=" * 74)
print(f"樣本: {len(rows)} 條 (px/err>3)")
out = {}
for cls in ("RRab", "RRc"):
    sub = [r for r in rows if r["cls"] == cls]
    if len(sub) < 20:
        print(f"⚠️ {cls} 樣本不足 ({len(sub)})")
        continue
    (b, a, se, _), n = fit([r["logP"] for r in sub], [r["MW"] for r in sub])
    out[cls] = (b, a, se, n, sub)
    med = sorted(r["logP"] for r in sub)[len(sub) // 2]
    print(f"  {cls}: N={len(sub)}, fit N={n}, α = {-b:.4f} ± {se:.4f}, "
          f"β = {a:.4f}, P 中位 = {10**med:.3f} d")

checks, fails = [], []


def chk(name, val, cond):
    ok = bool(cond)
    checks.append((name, val, ok))
    if not ok:
        fails.append(f"{name}: {val}")
    print(f"  {'✅' if ok else '❌'} {name}: {val}")


print("\n[1] 樣本數（全量 + ORDER BY 完備樣本）")
if "RRab" in out:
    chk("RRab N = 22478", len(out["RRab"][4]), len(out["RRab"][4]) == 22478)
if "RRc" in out:
    chk("RRc N = 11284", len(out["RRc"][4]), len(out["RRc"][4]) == 11284)

print("\n[2] Δα (RRab − RRc) — 全量樣本基準 +0.3484 ± 0.1254")
if len(out) == 2:
    da = (-out["RRab"][0]) - (-out["RRc"][0])
    se_da = math.sqrt(out["RRab"][2] ** 2 + out["RRc"][2] ** 2)
    print(f"  α_RRab = {-out['RRab'][0]:.4f} ± {out['RRab'][2]:.4f} (N={out['RRab'][3]})")
    print(f"  α_RRc  = {-out['RRc'][0]:.4f} ± {out['RRc'][2]:.4f} (N={out['RRc'][3]})")
    print(f"  Δα = {da:+.4f} ± {se_da:.4f}")
    chk("Δα ≈ +0.348 (|差|<0.02)", f"{da:+.4f}", abs(da - 0.348) < 0.02)
    chk("σ_Δα ≈ 0.125 (|差|<0.02)", f"{se_da:.4f}", abs(se_da - 0.125) < 0.02)
    print("\n[3] 判詞 — 無鑑別力?")
    comb = math.sqrt(se_da ** 2 + 0.021 ** 2)
    zpull = abs(da - 0.004) / comb
    print(f"  O186 側 Li+2025: Δα = +0.004 ± 0.021")
    print(f"  統計張力 = {zpull:.2f}σ（合併 σ {comb:.4f}）")
    chk("統計 σ 仍遠大於 Li+2025 (≥5×)", f"{se_da/0.021:.1f}×", se_da / 0.021 >= 5)
    print("  ⚠️ 但系統主導（見 [5] 分箱擺幅）⟹ 張力不可判為真，判詞維持 🔴 無鑑別力")

    print("\n[4] 基頻化 RRc (P_F = p1_o/0.745)")
    rc_f = [dict(r, logP=math.log10(r["P"] / P_RATIO)) for r in out["RRc"][4]]
    (b2, a2, se2, _), n2 = fit([r["logP"] for r in rc_f], [r["MW"] for r in rc_f])
    dM = (b2 * (-0.5) + a2) - (out["RRab"][0] * (-0.5) + out["RRab"][1])
    print(f"  α = {-b2:.4f} ± {se2:.4f}, ΔM(logP=−0.5) = {dM:+.4f} mag")
    chk("ΔM(基頻化) ≈ −0.277 (|差|<0.03)", f"{dM:+.4f}", abs(dM + 0.277) < 0.03)

    print("\n[5] Malmquist 分箱（證明 Δα 不穩 ⟹ 系統主導）")
    spreads = []
    for lo, hi in ((0.1, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 10.0)):
        vals = {}
        for cls in ("RRab", "RRc"):
            sub = [r for r in out[cls][4] if lo <= r["px"] < hi]
            if len(sub) < 40:
                vals = {}
                break
            (bb, _, _, _), _ = fit([r["logP"] for r in sub], [r["MW"] for r in sub])
            vals[cls] = -bb
        if len(vals) == 2:
            d = vals["RRab"] - vals["RRc"]
            spreads.append(d)
            print(f"  ϖ {lo}–{hi}: Δα = {d:+.4f}")
    if spreads:
        span = max(spreads) - min(spreads)
        print(f"  跨箱擺幅 = {span:.3f}")
        chk("分箱擺幅 > 0.5 (系統主導)", f"{span:.3f}", span > 0.5)

print("\n" + "=" * 74)
np_ = sum(1 for c in checks if c[2])
print(f"服務量度自檢: {np_}/{len(checks)} PASS")
if fails:
    print(f"❌ {len(fails)}:")
    for f in fails:
        print("   " + f)
    raise SystemExit(1)
print("🟢 全量樣本基準（RRab 22478 / RRc 11284；Δα = +0.348 ± 0.125）")
print("=" * 74)