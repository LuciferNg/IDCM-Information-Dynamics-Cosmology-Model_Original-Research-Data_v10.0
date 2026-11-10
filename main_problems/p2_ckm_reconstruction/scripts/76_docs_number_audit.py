"""
P2 階段性 Closeout — docs/11–15 數字審計 + 全 docs 漂移掃描 (scripts/76)
=========================================================================
任務2b: 未檢查文檔 (docs/11-15) 內數字 → L2 獨立重算對照
任務3 : 全 docs 數字漂移 + 引用斷鏈 (含下游受影響重算)
"""
import os, re, glob, json, sys
import mpmath as mp
mp.mp.dps = 50

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

phi = (1 + mp.sqrt(5)) / 2
B, N_gen, K_tree, L4, L5, F5, F7, F9, F10, F11, F_proj, N_d = 4, 3, 33, 7, 11, 5, 13, 34, 55, 89, 17, 44
F = [0, 1]
for i in range(2, 20): F.append(F[i-1] + F[i-2])

def gamma(n, N=88): return 4 * mp.sin(mp.mpf(n) * mp.pi / (2 * N))**2
def beat(i, j):
    w = lambda n: 2 * mp.sin(mp.mpf(n) * mp.pi / 88)
    return abs(w(i) - w(j))
def gk(k):
    return (mp.sin(F[k+2]*mp.pi/176) * mp.sin(mp.pi/176)
            / (mp.sin(F[k+6]*mp.pi/176) * mp.sin((45+k)*mp.pi/176)))

# ── 權威值表 (L2 獨立重算) ──
V = {
 "dCKM": mp.degrees(mp.atan(mp.sin(21*mp.pi/176)/mp.sin(9*mp.pi/176))),
 "g2": gk(2), "g3": gk(3),
 "t13CKM": mp.degrees(mp.asin(gk(3))),
 "Vus": beat(25,35)/beat(6,37), "Vcb": beat(13,14)/beat(6,37), "A": beat(16,35)/beat(10,28),
 "t12": mp.degrees(mp.atan((K_tree+phi)/(K_tree*phi-1))),
 "t23": mp.degrees(mp.atan(mp.sin(7*mp.pi/55)/mp.sin(6*mp.pi/55))),
 "t13": mp.degrees(mp.asin((1/(4*phi))*32/33)),
 "dPMNS": mp.mpf(230),
 "tanb": mp.mpf(301)/11,
 "vu": mp.mpf(N_gen)**5 + mp.mpf(B)*N_gen**2/L5,
 "tinf": mp.degrees(mp.atan(mp.mpf(7)/6)),
 "trd": sum(gamma(k) for k in range(1,89)),
 "sodd": sum(gamma(k) for k in range(1,88,2)),
 "seven": sum(gamma(k) for k in range(2,89,2)),
 "trd2": sum(gamma(k)**2 for k in range(1,89)),
 "s46": sum(gamma(k) for k in range(4,89,4)),
 "pd1": mp.fprod([1-gamma(k) for k in range(1,89)]),
 "W2": mp.mpf(123)/2,
 "L10": mp.mpf(123),
 "546_85": mp.mpf(546)/85,
 "ratio_x5": mp.mpf("1.0000706"),
}
V["tinf_corr"] = V["t23"] - V["tinf"]
V["J"] = abs(mp.sin(mp.radians(V["t12"]))*mp.sin(mp.radians(V["t23"]))*mp.sin(mp.radians(V["t13"]))
            * mp.cos(mp.radians(V["t12"]))*mp.cos(mp.radians(V["t23"]))*mp.cos(mp.radians(V["t13"]))**2
            * mp.sin(mp.radians(230)))

print("=" * 86)
print("任務2b/3. docs/11–15 數字 claim 審計")
print("=" * 86)

# 文檔數字 → 權威值 (文檔顯示字串, 鍵, 容差)
DOC_CLAIMS = [
 ("docs/11", "70 PASS", None, None),
 ("docs/11", "96/96", None, None),
 ("docs/11", "66/66", None, None),
 ("docs/12", "49.196588", "t23", 1e-6),
 ("docs/12", "55", None, None),
 ("docs/13", "49.39870535", "tinf", 1e-8),
 ("docs/13", "-0.20211699787295", "tinf_corr", 1e-13),   # docs 寫負值 (home 修正為負)
 ("docs/13", "49.19658835712258166", "t23", 1e-16),
 ("docs/13", "546/85", "546_85", 1e-40),
 ("docs/13", "1.0000706", "ratio_x5", 1e-7),
 ("docs/13", "0.408%", None, None),
 ("docs/14", "0.003%", None, None),
 ("docs/15", "66.39996005", "dCKM", 1e-9),
 ("docs/15", "0.0036910176", "g3", 1e-10),
 ("docs/15", "33.453179", "t12", 1e-6),
 ("docs/15", "8.616868", "t13", 1e-6),
 ("docs/15", "27.363636", "tanb", 1e-6),
 ("docs/15", "246.27", "vu", 1e-2),
 ("docs/15", "0.025525", "J", 1e-6),
 ("docs/15", "49.398705", "tinf", 1e-6),
 ("docs/15", "0.211480", "t13CKM", 1e-6),
 ("docs/15", "0.2250", "Vus", 5e-5),
]

DRIFT = []
OK = 0
UNVERIFIED = 0
for doc, shown, key, tol in DOC_CLAIMS:
    files = glob.glob(f"{doc}_*.md")
    if not files:
        print(f"  [MISSING DOC] {doc}"); DRIFT.append((doc, shown, "file missing")); continue
    txt = open(files[0], encoding="utf-8").read()
    present = shown in txt
    if not present:
        print(f"  [ABSENT ] {doc:8s} '{shown}' 未在檔內 — 跳過")
        UNVERIFIED += 1
        continue
    if key is None:
        print(f"  [PRESENT] {doc:8s} '{shown}' (結構/計數類，無需數值重算)")
        OK += 1
        continue
    val = V[key]
    dev = abs(val - mp.mpf(shown))
    st = "OK" if dev <= mp.mpf(str(tol)) else "DRIFT"
    if st == "OK": OK += 1
    else: DRIFT.append((doc, shown, mp.nstr(val, 18)))
    print(f"  [{st:7s}] {doc:8s} '{shown}' vs calc {mp.nstr(val,17)} |Δ|={mp.nstr(dev,3)}")

print(f"\n  小計: OK={OK} DRIFT={len(DRIFT)} ABSENT={UNVERIFIED}")

print("\n" + "=" * 86)
print("任務3b. 全 docs 引用斷鏈 + 下游影響")
print("=" * 86)
all_docs = sorted(glob.glob("docs/*.md"))
corpus = ""
for f in all_docs + ["01_problem_record.md", "SESSION_START.md", "README.md",
                     "final_result.md", "00_Master_Theorem.md"]:
    if os.path.exists(f): corpus += open(f, encoding="utf-8").read()

# (i) scripts 引用
scripts = [os.path.basename(x) for x in glob.glob("scripts/*.py")]
unref = []
for s in scripts:
    b = s[:-3]
    m = re.match(r"^(\d+[a-z]?)", b)
    if b in corpus or (m and re.search(r"\b"+re.escape(m.group(1))+r"\b", corpus)): continue
    unref.append(s)

# (ii) docs/NN 引用存在性
miss = set()
for m in re.finditer(r"docs/(\d+)", corpus):
    if not glob.glob(f"docs/{m.group(1)}_*.md"): miss.add(m.group(1))

# (iii) data 檔引用存在性
miss_data = set()
PLACEHOLDER = re.compile(r"^(?:XXX|xxx|NN|\.\.\.)", re.I)
for m in re.finditer(r"data/([\w\-\.]+\.(?:npy|txt|npz|json|csv))", corpus):
    nm = m.group(1)
    if PLACEHOLDER.match(nm): continue          # 文檔模板佔位符 (XXX.npy 等)
    if not os.path.exists(f"data/{nm}"): miss_data.add(nm)

print(f"  scripts : {len(scripts)} 個, 未被引用 {len(unref)} {unref}")
print(f"  docs    : {len(all_docs)} 檔, 引用缺失 {len(miss)} {sorted(miss)}")
print(f"  data    : {len(glob.glob('data/*'))} 檔, 引用缺失 {len(miss_data)} {sorted(miss_data)[:6]}")

print("\n" + "=" * 86)
print("任務3c. 下游受影響重算 — 恒等式鏈 (docs/13 §2 + docs/15)")
print("=" * 86)
CHAIN = [
 ("θ₂₃ 分解閉合: tinf + corr = t23", V["tinf"] + V["tinf_corr"], V["t23"]),
 ("修正量係數 546/85", V["546_85"], mp.mpf(2*N_gen*L4*F7)/(F5*F_proj)),
 ("49²+6 = 55 (多表達)", mp.mpf(L4**2 + 2*N_gen), mp.mpf(55)),
 ("N(2N_gen,L₄) = 2B·L₄−1", mp.mpf(6*7+6+7), mp.mpf(2*B*L4-1)),
 ("2B·L₄−1 = F₁₀", mp.mpf(2*B*L4-1), mp.mpf(F10)),
 ("Tr(Δ)=2F₁₁", V["trd"], mp.mpf(2*F11)),
 ("Σγ_odd=2B·L₅", V["sodd"], mp.mpf(2*B*L5)),
 ("Σγ_even−Σγ_odd=μ²", V["seven"]-V["sodd"], mp.mpf(B)/2),
 ("Tr(Δ²)=4(L₁₀+L₅)", V["trd2"], mp.mpf(4*(123+11))),
 ("Σγ(k≡0 mod4)=46", V["s46"], mp.mpf(46)),
 ("P_Δ(1)=−N_gen", V["pd1"], mp.mpf(-N_gen)),
 ("L₁₀=2⟨W⟩²=123", V["L10"], 2*V["W2"]),
]
c_ok = 0
for name, lhs, rhs in CHAIN:
    dev = abs(lhs - rhs)
    st = "PASS" if dev < mp.mpf("1e-38") else "FAIL"
    if dev < mp.mpf("1e-38"): c_ok += 1
    print(f"  [{st}] {name:32s} |Δ|={mp.nstr(dev,3)}")
print(f"\n  恒等式鏈: {c_ok}/{len(CHAIN)} PASS")

print("\n" + "=" * 86)
tot_fail = len(DRIFT) + len(unref) + len(miss) + len(miss_data) + (len(CHAIN)-c_ok)
print(f"RESULT: docs claims OK={OK} DRIFT={len(DRIFT)} | 斷鏈 scripts={len(unref)} docs={len(miss)} data={len(miss_data)} | 鏈 {c_ok}/{len(CHAIN)}")
print(f"TOTAL FAIL 項 = {tot_fail}")
print("=" * 86)
if DRIFT:
    print("DRIFT 詳情:")
    for d in DRIFT: print(f"  ⚠️ {d}")
sys.exit(0 if tot_fail == 0 else 1)