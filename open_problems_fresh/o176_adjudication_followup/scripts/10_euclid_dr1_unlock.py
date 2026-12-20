#!/usr/bin/env python3
"""O176 — Euclid DR1-Foundation unlock audit for blocked items + P13 statistics.

DR1-Foundation facts (ESA 2026-11-12, arxiv:2611.15883):
  - 15,000 strong-lens candidates (all previous catalogues combined: few thousand cand + 1000 confirmed)
  - uniform selection (same telescope, same pipeline) -> population statistics possible
  - 1900 deg2 (14% of final survey), LE1+LE2 (NO LE3, NO weak lensing SHE)
  - 900M galaxies, 60M quasar candidates, 160M spectra
P13 test: exclusion of 1e12+ SMBH with enlarged lens sample.
"""
import math

print("="*72)
print("P13 statistics with DR1-Foundation lens sample")
print("="*72)
N_old_cand = 7000    # O176 docs/01 expectation for DR1
N_new = 15000        # actual DR1-Foundation
print(f"  expected (docs/01): ~{N_old_cand} candidates")
print(f"  actual DR1-Foundation: {N_new} candidates  (factor {N_new/N_old_cand:.2f}x)")

# 95% CL upper bound on fraction f of lenses hosting 1e12+ SMBH (zero detections)
# Poisson: P(0|fN) = exp(-fN) <= 0.05 -> f <= 3/N
for N, lab in [(N_old_cand, "old expectation"), (N_new, "DR1-Foundation")]:
    f95 = 3.0/N
    print(f"  {lab:<16} N={N:>6}: zero-detection 95% CL f(1e12+) < {f95:.2e}")

print()
print("  P13 cap check (unchanged): Abell 1201 3.0e10 = 0.91 x IDCM cap 3.3e10")
print(f"  sample gain: {N_new/N_old_cand:.2f}x -> exclusion power on rare massive hosts")
print("  NOTE: catalogue = CANDIDATES, no lens-model masses published in DR1-Foundation")
print("        -> statistical exclusion improves; per-object BH masses NOT unlocked")

print()
print("="*72)
print("O176 blocked-item unlock audit (DR1-Foundation, 2026-11-12)")
print("="*72)
items = [
    ("P13 statistics", "🟡 PARTIAL", "15k lens candidates (2.1x); no masses yet -> population stats only"),
    ("P1 z<2 / D20", "🟡 PARTIAL", "160M spectra + 60M quasar cand -> low-z AGN samples; LRD-descendant ID still needs JWST depths"),
    ("D16/P14 BHMF z=0", "🟡 PARTIAL", "galaxy stellar-mass function side unlocked (M* denominator); BH mass function still external (SDSS)"),
    ("R2 N(z) geometry", "🟡 PARTIAL", "900M galaxies, N(z) geometry available; event-rate test needs LRD selection"),
    ("D21 R1 M_host=306*M_BH", "🔴 BLOCKED", "needs BH masses + IFU host decomposition (JWST), Euclid has neither"),
    ("D11 LRD vs non-LRD residual", "🔴 BLOCKED", "needs IFU (JWST NIRSpec), Euclid = imaging/slitless"),
    ("D12 assembly-phase alpha", "🔴 BLOCKED", "needs broad-line BH masses at z=2-3; Euclid R~380 insufficient"),
    ("D22 z<3 ratio predictions", "🔴 BLOCKED", "same: BH masses needed"),
    ("P9' AugerPrime >5sigma", "🔴 BLOCKED", "independent of Euclid"),
    ("P15 Gaia DR4", "🔴 BLOCKED", "independent"),
    ("D1 CMB node identity", "🔴 BLOCKED", "independent"),
]
for name, st, note in items:
    print(f"  {name:<28} {st:<12} {note}")

print()
print("="*72)
print("VERDICT")
print("="*72)
print("  UNLOCKED (now derivable):")
print("    - P13 statistical exclusion with 15k uniform-selection lenses (2.1x power)")
print("    - galaxy stellar-mass function / N(z) geometry side (R2, D16 denominator)")
print("  STILL BLOCKED: every item needing BH MASSES (D11/D12/D21/D22) or non-Euclid")
print("    data (P9'/P15/D1). DR1-Foundation has NO LE3 = no value-added BH catalogues.")
print("  -> 'DR1' full release (2027-06, +SHE+LE3) is the real unlock for cosmology products.")
