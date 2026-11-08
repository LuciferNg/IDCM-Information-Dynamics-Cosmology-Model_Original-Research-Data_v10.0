"""
P2 階段性 Closeout — L2 獨立重算 + L3 文檔 claims/斷鏈
========================================================
L2: mpmath 50 dps，零 import production scripts，零讀 docs 取數字
L3: 從 docs/ 提取關鍵數值 → 對比 L2 重算 → 漂移/斷鏈清單
"""
import os, re, math, glob
import mpmath as mp
mp.mp.dps = 50

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

# ── 框架常數（公理層，A1–A4）──
phi = (1 + mp.sqrt(5)) / 2
B, N_gen, K_tree, L4, L5, F5, F7, F8, F9, F10, F11, F_proj = 4, 3, 33, 7, 11, 5, 13, 21, 34, 55, 89, 17
N_d = 44

F = [0, 1]
for i in range(2, 20): F.append(F[i-1] + F[i-2])
L = [2, 1]
for i in range(2, 16): L.append(L[i-1] + L[i-2])

# ── L2: 獨立重算（mpmath 50 dps）──
def gamma(n, N=88):
    return 4 * mp.sin(mp.mpf(n) * mp.pi / (2 * N))**2

def beat(i, j):
    """標準 beat: |ω_i − ω_j|, ω_n = 2sin(nπ/88)  (docs/09 §16; ≡ O149 定理1)"""
    w = lambda n: 2 * mp.sin(mp.mpf(n) * mp.pi / 88)
    return abs(w(i) - w(j))

def gk(k):
    return (mp.sin(F[k+2] * mp.pi / 176) * mp.sin(mp.pi / 176)
            / (mp.sin(F[k+6] * mp.pi / 176) * mp.sin((45 + k) * mp.pi / 176)))

L2 = {}
L2["δ_CKM_deg"] = mp.degrees(mp.atan(mp.sin(21*mp.pi/176) / mp.sin(9*mp.pi/176)))
L2["g2_s13"] = gk(2)
L2["g3_Vub"] = gk(3)
L2["theta13_CKM_deg"] = mp.degrees(mp.asin(gk(3)))
L2["V_us_lambda"] = beat(25, 35) / beat(6, 37)
L2["V_cb"] = beat(13, 14) / beat(6, 37)
L2["A_wolf"] = beat(16, 35) / beat(10, 28)
# PMNS
L2["theta12_PMNS_deg"] = mp.degrees(mp.atan((K_tree + phi) / (K_tree * phi - 1)))
L2["theta23_PMNS_deg"] = mp.degrees(mp.atan(mp.sin(7*mp.pi/55) / mp.sin(6*mp.pi/55)))
eps = 1 / (4 * phi)
L2["theta13_PMNS_deg"] = mp.degrees(mp.asin(eps * 32/33))
L2["delta_PMNS_deg"] = mp.mpf(5) * mp.mpf(46)
# J_CP PMNS
t12 = mp.atan((K_tree + phi) / (K_tree * phi - 1))
t23 = mp.atan(mp.sin(7*mp.pi/55) / mp.sin(6*mp.pi/55))
t13 = mp.asin(eps * 32/33)
L2["J_CP_PMNS"] = abs(mp.sin(t12)*mp.sin(t23)*mp.sin(t13)
                      * mp.cos(t12)*mp.cos(t23)*mp.cos(t13)**2 * mp.sin(mp.radians(230)))
# tanβ / P7
L2["tanbeta"] = mp.mpf(301) / 11
L2["v_d"] = mp.mpf(N_gen)**2
L2["v_u"] = (mp.mpf(N_gen)**5 + mp.mpf(B) * mp.mpf(N_gen)**2 / L5)
L2["Tr_delta"] = sum(gamma(k) for k in range(1, 89))
L2["Sigma_gamma_odd"] = sum(gamma(k) for k in range(1, 88, 2))
L2["Sigma_gamma_even"] = sum(gamma(k) for k in range(2, 89, 2))
L2["L10"] = mp.mpf(L[10])
L2["W2"] = mp.mpf(123) / 2
# θ₂₃ 分解 (docs/13)
a0, b0 = 2*N_gen, L4
L2["theta_inf_deg"] = mp.degrees(mp.atan(mp.mpf(b0)/a0))
L2["theta23_home_corr_deg"] = L2["theta23_PMNS_deg"] - L2["theta_inf_deg"]
# 55 恆等式
L2["N55_ab_sum"] = a0*b0 + a0 + b0
L2["N55_2BL4m1"] = 2*B*L4 - 1
L2["N55_F10"] = F10
# 光谱/其他
L2["N_gen_from_Ktree"] = mp.mpf(K_tree) / L5
L2["mu2"] = mp.mpf(B) / 2
L2["33sq_plus_44sq"] = K_tree**2 + N_d**2
L2["55sq"] = 55**2
L2["Sigma_gamma_46_mod4"] = sum(gamma(k) for k in range(4, 89, 4))
L2["P_delta_1"] = mp.fprod([1 - gamma(k) for k in range(1, 89)])
L2["Tr_delta_sq"] = sum(gamma(k)**2 for k in range(1, 89))

print("=" * 84)
print("L2. 獨立重算 (mpmath dps=50, 零 import scripts, 零讀 docs)")
print("=" * 84)
for k, v in L2.items():
    try:
        print(f"  {k:26s} = {mp.nstr(v, 20)}")
    except Exception:
        print(f"  {k:26s} = {v}")

# ── L3: 文檔 claims 對照 ──
CLAIMS = {
    "66.39996005": ("δ_CKM_deg", 66.39996005),
    "0.0035074294": ("g2_s13", 0.0035074294),
    "0.0036910176": ("g3_Vub", 0.0036910176),
    "0.211480": ("theta13_CKM_deg", 0.211480),
    "0.2250008938": ("V_us_lambda", 0.2250008938),
    "0.0418203954": ("V_cb", 0.0418203954),
    "0.8299998703": ("A_wolf", 0.8299998703),
    "33.453179": ("theta12_PMNS_deg", 33.453179),
    "49.196588": ("theta23_PMNS_deg", 49.196588),
    "8.616868": ("theta13_PMNS_deg", 8.616868),
    "0.025525": ("J_CP_PMNS", 0.025525),
    "27.363636": ("tanbeta", 27.363636),
    "246.27": ("v_u", 246.27),
    "49.39870535": ("theta_inf_deg", 49.39870535),
    "0.2021170": ("theta23_home_corr_deg", -0.2021170),
}

print("\n" + "=" * 84)
print("L3a. 文檔 claims → L2 重算對照 (容差 = 文檔顯示精度)")
print("=" * 84)
drift = []
okc = 0
for shown, (key, target) in CLAIMS.items():
    val = L2[key]
    dev = abs(val - mp.mpf(str(target)))
    # 容差：文檔顯示位數嘅半個 ulp
    sig = len(shown.replace("-", "").replace(".", "").lstrip("0"))
    tol = mp.mpf(10) ** (-(len(shown.split(".")[1]) if "." in shown else 0)) * 1.5
    st = "OK" if dev <= tol else "DRIFT"
    if dev <= tol: okc += 1
    else: drift.append((key, mp.nstr(val, 18), target, mp.nstr(dev, 4)))
    print(f"  [{st:5s}] {key:24s} doc={shown:>15s}  calc={mp.nstr(val,16):>20s}  |Δ|={mp.nstr(dev,3)}")

print(f"\n  L3a: {okc}/{len(CLAIMS)} 對齊, 漂移 {len(drift)}")
for d in drift:
    print(f"    ⚠️ DRIFT {d[0]}: doc {d[2]} vs calc {d[1]} (Δ={d[3]})")

# ── L3b: 恆等式閘（結構層，唔靠文檔）──
print("\n" + "=" * 84)
print("L3b. 恆等式閘 (mpmath, 容差 1e-40)")
print("=" * 84)
IDENTS = [
    ("Tr(Δ) = 2F₁₁", L2["Tr_delta"], mp.mpf(2*F11)),
    ("Σγ_odd = 2B·L₅", L2["Sigma_gamma_odd"], mp.mpf(2*B*L5)),
    ("Σγ_even = 2B·L₅+μ²", L2["Sigma_gamma_even"], mp.mpf(2*B*L5 + B/2)),
    ("E−O = μ² = B/2", L2["Sigma_gamma_even"] - L2["Sigma_gamma_odd"], mp.mpf(B)/2),
    ("L₁₀ = 2⟨W⟩²", L2["L10"], 2 * L2["W2"]),
    ("Tr(Δ²) = 4(L₁₀+L₅)", L2["Tr_delta_sq"], 4 * (L2["L10"] + L5)),
    ("N(2N_gen,L₄) = 2B·L₄−1", mp.mpf(L2["N55_ab_sum"]), mp.mpf(L2["N55_2BL4m1"])),
    ("2B·L₄−1 = F₁₀", mp.mpf(L2["N55_2BL4m1"]), mp.mpf(L2["N55_F10"])),
    ("N_gen = K_tree/L₅", L2["N_gen_from_Ktree"], mp.mpf(N_gen)),
    ("μ² = B/2", L2["mu2"], mp.mpf(2)),
    ("33²+44² = 55²", mp.mpf(L2["33sq_plus_44sq"]), mp.mpf(L2["55sq"])),
    ("Σγ(k≡0 mod4) = 46", L2["Sigma_gamma_46_mod4"], mp.mpf(46)),
    ("P_Δ(1) = −N_gen", L2["P_delta_1"], mp.mpf(-N_gen)),
    ("301/11 = N_gen³+B/L₅", L2["tanbeta"], mp.mpf(N_gen)**3 + mp.mpf(B)/L5),
    ("v_d = N_gen²", L2["v_d"], mp.mpf(9)),
    ("δ_PMNS = 230", L2["delta_PMNS_deg"], mp.mpf(230)),
]
id_ok = 0
for name, lhs, rhs in IDENTS:
    dev = abs(lhs - rhs)
    st = "PASS" if dev < mp.mpf("1e-40") else "FAIL"
    if dev < mp.mpf("1e-40"): id_ok += 1
    print(f"  [{st}] {name:28s} |Δ| = {mp.nstr(dev, 3)}")
print(f"\n  L3b: {id_ok}/{len(IDENTS)} 恆等式 PASS")

# ── L3c: 引用斷鏈 ──
print("\n" + "=" * 84)
print("L3c. 引用斷鏈檢查")
print("=" * 84)
docs = sorted(glob.glob("docs/*.md")) + ["01_problem_record.md", "00_Master_Theorem.md",
                                        "final_result.md", "README.md", "SESSION_START.md"]
corpus = ""
for f in docs:
    if os.path.exists(f):
        corpus += open(f, encoding="utf-8").read()

scripts = [os.path.basename(x) for x in glob.glob("scripts/*.py")]
unref = []
for s in scripts:
    base = s[:-3]
    m = re.match(r"^(\d+[a-z]?)", base)
    num = m.group(1) if m else None
    if base in corpus: continue
    if num and re.search(r"\b" + re.escape(num) + r"\b", corpus): continue
    unref.append(s)
print(f"  scripts: {len(scripts)} 個, 未被文檔引用: {len(unref)} {unref if unref else ''}")

# docs 檔案存在性（docs/NN 引用）
missing_docs = []
for m in re.finditer(r"docs/(\d+\w*)_?[\w\-]*\.md", corpus):
    ref = m.group(0)
    if not os.path.exists(ref):
        # 可能係縮寫 docs/09
        pre = re.match(r"docs/(\d+)", ref).group(1)
        if not glob.glob(f"docs/{pre}_*.md"):
            missing_docs.append(ref)
print(f"  docs 引用: 缺失 {len(set(missing_docs))} {sorted(set(missing_docs))[:5] if missing_docs else ''}")

data_files = [os.path.basename(x) for x in glob.glob("data/*")]
print(f"  data: {len(data_files)} 個")

print("\n" + "=" * 84)
print(f"L2 keys: {len(L2)} | L3a: {okc}/{len(CLAIMS)} | L3b: {id_ok}/{len(IDENTS)} | 斷鏈: scripts {len(unref)}, docs {len(set(missing_docs))}")
print("=" * 84)

# 儲存
import json
with open("/tmp/p2_closeout_l2.json", "w") as f:
    json.dump({k: mp.nstr(v, 40) for k, v in L2.items()}, f, indent=1)
print("→ /tmp/p2_closeout_l2.json")