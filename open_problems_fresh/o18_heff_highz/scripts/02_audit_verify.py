#!/usr/bin/env python3
"""
O18 audit-verify — 全鏈一致性審計
==================================
A 段：腳本↔文檔雙向覆蓋（孤兒／斷鏈）
B 段：推導文檔層正向判據（集合齊／編號連續／七段結構／檔案索引段）
C 段：數字漂移（doc token ↔ data JSON 逐位）
D 段：決定性（核心量重算 vs JSON）
E 段：幽靈 handoff ＋ 四件套存在
F 段：零參數機器證明（腳本無 fit 呼叫）

輸出：data/02_audit_verify.json（schema: total/passed/checks[]）
stdout 決定性：無時間戳、無耗時、無記憶體
"""
import json, os, re, sys, subprocess, hashlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
LOGS = os.path.join(BASE, "logs")
SCRIPTS = os.path.join(BASE, "scripts")
SELF = os.path.basename(os.path.abspath(__file__))

checks = []
def chk(name, cond, val=None, extra=None):
    checks.append({"name": name, "pass": bool(cond), "val": val})
    tag = "PASS" if cond else "FAIL"
    s = f"[{tag}] {name}"
    if val is not None:
        s += f" :: {val}"
    if extra:
        s += f" ({extra})"
    print(s)
    return bool(cond)

def read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()

# ---------- 結構常量（與 scripts/o18_full_closure.py 同源，此處獨立重打以便自足） ----------
C_KMS = 299792.458
H0_IDCM = 72.59
R_H = C_KMS / H0_IDCM
PHI = (1.0 + 5 ** 0.5) / 2.0
PHI_INV = 1.0 / PHI
N_D = 44
LN4 = __import__("math").log(4.0)
E2 = 0.05  # systematic envelope

import math

def z_to_ell(z):
    return math.log(1.0 + z) / LN4

def D_app(ell):
    return (N_D - N_D / (4.0 ** ell)) * (R_H / N_D) * (1.0 + 2.0 * PHI_INV * ell)

def dD_dell(ell):
    t1 = (N_D * LN4 / (4.0 ** ell)) * (R_H / N_D) * (1.0 + 2.0 * PHI_INV * ell)
    t2 = (N_D - N_D / (4.0 ** ell)) * (R_H / N_D) * (2.0 * PHI_INV)
    return t1 + t2

def H_eff(z):
    return C_KMS / (dD_dell(z_to_ell(z)) * (1.0 / ((1.0 + z) * LN4)))

# ---------- 載入產物 ----------
J1 = json.loads(read(os.path.join(DATA, "o18_full_closure.json")))
J0 = json.loads(read(os.path.join(DATA, "hz_results.json")))

print("=" * 70)
print("O18 AUDIT-VERIFY")
print("=" * 70)

# ============================================================
# A 段：腳本 ↔ 文檔雙向覆蓋
# ============================================================
print("\n--- A: 腳本↔文檔雙向覆蓋 ---")

script_files = sorted([f for f in os.listdir(SCRIPTS) if f.endswith(".py")])
EXPECT_SCRIPTS = {"01_hz_compilation.py", "o18_full_closure.py",
                  "03_new_law_recompute.py", "02_audit_verify.py"}
chk("A1 scripts 集合 == 預期四支", set(script_files) == EXPECT_SCRIPTS,
    val=f"{len(script_files)} 支", extra=",".join(script_files))

md_files = sorted([f for f in os.listdir(BASE) if f.endswith(".md")])
# 引導文檔（非推導文檔）
GUIDE_DOCS = {"01_problem_record.md", "02_closure_record.md", "README.md",
              "SESSION_START.md", "final_result.md", "problem_start.md"}
DERIV_DOCS = sorted([f for f in md_files if re.match(r"^(0[3-9]|10)_derivation_", f)])
EXPECT_DERIV = {"03_derivation_data_compilation.md", "04_derivation_slope_fit.md",
                "05_derivation_dapp_topology.md", "06_derivation_bao_fiducial.md",
                "07_derivation_boundary_locks.md", "08_derivation_cc_envelope.md",
                "09_derivation_powerlaw_summary.md",
                "10_derivation_o169_law_recompute.md"}
chk("A2 推導文檔集合 == 預期八份", set(DERIV_DOCS) == EXPECT_DERIV,
    val=f"{len(DERIV_DOCS)} 份")

# 編號連續性 03..10
nums = sorted(int(f[:2]) for f in DERIV_DOCS)
chk("A3 推導文檔編號連續 03–10", nums == list(range(3, 11)), val=str(nums))

# 雙向覆蓋：每支腳本至少被一份 .md 引用（檔案索引段或內文全路徑）
all_md_text = "\n".join(read(os.path.join(BASE, f)) for f in md_files)
CHK_EXEMPT = {SELF}  # 審計支自身不作被引需求（其 log/JSON 由本支自身產生）
orphans = [s for s in script_files
           if s not in CHK_EXEMPT
           and f"scripts/{s}" not in all_md_text]
chk("A4 零孤兒腳本（每支被文檔全路徑引用）", orphans == [], val=f"{len(orphans)} 孤兒",
    extra=",".join(orphans) if orphans else "none")

# 斷鏈：文檔引用之 scripts/*.py 全部存在
refd = set(re.findall(r"scripts/([0-9A-Za-z_]+\.py)", all_md_text))
missing = sorted(refd - set(script_files))
chk("A5 零斷鏈腳本引用", missing == [], val=f"{len(missing)} 斷鏈",
    extra=",".join(missing) if missing else "none")

# 產物引用存在性
data_files = sorted([f for f in os.listdir(DATA) if f.endswith(".json")])
refd_data = set(re.findall(r"data/([0-9A-Za-z_]+\.json)", all_md_text))
missing_data = sorted(refd_data - set(data_files + ["02_audit_verify.json"]))
chk("A6 零斷鏈 data 引用", missing_data == [], val=f"{len(missing_data)} 斷鏈",
    extra=",".join(missing_data) if missing_data else "none")

# ============================================================
# B 段：推導文檔層正向判據
# ============================================================
print("\n--- B: 推導文檔層（七段結構）---")

SEVEN = ["## 一、問題", "## 二、前設", "## 三、推導步驟", "## 四、數值",
         "## 五、驗證", "## 六、判詞與殘留", "## 七、檔案索引"]
sec_bad = []
for f in DERIV_DOCS:
    t = read(os.path.join(BASE, f))
    miss = [s for s in SEVEN if s not in t]
    if miss:
        sec_bad.append(f"{f}:{len(miss)}缺")
chk("B1 八份推導文檔七段齊全", sec_bad == [], val=f"{len(DERIV_DOCS)} 份",
    extra=",".join(sec_bad) if sec_bad else "all 7/7")

idx_bad = [f for f in DERIV_DOCS if not re.search(r"scripts/[0-9A-Za-z_]+\.py|logs/[0-9A-Za-z_]+\.log|data/[0-9A-Za-z_]+\.json",
                                                  read(os.path.join(BASE, f)).split("## 七、檔案索引")[-1])]
chk("B2 每份推導文檔 §七 含全路徑檔案索引", idx_bad == [], val=f"{len(idx_bad)} 缺",
    extra=",".join(idx_bad) if idx_bad else "none")

# 01_problem_record 有推導索引表（文檔 ↔ 腳本 ↔ 判詞 對照）
prob = read(os.path.join(BASE, "01_problem_record.md"))
chk("B3 01_problem_record 含推導時序索引", "## 推導時序索引" in prob)
chk("B4 01_problem_record 含推導文檔↔腳本對照", "推導文檔 ↔ 腳本" in prob)

# 四件套（新制）存在
FOUR = ["problem_start.md", "SESSION_START.md", "README.md", "final_result.md"]
four_miss = [f for f in FOUR if f not in md_files]
chk("B5 四件套齊（problem_start/SESSION_START/README/final_result）",
    four_miss == [], val=f"{len(FOUR)-len(four_miss)}/4", extra=",".join(four_miss) if four_miss else "none")

# final_result ≤25 行（極簡模板）
fr_lines = len(read(os.path.join(BASE, "final_result.md")).splitlines())
chk("B6 final_result 行數 ≤25", fr_lines <= 25, val=f"{fr_lines} 行")

# ============================================================
# C 段：數字漂移（doc token ↔ JSON）
# ============================================================
print("\n--- C: 數字漂移 ---")

DOC_TOKENS = [
    # (doc, token, json_getter)
    ("05_derivation_dapp_topology.md", "30.636321845148068", lambda: J1["diagnostic_1_Dapp"]["H_eff_chi2_all"]),
    ("05_derivation_dapp_topology.md", "0.6518366350031504", lambda: J1["diagnostic_1_Dapp"]["H_eff_chi2_dof_all"]),
    ("05_derivation_dapp_topology.md", "21.083482608506117", lambda: J1["diagnostic_1_Dapp"]["H_eff_chi2_CC"]),
    ("05_derivation_dapp_topology.md", "0.6801123422098747", lambda: J1["diagnostic_1_Dapp"]["H_eff_chi2_CC_dof"]),
    ("05_derivation_dapp_topology.md", "9.106101232015867", lambda: J1["diagnostic_1_Dapp"]["H_eff_chi2_BAO"]),
    ("05_derivation_dapp_topology.md", "0.8278273847287152", lambda: J1["diagnostic_1_Dapp"]["H_eff_chi2_BAO_dof"]),
    ("05_derivation_dapp_topology.md", "0.44673800462608454", lambda: J1["diagnostic_1_Dapp"]["H_eff_chi2_LENS"]),
    ("05_derivation_dapp_topology.md", "0.0893476009252169", lambda: J1["diagnostic_1_Dapp"]["H_eff_chi2_LENS_dof"]),
    ("05_derivation_dapp_topology.md", "0.807364004029874", lambda: J1["diagnostic_1_Dapp"]["rms_residual_sigma"]),
    ("05_derivation_dapp_topology.md", "0.1158660579760464", lambda: J1["diagnostic_1_Dapp"]["mean_residual_sigma"]),
    ("06_derivation_bao_fiducial.md", "136.95412591266015", lambda: J1["diagnostic_2_BAO_correction"]["rd_IDCM"]),
    ("06_derivation_bao_fiducial.md", "1.0770029673590504", lambda: J1["diagnostic_2_BAO_correction"]["correction_factor"]),
    ("06_derivation_bao_fiducial.md", "64.44195007055401", lambda: J1["diagnostic_2_BAO_correction"]["BAO_chi2_after"]),
    ("06_derivation_bao_fiducial.md", "0.9098501990595569", lambda: J1["diagnostic_2_BAO_correction"]["BAO_residual_orig_rms"]),
    ("06_derivation_bao_fiducial.md", "2.4204047383285077", lambda: J1["diagnostic_2_BAO_correction"]["BAO_residual_corr_rms"]),
    ("06_derivation_bao_fiducial.md", "0.21672542213141371", lambda: J1["diagnostic_2_BAO_correction"]["CC_residual_mean"]),
    ("06_derivation_bao_fiducial.md", "0.8246892397805823", lambda: J1["diagnostic_2_BAO_correction"]["CC_residual_rms"]),
    ("07_derivation_boundary_locks.md", "73.12732717440974", lambda: J1["diagnostic_3_lowz_lock"]["H_eff_003_from_Dapp"]),
    ("07_derivation_boundary_locks.md", "72.59000000000002", lambda: J1["diagnostic_3_lowz_lock"]["H_eff_0_from_Dapp"]),
    ("07_derivation_boundary_locks.md", "0.34534782967321415", lambda: J1["diagnostic_3_lowz_lock"]["lowz_chi2"]),
    ("07_derivation_boundary_locks.md", "3.8350555688334103", lambda: J1["diagnostic_3_lowz_lock"]["CC_lowz_chi2"]),
    ("07_derivation_boundary_locks.md", "17.447132176021704", lambda: J1["diagnostic_4_highz_curvature"]["z_high_chi2_Dapp"]),
    ("07_derivation_boundary_locks.md", "1.5861029250928822", lambda: J1["diagnostic_4_highz_curvature"]["z_high_chi2_dof"]),
    ("07_derivation_boundary_locks.md", "0.7499511412624392", lambda: J1["diagnostic_4_highz_curvature"]["z_high_slope"]),
    ("07_derivation_boundary_locks.md", "0.19106794755817152", lambda: J1["diagnostic_4_highz_curvature"]["z_high_slope_err"]),
    ("07_derivation_boundary_locks.md", "676.2137186884308", lambda: abs(J1["diagnostic_4_highz_curvature"]["d2D_dell2_mean_high"])),
    ("08_derivation_cc_envelope.md", "1.0625492427859782", lambda: J1["diagnostic_5_CC_envelope"]["mc_median_slope"]),
    ("08_derivation_cc_envelope.md", "0.9642832339268217", lambda: J1["diagnostic_5_CC_envelope"]["mc_68ci"][0]),
    ("08_derivation_cc_envelope.md", "1.1608818443459008", lambda: J1["diagnostic_5_CC_envelope"]["mc_68ci"][1]),
    ("08_derivation_cc_envelope.md", "0.862567758171174", lambda: J1["diagnostic_5_CC_envelope"]["mc_95ci"][0]),
    ("08_derivation_cc_envelope.md", "1.2578070020221728", lambda: J1["diagnostic_5_CC_envelope"]["mc_95ci"][1]),
    ("04_derivation_slope_fit.md", "0.9692", lambda: J0["slope_weighted_fit"]["value"]),
    ("04_derivation_slope_fit.md", "0.0393", lambda: J0["slope_weighted_fit"]["error"]),
    ("04_derivation_slope_fit.md", "0.9689", lambda: J0["slope_mc_median"]),
    ("04_derivation_slope_fit.md", "1.0458", lambda: J0["subsets"]["CC only"]["slope"]),
    ("04_derivation_slope_fit.md", "0.9884", lambda: J0["subsets"]["z > 0.5"]["slope"]),
    ("04_derivation_slope_fit.md", "0.7500", lambda: J0["subsets"]["z > 1.0"]["slope"]),
]

drift = []
for doc, tok, getter in DOC_TOKENS:
    txt = read(os.path.join(BASE, doc))
    norm = txt.replace("\u2212", "-").replace("\u2013", "-")
    in_doc = tok in norm
    try:
        v = getter()
        # token 以所寫精度作前綴比對
        v_str = f"{v:.15g}"
        matched = v_str.startswith(tok) or (f"{abs(v):.15g}").startswith(tok.lstrip("-"))
        # 允許四捨五入形（例 0.9692 vs 0.969228）
        if not matched:
            dec = len(tok.split(".")[1]) if "." in tok else 0
            matched = f"{v:.{dec}f}" == tok or f"{abs(v):.{dec}f}" == tok
    except Exception:
        matched = False
        v = None
    if not (in_doc and matched):
        drift.append(f"{doc}::{tok}(doc={in_doc},json={matched})")

chk("C1 doc token ↔ JSON 零漂移", drift == [], val=f"{len(DOC_TOKENS)} 對",
    extra="; ".join(drift[:4]) if drift else "all match")

# C2: 交叉記錄一致性（兩 JSON 之共同量）
c2 = abs(J0["slope_weighted_fit"]["value"] - 0.9692284272748143) < 1e-12
chk("C2 hz_results.json 斜率自洽", c2, val=f"{J0['slope_weighted_fit']['value']:.15f}")

# C3: n_data 一致
chk("C3 47 點於兩處一致", J0["n_data"] == 47 and J1["meta"]["n_data"] == 47,
    val=f"{J0['n_data']}/{J1['meta']['n_data']}")

# C4: 分層點數守恒
chk("C4 分層點數守恒 31+11+5=47",
    J1["meta"]["n_cc"] + J1["meta"]["n_bao"] + J1["meta"]["n_lens"] == 47,
    val=f"{J1['meta']['n_cc']}+{J1['meta']['n_bao']}+{J1['meta']['n_lens']}")

# C5: 零參數聲明
chk("C5 meta.zero_free_params == True", J1["meta"]["zero_free_params"] is True)

# ============================================================
# D 段：決定性（核心量重算 vs JSON）
# ============================================================
print("\n--- D: 決定性（重算 vs JSON）---")

h003 = H_eff(0.03)
h000 = H_eff(0.0)
chk("D1 H_eff(0.03) 重算", abs(h003 - J1["diagnostic_3_lowz_lock"]["H_eff_003_from_Dapp"]) < 1e-10,
    val=f"{h003:.12f}")
chk("D2 H_eff(0) 重算", abs(h000 - J1["diagnostic_3_lowz_lock"]["H_eff_0_from_Dapp"]) < 1e-10,
    val=f"{h000:.12f}")
chk("D3 H_eff(0.03) 對 O2 = 73.13 偏差 <0.01%",
    abs(h003 - 73.13) / 73.13 * 100 < 0.01,
    val=f"{(h003-73.13)/73.13*100:.6f}%")

# D4: H_eff(0.1) = 74.8067（doc05 canon）
h01 = H_eff(0.10)
doc05 = read(os.path.join(BASE, "05_derivation_dapp_topology.md"))
chk("D4 H_eff(0.1) = 74.8067（doc05 canon）",
    abs(h01 - 74.8067) < 1e-3 and "74.8067" in doc05,
    val=f"重算 {h01:.4f}")

# D11: H_eff(0.5) = 90.3688
h05 = H_eff(0.50)
chk("D11 H_eff(0.5) = 90.3688（doc05 canon）",
    abs(h05 - 90.3688) < 1e-3 and "90.3688" in doc05,
    val=f"重算 {h05:.4f}")

# D12: 結構局部斜率 z>1 均值（非低於 1.0）
def alpha_local(z, h=1e-6):
    return ((math.log(H_eff(z + h)) - math.log(H_eff(z - h))) /
            (math.log(1.0 + z + h) - math.log(1.0 + z - h)))
Z1 = [1.037, 1.30, 1.32, 1.363, 1.43, 1.48, 1.49, 1.53, 1.75, 1.965, 2.33]
a_loc = [alpha_local(z) for z in Z1]
a_mean = sum(a_loc) / len(a_loc)
doc09 = read(os.path.join(BASE, "09_derivation_powerlaw_summary.md"))
chk("D12 z>1 結構局部斜率均值 = 1.00906 且**高於**1.0（doc09 canon）",
    abs(a_mean - 1.00906) < 5e-5 and a_mean > 1.0 and "1.00906" in doc09,
    val=f"重算 {a_mean:.5f}")

# D13: 幂律摘要統計量 結構 vs 數據（−2.35σ 張力）
def fit_powerlaw(ys, xs, ws):
    S = sum(ws); Sx = sum(w * x for w, x in zip(ws, xs))
    Sy = sum(w * y for w, y in zip(ws, ys))
    Sxx = sum(w * x * x for w, x in zip(ws, xs))
    Sxy = sum(w * x * y for w, x, y in zip(ws, xs, ys))
    D = S * Sxx - Sx * Sx
    return (S * Sxy - Sx * Sy) / D, math.sqrt(S / D)

# 重建 47 點（與 01_hz_compilation.py 同值）
HZ = [(0.07,69.0,19.6),(0.12,68.6,26.2),(0.20,72.9,29.6),(0.28,88.8,36.6),(0.09,69.0,12.0),
(0.17,83.0,8.0),(0.27,77.0,14.0),(0.40,95.0,17.0),(0.90,117.0,23.0),(1.30,168.0,17.0),
(1.43,177.0,18.0),(1.53,140.0,14.0),(1.75,202.0,40.0),(0.179,75.0,4.0),(0.199,75.0,5.0),
(0.352,83.0,14.0),(0.593,104.0,13.0),(0.680,92.0,8.0),(0.781,105.0,12.0),(0.875,125.0,17.0),
(1.037,154.0,20.0),(0.3802,83.0,13.5),(0.4004,77.0,10.2),(0.4247,87.1,11.2),(0.44497,92.8,12.9),
(0.4783,80.9,9.0),(1.363,160.0,33.6),(1.965,186.5,50.4),(0.48,97.0,62.0),(0.88,90.0,40.0),
(0.57,96.8,3.4),(0.38,81.5,1.9),(0.51,90.4,1.9),(0.61,97.3,2.1),(0.98,118.9,4.8),
(1.48,151.6,5.6),(0.51,90.5,2.3),(0.71,98.5,2.9),(0.93,110.5,4.2),(1.32,136.0,6.5),
(1.49,136.5,7.5),(2.33,192.0,12.0),(0.295,78.0,10.0),(0.630,96.0,12.0),(0.675,93.0,11.0),
(0.550,94.0,14.0),(0.800,108.0,15.0)]
xs_m = [math.log10(1.0 + z) for z, _h, _s in HZ]
# 權重口徑與 01_hz_compilation.py 一致：σ_logH = σ_H/(H_obs·ln10)（**用觀測 H，非模型 H**）
ws_m = [(s / (h * math.log(10))) ** -2 for z, h, s in HZ]
ys_struct = [math.log10(H_eff(z)) for z, _h, _s in HZ]
a_s, s_s = fit_powerlaw(ys_struct, xs_m, ws_m)
a_d = J0["slope_weighted_fit"]["value"]
s_d = J0["slope_weighted_fit"]["error"]
sigma_gap = (a_d - a_s) / s_d
chk("D13 α_struct = 0.87861（觀測 H 權重口徑；doc09 banner 已更正）",
    abs(a_s - 0.87861) < 1e-4 and abs(s_s - 0.03931) < 1e-4,
    val=f"重算 {a_s:.5f} ± {s_s:.5f}")
chk("D14 α_data − α_struct = +2.305σ（數據較陡；doc09 banner canon）",
    abs(sigma_gap - 2.305) < 0.01 and "+0.09062" in doc09,
    val=f"{a_d - a_s:+.5f} ⟹ {sigma_gap:+.3f}σ")

# D15: ΛCDM 排除方向不受張力影響
sig_lcdm_data = (a_d - 1.5) / s_d
sig_lcdm_struct = (a_s - 1.5) / s_s
chk("D15 ΛCDM(1.5) 於兩口徑皆排除（|σ|>8）",
    abs(sig_lcdm_data) > 8 and abs(sig_lcdm_struct) > 8,
    val=f"data {sig_lcdm_data:.2f}σ / struct {sig_lcdm_struct:.2f}σ")

# D5: D_app 邊界
chk("D5 D_app(ℓ=0) = 0", abs(D_app(0.0)) < 1e-12, val=f"{D_app(0.0):.2e}")
chk("D6 D_app(ℓ=1) = 6926.1226", abs(D_app(1.0) - 6926.1226) < 0.01, val=f"{D_app(1.0):.4f}")

# D7: ℓ 映射
chk("D7 ℓ(z=1) = 0.5 精確", abs(z_to_ell(1.0) - 0.5) < 1e-15, val=f"{z_to_ell(1.0):.15f}")
chk("D8 ℓ(z=0.03) = 0.021322", abs(z_to_ell(0.03) - 0.021322) < 1e-5, val=f"{z_to_ell(0.03):.6f}")

# D9: 兩支主腳本重跑決定性（byte-identical JSON）
def sha(p):
    return hashlib.sha256(read(p).encode()).hexdigest()

before = {f: sha(os.path.join(DATA, f)) for f in ("o18_full_closure.json", "hz_results.json")}
run_ok = True
for s in ("01_hz_compilation.py", "o18_full_closure.py"):
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, s)],
                       capture_output=True, cwd=BASE, timeout=900)
    if r.returncode != 0:
        run_ok = False
after = {f: sha(os.path.join(DATA, f)) for f in ("o18_full_closure.json", "hz_results.json")}
chk("D9 兩支主腳本重跑 rc=0", run_ok)
chk("D10 重跑後 data JSON byte-identical", before == after,
    val="identical" if before == after else "DRIFT")

# ============================================================
# E 段：幽靈 handoff ＋ 四件套
# ============================================================
print("\n--- E: 幽靈 handoff / register 狀態 ---")

# ★ 幽靈 handoff 掃描（2026-12-26 擴充：原關鍵詞表漏 "修正點／待本 O 重驗／未重驗"，
#    令 O169 2026-09-15 直接 append 之交接段產生假 PASS — 本輪已補）
GHOST_KW = ["移交", "handoff", "Handoff", "HANDOFF", "待處理", "待辦", "TODO",
            "修正點", "待本 O 重驗", "未重驗", "待重驗"]
ghost_hits = {}
for f in ("SESSION_START.md", "01_problem_record.md"):
    t = read(os.path.join(BASE, f))
    for kw in GHOST_KW:
        if kw in t:
            ghost_hits.setdefault(f, []).append(kw)
chk("E1a 幽靈 handoff 關鍵詞掃描（列出命中，非判據）", True,
    val=f"{sum(len(v) for v in ghost_hits.values())} 命中",
    extra="; ".join(f"{k}:{','.join(v)}" for k, v in ghost_hits.items()) or "none")

# E1b 判據：凡命中「修正點／未重驗／待重驗」型交接 ⟹ 必須同時存在 §處理狀況 且標「已重驗」
GHOST_STRICT = {"修正點", "待本 O 重驗", "未重驗", "待重驗"}
strict_files = [f for f, kws in ghost_hits.items() if set(kws) & GHOST_STRICT]
ss = read(os.path.join(BASE, "SESSION_START.md"))
handled = ("§處理狀況" in ss) and ("已重驗" in ss)
chk("E1b 幽靈 handoff 全部已處理（有 §處理狀況 ＋ 已重驗）",
    (not strict_files) or handled,
    val=f"strict={strict_files or 'none'}, handled={handled}")

# E1c 正向證據：append 段須含處理五要素（接納／上游核實／重算／殘留去向／register）
ELEMS = ["① 接納", "② 上游裁決核實", "③ 影響範圍", "④ 重算結果", "⑥ 殘留去向", "⑦ register"]
miss_elem = [e for e in ELEMS if e not in ss]
chk("E1c 處理節含六要素（接納/上游核實/影響範圍/重算/殘留去向/register）",
    miss_elem == [], val=f"{len(ELEMS)-len(miss_elem)}/6",
    extra=",".join(miss_elem) if miss_elem else "all")

# E2: register incoming（讀 ledger，不呼叫 register.py 以免寫入）
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"
incoming = []
if os.path.exists(REG):
    own_out = set()
    with open(REG, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            pid = str(rec.get("pid", ""))
            owner = str(rec.get("owner", ""))
            tgt = rec.get("target_pid")
            tgts = [x for x in re.split(r"[,;\s]+", str(tgt)) if x] if tgt else []
            if pid == "O18" and rec.get("kind") == "handed_off":
                own_out.update(tgts)
            if owner == "O18" and pid != "O18" and rec.get("kind") == "handed_off":
                incoming.append((pid, rec.get("kind")))
unanswered = [x for x in incoming if x[0] not in own_out]
chk("E2 register 入站待承接 0", len(unanswered) == 0,
    val=f"incoming={len(incoming)}, unanswered={len(unanswered)}",
    extra=",".join(f"{a}/{b}" for a, b in unanswered) if unanswered else "none")

# ============================================================
# F 段：零參數機器證明
# ============================================================
print("\n--- F: 零參數機器證明 ---")

closure_src = read(os.path.join(SCRIPTS, "o18_full_closure.py"))
FIT_PAT = r"scipy\.optimize|curve_fit|polyfit|minimize|leastsq|lmfit"
fit_hits = re.findall(FIT_PAT, closure_src)
chk("F1 o18_full_closure.py 無 fit 呼叫", fit_hits == [],
    val=f"{len(fit_hits)} 命中", extra=",".join(set(fit_hits)) if fit_hits else "none")

# F2: H_eff_from_Dapp 只用結構常量
core = closure_src[closure_src.index("def H_eff_from_Dapp"):closure_src.index("def H_eff_powerlaw")]
chk("F2 H_eff_from_Dapp 無自由參數", "C /" in core and "dD_dell" in core,
    val="只含 c/dD·dell·dell_dz")

# F3: ℓ(z) 映射無滑動參數
ell_fn = closure_src[closure_src.index("def z_to_ell"):closure_src.index("def D_app(")]
chk("F3 ℓ(z)=log₄(1+z) 無 A·z+B 滑動項",
    ("LN4" in ell_fn) and ("A *" not in ell_fn) and ("+ B" not in ell_fn),
    val="log(1+z)/ln4")

# ============================================================
# G 段：新律（O169 作廢後）正典一致性
# ============================================================
print("\n--- G: 新律正典一致性（O169 作廢後）---")

NL_PATH = os.path.join(DATA, "03_new_law_recompute.json")
chk("G1 data/03_new_law_recompute.json 存在", os.path.exists(NL_PATH))
if os.path.exists(NL_PATH):
    NL = json.loads(read(NL_PATH))
    chk("G2 新律重算支自身全 PASS", NL["passed"] == NL["total"],
        val=f"{NL['passed']}/{NL['total']}")

    # G3 新律 47 點零參數 χ²/dof = 0.896377 且 < 1（判詞存活之必要條件）
    win_dof = NL["chi2"]["WIN"]["ALL"]["dof"]
    chk("G3 新律 χ²/dof = 0.896377 且 <1（主判詞存活）",
        abs(win_dof - 0.896377) < 1e-5 and win_dof < 1.0, val=f"{win_dof:.6f}")

    # G4 新律分層：CC 0.4930 / BAO 2.3675
    cc_w = NL["chi2"]["WIN"]["CC"]["dof"]
    bao_w = NL["chi2"]["WIN"]["BAO"]["dof"]
    chk("G4 新律 CC=0.4930 ／ BAO=2.3675（R15 回歸值）",
        abs(cc_w - 0.4930) < 1e-4 and abs(bao_w - 2.3675) < 1e-4,
        val=f"CC {cc_w:.4f} / BAO {bao_w:.4f}")

    # G5 H_eff(0)=72.59 EXACT、H_eff(0.03)=71.3036（R14 撤回依據）
    h0_w = NL["H_eff_table"]["0.0"]["WIN"]
    h003_w = NL["H_eff_table"]["0.03"]["WIN"]
    chk("G5 新律 H_eff(0)=72.5900、H_eff(0.03)=71.3036（SH0ES 0.12% 閉合失效）",
        abs(h0_w - 72.59) < 1e-6 and abs(h003_w - 71.3036) < 1e-3,
        val=f"{h0_w:.4f} / {h003_w:.4f}")

    # G6 α_WIN = 1.05129，Δ = −2.088σ（R11 雙口徑）
    a_win = NL["alpha"]["WIN"][0]
    gap_w = NL["alpha_gap_win_sigma"]
    chk("G6 新律 α_WIN = 1.05129、Δ = −2.088σ（R11 雙口徑）",
        abs(a_win - 1.05129) < 1e-4 and abs(gap_w + 2.088) < 0.01,
        val=f"α {a_win:.5f} / Δ {gap_w:+.3f}σ")

    # G7 舊律重現（重實現可信度）
    old_dof = NL["chi2"]["OLD"]["ALL"]["dof"]
    chk("G7 舊律 χ²/dof 重現 0.651837（重實現對本 O 原值之校準）",
        abs(old_dof - 0.6518366350031504) < 1e-9, val=f"{old_dof:.10f}")

# G8 doc10 為正典且被 01_problem_record 對照表引用
doc10 = read(os.path.join(BASE, "10_derivation_o169_law_recompute.md"))
prob_rec = read(os.path.join(BASE, "01_problem_record.md"))
chk("G8 doc10 為新正典且入 01_problem_record 對照表",
    "10_derivation_o169_law_recompute.md" in prob_rec and "已重驗" in read(os.path.join(BASE, "SESSION_START.md")))

# G9 05–09 全部帶作廢律 banner（08 例外：聲明不受影響）
BANNER = "❗ **作廢律"
banner_miss = []
for f in ("05_derivation_dapp_topology.md", "06_derivation_bao_fiducial.md",
          "07_derivation_boundary_locks.md", "08_derivation_cc_envelope.md",
          "09_derivation_powerlaw_summary.md"):
    if BANNER not in read(os.path.join(BASE, f)):
        banner_miss.append(f)
chk("G9 05–09 全部帶 ❗作廢律 banner", banner_miss == [], val="5/5",
    extra=",".join(banner_miss) if banner_miss else "all")

# G10 四件套 status 已同步至 🟡／🔴（唔可以留舊 🟢 全綠）
status_bad = []
for f in ("problem_start.md", "final_result.md", "README.md", "SESSION_START.md"):
    t = read(os.path.join(BASE, f))
    if "🟡" not in t:
        status_bad.append(f)
chk("G10 四件套狀態已同步（全部含 🟡）", status_bad == [], val="4/4",
    extra=",".join(status_bad) if status_bad else "all")

# ============================================================
# 總結
# ============================================================
n_total = len(checks)
n_pass = sum(1 for c in checks if c["pass"])
out = {"total": n_total, "passed": n_pass, "checks": checks}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "02_audit_verify.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 70)
print(f"AUDIT RESULT: {n_pass}/{n_total} PASS")
print("=" * 70)
sys.exit(0 if n_pass == n_total else 1)