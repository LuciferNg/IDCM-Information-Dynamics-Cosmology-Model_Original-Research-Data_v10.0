#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
O120 scripts/04 — u/d 扇區：由公理層重新推導 (2026-10-27)

====================================================================
§0 預註冊（寫定於任何計算之前；禁止事後改假設或改判準）
====================================================================
輸入僅限：
  (a) x²+x−1=0 / φ 公理層
  (b) 88-site K_chain 譜：γ_n = 4sin²(nπ/88)，n=1..44
  (c) M₀ = 27.900915 MeV（O34/O38 標度錨）
  (d) O209 閾值定理：合法模式 ⟺ n < l_first(parity)，l_first(even)=6, l_first(odd)=15
  (e) O234 凍結觀測層（FLAG 2024，2026-10-06 凍結）——只作比對，不作輸入
  (f) O145：C_f(gen1) = Σv₂(G8)/|G8| = 18/5 = 3.6（獨立推導，非由夸克質量擬合）

假設（逐條可證偽）：
  H1 雙重態共用投影：同一世代 iso-doublet 除 T₃ 外量子數全同 ⟹ 共用 C_f
     ⟹ m_hi/m_lo = γ_{n_hi}/γ_{n_lo}（零參數）
  H2 合法性：模式集由 (d) + 費米子反週期條件 {v₂(n)≤2, ∃L: nL≡44 mod 88} 決定
  H3 絕對標度：C_f(gen1) = 18/5（(f)）
  H4 飽和性：若 C_f 逐粒子自由，m = M₀γ_nC_f 形式 dof = 0 ⟹ 零預言力

判準（事前定）：
  |z| ≤ 2 → 通過；2 < |z| ≤ 5 → 張力；|z| > 5 → 否證
  z 一律在 ln 空間：z = ln(pred/obs)/σ_ln

====================================================================
"""

import sys
import itertools
from fractions import Fraction
import mpmath
from mpmath import mp, mpf, sin, pi, log, sqrt, nstr

mp.dps = 60
PY = sys.version.split()[0]

CHK = []          # (label, passed, detail)


def chk(label, passed, detail=""):
    CHK.append((label, bool(passed), detail))
    print(("  ✅ " if passed else "  ❌ ") + label + (("  | " + detail) if detail else ""))


def hdr(s):
    print("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


# ====================================================================
# §A  K_chain 譜（第一性原理，零外部輸入）
# ====================================================================
hdr("§A  K_chain 譜：γ_n = 4sin²(nπ/88)")

ND = 88            # 鏈長（世界側）
NDH = 44           # 半鏈 = N_d
M0 = mpf('27.900915')


def gam(n):
    """K_chain 特徵值；n 可為整數（半整數亦定義，用於對偶檢查）"""
    return 4 * sin(pi * n / ND) ** 2


g = {n: gam(n) for n in range(1, 45)}

print("  n: γ_n（前 13 個）")
for n in [1, 2, 3, 4, 5, 7, 9, 11, 13]:
    print(f"   {n:2d}: {nstr(g[n], 18)}   M₀γ = {nstr(M0*g[n], 14)} MeV")

# --- 譜恆等式（若呢啲唔過，之後全部無意義）---
s_all = sum(g[n] for n in range(1, NDH + 1))
chk("Σγ_n (n=1..44) = 90 = Σγ（O212）", abs(s_all - 90) < mpf('1e-40'),
    "Σ = " + nstr(s_all, 25))

comp_ok = all(abs(g[n] + gam(NDH - n) - 4) < mpf('1e-40') for n in range(1, NDH))
chk("對偶：γ_n + γ_{44−n} = 4（∀n=1..43）", comp_ok, "max|err| < 1e-40")

chk("γ_44 = 4（Nyquist）", abs(g[44] - 4) < mpf('1e-45'), nstr(g[44], 25))
chk("γ_1 = 4sin²(π/88)（基模）", abs(g[1] - 4 * sin(pi / 88) ** 2) < mpf('1e-50'))

# ====================================================================
# §B  合法模式集（O209 閾值定理 + 費米子反週期）
# ====================================================================
hdr("§B  合法模式集：結構推導，非擬合")

L_FIRST = {'even': 6, 'odd': 15}     # O209 docs/09 閾值定理


def legal_modes():
    out = []
    for n in range(1, NDH + 1):
        par = 'even' if n % 2 == 0 else 'odd'
        if n < L_FIRST[par]:
            out.append(n)
    return out


def v2(x):
    k = 0
    while x % 2 == 0:
        x //= 2
        k += 1
    return k


def antiperiodic(n):
    """費米子條件：v₂(n) ≤ 2 且 ∃L: nL ≡ 44 (mod 88)"""
    if v2(n) > 2:
        return False
    return any((n * L) % ND == NDH for L in range(1, ND))


LEGAL = legal_modes()
print("  閾值定理：n < l_first(parity(n))，l_first(even)=6, l_first(odd)=15")
print("  合法集 =", LEGAL, "  |集| =", len(LEGAL))
chk("合法集 = {1,2,3,4,5,7,9,11,13}（A₅ 集，O136）",
    LEGAL == [1, 2, 3, 4, 5, 7, 9, 11, 13])

v2tab = ", ".join(f"{n}:v₂={v2(n)}" for n in LEGAL)
ap = [n for n in LEGAL if antiperiodic(n)]
chk("合法集全部通過費米子反週期條件", ap == LEGAL, "v₂≤2 且 nL≡44 有解 | " + v2tab)

# 每個模式的反週期見證 L
wit = {}
for n in LEGAL:
    wit[n] = min(L for L in range(1, ND) if (n * L) % ND == NDH)
print("  反週期見證 L(n)：", ", ".join(f"n={n}→L={wit[n]}" for n in LEGAL))

# ====================================================================
# §C  凍結觀測層（O234，FLAG 2024）—— 只作比對
# ====================================================================
hdr("§C  凍結觀測層 O234（FLAG 2024，2026-10-06 凍結）")

m_ud_obs, sig_ud = mpf('3.427'), mpf('0.051')      # FLAG Nf=2+1+1
m_s_obs, sig_s = mpf('93.46'), mpf('0.58')
r_ud_obs, sig_r = mpf('0.465'), mpf('0.024')       # m_u/m_d

# 由 (m_ud, r) 推個別質量
m_u_obs = m_ud_obs * 2 * r_ud_obs / (1 + r_ud_obs)
m_d_obs = m_ud_obs * 2 / (1 + r_ud_obs)
# ln 空間誤差傳播
sln_ud = sig_ud / m_ud_obs
sln_r = sig_r / r_ud_obs
sln_u = sqrt(sln_ud ** 2 + (sig_r / (r_ud_obs * (1 + r_ud_obs))) ** 2)
sln_d = sqrt(sln_ud ** 2 + (sig_r / (1 + r_ud_obs)) ** 2)

print(f"  m_ud = {nstr(m_ud_obs,8)} ± {nstr(sig_ud,4)} MeV   (σ_ln = {nstr(sln_ud*100,5)}%)")
print(f"  m_u/m_d = {nstr(r_ud_obs,6)} ± {nstr(sig_r,4)}   (σ_ln = {nstr(sln_r*100,5)}%)")
print(f"  ⟹ m_u = {nstr(m_u_obs,8)} ± {nstr(m_u_obs*sln_u,5)} MeV  (σ_ln = {nstr(sln_u*100,5)}%)")
print(f"  ⟹ m_d = {nstr(m_d_obs,8)} ± {nstr(m_d_obs*sln_d,5)} MeV  (σ_ln = {nstr(sln_d*100,5)}%)")
print(f"  m_d/m_u（推導值）= {nstr(1/r_ud_obs,10)}")

m_e_obs = mpf('0.51099895')          # CODATA pole
m_e_sig = mpf('1.5e-7')

# 重夸克（同 scheme）
mc_ms_obs, sig_mcms = mpf('11.85'), mpf('0.16')     # FLAG tabulated
mb_mc_obs, sig_mbmc = mpf('4.586'), mpf('0.012')    # HPQCD21 @3GeV
mt_pole, sig_mt = mpf('172570'), mpf('290')         # MeV, freeze v2
m_b_freeze = m_s_obs * mpf('11.652') * mb_mc_obs    # O209 freeze v2 構造
sig_b_freeze = m_b_freeze * sqrt((sig_s/m_s_obs)**2 + (mpf('0.065')/mpf('11.652'))**2 + (sig_mbmc/mb_mc_obs)**2)
print(f"  m_b（freeze v2）= {nstr(m_b_freeze,8)} ± {nstr(sig_b_freeze,5)} MeV")
print(f"  m_t/m_b = {nstr(mt_pole/m_b_freeze,8)} ± {nstr(mt_pole/m_b_freeze*sqrt((sig_mt/mt_pole)**2+(sig_b_freeze/m_b_freeze)**2),6)}")

# ====================================================================
# §D  H4 飽和性：m = M₀γ_nC_f 嘅自由度賬
# ====================================================================
hdr("§D  H4 飽和性：γ_n × C_f 形式嘅自由度審計")

N_FERM = 9
print(f"  觀測數據維度（9 個費米子質量）= {N_FERM}")
print(f"  模型連續自由度（每粒子一個 C_f）= {N_FERM}")
print(f"  ⟹ 殘餘 dof = {N_FERM - N_FERM}")

# 逐粒子 required C_f —— 任何模式指派都精確可達
assign_ref = {1: 'e', 2: 'u', 3: 'd', 4: 's', 5: 'mu', 7: 'c', 9: 'tau', 11: 'b', 13: 't'}
m_obs = {1: m_e_obs, 2: m_u_obs, 3: m_d_obs, 4: m_s_obs, 5: mpf('105.6583755'),
         7: m_s_obs * mc_ms_obs, 9: mpf('1776.86'), 11: m_b_freeze, 13: mt_pole}
print("\n  逐粒子 required C_f = m/(M₀γ_n)（A₅ γ升序指派，作參考指派）")
Creq = {}
for n, name in assign_ref.items():
    Creq[name] = m_obs[n] / (M0 * g[n])
    print(f"   {name:4s} n={n:2d}  γ={nstr(g[n],10)}  C_req = {nstr(Creq[name],10)}")

n_assign = 1
for k in range(2, 10):
    n_assign *= k
chk("形式 m = M₀γ_nC_f 對 9 質量嘅精確解數 = 9!（任何指派都精確可解）",
    n_assign == 362880, f"9! = {n_assign}")

chk("C_f 9 值互不相同（冇任何 C 共用結構）",
    len(set(nstr(v, 20) for v in Creq.values())) == 9,
    "C_req ∈ {" + ", ".join(nstr(v, 6) for v in Creq.values()) + "}")

# --- §D2：合法模式上嘅 C_f 池審計 ---
print("\n  §D2  C_f 池（O120/O143 舊池）在合法模式集上嘅命中率")
POOL = [mpf('3.6'), mpf('13'), mpf('15.5'), mpf('33'), mpf('37'), mpf('44')]
print("   池 P = {" + ", ".join(nstr(p, 4) for p in POOL) + "}")
hits = 0
for name in ['e', 'u', 'd', 's', 'mu', 'c', 'tau', 'b', 't']:
    c = Creq[name]
    rel = [(abs(c / p - 1), p) for p in POOL]
    rel.sort()
    ok = rel[0][0] < mpf('0.01')
    hits += 1 if ok else 0
    print(f"   {name:4s} C_req = {nstr(c,10):>12}  最近池值 {nstr(rel[0][1],5):>6}  "
          f"偏差 {nstr(rel[0][0]*100,7):>9}%  {'✅' if ok else '❌'}")

import random
random.seed(20261027)
lo_c, hi_c = min(Creq.values()), max(Creq.values())
N_MC, TRIALS, ge = 9, 100000, 0
for _ in range(TRIALS):
    k = 0
    for _i in range(N_MC):
        c = lo_c * (hi_c / lo_c) ** mpf(random.random())
        if min(abs(c / p - 1) for p in POOL) < mpf('0.01'):
            k += 1
    if k >= hits:
        ge += 1
p_mc = mpf(ge) / TRIALS
print(f"   命中 {hits}/9；MC null（log-uniform，同範圍，10⁵ 次）P(K ≥ {hits}) = {nstr(p_mc,5)}")
chk("C_f 池在合法模式上有結構（命中 ≥ 3/9）", hits >= 3,
    f"命中 {hits}/9，MC P = {nstr(p_mc,4)} ⟹ " +
    ("有結構" if hits >= 3 else "與隨機不可分（池 = 後驗產物）"))

# ====================================================================
# §E  H1 雙重態共用投影：三個世代嘅判別測試
# ====================================================================
hdr("§E  H1 雙重態共用投影：m_hi/m_lo = γ_{n_hi}/γ_{n_lo}")


def z_ln(pred, obs, sln):
    return log(pred / obs) / sln


# 三個 doublet 目標比（凍結層，同 scheme）；誤差按比值方向正確傳播
R_ud = 1 / r_ud_obs
sig_R_ud = R_ud * (sig_r / r_ud_obs)      # ← 0.111，非 0.024
R_cs = mc_ms_obs
sig_R_cs = sig_mcms
R_tb = mt_pole / m_b_freeze
sig_R_tb = R_tb * sqrt((sig_mt / mt_pole) ** 2 + (sig_b_freeze / m_b_freeze) ** 2)

DOUBLETS = [
    ("u/d", R_ud, sig_R_ud, m_u_obs, m_d_obs),
    ("c/s", R_cs, sig_R_cs, m_s_obs * mc_ms_obs, m_s_obs),
    ("t/b", R_tb, sig_R_tb, m_b_freeze, mt_pole),
]


def scan_pairs(R, sigR):
    rows = []
    for lo, hi in itertools.combinations(LEGAL, 2):
        r = g[hi] / g[lo]
        rows.append((lo, hi, r, z_ln(r, R, sigR / R)))
    rows.sort(key=lambda t: abs(t[3]))
    return rows


summary = {}
for label, R, sigR, m_lo, m_hi in DOUBLETS:
    rows = scan_pairs(R, sigR)
    lo, hi, r, z = rows[0]
    w2 = [x for x in rows if abs(x[3]) <= 2]
    print(f"\n  ({label})  目標 m_hi/m_lo = {nstr(R,10)} ± {nstr(sigR,6)}  "
          f"(σ/μ = {nstr(sigR/R*100,5)}%)")
    print(f"       最佳：n_lo={lo}, n_hi={hi}  γ比 = {nstr(r,12)}  z = {nstr(z,6)}")
    print(f"       2σ 內候選 = {len(w2)}：" +
          ("; ".join(f"({a},{b}) r={nstr(rr,10)} z={nstr(zz,5)}" for a, b, rr, zz in w2) or "（無）"))
    for a, b, rr, zz in w2:      # 標度仲裁：required C 係咪落喺 gen-1 結構標度附近
        c_lo = m_lo / (M0 * g[a])
        c_hi = m_hi / (M0 * g[b])
        print(f"           候選 ({a},{b})：C_req(light) = {nstr(c_lo,8)}，"
              f"C_req(heavy) = {nstr(c_hi,8)}  ← C₁=3.6 偏差 "
              f"{nstr((c_lo/mpf('3.6')-1)*100,5)}%/{nstr((c_hi/mpf('3.6')-1)*100,5)}%")
    summary[label] = (lo, hi, r, z, len(w2))
    chk(f"{label}：最佳合法對 |z| ≤ 2", abs(z) <= 2, f"z = {nstr(z,5)}")

chk("u/d：最佳對 = (2,3) 且 u→2, d→3", (summary['u/d'][0], summary['u/d'][1]) == (2, 3),
    f"u={summary['u/d'][0]}, d={summary['u/d'][1]}")
chk("u/d：比值唯一決定指派（2σ 內僅一對）", summary['u/d'][4] == 1,
    f"2σ 內 {summary['u/d'][4]} 對 ⟹ " +
    ("唯一" if summary['u/d'][4] == 1 else "look-elsewhere（唯一性唔成立）"))

# --- 全局互斥指派窮舉：6 個夸克 → 6 個相異合法模式 ---
print("\n  (E4) 全局互斥指派窮舉（9P6 = 60480；三個 doublet 同時 |z| ≤ 2）")
n_perm = 0
sols = []
for perm in itertools.permutations(LEGAL, 6):
    nu, nd, nc, ns_, nt, nb = perm
    z1 = z_ln(g[nd] / g[nu], R_ud, sig_R_ud / R_ud)
    z2 = z_ln(g[nc] / g[ns_], R_cs, sig_R_cs / R_cs)
    z3 = z_ln(g[nt] / g[nb], R_tb, sig_R_tb / R_tb)
    n_perm += 1
    if abs(z1) <= 2 and abs(z2) <= 2 and abs(z3) <= 2:
        sols.append((perm, z1, z2, z3))

print(f"       窮舉 {n_perm} 個指派，同時滿足三個 doublet（|z|≤2）之解 = {len(sols)}")
if sols:
    for perm, z1, z2, z3 in sols[:5]:
        print(f"        (u,d,c,s,t,b) = {perm}  z = ({nstr(z1,5)}, {nstr(z2,5)}, {nstr(z3,5)})")
H1_GENERAL = len(sols) > 0
chk("H1 作為普遍定律（三個 doublet 同時成立，模式互斥）", H1_GENERAL,
    f"解數 = {len(sols)} ⟹ " + ("普遍成立" if H1_GENERAL else "被否證（t/b 無任何合法對）"))

# 若 H1 全滅，報告「最小違反」doublet
worst = max(DOUBLETS, key=lambda t: abs(summary[t[0]][3]))
print(f"       最小違反：{worst[0]} 最佳 z = {nstr(summary[worst[0]][3],6)} "
      f"（模式 ({summary[worst[0]][0]},{summary[worst[0]][1]})）")

# ====================================================================
# §F  H3 絕對標度：C_f(gen1) = 18/5
# ====================================================================
hdr("§F  H3 絕對標度：C_f(gen1) = Σv₂(G8)/|G8| = 18/5 = 3.6（O145）")

G8 = [8, 16, 24, 32, 40]
v2G8 = [v2(a) for a in G8]
C1 = Fraction(sum(v2G8), len(G8))
print(f"  G8 = {G8},  v₂ = {v2G8},  Σv₂/|G8| = {sum(v2G8)}/{len(G8)} = {C1} = {float(C1)}")
chk("C₁ = 18/5 = 3.6（整數運算，非浮點）", C1 == Fraction(18, 5), f"Fraction = {C1}")

C1m = mpf(C1.numerator) / mpf(C1.denominator)

pred_u = M0 * g[2] * C1m
pred_d = M0 * g[3] * C1m
pred_ud = M0 * (g[2] + g[3]) / 2 * C1m
pred_e = M0 * g[1] * C1m

rows = [
    ("e",  pred_e,  m_e_obs,   m_e_sig / m_e_obs),
    ("u",  pred_u,  m_u_obs,   sln_u),
    ("d",  pred_d,  m_d_obs,   sln_d),
    ("m_ud", pred_ud, m_ud_obs, sln_ud),
]
print("\n  零參數預言（C₁ 固定，模式由 §B/§E 決定）：")
for name, pred, obs, sln in rows:
    z = z_ln(pred, obs, sln)
    dev = (pred - obs) / obs * 100
    print(f"   {name:5s} pred = {nstr(pred,10):>16}  obs = {nstr(obs,10):>16}  "
          f"dev = {nstr(dev,6):>8}%  z = {nstr(z,6):>8}")

# χ² 必須喺獨立基 (m_ud, m_u/m_d) 計，唔可以將 u,d,m_ud 三條相關約束直接相加
z_ratio = z_ln(g[2] / g[3], r_ud_obs, sig_r / r_ud_obs)
z_mud = z_ln(pred_ud, m_ud_obs, sln_ud)
chi2 = z_mud ** 2 + z_ratio ** 2
pval = mp.e ** (-chi2 / 2)
print(f"\n  獨立基 (m_ud, m_u/m_d)：z(m_ud) = {nstr(z_mud,6)}，z(m_u/m_d) = {nstr(z_ratio,6)}")
print(f"  χ² = {nstr(chi2,6)}（dof = 2，零自由參數模型）⟹ p = {nstr(pval,6)}")

z_u = z_ln(pred_u, m_u_obs, sln_u)
z_d = z_ln(pred_d, m_d_obs, sln_d)
z_ud = z_ln(pred_ud, m_ud_obs, sln_ud)
chk("u 預言 |z| ≤ 2", abs(z_u) <= 2, f"z = {nstr(z_u,5)}")
chk("d 預言 |z| ≤ 2", abs(z_d) <= 2, f"z = {nstr(z_d,5)}")
chk("m_ud 預言 |z| ≤ 2（最乾淨錨，1.5%）", abs(z_ud) <= 2, f"z = {nstr(z_ud,5)}")
chk("e 預言 dev < 1%", abs((pred_e - m_e_obs) / m_e_obs) < mpf('0.01'),
    f"dev = {nstr((pred_e-m_e_obs)/m_e_obs*100,6)}%")

# ====================================================================
# §F2  通道一致性審計 —— C_f 到底係咪一個結構量？
# ====================================================================
hdr("§F2  通道審計：C_f 嘅定義域（pole / MS̄2GeV / m(m)）")

CHANNEL = [
    ("e",  "pole(CODATA)"),
    ("u",  "MS̄ 2 GeV"),
    ("d",  "MS̄ 2 GeV"),
    ("s",  "MS̄ 2 GeV"),
    ("μ",  "pole"),
    ("c",  "m_c(m_c)"),
    ("τ",  "pole"),
    ("b",  "m_b(m_b)"),
    ("t",  "pole"),
]
print("  逐粒子質量通道：")
for name, ch in CHANNEL:
    print(f"   {name:2s} → {ch}")

R_RGI_MS = mpf('4.768') / mpf('3.427')
print(f"\n  同一 m_ud 兩個通道嘅換算：RGI/MS̄(2GeV) = 4.768/3.427 = {nstr(R_RGI_MS,10)}")

m_ud_rgi, sig_ud_rgi = mpf('4.768'), sqrt(mpf('0.071') ** 2 + mpf('0.046') ** 2)
m_s_rgi, sig_s_rgi = mpf('130.0'), sqrt(mpf('0.8') ** 2 + mpf('1.3') ** 2)
g_ud_avg = (g[2] + g[3]) / 2

C_ud_ms = m_ud_obs / (M0 * g_ud_avg)
C_ud_rgi = m_ud_rgi / (M0 * g_ud_avg)
C_s_ms = m_s_obs / (M0 * g[4])
C_s_rgi = m_s_rgi / (M0 * g[4])
C_e = Creq['e']

print(f"\n  C_f 隨通道改變（同一模式指派）：")
print(f"   m_ud：MS̄2GeV {nstr(m_ud_obs,8)} → C = {nstr(C_ud_ms,8)}"
      f"   |  RGI {nstr(m_ud_rgi,8)} → C = {nstr(C_ud_rgi,8)}"
      f"   |  比值 {nstr(C_ud_rgi/C_ud_ms,8)}")
print(f"   m_s ：MS̄2GeV {nstr(m_s_obs,8)} → C = {nstr(C_s_ms,8)}"
      f"   |  RGI {nstr(m_s_rgi,8)} → C = {nstr(C_s_rgi,8)}"
      f"   |  比值 {nstr(C_s_rgi/C_s_ms,8)}")
print(f"   C_e（pole）= {nstr(C_e,8)}")

z_ch = z_ln(C_ud_rgi, C_e, sig_ud_rgi / m_ud_rgi)
print(f"\n  H3（C_f 跨扇區共用 = 3.6）在通道一致基底（RGI）下：")
print(f"   C_ud(RGI)/C_e = {nstr(C_ud_rgi/C_e,8)}  ⟹ 偏離 {nstr((C_ud_rgi/C_e-1)*100,7)}%，z = {nstr(z_ch,7)}")

chk("C_f 跨通道不變（H3 前提：C_f 係結構量）", abs(z_ch) <= 2,
    f"C_ud(RGI)/C_e = {nstr(C_ud_rgi/C_e,6)}，z = {nstr(z_ch,5)} ⟹ "
    + ("跨通道一致" if abs(z_ch) <= 2 else "C_f 混合通道 ⟹ 唔係單一結構量"))

chk("C_f 池跨通道可復現（同一 C 在 MS̄ 與 RGI 都命中 <1%）",
    abs(C_ud_rgi / C_ud_ms - 1) < mpf('0.01'),
    f"通道比 = {nstr(C_ud_rgi/C_ud_ms,8)} ⟹ 同一 C 不可能同時服務兩個通道")

print("\n  ⟹ 診斷：C_f(f) = m_f^channel/(M₀γ_n) 混合三個通道；")
print("     任何『C_f 結構』（池 / 共用 / 階梯）都同 QCD running 混淆。")
print("     呢個係 O233 生成器 5 線全負嘅候選結構原因（假設，未證）。")

# ====================================================================
# §G  判別力 / 樣本外預言
# ====================================================================
hdr("§G  判別力分析：現時精度夠唔夠裁決？")

# (G1) 若要分開 (2,3) vs (9,13)（兩個 2σ 候選），需要幾精確？
r23 = g[3] / g[2]
r913 = g[13] / g[9]
sep = abs(r23 - r913) / r23
print(f"  (2,3) 預言 m_d/m_u = {nstr(r23,10)}")
print(f"  (9,13) 預言 m_d/m_u = {nstr(r913,10)}")
print(f"  分離度 = {nstr(sep*100,6)}%（需要 σ(m_u/m_d) < {nstr(sep*100/2,5)}% 才 2σ 分開；現時 {nstr(sig_r/r_ud_obs*100,5)}%）")

# (G2) 若要裁決 C₁=3.6 vs 自由 C，需要 m_ud 精度
resid = abs(pred_ud - m_ud_obs) / m_ud_obs
print(f"  m_ud 殘餘 {nstr(resid*100,5)}% ⟹ 需 σ(m_ud)/m_ud < {nstr(resid*100/2,5)}% 才 2σ 裁決；現時 {nstr(sln_ud*100,5)}%")

# (G3) 預言：若 C₁=3.6 正確，未來 m_ud 應向 3.319 移動
print(f"  可證偽預言：m_ud 真值 = {nstr(pred_ud,8)} MeV（C₁=3.6）或 ≠（H3 偽）")

# ====================================================================
# §H  總結
# ====================================================================
hdr("§H  總結")

npass = sum(1 for _, p, _ in CHK if p)
print(f"  python {PY} | mpmath {mpmath.__version__} | dps={mp.dps} | 檢查 {npass}/{len(CHK)} PASS")
fails = [(l, d) for l, p, d in CHK if not p]
if fails:
    print("  FAIL：")
    for l, d in fails:
        print("   -", l, "|", d)

print("""
  ── 結構結論 ──────────────────────────────────────────────
  ✅ 合法模式集由 O209 閾值定理導出（非擬合）：{1,2,3,4,5,7,9,11,13}
  ✅ u/d 零參數比值預言 γ₃/γ₂ = 2.24522 vs 2.15054 ± 0.11099 → z = +0.83（通過）
  ❌ 但 2σ 內有 3 個合法對：(2,3) z=+0.83 / (9,13) z=-1.32 / (5,7) z=-2.00
     ⟹ 比值本身唔唯一決定指派（唯一切割靠 C 標度，唔係譜量）
  ❌ 雙重態共用投影（H1）被 c/s 邊緣、t/b 14.6σ 否證；全局互斥窮舉 0/60480
     ⟹ H1 唔係普遍定律，u/d 嘅 0.83σ 命中失去結構依據
  ❌ C_f 舊池在合法模式上命中 1/9（MC P = 0.124）⟹ 池 = 後驗產物
  ❌ C_f 混合三個質量通道（pole / MS̄2GeV / m(m)）⟹ 唔係單一結構量
     RGI 基底下 C_ud/C_e = 1.4394（z = 20.5）——「3.6 跨扇區共用」係通道偽影
  🔴 絕對標度：C_f 逐粒子自由 ⟹ 9! 精確解 ⟹ 零預言力（H4 成立）
""")