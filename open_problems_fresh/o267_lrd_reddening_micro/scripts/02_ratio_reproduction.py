#!/usr/bin/env python3
"""
O267 R1 / S2 — 88/21 之精確重現（Fraction 精確；候選池 look-elsewhere）
=====================================================================
預註冊：docs/01_r1_prereg.md §二（E1–E5）。

E1  精確相等鏈：88/21 = 176/42 = 4N_d/(N_d−μ²) = Tr L(C₈₈)/(N_d−μ²) = Σγ_odd/pairs = 2N_d/F₈
E2  RG 不變量：pairs × (88/21) = 88 = 2N_d
E3  候選池：𝒮 由 data/01 之已算不變量程式生成；枚舉 a/b, a·b, |a−b|；報 |pool|、命中數、密度
E4  判別力：對 P11 data/13_scaling_law.json 之觀測 4.0807 ± 0.4971 計各結構候選 σ
E5  界線旗：譜／代數層閉合 ≠ 動力學（"為何斜率=模態比"）閉合

輸出：data/02_ratio_reproduction.json
"""
import json
from fractions import Fraction as F
from pathlib import Path

FILE = Path(__file__).resolve()
SCRIPTS = FILE.parent
ROOT = SCRIPTS.parent
STEM = FILE.stem

REPO = ROOT
while not ((REPO / "open_problems_fresh").is_dir() and (REPO / "main_problems").is_dir()):
    if REPO.parent == REPO:
        raise SystemExit("repo root not found")
    REPO = REPO.parent

D1 = ROOT / "data" / "01_graph_operator_spectra.json"
P11_SCAL = REPO / "main_problems" / "p11_little_red_dots" / "data" / "13_scaling_law.json"
OUT = ROOT / "data" / (STEM + ".json")

CHECKS = []


def chk(tag, ok, detail):
    ok = bool(ok)
    CHECKS.append({"id": tag, "ok": ok, "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}: {detail}")
    return ok


d1 = json.loads(D1.read_text(encoding="utf-8"))
sx = d1["spectrum_exact"]

N_d = F(sx["N_d"])
mu2 = F(sx["mu2"])
B = F(sx["B"])
N_eff = F(sx["N_eff"])
pairs = F(sx["pairs"])
S_odd = F(sx["sum_odd"])
S_even = F(sx["sum_even"])
S_all = F(sx["sum_all_1_88"])
S43 = F(sx["sum_h_1_43"])
TrL = F(d1["ring_C88"]["Tr_L"])
F8 = F(21)                       # F₈ = 21（Fibonacci；與 pairs 同值，結構別名）

TARGET = F(88, 21)
print("=" * 78)
print("O267 R1 S2 — 88/21 精確重現")
print("=" * 78)
print(f"N_d={N_d}  μ²={mu2}  B={B}  N_eff={N_eff}  pairs={pairs}  TrL={TrL}  S_odd={S_odd}  target={TARGET}")

# ---------------------------------------------------------------- E1
chain = {
    "88/21": F(88, 21),
    "176/42": F(176, 42),
    "4N_d/(N_d-mu2)": 4 * N_d / (N_d - mu2),
    "TrL/(N_d-mu2)": TrL / (N_d - mu2),
    "S_odd/pairs": S_odd / pairs,
    "2N_d/F8": 2 * N_d / F8,
    "4N_d/N_eff": 4 * N_d / N_eff,
}
all_eq = all(v == TARGET for v in chain.values())
chk("E1", all_eq, "相等鏈全等：" + ", ".join(f"{k}={v}" for k, v in chain.items()))

# ---------------------------------------------------------------- E2
I = pairs * TARGET
chk("E2", I == 88 and I == 2 * N_d,
    f"RG 不變量 pairs × 88/21 = {I} = 2N_d = {2*N_d}（= Σγ_odd = {S_odd}）")

# ---------------------------------------------------------------- E3 候選池
# 𝒮：全部由 data/01 之機算不變量（整數）程式生成；額外入池者只限由該等不變量之明示代數（N_eff, pairs, S43）
pool_src = {
    "N_d": int(N_d), "mu2": int(mu2), "B": int(B), "N_eff": int(N_eff), "pairs": int(pairs),
    "N_sites": 88, "S_odd": int(S_odd), "S_even": int(S_even), "S_all": int(S_all),
    "S43": int(S43), "TrL": int(TrL), "TrL2": int(d1["ring_C88"]["Tr_L2"]),
    "TrL3": int(d1["ring_C88"]["Tr_L3"]), "TrA2": int(d1["ring_C88"]["Tr_A2"]),
    "tau_C88": int(d1["ring_C88"]["tau_kirchhoff"]),
    "C176_half": int(d1["ring_C176"]["half_sum"]), "C176_full": int(d1["ring_C176"]["full_sum"]),
    "dd_trace": int(round(d1["dd_path_87"]["trace"])),
    "A5_V": int(d1["A5_graph"]["V"]), "A5_E": int(d1["A5_graph"]["E"]),
    "A5_TrA2": int(d1["A5_graph"]["TrA2"]), "A5_TrA3": int(d1["A5_graph"]["TrA3"]),
    "A5_TrA4": int(d1["A5_graph"]["TrA4"]),
}
# 去重但保存名字別名
uniq = {}
for k, v in pool_src.items():
    uniq.setdefault(v, []).append(k)

vals = sorted(uniq)
ratios = {}
for i, a in enumerate(vals):
    for b in vals:
        if a == b:
            continue
        r = F(a, b)
        ratios.setdefault(r, []).append((a, b))
products = {}
for i, a in enumerate(vals):
    for j in range(i, len(vals)):
        b = vals[j]
        products.setdefault(F(a * b), []).append((a, b))
diffs = {}
for i, a in enumerate(vals):
    for j in range(i + 1, len(vals)):
        b = vals[j]
        diffs.setdefault(F(abs(a - b)), []).append((a, b))

hit_ratios = sorted(ratios.get(TARGET, []))
hit_products = sorted(products.get(TARGET, []))
hit_diffs = sorted(diffs.get(TARGET, []))
pool_size = len(vals) * (len(vals) - 1) + len(vals) * (len(vals) + 1) // 2 + len(vals) * (len(vals) - 1) // 2
n_hits = len(hit_ratios) + len(hit_products) + len(hit_diffs)

print("\n[E3] 候選池（𝒮 由 data/01 機算不變量生成）")
print("  |𝒮| =", len(vals), " pool =", pool_size,
      " hits(88/21) =", n_hits, f"（ratio {len(hit_ratios)} / product {len(hit_products)} / diff {len(hit_diffs)}）")
for a, b in hit_ratios:
    na, nb = uniq[a], uniq[b]
    print(f"    ratio {a}/{b} = 88/21   [{','.join(na)}] / [{','.join(nb)}]")
for a, b in hit_products:
    print(f"    product {a}×{b} = 88/21")
for a, b in hit_diffs:
    print(f"    diff {a}−{b} = 88/21")

# 對照：其他簡單有理數在池中嘅命中密度（context）
ctrl = {}
for c in [F(4), F(3), F(2), F(44, 21), F(90, 21)]:
    ctrl[str(c)] = len(ratios.get(c, []))

chk("E3", n_hits >= 1,
    f"命中 {n_hits} 條（全部屬同一恆等式族）；密度 = {n_hits}/{pool_size} = {n_hits/pool_size:.3e}")

# ---------------------------------------------------------------- E4 判別力
sc = json.loads(P11_SCAL.read_text(encoding="utf-8"))["scaling"]
obs, err = sc["dbdl_weighted"], sc["err"]
cands = {
    "88/21 = 4N_d/(N_d−μ²)": float(F(88, 21)),
    "4  (4N_d/N_d，無截斷)": 4.0,
    "3N_d/(N_d−μ²)": float(3 * N_d / (N_d - mu2)),
    "88/(N_d−μ²) = 2.0952": float(88 / (N_d - mu2)),
    "2  (B/2)": 2.0,
}
print("\n[E4] 對觀測 dβ/dℓ = %.4f ± %.4f（P11 data/13_scaling_law.json）" % (obs, err))
sig = {}
for k, v in cands.items():
    s = (obs - v) / err
    sig[k] = {"value": v, "sigma": s}
    print(f"    {k:28s} = {v:.6f}   σ = {s:+.3f}")

within1 = [k for k, v in sig.items() if abs(v["sigma"]) <= 1.0]
disc = {"obs": obs, "err": err, "candidates": sig, "within_1sigma": within1,
        "discrimination_insufficient": ("88/21 = 4N_d/(N_d−μ²)" in within1) and ("4  (4N_d/N_d，無截斷)" in within1)}
chk("E4", abs(sig["88/21 = 4N_d/(N_d−μ²)"]["sigma"]) <= 1.0,
    f"88/21 σ = {sig['88/21 = 4N_d/(N_d−μ²)']['sigma']:+.3f}（≤1σ）；判別力不足旗 = {disc['discrimination_insufficient']}")

# ---------------------------------------------------------------- E5 界線旗
e5 = {"spectral_algebra_closed": all_eq and (I == 88),
      "dynamics_closed": False,
      "note": "E1–E3 只證譜不變量之比 = 88/21；『為何 dβ/dℓ 等於模態比』（step operator 動力學）未推"}
chk("E5", e5["spectral_algebra_closed"] and not e5["dynamics_closed"],
    "界線：譜／代數層 = 閉合；動力學層 = 🔴 未推（不互相升級）")

res = {
    "n_checks": len(CHECKS),
    "n_pass": int(sum(c["ok"] for c in CHECKS)),
    "checks": CHECKS,
    "chain": {k: str(v) for k, v in chain.items()},
    "RG_invariant": {"pairs": int(pairs), "target": str(TARGET), "product": str(I)},
    "pool": {"S": pool_src, "|S|": len(vals), "pool_size": pool_size,
             "n_hits": n_hits, "hit_ratios": [[a, b] for a, b in hit_ratios],
             "hit_products": [[a, b] for a, b in hit_products],
             "hit_diffs": [[a, b] for a, b in hit_diffs],
             "density": n_hits / pool_size, "control_counts": ctrl},
    "discrimination": disc,
    "boundary": e5,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (res["n_pass"], res["n_checks"]))
print("data:", OUT)
raise SystemExit(0 if res["n_pass"] == res["n_checks"] else 1)
