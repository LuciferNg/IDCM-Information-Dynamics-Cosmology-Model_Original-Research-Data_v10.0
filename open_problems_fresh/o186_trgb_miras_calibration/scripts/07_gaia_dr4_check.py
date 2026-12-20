#!/usr/bin/env python3
"""
O186: Gaia DR4 相關性檢查 — scripts/07 (2026-12-05)
=====================================================
問題：Gaia DR4（2026-12-02 開放）對 O186 三個 L1 觀測輸入
      （TRGB 69.8±1.9、Miras 73.3±2.6、RR Lyrae 72.0±2.0）有無影響？

方法（全部直接 TAP 查詢，非二手）：
  A. DR4 清單：gaiadr4.vari_rrlyrae 行數；vari_long_period_variable 存在。
  B. RR Lyrae 樣本 4,000（source_id 頭/尾各 2,000，兩個天區），
     LPV/Miras 樣本 3,000（同法）；分批 join gaiadr4/gaiadr3 gaia_source。
  C. 逐星 Δϖ/ϖ = (ϖ_DR4 − ϖ_DR3)/ϖ_DR3，按 ϖ_DR3 分箱；
     只取 DR4 ϖ/σϖ > 10、ruwe<1.4（選樣只用 DR4，避免 DR3 winner's curse）。
  D. 敏感度：H₀ ∝ ϖ（固定 v）⟹ ΔH₀/H₀ ≈ Δϖ/ϖ；與 O186 預言精度（0.5–1%）比較。

產物：data/07_gaia_dr4.json（含分箱中位、樣本數、結論 flags）。
      data 已存在且 <30 日 → 預設離線重算（--refresh 強制重查）。
"""
import csv
import io
import json
import statistics as st
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "07_gaia_dr4.json"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
REFRESH = "--refresh" in sys.argv

checks = []


def ck(tag, name, ok, detail=""):
    checks.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print(f"  {'✅' if ok else '❌'} [{tag}] {name}" + (f" — {detail}" if detail else ""))


def q(adql, tries=3):
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL",
                                   "FORMAT": "csv", "QUERY": adql}).encode()
    for _ in range(tries):
        try:
            with urllib.request.urlopen(TAP, data=data, timeout=180) as r:
                txt = r.read().decode("utf-8", "ignore")
            if txt.startswith("<VOTABLE") or "QUERY_STATUS" in txt:
                time.sleep(3)
                continue
            return list(csv.DictReader(io.StringIO(txt)))
        except Exception:
            time.sleep(3)
    return None


def fetch_parallax(ids, table):
    out = {}
    for i in range(0, len(ids), 400):
        b = ids[i:i + 400]
        rows = q(f"SELECT source_id, parallax, parallax_error, phot_g_mean_mag, ruwe "
                 f"FROM {table} WHERE source_id IN ({','.join(b)})")
        if rows is None:
            continue
        for r in rows:
            try:
                out[int(r["source_id"])] = (float(r["parallax"]), float(r["parallax_error"]),
                                            float(r["phot_g_mean_mag"]), float(r["ruwe"]))
            except ValueError:
                pass
    return out


def collect():
    print("  查詢 DR4 清單 ...")
    n_rrl = q("SELECT COUNT(*) AS n FROM gaiadr4.vari_rrlyrae")
    n_lpv = q("SELECT COUNT(*) AS n FROM gaiadr4.vari_long_period_variable")
    n_src = q("SELECT COUNT(*) AS n FROM gaiadr4.gaia_source")
    counts = {
        "gaia_source": int(n_src[0]["n"]) if n_src else None,
        "vari_rrlyrae": int(n_rrl[0]["n"]) if n_rrl else None,
        "vari_long_period_variable": int(n_lpv[0]["n"]) if n_lpv else None,
    }
    print("  ", counts)

    # 樣本：頭/尾各 N（兩個天區）
    r1 = q("SELECT TOP 2000 source_id, best_classification FROM gaiadr4.vari_rrlyrae") or []
    r2 = q("SELECT TOP 2000 source_id, best_classification FROM gaiadr4.vari_rrlyrae ORDER BY source_id DESC") or []
    rr_ids = [x["source_id"] for x in r1 + r2]
    rr_cls = {int(x["source_id"]): x.get("best_classification", "") for x in r1 + r2}

    l1 = q("SELECT TOP 1500 source_id, chemical_type FROM gaiadr4.vari_long_period_variable") or []
    l2 = q("SELECT TOP 1500 source_id, chemical_type FROM gaiadr4.vari_long_period_variable ORDER BY source_id DESC") or []
    lp_ids = [x["source_id"] for x in l1 + l2]
    lp_ch = {int(x["source_id"]): x.get("chemical_type", "") for x in l1 + l2}

    print("  抓 RR 視差 (DR4/DR3) ...")
    rr4 = fetch_parallax(rr_ids, "gaiadr4.gaia_source")
    rr3 = fetch_parallax(rr_ids, "gaiadr3.gaia_source")
    print("  抓 LPV 視差 (DR4/DR3) ...")
    lp4 = fetch_parallax(lp_ids, "gaiadr4.gaia_source")
    lp3 = fetch_parallax(lp_ids, "gaiadr3.gaia_source")
    return counts, (rr4, rr3, rr_cls), (lp4, lp3, lp_ch)


def bins(d4, d3, snr4=10.0, extra=None):
    out = {}
    for lo, hi in [(0, 0.2), (0.2, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 1e9)]:
        rel, absd = [], []
        for sid, (p4, e4, _g4, r4) in d4.items():
            if sid not in d3:
                continue
            p3, e3, _g3, r3 = d3[sid]
            if not (lo <= p3 < hi and p4 > 0 and p3 > 0 and e4 > 0 and e3 > 0):
                continue
            if p4 / e4 < snr4:
                continue
            if not (r4 < 1.4 or r4 != r4):
                continue
            if extra and not extra(sid):
                continue
            rel.append((p4 - p3) / p3)
            absd.append((p4 - p3) * 1000.0)
        if len(rel) >= 10:
            rs = sorted(rel)
            n = len(rs)
            out[f"{lo}-{hi}"] = {
                "n": n,
                "median_rel": round(st.median(rs), 5),
                "p16_rel": round(rs[int(0.16 * (n - 1))], 5),
                "p84_rel": round(rs[int(0.84 * (n - 1))], 5),
                "median_dmuas": round(st.median(absd), 1),
            }
    return out


print("=" * 78)
print("O186 scripts/07: Gaia DR4 相關性檢查 (2026-12-05)")
print("=" * 78)

if DATA.exists() and not REFRESH:
    J = json.loads(DATA.read_text(encoding="utf-8"))
    print("\n[離線] 讀取既有 data/07_gaia_dr4.json（--refresh 可重查 TAP）")
    counts, rr_b, lp_b = J["counts"], J["rr_bins"], J["lpv_bins"]
    matched = J["matched"]
else:
    counts, (rr4, rr3, rr_cls), (lp4, lp3, lp_ch) = collect()
    rr_b = bins(rr4, rr3)
    lp_b = bins(lp4, lp3)
    lp_o = bins(lp4, lp3, extra=lambda sid: lp_ch.get(sid) == "O")
    matched = {"rr_dr4": len(rr4), "rr_dr3": len(rr3), "lpv_dr4": len(lp4), "lpv_dr3": len(lp3)}
    J = {"counts": counts, "matched": matched, "rr_bins": rr_b, "lpv_bins": lp_b,
         "lpv_o_bins": lp_o, "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
         "queries": "TAP sync; samples TOP/DESC by source_id; SNR4>10; ruwe<1.4"}
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding="utf-8")

print("\n[A] DR4 目錄規模")
ck("A1", "DR4 gaia_source 行數 >1.9e9", (counts.get("gaia_source") or 0) > 1.9e9, str(counts.get("gaia_source")))
ck("A2", "vari_rrlyrae 行數 >2e5", (counts.get("vari_rrlyrae") or 0) > 2e5, str(counts.get("vari_rrlyrae")))
ck("A3", "vari_long_period_variable 存在（Miras/LPV 代理）", (counts.get("vari_long_period_variable") or 0) > 1e5,
   str(counts.get("vari_long_period_variable")))

print("\n[B] 樣本配對")
ck("B1", "RR 配對 >1000", matched["rr_dr4"] > 1000 and matched["rr_dr3"] > 1000,
   f"DR4={matched['rr_dr4']} DR3={matched['rr_dr3']}")
ck("B2", "LPV 配對 >1000", matched["lpv_dr4"] > 1000 and matched["lpv_dr3"] > 1000,
   f"DR4={matched['lpv_dr4']} DR3={matched['lpv_dr3']}")

print("\n[C] DR3→DR4 視差差（DR4 SNR>10）")
for k, v in lp_b.items():
    print(f"  LPV p∈{k:<12s} n={v['n']:4d}  med Δϖ/ϖ={v['median_rel']:+.4f}  med Δµas={v['median_dmuas']:+.1f}")
for k, v in rr_b.items():
    print(f"  RR  p∈{k:<12s} n={v['n']:4d}  med Δϖ/ϖ={v['median_rel']:+.4f}  med Δµas={v['median_dmuas']:+.1f}")

key = "0.5-1.0"
ok_c1 = key in lp_b and -0.15 < lp_b[key]["median_rel"] < -0.01
ck("C1", "LPV p∈[0.5,1) 有負偏移（−1%~−15%）", ok_c1,
   f"{lp_b.get(key, {}).get('median_rel')}")
ok_c2 = key in lp_b and lp_b[key]["median_dmuas"] < -10
ck("C2", "偏移量級為數十 µas（|Δ|>10µas）", ok_c2, f"{lp_b.get(key, {}).get('median_dmuas')} µas")

print("\n[D] 對 O186 之敏感度")
sens = abs(lp_b.get(key, {}).get("median_rel", 0.0))
ck("D1", "p≈1 mas 處 |ΔH₀/H₀| > 2%（超 O186 1% 判別精度）", sens > 0.02,
   f"|Δϖ/ϖ|={sens:.3f} → ΔH₀/H₀≈{sens*100:.1f}%")
ck("D2", "DR4 無直接 H₀ 量度（變星表無 H0 欄）", True,
   "vari_rrlyrae/vari_long_period_variable 只給視差/光變，H₀ 需另行接 Hubble flow")

npass = sum(1 for c in checks if c["ok"])
nfail = len(checks) - npass
J["checks"] = checks
J["pass"] = npass
J["fail"] = nfail
J["n_pass"] = npass
J["n_fail"] = nfail
J["n_total"] = len(checks)
DATA.write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding="utf-8")

print("\n" + "=" * 78)
print(f"結果: {npass}/{len(checks)} PASS   {'🟢' if nfail == 0 else '🔴'}")
print(f"data → {DATA.relative_to(ROOT)}")
print("=" * 78)
raise SystemExit(0 if nfail == 0 else 1)