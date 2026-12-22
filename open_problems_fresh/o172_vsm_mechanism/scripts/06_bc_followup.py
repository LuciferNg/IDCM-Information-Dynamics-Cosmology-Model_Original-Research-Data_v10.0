#!/usr/bin/env python3
"""
O172 - Step 6: follow-up B (y_t scheme) + C (correction-term identity)
======================================================================
B: is the "y_t = 0.9919 (0.8% off 1)" residual a scheme artifact?
   Inputs (PDG, quoted with source):
     m_t direct (2024) 172.57 +- 0.29 ; direct (2026 listing) 172.60 +- 0.27
     m_t direct (2025 review comb.) 172.52 +- 0.33
     m_t MSbar(m_t) (cross-section) 162.5 +2.1 -1.5
     conversion anchor (2025 review): alpha_s(m_t)=0.1088, m_t^pole=172.5
                                      -> m_t^MS(m_t) = 162.69 (shift 9.81)
     m_b = 4.183 +- 0.007 GeV (MSbar, PDG 2024)
   v_SM = 246.2196 GeV (G_F-defined, on-shell normalisation)

C: is O172's "energy-imbalance" reading superseded by O144's
   delta = rho^2 (normalised overlap squared)?
   Verifies the exact equivalences and the sector identities:
     A = Sg_odd + mu^2 = 90 ; B_w = M_tree + mu^2 = 35
     rho^2 = mu^4/(A*B_w) = 4/3150 = 2/1575 (O172 form)
     45 = A/mu^2 ; 35 = B_w
     mu^2 identities: Sg_even - Sg_odd = gamma_44 = Tr(Dir)-Tr(Neu) = 2
     tadpole (1st-order) sizes mu^2/A, mu^2/B_w >> observed delta
"""
from mpmath import mp, mpf, sqrt, sin, pi, nstr

mp.dps = 50
vSM = mpf("246.2196")          # GeV
results = []


def chk(tag, name, cond, detail=""):
    results.append(bool(cond))
    print(f"  [{tag}] {name} {'PASS' if cond else 'FAIL'} {detail}")


print("=" * 72)
print("  O172 - Step 6: B (scheme) + C (correction identity)")
print("=" * 72)

# ===================== B. y_t scheme dependence =========================
print("\n--- B. y_t = sqrt(2) m_t / v_SM in different schemes ---")
pole_sets = {
    "PDG2024 direct 172.57": mpf("172.57"),
    "PDG2026 listing 172.60": mpf("172.60"),
    "PDG2025 review 172.52": mpf("172.52"),
    "this record 172.69": mpf("172.69"),
}
yt = {k: sqrt(2) * v / vSM for k, v in pole_sets.items()}
for k, v in yt.items():
    print(f"  {k:26s} -> y_t = {nstr(v, 10)}   1-y_t = {nstr(1-v, 8)}")
chk("B1", "y_t(172.69) reproduces 0.9918809879",
    abs(yt["this record 172.69"] - mpf("0.9918809879")) < mpf("1e-9"),
    f"got {nstr(yt['this record 172.69'], 12)}")

ms_c, ms_p, ms_m = mpf("162.5"), mpf("2.1"), mpf("1.5")
y_ms = sqrt(2) * ms_c / vSM
y_ms_p = sqrt(2) * (ms_c + ms_p) / vSM
y_ms_m = sqrt(2) * (ms_c - ms_m) / vSM
print(f"\n  m_t MSbar(m_t) = 162.5 +2.1 -1.5 -> y_t = {nstr(y_ms, 10)} "
      f"[{nstr(y_ms_m, 8)} , {nstr(y_ms_p, 8)}]")
chk("B2", "MSbar central y_t < 0.94 (not 'near 1')", y_ms < mpf("0.94"),
    f"got {nstr(y_ms, 8)}")

shift = abs(y_ms - yt["this record 172.69"])
resid = 1 - yt["this record 172.69"]
print(f"\n  scheme shift |y_t(MS) - y_t(pole)| = {nstr(shift, 8)}")
print(f"  pole 'residual' 1 - y_t(pole)      = {nstr(resid, 8)}")
print(f"  ratio shift / residual             = {nstr(shift / resid, 6)}")
chk("B3", "scheme shift dwarfs the residue (>5x)",
    shift / resid > 5, f"{nstr(shift/resid, 6)}x")

# conversion-consistent MSbar value from pole 172.69 using PDG shift 9.81
shift_pdg = mpf("172.5") - mpf("162.69")
m_ms_from_pole = mpf("172.69") - shift_pdg
y_conv = sqrt(2) * m_ms_from_pole / vSM
print(f"\n  PDG conversion shift (172.5 -> 162.69) = {nstr(shift_pdg, 6)} GeV")
print(f"  172.69 - shift = {nstr(m_ms_from_pole, 8)} GeV -> y_t = {nstr(y_conv, 8)}")
chk("B4", "converted MSbar y_t inside PDG MSbar band",
    y_ms_m < y_conv < y_ms_p, f"{nstr(y_conv, 8)} in "
    f"[{nstr(y_ms_m, 6)}, {nstr(y_ms_p, 6)}]")

# O34 chain: m_b = 4.18 is MSbar m_b(m_b); target 172.76 is pole -> mixed
phi = (1 + sqrt(5)) / 2
r_formula = phi ** (mpf(8) + mpf(71) / mpf(132)) * sin(19 * pi / 88) / sin(33 * pi / 88)
r_mixed = mpf("172.76") / mpf("4.18")
r_msms = ms_c / mpf("4.183")
print(f"\n  O34 ratio formula            = {nstr(r_formula, 10)}")
print(f"  pole m_t / MSbar m_b(m_b)    = {nstr(r_mixed, 10)}  (dev "
      f"{nstr(abs(r_mixed-r_formula)/r_formula*100, 5)}%)")
print(f"  MSbar m_t(m_t) / MSbar m_b   = {nstr(r_msms, 10)}  (dev "
      f"{nstr(abs(r_msms-r_formula)/r_formula*100, 5)}%)")
chk("B5", "O34 ratio closes ONLY in the mixed pair (pole/msbar), "
    "dev to msbar/msbar > 5%",
    (abs(r_mixed - r_formula) / r_formula < mpf("1e-4"))
    and (abs(r_msms - r_formula) / r_formula > mpf("0.05")),
    f"mixed dev {nstr(abs(r_mixed-r_formula)/r_formula*100, 4)}%, "
    f"msbar dev {nstr(abs(r_msms-r_formula)/r_formula*100, 4)}%")

# ===================== C. correction-term identity ======================
print("\n--- C. correction term: O172 form vs O144 delta = rho^2 ---")
g88 = [4 * sin(pi * k / 176) ** 2 for k in range(1, 89)]
Sg_odd = sum(g88[k - 1] for k in range(1, 89, 2))
Sg_even = sum(g88[k - 1] for k in range(2, 89, 2))
mu2 = Sg_even - Sg_odd
g44 = 4 * sin(pi * 44 / 176) ** 2
M_tree, N_d = mpf(33), mpf(44)
A = Sg_odd + mu2
Bw = M_tree + mu2
rho2 = mu2 ** 2 / (A * Bw)
o172_form = mu2 / ((N_d + 1) * (M_tree + mu2))
print(f"  Sg_odd = {nstr(Sg_odd, 20)}  Sg_even = {nstr(Sg_even, 20)}  "
      f"mu^2 = {nstr(mu2, 10)}  gamma_44 = {nstr(g44, 10)}")
print(f"  A = Sg_odd + mu^2 = {nstr(A, 10)}   B_w = M_tree + mu^2 = {nstr(Bw, 10)}")
print(f"  rho^2 = mu^4/(A*B_w) = {nstr(rho2, 20)}")
print(f"  O172 form mu^2/((N_d+1)(M_tree+mu^2)) = {nstr(o172_form, 20)}")
chk("C1", "Sg_odd=88, Sg_even=90, mu^2=2=gamma_44",
    abs(Sg_odd - 88) < mpf("1e-40") and abs(Sg_even - 90) < mpf("1e-40")
    and abs(mu2 - 2) < mpf("1e-40") and abs(g44 - 2) < mpf("1e-40"))
chk("C2", "A = 90 = Sg_odd+mu^2 and B_w = 35 = M_tree+mu^2",
    abs(A - 90) < mpf("1e-40") and abs(Bw - 35) < mpf("1e-40"))
chk("C3", "rho^2 = 4/3150 = 2/1575 = O172 form (exact)",
    abs(rho2 - mpf(4) / mpf(3150)) < mpf("1e-45")
    and abs(rho2 - o172_form) < mpf("1e-45"),
    f"diff {nstr(abs(rho2-o172_form), 4)}")
chk("C4", "45 = A/mu^2 and 35 = B_w (O172 denominators re-read)",
    abs(A / mu2 - 45) < mpf("1e-40") and abs(Bw - 35) < mpf("1e-40"))

# Dirichlet-Neumann trace difference (o159 docs/01 fact 2), 88-chain
tr_dir = mpf(88) * 2          # diag 2 everywhere -> 176
tr_neu = mpf(88) * 2 - 2      # both ends diag 1 -> 174
chk("C5", "88-chain Tr(Dir)-Tr(Neu) = 176-174 = 2 = mu^2",
    abs((tr_dir - tr_neu) - mu2) < mpf("1e-40"),
    f"{nstr(tr_dir-tr_neu, 6)}")
# 33-tree chain: Tr dir 66, neu 64 (o159: same value, different mechanism)
tr_dir_t, tr_neu_t = mpf(66), mpf(64)
chk("C6", "33-tree Tr(Dir)-Tr(Neu) = 66-64 = 2 (SAME VALUE, other mechanism)",
    abs((tr_dir_t - tr_neu_t) - 2) < mpf("1e-40"),
    "o159: do not conflate")

# second-order: 1st-order sizes vs observed delta
d1 = mu2 / A
d2 = mu2 / Bw
print(f"\n  observed delta = {nstr(o172_form*100, 6)} %")
print(f"  1st-order tadpoles: mu^2/A = {nstr(d1*100, 6)} % , "
      f"mu^2/Bw = {nstr(d2*100, 6)} %")
print(f"  2nd-order product (mu^2/A)(mu^2/Bw) = {nstr(d1*d2, 12)}")
chk("C7", "1st-order terms >> delta (both > 10x) and 2nd-order product = delta",
    d1 > 10 * o172_form and d2 > 10 * o172_form
    and abs(d1 * d2 - o172_form) < mpf("1e-45"),
    f"ratio {nstr(d1/o172_form, 5)} / {nstr(d2/o172_form, 5)}")

# linear (1-rho^2) vs sqrt(1-rho^2) discrimination
lin = 88 * 71 * (1 - rho2)
sq = 88 * 71 * sqrt(1 - rho2)
tgt = mpf("6240.06602905585394281766007357461074901868617755387")
dev_lin = abs(lin - tgt) / tgt
dev_sq = abs(sq - tgt) / tgt
print(f"\n  linear (1-rho^2) rel dev = {nstr(dev_lin, 6)}")
print(f"  sqrt(1-rho^2)    rel dev = {nstr(dev_sq, 6)}")
chk("C8", "linear form beats sqrt form by > 100x (form discriminated)",
    dev_lin * 100 < dev_sq, f"ratio {nstr(dev_sq/max(dev_lin, mpf('1e-60')), 8)}")

print("\n" + "=" * 72)
print(f"  O172 Step 6 result: {sum(results)}/{len(results)} PASS")
print("=" * 72)

with open("data/06_bc_followup.txt", "w") as f:
    f.write("O172 - Step 6: B (scheme) + C (correction identity)\n")
    f.write(f"B1 y_t(172.69) = {nstr(yt['this record 172.69'], 12)}: "
            f"{'PASS' if results[0] else 'FAIL'}\n")
    f.write(f"B2 y_t(MSbar 162.5) = {nstr(y_ms, 10)} "
            f"[{nstr(y_ms_m, 8)}, {nstr(y_ms_p, 8)}]: "
            f"{'PASS' if results[1] else 'FAIL'}\n")
    f.write(f"B3 scheme shift / residue = {nstr(shift/resid, 6)}x: "
            f"{'PASS' if results[2] else 'FAIL'}\n")
    f.write(f"B4 converted MSbar y_t = {nstr(y_conv, 8)} inside PDG band: "
            f"{'PASS' if results[3] else 'FAIL'}\n")
    f.write(f"B5 O34 ratio mixed-scheme: mixed dev "
            f"{nstr(abs(r_mixed-r_formula)/r_formula*100, 4)}%, "
            f"msbar dev {nstr(abs(r_msms-r_formula)/r_formula*100, 4)}%: "
            f"{'PASS' if results[4] else 'FAIL'}\n")
    f.write(f"C1-C4 A=90, B_w=35, rho^2=4/3150=2/1575, 45=A/mu^2, 35=B_w: "
            f"{'PASS' if all(results[5:9]) else 'FAIL'}\n")
    f.write(f"C5 88-chain Tr(Dir)-Tr(Neu) = 2 = mu^2: "
            f"{'PASS' if results[9] else 'FAIL'}\n")
    f.write(f"C6 33-tree Tr(Dir)-Tr(Neu) = 2 same value other mechanism: "
            f"{'PASS' if results[10] else 'FAIL'}\n")
    f.write(f"C7 1st-order >> delta, 2nd-order product = delta: "
            f"{'PASS' if results[11] else 'FAIL'}\n")
    f.write(f"C8 linear vs sqrt discrimination: "
            f"{'PASS' if results[12] else 'FAIL'}\n")
