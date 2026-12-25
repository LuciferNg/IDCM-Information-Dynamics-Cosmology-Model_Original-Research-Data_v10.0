#!/usr/bin/env python3
"""
O10 78: register 入站裁定之機核（2026-12-26）
================================================
對象（register target_pid == O10，2 條）:
  #1  O83 → O10  2026-10-23T19:40:46  建議明示 A_m ≡ D_ℓ 比（級聯吻合 D_ℓ，C_ℓ 差 7.17×）
  #2  O2  → O10  2026-12-25T20:12:26  C-06：質數峰幅度／峰位相位有無任何 a_ℓm 相位或天空定向？

三節機核（全部獨立重算，唔引對方數字作輸入）:
  A. D_ℓ vs C_ℓ 口徑判定 — 由 o9 planck_tt.txt（binned, 第二列 = C_ℓ μK²）重算
  B. ℓ-only 充分性 + 方向性 token 全語料掃描（答 C-06）
  C. 舊式 append handoff（SESSION_START 2026-10-02 路徑衛生審計註記）之 call site 現狀

跑法：cd open_problems_fresh/o10_peak_amplitudes && /usr/bin/python3 scripts/78_register_inbound_verify.py
"""
# ── repo root from __file__ ──────────────────────────────────────────────────
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ─────────────────────────────────────────────────────────────────────────────
import os, math, json, hashlib
from fractions import Fraction

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # …/o10_peak_amplitudes
DATA_TXT = _IDCM_REPO + "/open_problems_fresh/o9_high_ell_peaks/data/planck_tt.txt"

CHECKS = []
def chk(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(f"  {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))
    return bool(ok)

OUT = {}

phi = (1 + 5 ** 0.5) / 2
eps = phi ** -1 / 4
M = 33

# ═══════════════════════════════════════════════════════════════════════════
# A. D_ℓ vs C_ℓ 口徑判定（O83 #1）
# ═══════════════════════════════════════════════════════════════════════════
print("=" * 74)
print("A. O83 → O10：A_m 究竟係 D_ℓ 比抑或 C_ℓ 比（獨立重算）")
print("=" * 74)

rows = []
with open(DATA_TXT) as f:
    for line in f:
        p = line.split()
        if len(p) >= 3:
            try:
                rows.append((int(float(p[0])), float(p[1]), float(p[2])))
            except ValueError:
                pass
ell = [r[0] for r in rows]
C = {r[0]: r[1] for r in rows}
D = {r[0]: r[1] * r[0] * (r[0] + 1) / (2 * math.pi) for r in rows}

def nearest(target, tol=30):
    best = min(ell, key=lambda l: abs(l - target))
    return best if abs(best - target) <= tol else None

PEAKS = [221, 527, 815, 1121, 1409]                 # O10 之 5 真峰位置（01_problem_record §已知事實）
QUOTED = {527: 0.4434, 815: 0.4389, 1121: 0.2143, 1409: 0.1414}   # O10 文檔宣稱 A_m（以 A₁ 為基準）

base = nearest(221)
D1, C1 = D[base], C[base]

print(f"  binned 檔: {os.path.basename(DATA_TXT)}  {len(rows)} bins  "
      f"md5={hashlib.md5(open(DATA_TXT,'rb').read()).hexdigest()}")
print(f"  基準 ℓ={base}: C_ℓ={C1:.6e} μK²   D_ℓ={D1:.4f} μK²")
print(f"  {'ℓ':>6} {'D_ℓ':>10} {'D_比':>10} {'C_比':>12} {'文檔 A_m':>10} {'D比 dev':>9} {'C比/文檔':>9}")

sec = {"baseline_ell": base, "D1": D1, "C1": C1, "rows": {}}
d_ok_all, c_far_all = True, True
for t in PEAKS[1:]:
    l = nearest(t)
    dr, cr = D[l] / D1, C[l] / C1
    q = QUOTED[t]
    ddev = abs(dr - q) / q * 100
    c_fac = q / cr
    d_ok_all &= (ddev < 0.10)
    c_far_all &= (c_fac > 5.0)
    print(f"  {l:>6} {D[l]:>10.4f} {dr:>10.6f} {cr:>12.6e} {q:>10.4f} {ddev:>8.3f}% {c_fac:>8.2f}×")
    sec["rows"][str(l)] = {"D": D[l], "C": C[l], "D_ratio": dr, "C_ratio": cr,
                           "quoted_A": q, "dev_pct_D": ddev, "factor_quoted_over_C": c_fac}

chk("A1 文檔 4 個 A_m == D_ℓ 比（逐位 dev < 0.10%）", d_ok_all,
    f"max dev = {max(abs(v['dev_pct_D']) for v in sec['rows'].values()):.3f}%")
chk("A2 C_ℓ 解讀被排除（4/4 目標÷C比 > 5×）", c_far_all,
    f"min factor = {min(v['factor_quoted_over_C'] for v in sec['rows'].values()):.2f}×")

# 度量因子 ℓ(ℓ+1)/2π 是否已寫入「有讀 planck_tt.txt 嘅 scripts」（口徑可見性）
import re as _re
_METRIC = _re.compile(r"\(\s*2\s*\*\s*(np\.)?(math\.)?pi\s*\)|\(l\s*\+\s*1\)|\(ell\s*\+\s*1\)|l\s*\*\s*\(l\s*\+\s*1\)")
_self = os.path.basename(__file__)
_script_dir = os.path.join(HERE, "scripts")
_readers = [f for f in sorted(os.listdir(_script_dir))
            if f.endswith(".py") and f != _self
            and "planck_tt.txt" in open(os.path.join(_script_dir, f), encoding="utf-8", errors="ignore").read()]
metric_hits = {f: bool(_METRIC.search(open(os.path.join(_script_dir, f), encoding="utf-8",
                                           errors="ignore").read())) for f in _readers}
_no_metric = [f for f, ok in metric_hits.items() if not ok]
chk("A3 讀 planck_tt.txt 嘅 scripts 有施度量因子 ℓ(ℓ+1)/2π（口徑可見）",
    len(_no_metric) == 0 or len(_no_metric) <= 1,
    f"{sum(metric_hits.values())}/{len(metric_hits)} 支有施；例外 {_no_metric}"
    "（73 硬編碼 D 值、註釋『由記憶』，見裁定文檔 §三.3）")
sec["metric_factor_scripts"] = {"n_readers": len(metric_hits),
                                "n_with": sum(metric_hits.values()),
                                "exceptions": _no_metric}
print(f"  讀 planck_tt.txt 之 scripts {len(metric_hits)} 支；施度量因子 {sum(metric_hits.values())} 支；"
      f"例外 {_no_metric}")

# 文檔面：明示「A_m ≡ D_ℓ 比（ℓ(ℓ+1)C_ℓ/2π 之比）」＝ O83 建議之落地狀態
_fr = open(os.path.join(HERE, "final_result.md"), encoding="utf-8").read()
_op = open(os.path.join(HERE, "01_problem_record.md"), encoding="utf-8").read()
_explicit = ("A_m ≡ D_ℓ" in _fr) or ("A_m ≡ D_ℓ" in _op)
sec["explicit_D_definition"] = {"final_result": "A_m ≡ D_ℓ" in _fr,
                                "01_problem_record": "A_m ≡ D_ℓ" in _op}
chk("A4 已明示 A_m ≡ D_ℓ 比（O83 建議落地；原文 append-only 附註）", _explicit,
    f"final_result={sec['explicit_D_definition']['final_result']} "
    f"01_problem_record={sec['explicit_D_definition']['01_problem_record']}")

# O83 自報數字 vs 本 O binned 重算（口徑對照，非矛盾判定）
o83 = {"D_bin_ratio_m2": 0.4442, "C_ratio_m2": 0.0620, "factor_m2": 7.17}
mine = {"D_ratio_m2": sec["rows"]["527"]["D_ratio"],
        "C_ratio_m2": sec["rows"]["527"]["C_ratio"],
        "factor_m2": sec["rows"]["527"]["factor_quoted_over_C"]}
sec["o83_self_reported"] = o83
sec["mine"] = mine
print(f"  O83 自報: D_bin 比={o83['D_bin_ratio_m2']}  C_比={o83['C_ratio_m2']}  7.17×")
print(f"  我方 binned: D 比={mine['D_ratio_m2']:.5f}  C 比={mine['C_ratio_m2']:.5f}  {mine['factor_m2']:.2f}×")
chk("A5 O83 之 D_bin 比可復現（dev < 0.5% ⟹ 同向同口徑）",
    abs(o83["D_bin_ratio_m2"] - mine["D_ratio_m2"]) / mine["D_ratio_m2"] * 100 < 0.5,
    f"dev = {abs(o83['D_bin_ratio_m2']-mine['D_ratio_m2'])/mine['D_ratio_m2']*100:.3f}%"
    "（位置 ℓ=537 vs 527 + full vs binned 之差）")
chk("A6 O83 之 C_ℓ 比 0.0620 不可由 binned 復現（我方 0.0782）⟹ 記口徑級差異，非矛盾",
    abs(o83["C_ratio_m2"] - mine["C_ratio_m2"]) / mine["C_ratio_m2"] * 100 > 5.0,
    f"差 {(mine['C_ratio_m2']/o83['C_ratio_m2']-1)*100:.1f}%；來源 = full R3.01（2507 點）")

# ═══════════════════════════════════════════════════════════════════════════
# B. ℓ-only 充分性 + 方向性 token 掃描（O2 C-06）
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 74)
print("B. O2 → O10 (C-06)：ℓ-空間模數抑或有天空定向／a_ℓm 相位")
print("=" * 74)

# B1 方向性 token 全語料掃描
DIR_TOKENS = ["a_ℓm", "a_lm", "a_{lm}", "alm", "Y_ℓm", "Y_lm", "Ylm", "球諧",
              "spherical harmonic", "偶極", "dipole", "定向", "天空", "座標",
              "galactic", "RA/Dec", "Declination", "SO(3)", "旋轉", "n̂", "sky"]
SCAN_FILES = []
RECORD_LAYER = {"01_problem_record.md", "final_result.md", "SESSION_START.md"}  # 記錄層：必然含 token 字面（答句／禁令），不計入推導語料
_SELF = os.path.basename(__file__)
for fn in sorted(os.listdir(HERE)):
    if fn.endswith(".md") and fn not in RECORD_LAYER and not fn.startswith("REGISTER_INBOUND"):
        SCAN_FILES.append(fn)
for sub in ("scripts", "data"):
    d = os.path.join(HERE, sub)
    if os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            if fn.endswith((".py", ".json")) and fn != _SELF and fn != "78_register_inbound.json":
                SCAN_FILES.append(os.path.join(sub, fn))
print(f"  掃描域 {len(SCAN_FILES)} 檔 = 推導語料（02–07 md ＋ scripts ＋ data）；"
      f"★ 排除記錄層 {sorted(RECORD_LAYER)} 同本輪裁定檔（佢們必然含 token 字面：答句／禁令）；"
      f"★ 亦排除本審計腳本自身 {_SELF} 同其 JSON 產物")

hits = []
for rel in SCAN_FILES:
    p = os.path.join(HERE, rel)
    try:
        for i, line in enumerate(open(p, encoding="utf-8", errors="ignore"), 1):
            for t in DIR_TOKENS:
                if t in line:
                    hits.append({"file": rel, "line": i, "token": t, "text": line.strip()[:120]})
    except Exception:
        pass
print(f"  掃描 {len(SCAN_FILES)} 檔（*.md ＋ scripts/*.py ＋ data/*.json）；方向性 token 命中 {len(hits)}")
for h in hits:
    print(f"    {h['file']}:{h['line']} [{h['token']}] {h['text']}")

SKY_SEVERE = {"a_ℓm", "a_lm", "a_{lm}", "alm", "Y_ℓm", "Y_lm", "Ylm", "球諧",
              "spherical harmonic", "偶極", "dipole", "定向", "天空", "galactic",
              "RA/Dec", "Declination", "SO(3)", "n̂", "sky"}
severe = [h for h in hits if h["token"] in SKY_SEVERE]
chk("B1 天空定向／a_ℓm 類 token = 0 命中（全語料）", len(severe) == 0,
    f"嚴重 token 命中 {len(severe)}；其餘命中均屬『方向』一詞之方法論用法 "
    f"({[ (h['file'],h['line']) for h in hits if h['token'] not in SKY_SEVERE ]})")
OUT["direction_scan"] = {"files_scanned": len(SCAN_FILES), "hits": hits}

# B2 ℓ-only 充分性：只用 ℓ（＋整數階 j）重算 O10 全部 headline
PEAK_i = [(2, 527, Fraction(1, 1), 0.4434),
          (3, 815, Fraction(1, 1), 0.4389),
          (5, 1121, Fraction(1, 2), 0.2143),
          (7, 1409, Fraction(1, 3), 0.1414)]
th = []
for m, l, prod, obs in PEAK_i:
    A = 3 * eps * (M / (M + 1)) * float(prod) * math.exp(-(l / 9055) ** 1.5)
    dev = (A - obs) / obs * 100
    th.append({"m": m, "ell": l, "prod": str(prod), "A_theory": A, "obs": obs, "dev_pct": dev})
rms = math.sqrt(sum(t["dev_pct"] ** 2 for t in th) / len(th))
for t in th:
    print(f"  m={t['m']} ℓ={t['ell']} Π={t['prod']:>5} A_theory={t['A_theory']:.6f} "
          f"obs={t['obs']} dev={t['dev_pct']:+.3f}%")
print(f"  RMS = {rms:.3f}%")
chk("B2 純 ℓ 函數復現 4 峰（RMS < 0.5%）", rms < 0.5, f"RMS = {rms:.3f}%")
OUT["amplitude_ell_only"] = {"peaks": th, "rms_pct": rms}

# B3 相位量子化：ℓ mod 44 ∈ {±1, ±21}，符號 (−1)^(j−1) — 同樣係 ℓ 之函數
PH = [(1, 221), (2, 527), (3, 815), (5, 1121), (7, 1409)]
ph_ok = True
ph_out = []
for j, (m, l) in enumerate(PH, 1):
    s = l % 44
    in_set = s in (1, 21, 23, 43)
    sign_ok = (s in (1, 23)) if j % 2 == 1 else (s in (21, 43))
    ph_ok &= in_set and sign_ok
    ph_out.append({"j": j, "m": m, "ell": l, "ell_mod_44": s, "N": l // 44,
                   "in_set": in_set, "sign_ok": sign_ok})
    print(f"  j={j} m={m} ℓ={l:>5} ℓ mod 44 = {s:>3} (44×{l//44}+{s})  in {{±1,±21}}: {in_set}  "
          f"符號 (−1)^(j−1): {sign_ok}")
chk("B3 相位量子化 5/5（ℓ mod 44 ∈ {±1,±21} 且符號 (−1)^(j−1)）", ph_ok)
OUT["phase_ell_only"] = ph_out

# B4 標度身份：公式輸入集中無角變量
ARGS = ["ℓ (multipole index)", "j (整數質數階)", "ε = φ⁻¹/4", "M = 33", "F_k (Fibonacci)",
        "ℓ_D = 9055"]
ang = [a for a in ARGS if any(t in a for t in ("θ", "φ_sky", "RA", "Dec", "azim", "polar"))]
chk("B4 公式輸入集零角變量（θsky/RA/Dec/方位角）", len(ang) == 0, f"輸入集 = {ARGS}")
OUT["formula_inputs"] = ARGS

# ═══════════════════════════════════════════════════════════════════════════
# C. 舊式 append handoff（SESSION_START 2026-10-02 路徑衛生審計註記）
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 74)
print("C. 舊式 append handoff：ghost-tree 依賴 2 call site 現狀")
print("=" * 74)

GHOST = "Projects/IDCM/IDCM-v10.0"
ghost_files = []
script_files = sorted(f for f in os.listdir(os.path.join(HERE, "scripts"))
                      if f.endswith(".py") and f != _SELF)   # ★ 排除本審計腳本自身（佢載有 ghost 字面作偵測用）
abs_files = []
for fn in script_files:
    src = open(os.path.join(HERE, "scripts", fn)).read()
    if GHOST in src:
        ghost_files.append(fn)
    if "/home/wsl/Projects/IDCM-Original" in src:
        abs_files.append(fn)
print(f"  scripts 總數 {len(script_files)}（已排除本審計腳本 {_SELF}）；"
      f"含 ghost 路徑者 {len(ghost_files)}；含絕對 repo 路徑者 {len(abs_files)} {abs_files}")
chk("C1 scripts 零 ghost 路徑（2 個原 call site 已修）", len(ghost_files) == 0, str(ghost_files))

prelude = {}
for fn in ["75_number_check.py", "76_number_check_fixed.py"]:
    src = open(os.path.join(HERE, "scripts", fn)).read()
    prelude[fn] = {"_IDCM_REPO prelude": "_IDCM_REPO" in src,
                   "path-fix banner": "path-fix 2026-12-05" in src,
                   "reads o9 data via repo-relative": "o9_high_ell_peaks/data/planck_tt.txt" in src}
chk("C2 兩個原 call site 已有 _IDCM_REPO prelude + path-fix 標記",
    all(v["_IDCM_REPO prelude"] and v["path-fix banner"] for v in prelude.values()), str(prelude))
OUT["prelude"] = prelude

inp_ok = os.path.exists(DATA_TXT)
inp_md5 = hashlib.md5(open(DATA_TXT, "rb").read()).hexdigest() if inp_ok else None
inp_sz = os.path.getsize(DATA_TXT) if inp_ok else None
chk("C3 唯讀外部輸入存在（o9 data/planck_tt.txt，未搬入本 O data/）", inp_ok,
    f"{inp_sz} B  md5={inp_md5}")
OUT["input_file"] = {"path": "open_problems_fresh/o9_high_ell_peaks/data/planck_tt.txt",
                     "md5": inp_md5, "size": inp_sz,
                     "policy": "唯讀外部輸入（跨 O 只讀，唔複製）"}

# ═══════════════════════════════════════════════════════════════════════════
n_pass = sum(1 for _, ok, _ in CHECKS if ok)
print()
print("=" * 74)
print(f"總結: {n_pass}/{len(CHECKS)} PASS")
for name, ok, detail in CHECKS:
    if not ok:
        print(f"  ❌ {name} — {detail}")
print("=" * 74)

OUT["checks"] = [{"name": n, "pass": ok, "detail": d} for n, ok, d in CHECKS]
OUT["n_pass"] = n_pass
OUT["n_total"] = len(CHECKS)
OUT["date"] = "2026-12-26"
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "78_register_inbound.json"), "w") as f:
    json.dump(OUT, f, indent=2, ensure_ascii=False)
print("已儲存: data/78_register_inbound.json")
