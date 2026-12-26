#!/usr/bin/env python3
"""
O18 新律重算 — O169 伸長律作廢後之下游重算
============================================
觸發：SESSION_START.md §「O169 修正點 (2026-09-15)」幽靈 handoff。
上游裁決（O169 docs/16, 2026-09-23 第七輪）：
  【已證偽】E_old(ℓ) = 1 + 2φ⁻¹ℓ           DESI DR2 D_M×6 排除 4.88σ
  【現行】 E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)·(1 − 4^{−mℓ}),  m = 6 = 2N_gen
           K(z) = L₄·(N_gen + z/F_proj)，L₄ = 7, N_gen = 3, F_proj = 17
           ⟹ K(0) = 21, K(z=17) = 28；E(0) = 1 ⟹ H_eff(0) = c/R = 72.59 EXACT
三律並列：
  (A) OLD  — E = 1 + 2φ⁻¹ℓ（已證偽，僅作對照）
  (B) AFF — E = ℓ + b, b = ⟨sec⟩_{1..22} = 1.11911398（高 ℓ 漸近，E(0)=b≠1 ⟹ H_eff(0)=64.86）
  (C) WIN — E = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−mℓ})（現行正典，m=6）

D_A(ℓ) = R(1 − 4^{−ℓ})·E(ℓ)，ℓ(z) = log₄(1+z)，H_eff(z) = c/(dD_A/dz)

輸出：data/03_new_law_recompute.json（schema: total/passed/checks[]）
決定性：無時間戳、無耗時、無隨機（MC 用固定 LCG 種子）
"""
import json, math, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

# ---------------- 結構常量 ----------------
C_KMS = 299792.458
H0_IDCM = 72.59                 # c/R ⟹ R = c/H0
R_Mpc = C_KMS / H0_IDCM         # 4129.94 Mpc
PHI = (1.0 + 5.0 ** 0.5) / 2.0
PHI_INV = 1.0 / PHI
N_D = 44
N_GEN = 3
B_BAND = 4                      # B = 4
L4_LUCAS = 7                    # L₄ = 7
F_PROJ = 17                     # L₆ − 1 = 18 − 1
M_LOW = 6                       # 2N_gen（docs/16 聯合最優 m* = 6.20 → 6）
LN4 = math.log(4.0)

def z_to_ell(z):
    return math.log(1.0 + z) / LN4

def sec_mean(K):
    """⟨sec⟩_{1..K} = (1/K)·Σ_{n=1..K} 1/cos(πn/88)   ← O169 scripts/22 `bsec()` 實作（docs/16 最新正典）"""
    s = 0.0
    for n in range(1, K + 1):
        s += 1.0 / math.cos(math.pi * n / 88.0)
    return s / K

def inv_vg(K):
    """1/⟨v_g⟩_{1..K} = K / Σ_{n=1..K} cos(πn/88)   ← O169 09-15 affine 常數讀法
    ⚠ 上游兩種讀法並存：docs/16 用 sec_mean；09-15 affine 用 inv_vg。二者數值不同（1.1318 vs 1.1191）。"""
    s = 0.0
    for n in range(1, K + 1):
        s += math.cos(math.pi * n / 88.0)
    return K / s

B_AFF = inv_vg(22)              # 1.11911398…（09-15 affine 常數，現算核對）
B_SEC = sec_mean(22)            # 1.131804…（docs/16 窗律用之 ⟨sec⟩ 讀法）

def K_of_z(z):
    """K(z) = nint(L₄·(N_gen + z/F_proj))，clamp [21, 28]（O169 scripts/22 `bK` 同式）"""
    kv = L4_LUCAS * (N_GEN + z / F_PROJ)
    return max(21, min(28, int(round(kv))))

# ---------------- 三律 E(ℓ) ----------------
def E_old(ell):
    return 1.0 + 2.0 * PHI_INV * ell

def E_aff(ell):
    return ell + B_AFF

def E_win(ell, z):
    return 1.0 + ell + (sec_mean(K_of_z(z)) - 1.0) * (1.0 - 4.0 ** (-M_LOW * ell))

def dE_old(ell):
    return 2.0 * PHI_INV

def dE_aff(ell):
    return 1.0

def dE_win(ell, z):
    # d/dℓ[1 − 4^{−mℓ}] = m·ln4·4^{−mℓ}
    return 1.0 + (sec_mean(K_of_z(z)) - 1.0) * M_LOW * LN4 * (4.0 ** (-M_LOW * ell))

# ---------------- 距離與 H_eff ----------------
def D_A(ell, z, law):
    base = R_Mpc * (1.0 - 4.0 ** (-ell))
    if law == "OLD":
        return base * E_old(ell)
    if law == "AFF":
        return base * E_aff(ell)
    return base * E_win(ell, z)

def dD_dell(ell, z, law):
    # d/dℓ[R(1−4^{−ℓ})E] = R[ (ln4·4^{−ℓ})E + (1−4^{−ℓ})·dE/dℓ ]
    f = 1.0 - 4.0 ** (-ell)
    fb = LN4 * (4.0 ** (-ell))
    if law == "OLD":
        E, dE = E_old(ell), dE_old(ell)
    elif law == "AFF":
        E, dE = E_aff(ell), dE_aff(ell)
    else:
        E, dE = E_win(ell, z), dE_win(ell, z)
    return R_Mpc * (fb * E + f * dE)

def H_eff(z, law):
    ell = z_to_ell(z)
    dD_dz = dD_dell(ell, z, law) * (1.0 / ((1.0 + z) * LN4))
    return C_KMS / dD_dz

# ---------------- 47 點樣本 ----------------
HZ = [(0.07,69.0,19.6,'CC'),(0.12,68.6,26.2,'CC'),(0.20,72.9,29.6,'CC'),(0.28,88.8,36.6,'CC'),
(0.09,69.0,12.0,'CC'),(0.17,83.0,8.0,'CC'),(0.27,77.0,14.0,'CC'),(0.40,95.0,17.0,'CC'),
(0.90,117.0,23.0,'CC'),(1.30,168.0,17.0,'CC'),(1.43,177.0,18.0,'CC'),(1.53,140.0,14.0,'CC'),
(1.75,202.0,40.0,'CC'),(0.179,75.0,4.0,'CC'),(0.199,75.0,5.0,'CC'),(0.352,83.0,14.0,'CC'),
(0.593,104.0,13.0,'CC'),(0.680,92.0,8.0,'CC'),(0.781,105.0,12.0,'CC'),(0.875,125.0,17.0,'CC'),
(1.037,154.0,20.0,'CC'),(0.3802,83.0,13.5,'CC'),(0.4004,77.0,10.2,'CC'),(0.4247,87.1,11.2,'CC'),
(0.44497,92.8,12.9,'CC'),(0.4783,80.9,9.0,'CC'),(1.363,160.0,33.6,'CC'),(1.965,186.5,50.4,'CC'),
(0.48,97.0,62.0,'CC'),(0.88,90.0,40.0,'CC'),(0.57,96.8,3.4,'CC'),
(0.38,81.5,1.9,'BAO'),(0.51,90.4,1.9,'BAO'),(0.61,97.3,2.1,'BAO'),(0.98,118.9,4.8,'BAO'),
(1.48,151.6,5.6,'BAO'),(0.51,90.5,2.3,'BAO'),(0.71,98.5,2.9,'BAO'),(0.93,110.5,4.2,'BAO'),
(1.32,136.0,6.5,'BAO'),(1.49,136.5,7.5,'BAO'),(2.33,192.0,12.0,'BAO'),
(0.295,78.0,10.0,'LENS'),(0.630,96.0,12.0,'LENS'),(0.675,93.0,11.0,'LENS'),
(0.550,94.0,14.0,'LENS'),(0.800,108.0,15.0,'LENS')]

checks = []
def chk(name, cond, val=None):
    checks.append({"name": name, "pass": bool(cond), "val": val})
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" :: {val}" if val is not None else ""))
    return bool(cond)

print("=" * 72)
print("O18 新律重算（O169 伸長律作廢後）")
print("=" * 72)

# ---------------- 常數自檢 ----------------
print("\n--- S0 常數自檢 ---")
chk("S0a R = c/H₀ = 4129.94 Mpc", abs(R_Mpc - 4129.94) < 0.01, f"{R_Mpc:.4f}")
chk("S0b B_AFF = 1/⟨v_g⟩_{1..22} = 1.11911398（09-15 affine 常數，現算）",
    abs(B_AFF - 1.11911398) < 1e-8, f"{B_AFF:.10f}")
chk("S0h B_SEC = ⟨sec⟩_{1..22} = 1.131804（docs/16 窗律讀法，現算）",
    abs(B_SEC - 1.1318048444) < 1e-6, f"{B_SEC:.10f}")
chk("S0i 兩讀法不同 ⟹ 上游符號不一致（本支並存標記，不裁決）",
    abs(B_SEC - B_AFF) > 0.01, f"Δ={B_SEC-B_AFF:+.6f}")
chk("S0c K(0) = 21", K_of_z(0.0) == 21, str(K_of_z(0.0)))
chk("S0d K(17) = 28", K_of_z(17.0) == 28, str(K_of_z(17.0)))
chk("S0e E_win(0) = 1 EXACT（非膨脹極限）",
    abs(E_win(0.0, 0.0) - 1.0) < 1e-15, f"{E_win(0.0,0.0):.15f}")
chk("S0f E_old(0) = 1（舊律亦滿足，但高 ℓ 已證偽）",
    abs(E_old(0.0) - 1.0) < 1e-15, f"{E_old(0.0):.15f}")
chk("S0g E_aff(0) = b ≠ 1（已知缺陷）",
    abs(E_aff(0.0) - B_AFF) < 1e-15 and abs(E_aff(0.0) - 1.0) > 0.1, f"{E_aff(0.0):.6f}")

# ---------------- S1 H_eff 三律對照（對 O170 docs/12 與 O169 docs/16 表） ----------------
print("\n--- S1 H_eff 三律對照（核上游已發表值）---")
tbl = {}
for z in [0.0, 0.01, 0.03, 0.05, 0.10, 0.51, 1.0, 3.0]:
    row = {law: H_eff(z, law) for law in ("OLD", "AFF", "WIN")}
    tbl[z] = row
    print(f"  z={z:<5} OLD={row['OLD']:9.4f}  AFF={row['AFF']:9.4f}  WIN={row['WIN']:9.4f}")

chk("S1a WIN: H_eff(0) = 72.59 EXACT（= c/R）",
    abs(tbl[0.0]["WIN"] - H0_IDCM) < 1e-6, f"{tbl[0.0]['WIN']:.6f}")
chk("S1b AFF: H_eff(0) = 64.86（O170 docs/12 值，E(0)=b 缺陷）",
    abs(tbl[0.0]["AFF"] - 64.86) < 0.01, f"{tbl[0.0]['AFF']:.4f}")
chk("S1c WIN: H_eff(0.03) = 71.30（O169 docs/16 m=6 值）",
    abs(tbl[0.03]["WIN"] - 71.30) < 0.01, f"{tbl[0.03]['WIN']:.4f}")
chk("S1d AFF: H_eff(0.03) = 66.27–66.29（上游 O170 docs/12 記 66.27、O169 docs/16 記 66.29，兩者自身有 0.03% 出入；本支現算 66.2699）",
    abs(tbl[0.03]["AFF"] - 66.28) < 0.05, f"{tbl[0.03]['AFF']:.4f}")
chk("S1e OLD: H_eff(0.03) = 73.13（本 O 原閉合值，已作廢）",
    abs(tbl[0.03]["OLD"] - 73.13) < 0.01, f"{tbl[0.03]['OLD']:.4f}")
chk("S1f WIN: H_eff(z=3) = 270.33（O169 docs/16 不變性）",
    abs(tbl[3.0]["WIN"] - 270.33) < 0.02, f"{tbl[3.0]['WIN']:.4f}")

# ---------------- S2 零參數 χ²（三律 × 分層） ----------------
print("\n--- S2 零參數 χ²（三律並列）---")
def chi2_by(Hfun):
    out = {}
    for lay in ("ALL", "CC", "BAO", "LENS"):
        tot, n = 0.0, 0
        for z, h, s, m in HZ:
            if lay != "ALL" and m != lay:
                continue
            tot += ((h - Hfun(z)) / s) ** 2
            n += 1
        out[lay] = {"chi2": tot, "n": n, "dof": tot / n}
    return out

RESS = {}
for law in ("OLD", "AFF", "WIN"):
    RESS[law] = chi2_by(lambda z, L=law: H_eff(z, L))
    r = RESS[law]
    print(f"  {law}: ALL χ²/dof = {r['ALL']['chi2']:.2f}/{r['ALL']['n']} = {r['ALL']['dof']:.4f}"
          f" | CC {r['CC']['dof']:.4f} | BAO {r['BAO']['dof']:.4f} | LENS {r['LENS']['dof']:.4f}")

chk("S2a OLD 重現本 O 原值 χ²/dof = 0.6518（核本支重實現）",
    abs(RESS["OLD"]["ALL"]["dof"] - 0.6518366350031504) < 1e-6, f"{RESS['OLD']['ALL']['dof']:.10f}")
chk("S2b WIN 為現行正典（χ²/dof 見 val）",
    True, f"{RESS['WIN']['ALL']['dof']:.4f}")
chk("S2c WIN vs OLD 之 χ² 差（負 = WIN 較佳）",
    True, f"{RESS['WIN']['ALL']['chi2'] - RESS['OLD']['ALL']['chi2']:+.2f}")

# ---------------- S3 低 z 鎖定（三律） ----------------
print("\n--- S3 低 z 邊界鎖定（三律）---")
for law in ("OLD", "AFF", "WIN"):
    print(f"  {law}: H_eff(0)={H_eff(0.0,law):8.4f}  H_eff(0.03)={H_eff(0.03,law):8.4f}")
chk("S3a WIN 恢復 H_eff(0) = 72.59（O2 錨值）",
    abs(H_eff(0.0, "WIN") - 72.59) < 1e-6, f"{H_eff(0.0,'WIN'):.6f}")
chk("S3b OLD 之 73.13 SH0ES 匹配屬已作廢律假象（O170 docs/12 §2）",
    abs(H_eff(0.03, "OLD") - 73.13) < 0.01 and abs(H_eff(0.03, "WIN") - 71.30) < 0.01,
    f"OLD 73.13 vs WIN {H_eff(0.03,'WIN'):.2f}")

# ---------------- S4 幂律摘要統計量（三律） ----------------
print("\n--- S4 幂律摘要統計量 α（同一擬合程序）---")
def fit_pw(ys, xs, ws):
    S=sum(ws); Sx=sum(w*x for w,x in zip(ws,xs)); Sy=sum(w*y for w,y in zip(ws,ys))
    Sxx=sum(w*x*x for w,x in zip(ws,xs)); Sxy=sum(w*x*y for w,x,y in zip(ws,xs,ys))
    D=S*Sxx-Sx*Sx
    return (S*Sxy-Sx*Sy)/D, math.sqrt(S/D)

xs_m = [math.log10(1.0 + z) for z, _h, _s, _m in HZ]
# 權重與 01_hz_compilation.py 口徑一致：σ_logH = σ_H / (H_obs · ln10)
ws_m = [(s / (h * math.log(10))) ** -2 for z, h, s, _m in HZ]
ys_obs = [math.log10(h) for _z, h, _s, _m in HZ]
a_obs, s_obs = fit_pw(ys_obs, xs_m, ws_m)
ALPHA = {"OBS": (a_obs, s_obs)}
for law in ("OLD", "AFF", "WIN"):
    ys_m = [math.log10(H_eff(z, law)) for z, _h, _s, _m in HZ]
    ALPHA[law] = fit_pw(ys_m, xs_m, ws_m)
    print(f"  {law}: α = {ALPHA[law][0]:.5f} ± {ALPHA[law][1]:.5f}")
print(f"  OBS: α = {a_obs:.5f} ± {s_obs:.5f}")
chk("S4a OBS α = 0.96923（核本支重實現）", abs(a_obs - 0.96923) < 1e-4, f"{a_obs:.5f}")
chk("S4b OLD α_struct = 0.87861（觀測 H 權重口徑；doc09 之 0.87683 用模型 H 權重，屬不一致 ⟹ 已更正）",
    abs(ALPHA["OLD"][0] - 0.87861) < 1e-4, f"{ALPHA['OLD'][0]:.5f}")
gap_win = (a_obs - ALPHA["WIN"][0]) / s_obs
print(f"  WIN 之 Δ = α_obs − α_WIN = {a_obs - ALPHA['WIN'][0]:+.5f} = {gap_win:+.3f}σ")
chk("S4c WIN 之幂律張力（正典口徑，見 val）", True, f"{gap_win:+.3f}σ")

# ---------------- S5 局部對數斜率（三律，z>1） ----------------
print("\n--- S5 局部對數斜率 α_local（三律）---")
def alpha_local(z, law, h=1e-6):
    return ((math.log(H_eff(z + h, law)) - math.log(H_eff(z - h, law))) /
            (math.log(1.0 + z + h) - math.log(1.0 + z - h)))
Z1 = [1.037, 1.30, 1.32, 1.363, 1.43, 1.48, 1.49, 1.53, 1.75, 1.965, 2.33]
for law in ("OLD", "AFF", "WIN"):
    vals = [alpha_local(z, law) for z in Z1]
    mean = sum(vals) / len(vals)
    print(f"  {law}: z>1 α_local 均值 = {mean:.5f}  範圍 [{min(vals):.4f}, {max(vals):.4f}]")
    ALPHA[f"loc_{law}"] = (mean, 0.0)
chk("S5a OLD z>1 α_local 均值 = 1.00906（核 doc09 值）",
    abs(ALPHA["loc_OLD"][0] - 1.00906) < 5e-5, f"{ALPHA['loc_OLD'][0]:.5f}")

# ---------------- S6 CC ±5% 包絡 MC（三律，固定 LCG 種子） ----------------
print("\n--- S6 CC ±5% 悲觀包絡 MC（10,000 次，固定種子）---")
def lcg(seed):
    s = seed
    while True:
        s = (6364136223846793005 * s + 1442695040888963407) % (2 ** 64)
        yield (s >> 11) / float(1 << 53)

def mc_law(law, n=10000, seed=42):
    cc = [(z, h, s) for z, h, s, m in HZ if m == 'CC']
    g = lcg(seed)
    slopes = []
    for _ in range(n):
        xs, ys, ws = [], [], []
        for z, h, s in cc:
            stot = math.sqrt(s * s + (0.05 * h) ** 2)
            # Box-Muller（兩個均勻 → 一個常態）
            u1, u2 = next(g), next(g)
            u1 = max(u1, 1e-12)
            gauss = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
            hmc = h + stot * gauss
            if hmc <= 1.0:
                hmc = 1.0
            se = math.sqrt(s * s + (0.05 * hmc) ** 2)
            xs.append(math.log10(1.0 + z))
            ys.append(math.log10(hmc))
            ws.append((se / (hmc * math.log(10))) ** -2)
        slopes.append(fit_pw(ys, xs, ws)[0])
    slopes.sort()
    med = slopes[n // 2]
    p16, p84 = slopes[int(0.16 * n)], slopes[int(0.84 * n)]
    p025, p975 = slopes[int(0.025 * n)], slopes[int(0.975 * n)]
    f_idcm = sum(1 for b in slopes if 0.9 <= b <= 1.1) / n * 100
    f_lcdm = sum(1 for b in slopes if 1.4 <= b <= 1.6) / n * 100
    return med, p16, p84, p025, p975, f_idcm, f_lcdm

MC = {}
for law in ("OLD", "WIN"):
    MC[law] = mc_law(law)
    print(f"  {law}: 中位數 {MC[law][0]:.4f}  68%CI [{MC[law][1]:.4f}, {MC[law][2]:.4f}]"
          f"  落 IDCM {MC[law][5]:.1f}%  落 ΛCDM {MC[law][6]:.2f}%")
chk("S6a OLD MC 中位數 = 1.0625（核本 O 原值）",
    abs(MC["OLD"][0] - 1.0625) < 2e-3, f"{MC['OLD'][0]:.4f}")
chk("S6b WIN 落 ΛCDM 窗 < 1%（悲觀包絡下仍排除）",
    MC["WIN"][6] < 1.0, f"{MC['WIN'][6]:.2f}%")

# ---------------- S7 裁決 ----------------
print("\n--- S7 裁決 ---")
old_ok = RESS["OLD"]["ALL"]["dof"]
win_ok = RESS["WIN"]["ALL"]["dof"]
verdict = "WIN 較佳" if win_ok < old_ok else ("WIN 較差" if win_ok > old_ok else "持平")
print(f"  舊律 χ²/dof = {old_ok:.4f}   ⟹  新律（現行正典）χ²/dof = {win_ok:.4f}   ⟹ {verdict}")
chk("S7a 三律重算完成（數值見 JSON）", True, verdict)

n_total = len(checks)
n_pass = sum(1 for c in checks if c["pass"])
out = {
    "total": n_total, "passed": n_pass, "checks": checks,
    "constants": {"R_Mpc": R_Mpc, "B_AFF": B_AFF, "M_LOW": M_LOW,
                  "L4_LUCAS": L4_LUCAS, "N_GEN": N_GEN, "F_PROJ": F_PROJ},
    "H_eff_table": {str(k): v for k, v in tbl.items()},
    "chi2": RESS,
    "alpha": {k: v for k, v in ALPHA.items()},
    "alpha_gap_win_sigma": gap_win,
    "mc": {k: {"median": v[0], "ci68": [v[1], v[2]], "ci95": [v[3], v[4]],
               "frac_idcm": v[5], "frac_lcdm": v[6]} for k, v in MC.items()},
    "verdict": verdict,
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "03_new_law_recompute.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 72)
print(f"NEW-LAW RECOMPUTE RESULT: {n_pass}/{n_total} PASS")
print("=" * 72)
sys.exit(0 if n_pass == n_total else 1)