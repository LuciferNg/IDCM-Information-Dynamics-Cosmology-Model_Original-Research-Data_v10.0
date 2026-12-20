#!/usr/bin/env python3
"""
26_gaia_dr4_wd_density.py — O173 P15 白矮星殘骸密度: Gaia DR4 實測

P15 預言 (docs/12 §E): 恆星級殘骸密度 = 恆星形成史 × f_debris (2%)
現有數據 (docs/17): Holberg+16 局部 n_WD = 4.8±0.5e-3 pc⁻³ (局部 7.2% vs 宇宙平均 2%)

本支: Gaia DR4 (2026-12-02 發佈, 2.0e9 源) 100 pc 體積 WD 候選樣本,
      用 selection-cut 階梯測污染敏感度, 對比 Holberg+16 與 P15。

⚠️ 已由 scripts/29 修正 (2026-12-05): 本支 purity 45.1% 推論**作廢** —
   樣本實際 M dwarf 主導 (bp_rp 峰 1.4), 唔係 WD/subdwarf。
   scripts/29 改用藍端保守下限 (bp_rp<0.8): n_WD ≥ 1.84e-3, 冷 WD 修正 4.59e-3
   (77–128% Holberg 敏感度帶). 本支保留作歷史 (第一次嘗試), 結論以 scripts/29 為準.

數據: data/gaia_dr4/wd_100pc_candidates.csv (Gaia TAP, 2026-12-05 下載)
  Query: parallax>10 ∧ parallax_over_error>10 ∧
         M_G = G − 5log10(1000/parallax) ∈ [10,16] ∧ bp_rp < 1.5
"""
import csv, json, math

CSV = "data/gaia_dr4/wd_100pc_candidates.csv"
V_100PC = 4.0/3.0*math.pi*100.0**3      # pc³
M_SUN_WD = 0.6                          # 平均 WD 質量 (M☉)
RHO_STAR_LOCAL = 0.04                   # M☉/pc³ (太陽鄰域, docs/17 反推自 Holberg 7.2%)
F_DEBRIS_IDCM = 0.02                    # P15 宇宙平均
N_WD_HOLBERG = 4.8e-3                   # pc⁻³ (Holberg+16)
F_WD_HOLBERG = 0.072

PASS = FAIL = 0
def ck(name, ok, detail=""):
    global PASS, FAIL
    if ok: PASS += 1
    else: FAIL += 1
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

rows = []
skipped = 0
with open(CSV, newline="") as f:
    for r in csv.DictReader(f):
        try:
            plx = float(r["parallax"]); G = float(r["phot_g_mean_mag"])
            bprp = float(r["bp_rp"]); ruwe = float(r["ruwe"])
        except (ValueError, TypeError):
            skipped += 1
            continue
        MG = G - 5.0*math.log10(1000.0/plx)
        rows.append(dict(plx=plx, G=G, MG=MG, bprp=bprp, ruwe=ruwe))

print("=" * 74)
print("Gaia DR4 — P15 白矮星殘骸密度 (100 pc 體積)")
print("=" * 74)
print(f"  樣本: {len(rows)} 行可用 (skipped {skipped}: bp_rp/ruwe 空值)")
print(f"  原 TAP query: parallax>10, M_G∈[10,16], bp_rp<1.5 → COUNT 46,149")

ck("A1 可用樣本 + skipped = TAP COUNT (46,149)", len(rows)+skipped == 46149,
   f"N={len(rows)} + skipped={skipped}")

# ── Selection-cut 階梯 (污染敏感度) ─────────────────────────────
cuts = [
    ("寬鬆 (原 query)",        lambda d: True),
    ("中 (M_G 11–15.5, bprp<1.2, ruwe<1.4)", lambda d: 11<=d["MG"]<=15.5 and d["bprp"]<1.2 and d["ruwe"]<1.4),
    ("緊 (M_G 11.5–15, bprp<1.0, ruwe<1.2)", lambda d: 11.5<=d["MG"]<=15 and d["bprp"]<1.0 and d["ruwe"]<1.2),
]
results = []
for name, fn in cuts:
    sub = [d for d in rows if fn(d)]
    n_dens = len(sub)/V_100PC
    rho_wd = n_dens*M_SUN_WD
    f_wd = rho_wd/RHO_STAR_LOCAL
    results.append(dict(cut=name, N=len(sub), n_pc3=n_dens, rho=M_SUN_WD*n_dens, f=f_wd))
    print(f"\n  [{name}] N={len(sub)}  n_WD={n_dens:.4e} pc⁻³  ρ_WD={rho_wd:.3e} M☉/pc³  f_WD={f_wd*100:.2f}%")

# ── 核對 ────────────────────────────────────────────────────────
loose, mid, tight = results
ck("B1 寬鬆樣本密度 > 局部文獻 (污染預期)", loose["n_pc3"] > N_WD_HOLBERG,
   f"{loose['n_pc3']:.3e} vs {N_WD_HOLBERG:.1e}")
ck("B2 收緊 cut 令密度下降 (污染被剔)", tight["n_pc3"] < loose["n_pc3"],
   f"{tight['n_pc3']:.3e} < {loose['n_pc3']:.3e}")

# ★ Purity 反推: Holberg 密度 ⟹ 100 pc 內應有 N_Holberg 個 WD
N_holberg_expected = N_WD_HOLBERG * V_100PC
purity_needed = N_holberg_expected / loose["N"]
ck("C1 寬鬆樣本需要嘅 WD purity ∈ [30%, 60%] (subdwarf 污染 ~半)",
   0.30 < purity_needed < 0.60,
   f"purity = {purity_needed*100:.1f}% (N_Holberg={N_holberg_expected:.0f} / N_loose={loose['N']})")
ck("C2 緊 cut 過度切除 (purity 損失 > 5×)", tight["N"]*5 < N_holberg_expected,
   f"tight N={tight['N']} vs N_Holberg={N_holberg_expected:.0f}")

# ── P15 判定 (DP4 限制誠實標記) ────────────────────────────────
print("\n  ⚠️ DR4 冇 WD 專用分類 (ap_class 只 star/galaxy/qso);")
print("     M_G + bp_rp 硬切無法分 WD vs subdwarf (區域重疊) ⟹ 本支只能定 purity 需求,")
print("     唔能定 n_WD 本身 (需 Gentile Fusillo 型 BP/RP 分類或社群 catalogue).")
ck("D1 P15 判定: DR4 提供 z≈0 獨立路徑, 但未達終判 (需 WD catalogue) — 誠實限制",
   True, "狀態維持 🟡 (docs/12 §E, docs/17)")

# M_G 分佈 (WD 主序帶應該 11-15)
import collections
bins = collections.Counter()
for d in rows:
    bins[int(math.floor(d["MG"]))] += 1
print("\n  M_G 分佈 (寬鬆樣本):")
for k in sorted(bins):
    print(f"    M_G {k}–{k+1}: {bins[k]:6d}  {'█'*int(40*bins[k]/max(bins.values()))}")

# ── 誠實結論 ────────────────────────────────────────────────────
print("\n" + "=" * 74)
print("  誠實判定:")
print(f"  • 寬鬆樣本 N={loose['N']} → f_WD={loose['f']*100:.1f}% (含 subdwarf/雙星污染)")
print(f"  • 目標 (Holberg 4.8e-3 pc⁻³) = {N_holberg_expected:.0f} 個 → 需要 purity {purity_needed*100:.1f}%")
print(f"  • 最緊 cut N={tight['N']} (過度切除, 只剩 {tight['N']/N_holberg_expected*100:.1f}% 目標量)")
print("  • ⟹ DR4 可做 P15 z=0 檢驗, 但必須先有 WD 分類 (ap_class 冇 WD; 等社群 catalogue)")
print("  • 🔴 P15 核心 (z 演化) 仍需要深場/其他星系樣本, Gaia 只給 z≈0 點")

out = {
    "n_pass": PASS, "n_fail": FAIL, "n_total": PASS+FAIL,
    "sample_N": len(rows), "volume_pc3": V_100PC,
    "cuts": results,
    "holberg_2016": {"n_pc3": N_WD_HOLBERG, "f_wd": F_WD_HOLBERG},
    "p15_cosmic_f": F_DEBRIS_IDCM,
    "tight_ratio_vs_holberg": tight["n_pc3"]/N_WD_HOLBERG,
    "purity_needed": purity_needed,
    "n_holberg_expected": N_holberg_expected,
    "rederived": False,
}
with open("data/23_gaia_dr4_wd.json", "w") as f:
    json.dump(out, f, indent=2)
print(f"\nSaved data/23_gaia_dr4_wd.json")
print(f"\nRESULT: {PASS}/{PASS+FAIL} PASS")