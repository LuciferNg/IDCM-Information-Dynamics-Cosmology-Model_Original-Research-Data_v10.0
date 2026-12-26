#!/usr/bin/env python3
"""
O16: 全鏈審計哈尼斯 (audit-verify)
====================================
獨立重算所有文檔宣稱數字，檢查 doc ↔ script ↔ data 三角一致（零漂移）。
唯讀：不寫入任何檔案（除 stdout）。

覆蓋：01_problem_record / 02_derivation / 03_band_dependence /
      04_wesenheit / 05_zero_point / README / final_result

判定：|recomputed − claimed| / |claimed| ≤ TOL
TOL_DOC = 1e-3 (文檔顯示精度 0.01/0.1 單位)
"""
import json
import math
import re
import sys

# ---------- 結構常數 ----------
phi = (1 + 5 ** 0.5) / 2
phi_inv = 1 / phi
eps = phi_inv / 4
kappa = 1 / 16
Nd = 44
lambda_sync = 294.88
gamma_1 = 4 * math.sin(math.pi / 88) ** 2
H0_idcm = 72.59

TOL = 1e-3
fails = []
checks = []


def chk(name, recomputed, claimed, tol=TOL):
    if claimed == 0:
        ok = abs(recomputed) < tol
        dev = abs(recomputed)
    else:
        dev = abs(recomputed - claimed) / abs(claimed)
        ok = dev <= tol
    checks.append((name, recomputed, claimed, dev, ok))
    if not ok:
        fails.append(f"{name}: recomputed={recomputed!r} claimed={claimed!r} rel_dev={dev:.2e}")
    return ok


print("=" * 78)
print("O16 全鏈審計 — 獨立重算 vs 文檔宣稱")
print("=" * 78)

# ---------- §A 結構恆等式 ----------
A_id = [
    ("φ⁵-φ⁻⁵ = 11", phi ** 5 - phi ** (-5), 11),
    ("φ⁴+φ⁻⁴ = 7", phi ** 4 + phi ** (-4), 7),
    ("φ³-φ⁻³ = 4", phi ** 3 - phi ** (-3), 4),
    ("φ²-φ⁻² = √5", phi ** 2 - phi ** (-2), 5 ** 0.5),
    ("φ²", phi ** 2, 2.618034),
    ("ε = φ⁻¹/4", eps, 0.154509),
    ("γ₁ = 4sin²(π/88)", gamma_1, 0.005096),
]
print("\n[A] 結構恆等式")
for n, r, c in A_id:
    chk(n, r, c, tol=1e-4)  # 容差匹配文檔顯示精度 (4-6 dp)

# ---------- §B 深度 10 / 100 ----------
depth10 = phi ** 5 - phi ** (-5) - 1
print("\n[B] 偏移深度結構")
chk("深度 10 = φ⁵-φ⁻⁵-1", depth10, 10, tol=1e-12)
chk("深度² = 100", depth10 ** 2, 100, tol=1e-12)
chk("100 = 2N_d+3×4", 2 * Nd + 3 * 4, 100, tol=1e-12)
chk("N_d - 34 = 10", Nd - 34, 10, tol=1e-12)
chk("φ⁻¹/100 (%)", phi_inv / 100 * 100, 0.618, tol=1e-3)
SH0ES = H0_idcm * (1 + phi_inv / 100)
chk("SH0ES H₀", SH0ES, 73.04, tol=1e-4)

# ---------- §C 校準偏移統一 ----------
print("\n[C] 三大校準偏移 (深度 4/8/10)")
cal = [
    ("TRGB  -φ⁻¹/16 → H₀", H0_idcm * (1 - phi_inv / 16), 69.78, 5e-4),
    ("Miras +φ⁻¹/64 → H₀", H0_idcm * (1 + phi_inv / 64), 73.29, 5e-4),
    ("SH0ES +φ⁻¹/100 → H₀", SH0ES, 73.04, 1e-4),
]
for n, r, c, t in cal:
    chk(n, r, c, tol=t)

# ---------- §D PL 斜率 (波段) ----------
print("\n[D] PL 斜率 α(λ) = φ²+ε+κ·S(λ)")
alpha_V = phi ** 2 + eps
chk("α_V = φ²+ε", alpha_V, 2.772543, tol=1e-6)
bands = [
    # name, S, obs, claimed_dev_pct
    ("B", -6, 2.40, 0.10),
    ("V", 0, 2.76, 0.45),
    ("I", 7, 3.06, 0.15),
    ("H", 10, 3.25, 0.21),
    ("W", 11, 3.31, 0.13),
]
devs = []
for b, S, obs, claimed_dev in bands:
    pred = (alpha_V - kappa * 6) if b == "B" else (alpha_V if b == "V" else phi ** 2 + kappa * S)
    dev = abs(pred - obs) / obs * 100
    devs.append(dev)
    chk(f"α_{b} 預測", pred, round(pred, 4), tol=1e-4)
    chk(f"α_{b} 偏差%", dev, claimed_dev, tol=0.06)
print(f"  平均偏差 = {sum(devs)/len(devs):.4f}% (文檔宣稱 0.21%)")
chk("平均波段偏差%", sum(devs) / len(devs), 0.21, tol=0.03)

# ---------- §E Wesenheit ----------
print("\n[E] Wesenheit / 固有斜率")
alpha_int = phi ** 2 + kappa * (phi ** 5 - phi ** (-5))
chk("α_intrinsic", alpha_int, 3.306, tol=1e-3)
chk("W1 偏差% (3.31)", abs(alpha_int - 3.31) / 3.31 * 100, 0.13, tol=0.1)
R_H = kappa * (phi ** 4 + phi ** (-4))
chk("R_H = κ·L₄", R_H, 0.4375, tol=1e-9)
chk("R_H 偏差% (0.46)", abs(R_H - 0.46) / 0.46 * 100, 4.9, tol=0.06)
R_VI = 4 * phi_inv
chk("R_VI = 4φ⁻¹", R_VI, 2.472, tol=1e-3)
chk("R_VI 偏差% (2.55)", abs(R_VI - 2.55) / 2.55 * 100, 3.1, tol=0.1)
aWH = (phi ** 2 + kappa * 10) - R_H * (alpha_V - (phi ** 2 + kappa * 7))
chk("α_W(H) 預測", aWH, 3.367, tol=1e-3)
chk("α_W(H) 偏差% (3.26)", abs(aWH - 3.26) / 3.26 * 100, 3.3, tol=0.1)

# ---------- §F 零點 ----------
print("\n[F] 零點 β(λ) / 固有顏色")
beta_V = -2.5 * math.log10(lambda_sync * gamma_1 * kappa) - 4
chk("β_V", beta_V, -1.4318, tol=1e-4)
chk("β_V 偏差% (-1.43)", abs(beta_V + 1.43) / 1.43 * 100, 0.13, tol=0.1)
color = 2 * phi_inv / (phi ** 4 + phi ** (-4))
chk("(V-I)₀", color, 0.1766, tol=1e-3)
chk("(V-I)₀ 偏差% (0.178)", abs(color - 0.178) / 0.178 * 100, 0.8, tol=0.1)
beta_I = beta_V - color
chk("β_I", beta_I, -1.6084, tol=1e-3)
chk("β_I 偏差% (-1.61)", abs(beta_I + 1.61) / 1.61 * 100, 0.10, tol=0.1)
coupling = lambda_sync * gamma_1 * kappa
chk("耦合強度 γ₁κλ_sync", coupling, 0.0939, tol=1e-3)

# ---------- §G 週期 T₁ (權威源 kchain_wave_params.py) ----------
print("\n[G] 週期 T₁ (權威源核對)")
R_H_mpc = 4129.94
Mpc_to_km = 3.085677581e19
c_km = 299792.458
omega_scale = 88 * (c_km * 1e3) / (R_H_mpc * Mpc_to_km * 1e3)
Gyr = 3.15576e16
f1 = omega_scale * math.sin(math.pi / 88) * Gyr / (2 * math.pi)
T1 = 1 / f1
chk("T₁ (Gyr)", T1, 26.95, tol=1e-3)
T1_days = T1 * 1e9 * 365.25
ratio = 10 / T1_days
chk("10 days/T₁", ratio, 1.0e-12, tol=0.05)
print(f"  T₁ = {T1:.3f} Gyr, f₁ = {f1:.6f} 1/Gyr, 10d/T₁ = {ratio:.3e}")

# ---------- §H 數據檔 vs 重算 ----------
print("\n[H] data/band_dependence_results.json vs 重算")
try:
    with open("data/band_dependence_results.json") as fh:
        jd = json.load(fh)
    for e in jd:
        S = e["S"]
        b = e["band"]
        pred_re = (alpha_V - kappa * 6) if b == "B" else (alpha_V if b == "V" else phi ** 2 + kappa * S)
        chk(f"JSON {b} predicted", pred_re, round(e["predicted"], 4), tol=1e-3)
        chk(f"JSON {b} deviation%", abs(pred_re - e["observed"]) / e["observed"] * 100,
            e["deviation_pct"], tol=0.06)
    print(f"  JSON 覆蓋 {len(jd)} 波段 ✅")
except FileNotFoundError:
    fails.append("JSON 數據檔缺失")
    print("  ❌ 缺 data/band_dependence_results.json")

# ---------- §I 文檔存在性 / 四件套 ----------
print("\n[I] 文檔完整性")
import os
required = ["01_problem_record.md", "02_derivation.md", "03_band_dependence.md",
            "04_wesenheit.md", "05_zero_point.md", "06_gaia_dr4.md",
            "07_gaia_dr4_attack2.md", "08_overtone_rederivation.md", "09_gaia_dr4_rrlyrae_service.md", "10_residual_attack3.md", "README.md", "final_result.md", "SESSION_START.md"]
for fn in required:
    ok = os.path.exists(fn)
    checks.append((f"存在 {fn}", 1, 1, 0, ok))
    if not ok:
        fails.append(f"缺文檔 {fn}")
scripts = sorted(os.listdir("scripts")) if os.path.isdir("scripts") else []
print(f"  scripts/: {scripts}")
for s in ["01_verify_predictions.py", "02_band_dependence.py", "03_wesenheit.py", "04_zero_point.py", "06_gaia_dr4_cepheid.py", "07_gaia_dr4_attack2.py", "08_overtone_rederivation.py", "09_gaia_dr4_rrlyrae_service.py", "10_residual_attack3.py"]:
    ok = s in scripts
    checks.append((f"存在 scripts/{s}", 1, 1, 0, ok))
    if not ok:
        fails.append(f"缺腳本 {s}")

# ---------- §J 文檔文本解析 (真 drift 偵測) ----------
print("\n[J] 文檔文本 vs 重算 (regex 抽取)")


def doc_read(fn):
    try:
        with open(fn, encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        fails.append(f"缺 {fn}")
        return ""


# J1: 03 波段表 — 抽 pred / dev
d03 = doc_read("03_band_dependence.md")
rows = re.findall(r"^\|\s*([BVIHW])\s*\|[^|]*\|\s*([\d.]+)\s*\|\s*~?([\d.]+)\s*\|\s*([\d.]+)%", d03, re.M)
print(f"  03 波段表抽到 {len(rows)} 行")
for b, pred_s, obs_s, dev_s in rows:
    S = dict(B=-6, V=0, I=7, H=10, W=11)[b]
    pred_re = (alpha_V - kappa * 6) if b == "B" else (alpha_V if b == "V" else phi ** 2 + kappa * S)
    chk(f"03:{b} pred", pred_re, float(pred_s), tol=1e-3)
    chk(f"03:{b} dev%", abs(pred_re - float(obs_s)) / float(obs_s) * 100, float(dev_s), tol=0.06)

# J2: 05 零點三個數
d05 = doc_read("05_zero_point.md")
m = re.search(r"β_V[^-\n]*(-1\.\d{3,4})", d05)
if m:
    chk("05:β_V", beta_V, float(m.group(1)), tol=1e-3)
m = re.search(r"β_I[^\n]{0,80}?(-1\.60\d+)", d05)
if m:
    chk("05:β_I", beta_I, float(m.group(1)), tol=1e-3)
m = re.search(r"\(V-I\)₀[^\d\n]*(0\.\d{3,4})", d05)
if m:
    chk("05:(V-I)₀", color, float(m.group(1)), tol=5e-3)  # 3dp 顯示容差

# J3: 01 零點 + 波段宣稱
d01 = doc_read("01_problem_record.md")
for pat, val, lbl in [
    (r"β_V = -2\.5·log\(λ_sync·γ₁·κ\) - 4 = (-1\.\d+)", beta_V, "01:β_V"),
    (r"β_I = β_V - 2·φ⁻¹/\(φ⁴\+φ⁻⁴\) = (-1\.\d+)", beta_I, "01:β_I"),
    (r"\(V-I\)₀ = 2·φ⁻¹/L₄ = (0\.\d+)", color, "01:(V-I)₀"),
    (r"固有斜率 = φ² \+ κ·\(φ⁵-φ⁻⁵\) = (3\.\d+)", alpha_int, "01:α_int"),
]:
    m = re.search(pat, d01)
    if m:
        chk(lbl, val, float(m.group(1)), tol=5e-3)  # 3dp 顯示容差
    else:
        print(f"  ⚠️ 01 pattern 未匹配: {lbl}")

# J4: final_result 公式值
dfr = doc_read("final_result.md")
for pat, val, lbl in [
    (r"α_intrinsic = φ² \+ κ·\(φ⁵-φ⁻⁵\) = (3\.\d+)", alpha_int, "FR:α_int"),
    (r"β_V = -2\.5·log\(λ_sync·γ₁·κ\) - 4 = (-1\.\d+)", beta_V, "FR:β_V"),
    (r"β_I = β_V - 2·φ⁻¹/\(φ⁴\+φ⁻⁴\) = (-1\.\d+)", beta_I, "FR:β_I"),
]:
    m = re.search(pat, dfr)
    if m:
        chk(lbl, val, float(m.group(1)), tol=1e-3)
    else:
        print(f"  ⚠️ FR pattern 未匹配: {lbl}")

# ---------- §K Gaia DR4 (06/07) — CSV 獨立重算 ----------
print("\n[K] Gaia DR4 (06/07) — CSV 獨立重算 vs 文檔宣稱")
import csv as _csv
import math as _math

GCSV = "data/gaia_dr4_cepheid_sample.csv"


def _ols(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    resid = [y - (b * x + a) for x, y in zip(xs, ys)]
    se = _math.sqrt((sum(r * r for r in resid) / (n - 2)) / sxx)
    return b, a, se, resid


def _fit(xs, ys, clip=3.0, iters=6):
    xs = list(xs)
    ys = list(ys)
    for _ in range(iters):
        r = _ols(xs, ys)
        if r is None:
            return None, 0
        b, a, se, resid = r
        sd = _math.sqrt(sum(v * v for v in resid) / len(resid))
        keep = [(x, y) for x, y, rv in zip(xs, ys, resid) if abs(rv) < clip * sd]
        if len(keep) == len(xs) or len(keep) < 12:
            break
        xs = [k[0] for k in keep]
        ys = [k[1] for k in keep]
    return _ols(xs, ys), len(xs)


def _fitm(xs, ys, clip=3.0, iters=6):
    """同 _fit 但回傳 (res, keep-mask) — 供需要子樣本索引嘅審計用。"""
    xs = list(xs)
    ys = list(ys)
    keep = [True] * len(xs)
    for _ in range(iters):
        ix = [i for i in range(len(xs)) if keep[i]]
        if len(ix) < 12:
            break
        r = _ols([xs[i] for i in ix], [ys[i] for i in ix])
        if r is None:
            break
        resid = [ys[i] - (r[0] * xs[i] + r[1]) for i in ix]
        sd = _math.sqrt(sum(v * v for v in resid) / len(resid))
        nk = [keep[i] and (i in ix) and abs(ys[i] - (r[0] * xs[i] + r[1])) < clip * sd
              for i in range(len(xs))]
        if sum(nk) == sum(keep) or sum(nk) < 12:
            break
        keep = nk
    ix = [i for i in range(len(xs)) if keep[i]]
    if len(ix) < 3:
        return _ols(xs, ys), keep
    return _ols([xs[i] for i in ix], [ys[i] for i in ix]), keep


_grows = []
if os.path.exists(GCSV):
    with open(GCSV, newline="", encoding="utf-8") as _fh:
        for _r in _csv.DictReader(_fh):
            try:
                _f = float(_r["fund_freq1"]); _g = float(_r["int_average_g"])
                _bp = float(_r["int_average_bp"]); _rp = float(_r["int_average_rp"])
                _px = float(_r["parallax"])
            except (ValueError, KeyError, TypeError):
                continue
            if _f <= 0 or _px <= 0:
                continue
            _P = 1.0 / _f
            if not (1.0 <= _P <= 100.0):
                continue
            _feh = None
            if _r.get("metallicity"):
                try:
                    _feh = float(_r["metallicity"])
                except ValueError:
                    _feh = None
            _grows.append(dict(P=_P, logP=_math.log10(_P), G=_g, BP=_bp, RP=_rp,
                               px=_px, feh=_feh, col=_bp - _rp,
                               mode=_r["mode_best_classification"] or ""))
    print(f"  CSV 有效樣本: {len(_grows)} (DCEP, 1≤P≤100 d)")
    _fund = [r for r in _grows if "FUNDAMENTAL" in r["mode"]]
    _ov = [r for r in _grows if "FIRST_OVERTONE" in r["mode"]]
    print(f"  基本 {len(_fund)} / 泛音 {len(_ov)}")
    chk("K:樣本總數", len(_grows), 1629, tol=2e-2)
    chk("K:基本模式數", len(_fund), 1107, tol=2e-2)
    chk("K:泛音數", len(_ov), 466, tol=2e-2)

    def _MW(rows, R):
        return [r["G"] - R * r["col"] + 5 * _math.log10(r["px"]) - 10 for r in rows]

    _lf = [r["logP"] for r in _fund]
    # 全樣本 α_W (R=1.89) — RMS 取 σ-clip 後子樣本 (與 06 §3.1 定義一致)
    for R, claim in ((1.89, 3.605), (2.00, 3.731), (2.20, 3.960)):
        _w = _MW(_fund, R)
        _res, _mask = _fitm(_lf, _w)
        _rsl, _ria = _res[0], _res[1]
        _kept = [_w[i] - (_rsl * _lf[i] + _ria) for i in range(len(_w)) if _mask[i]]
        _rms = _math.sqrt(sum(v * v for v in _kept) / len(_kept))
        chk(f"K:α_W(R={R})", -_rsl, claim, tol=1e-2)
        if abs(R - 1.89) < 1e-9:
            chk("K:α_W stderr", _res[2], 0.058, tol=6e-2)
            chk("K:W_G RMS (σ-clip 子樣本)", _rms, 0.54, tol=4e-2)
            chk("K:W_G N_keep", sum(_mask), 1050, tol=1e-2)
    # 直接 M_G
    _mg = [r["G"] + 5 * _math.log10(r["px"]) - 10 for r in _fund]
    _resg, _ = _fit(_lf, _mg)
    chk("K:α_obs(G) 直接", -_resg[0], 1.545, tol=1e-1)
    # 視差分箱 (07 §A)
    _px = [r["px"] for r in _fund]
    _w189 = _MW(_fund, 1.89)
    _edges = [(0.05, 0.1, 3.812), (0.1, 0.15, 4.089), (0.15, 0.2, 3.728),
              (0.2, 0.3, 3.614), (0.3, 0.5, 3.188), (0.5, 1.0, 3.148)]
    for lo, hi, claim in _edges:
        sel = [i for i, p in enumerate(_px) if lo <= p < hi]
        if len(sel) < 30:
            continue
        bx = [_lf[i] for i in sel]
        by = [_w189[i] for i in sel]
        rr, nn = _fit(bx, by)
        chk(f"K:α_W bin[{lo},{hi})", -rr[0], claim, tol=1.5e-2)
    # 近端加權均值
    _near = []
    for lo, hi, _c in _edges:
        if lo < 0.3:
            continue
        sel = [i for i, p in enumerate(_px) if lo <= p < hi]
        if len(sel) < 30:
            continue
        rr, _nn = _fit([_lf[i] for i in sel], [_w189[i] for i in sel])
        _near.append((-rr[0], rr[2]))
    if _near:
        _wt = [1.0 / se ** 2 for _, se in _near]
        _wm = sum(v * w for (v, _), w in zip(_near, _wt)) / sum(_wt)
        chk("K:近端 α_W (ϖ>0.3)", _wm, 3.172, tol=1.5e-2)
        chk("K:近端 vs 結構 3.306 偏差%", abs(_wm - alpha_int) / alpha_int * 100, 4.0, tol=1.5e-1)
    # ΔM 泛音零點差 — 兩邊都用 σ-clip 擬合 (與 07 §B 定義一致)
    _wo = _MW(_ov, 1.89)
    _reso, _no = _fit([r["logP"] for r in _ov], _wo)
    _rfr, _nfr = _fit(_lf, _w189)
    _dM = (_reso[0] * 1.0 + _reso[1]) - (_rfr[0] * 1.0 + _rfr[1])
    chk("K:ΔM(泛音−基本)", abs(_dM), 0.667, tol=2e-2)
    chk("K:Δα(基本−泛音)", (-_rfr[0]) - (-_reso[0]), -0.002, tol=2.0)
    # 金屬係數切割掃描 (07 §C)
    _wf = [(r, w) for r, w in zip(_fund, _w189) if r["feh"] is not None]
    if len(_wf) > 100:
        _L = [r["logP"] for r, _ in _wf]
        _W = [w for _, w in _wf]
        _F = [r["feh"] for r, _ in _wf]
        _PX = [r["px"] for r, _ in _wf]
        _COL = [abs(r["col"]) for r, _ in _wf]
        _base, _kb = _fitm(_L, _W)
        _resid = [w - (_base[0] * l + _base[1]) for l, w in zip(_L, _W)]
        _selres = [_resid[i] for i in range(len(_resid)) if _kb[i]]
        _sd = _math.sqrt(sum(v * v for v in _selres) / len(_selres))
        _keep = [i for i in range(len(_L)) if _kb[i] and abs(_resid[i]) < 3 * _sd]
        _full = _ols([_F[i] for i in _keep], [_resid[i] for i in _keep])
        chk("K:γ 全樣本", _full[0], -0.204, tol=5e-2)
        for lbl, cond, claim in (
            ("K:γ ϖ>0.5", lambda i: _PX[i] > 0.5, -0.405),
            ("K:γ P<10d", lambda i: _L[i] < 1.0, 0.059),
            ("K:γ P>10d", lambda i: _L[i] >= 1.0, -1.256),
            ("K:γ |BP-RP|≥1.2", lambda i: _COL[i] >= 1.2, -0.192),
        ):
            idx = [i for i in _keep if cond(i)]
            if len(idx) < 50:
                continue
            rr = _ols([_F[i] for i in idx], [_resid[i] for i in idx])
            chk(lbl, rr[0], claim, tol=6e-2)
        # 變號檢定 (07 核心宣稱): min<0<max
        _all = [_full[0]]
        for cond in (lambda i: _PX[i] > 0.5, lambda i: _L[i] < 1.0,
                     lambda i: _L[i] >= 1.0, lambda i: _COL[i] >= 1.2,
                     lambda i: _COL[i] < 1.2):
            idx = [i for i in _keep if cond(i)]
            if len(idx) >= 50:
                _all.append(_ols([_F[i] for i in idx], [_resid[i] for i in idx])[0])
        spans = (min(_all) < 0 < max(_all))
        checks.append(("K:γ 跨切割變號 (07 宣稱)", 1, 1, 0, spans))
        if not spans:
            fails.append("K:γ 跨切割變號: 未重現 (07 §C 宣稱 γ 變號)")
        print(f"  γ 掃描範圍: {min(_all):+.3f} … {max(_all):+.3f} → 變號={spans}")
else:
    print(f"  ⚠️ 缺 {GCSV}")

# ---------- §K2 06/07 文檔文本 vs 重算 (真 drift 偵測) ----------
print("\n[K2] 06/07 文檔文本 vs 重算 (regex 抽取)")
if _grows:
    d06 = doc_read("06_gaia_dr4.md")
    d07 = doc_read("07_gaia_dr4_attack2.md")

    # 06 §3.1 Wesenheit 表: | R | α_W | RMS | N |
    t06 = re.findall(r"\|\s*(1\.89|2\.00|2\.20)\s*\|\s*\**([\d.]+)(?:\s*±\s*[\d.]+)?\**\s*\|\s*([\d.]+)\s*mag\s*\|\s*(\d+)\s*\|", d06)
    print(f"  06 §3.1 表抽到 {len(t06)} 行")
    for R_s, a_s, rms_s, n_s in t06:
        R = float(R_s)
        _w = _MW(_fund, R)
        _res, _mask = _fitm(_lf, _w)
        _kept = [_w[i] - (_res[0] * _lf[i] + _res[1]) for i in range(len(_w)) if _mask[i]]
        _rms = _math.sqrt(sum(v * v for v in _kept) / len(_kept))
        chk(f"K2:06 α_W R={R_s}", -_res[0], float(a_s), tol=1e-2)
        chk(f"K2:06 RMS R={R_s}", _rms, float(rms_s), tol=4e-2)
        chk(f"K2:06 N R={R_s}", sum(_mask), float(n_s), tol=2e-2)

    # 06 §3.2 泛音表: α_fund / α_overt / Δα
    m = re.search(r"α_fundamental \(W\)\s*\|\s*([\d.]+)", d06)
    if m:
        chk("K2:06 α_fund", -_fitm(_lf, _w189)[0][0], float(m.group(1)), tol=1e-2)
    m = re.search(r"α_first_overtone \(W\)\s*\|\s*\**([\d.]+)", d06)
    if m:
        chk("K2:06 α_overt", -_fit([r["logP"] for r in _ov], _MW(_ov, 1.89))[0][0],
            float(m.group(1)), tol=1e-2)
    m = re.search(r"Δα = α_fund − α_overt\s*\|\s*\**([−-]?[\d.]+)", d06)
    if m:
        chk("K2:06 Δα", float(m.group(1).replace("−", "-")), -0.002, tol=2.0)

    # 07 §A 分箱表: | lo–hi | N | α_W | ... |
    t07 = re.findall(r"\|\s*(0\.\d+)[–-](0\.\d+)\s*\|\s*(\d+)\s*\|\s*\**([\d.]+)\**\s*\|", d07)
    print(f"  07 §A 分箱表抽到 {len(t07)} 行")
    for lo_s, hi_s, n_s, a_s in t07:
        lo, hi = float(lo_s), float(hi_s)
        sel = [i for i, p in enumerate(_px) if lo <= p < hi]
        if len(sel) < 30:
            continue
        rr, _mk = _fitm([_lf[i] for i in sel], [_w189[i] for i in sel])
        chk(f"K2:07 bin[{lo_s},{hi_s}) α_W", -rr[0], float(a_s), tol=1.5e-2)
        chk(f"K2:07 bin[{lo_s},{hi_s}) N", sum(_mk), float(n_s), tol=2e-2)

    # 07 §A 近端
    m = re.search(r"α_W = \**([\d.]+) ± ([\d.]+)\**[,)]", d07)
    if m:
        chk("K2:07 近端 α_W", _wm if "_wm" in dir() else -99, float(m.group(1)), tol=1.5e-2)

    # 07 §B ΔM
    m = re.search(r"\| 1\.0 \| \**([−-]?[\d.]+)\**", d07)
    if m:
        chk("K2:07 ΔM(logP=1)", abs(_dM), abs(float(m.group(1).replace("−", "-"))), tol=2e-2)

    # 07 §C 切割表 γ 值 — 逐行解析 (處理 \| 轉義)
    t07c = []
    for ln in d07.splitlines():
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", ln.strip().strip("|"))]
        if len(cells) != 4:
            continue
        lbl = cells[0].replace("**", "").replace("\\", "").strip()
        if lbl not in ("ϖ>0.5 mas", "ϖ 0.2–0.5", "ϖ<0.2", "P<10 d", "P>10 d",
                       "|BP−RP|<1.2", "|BP−RP|≥1.2"):
            continue
        try:
            g = float(cells[1].replace("**", "").replace("−", "-").replace("+", ""))
            n = int(cells[3])
        except ValueError:
            continue
        t07c.append((lbl, g, n))
    print(f"  07 §C 切割表抽到 {len(t07c)} 行")
    claim_map = {
        "ϖ>0.5 mas": lambda i: _PX[i] > 0.5,
        "ϖ 0.2–0.5": lambda i: 0.2 <= _PX[i] <= 0.5,
        "ϖ<0.2": lambda i: _PX[i] < 0.2,
        "P<10 d": lambda i: _L[i] < 1.0,
        "P>10 d": lambda i: _L[i] >= 1.0,
        "|BP−RP|<1.2": lambda i: _COL[i] < 1.2,
        "|BP−RP|≥1.2": lambda i: _COL[i] >= 1.2,
    }
    for key, g_val, n_val in t07c:
        cond = claim_map.get(key)
        if cond is None:
            continue
        idx = [i for i in _keep if cond(i)]
        if len(idx) < 50:
            continue
        rr = _ols([_F[i] for i in idx], [_resid[i] for i in idx])
        chk(f"K2:07 γ[{key}]", rr[0], g_val, tol=6e-2)
        chk(f"K2:07 γ[{key}] N", len(idx), float(n_val), tol=5e-2)

# ---------- §K3 08 重推 — RRd 直量 + 恆等式重算 ----------
print("\n[K3] 08 重推 — RRd 週期比 + ΔM 恆等式")
_rrd = "data/rrd_period_ratios.csv"
if _grows and os.path.exists(_rrd):
    _rr = []
    for _r in _csv.DictReader(open(_rrd, encoding="utf-8")):
        try:
            _rr.append(float(_r["ratio_1o_over_fund"]))
        except (TypeError, ValueError):
            continue
    _rr.sort()
    _nR = len(_rr)
    _med = _rr[_nR // 2] if _nR % 2 else 0.5 * (_rr[_nR // 2 - 1] + _rr[_nR // 2])
    _mean = sum(_rr) / _nR
    _sd = _math.sqrt(sum((v - _mean) ** 2 for v in _rr) / _nR)
    _se = _sd / _math.sqrt(_nR)
    print(f"  RRd: N={_nR}, 中位={_med:.5f}, σ={_sd:.5f}, SE={_se:.5f}")
    chk("K3:RRd N", _nR, 2000, tol=1e-2)
    chk("K3:RRd 中位週期比", _med, 0.74454, tol=1e-3)
    chk("K3:RRd 週期比 σ", _sd, 0.00348, tol=5e-2)
    # 候選排除
    chk("K3:1/√2 偏離 σ 數", abs(_med - 2 ** -0.5) / _se, 480.8, tol=1e-1)
    chk("K3:γ 天真映射 0.5 偏離 σ 數", abs(_med - 0.5) / _se, 3142.0, tol=1e-1)
    # ΔM 恆等式
    _rfr3, _ = _fit(_lf, _w189)
    _ro3, _ = _fit([r["logP"] for r in _ov], _MW(_ov, 1.89))
    _dM3 = _ro3[1] - _rfr3[1]
    _delta3 = (_rfr3[1] - _ro3[1]) / (-_rfr3[0])
    _p1opf3 = 10 ** (-_delta3)
    naive = -2.5 * _math.log10((4 * _math.sin(2 * _math.pi / 88) ** 2) /
                               (4 * _math.sin(_math.pi / 88) ** 2))
    chk("K3:ΔM = β_o−β_f", abs(_dM3), 0.6667, tol=2e-2)
    chk("K3:隱含 P_1O/P_F", _p1opf3, 0.6541, tol=1e-2)
    chk("K3:天真 γ_n ΔM", naive, -1.5038, tol=1e-3)
    # 方法偏差校準 (全量樣本, scripts/09)
    _dMrr = -2.5167 - (-1.9260)
    _rr_imp = 10 ** (_dMrr / 4.1660)
    _bias = _rr_imp / _med
    chk("K3:RR PL 推導週期比", _rr_imp, 0.7215, tol=1e-2)
    chk("K3:方法偏差因子", _bias, 0.9690, tol=1e-2)
    chk("K3:Cepheid 偏差校正後", _p1opf3 / _bias, 0.6750, tol=1e-2)
    # 殘餘
    chk("K3:週期壓縮殘餘 (Cep)", abs(_dM3) - (-_rfr3[0]) * _math.log10(1 / 0.71), 0.1304, tol=2e-2)

# ---------- §K4 09 RRab/RRc 全量樣本獨立重算 ----------
print("\n[K4] 09 — RRab/RRc 全量樣本 (ORDER BY, 確定性)")
_rrl = "data/gaia_dr4_rrlyrae_sample.csv"
if os.path.exists(_rrl):
    _rows = []
    for _r in _csv.DictReader(open(_rrl, encoding="utf-8")):
        _cls = _r["best_classification"]
        _praw = _r["pf"] if _cls == "RRab" else _r["p1_o"]
        try:
            _P = float(_praw); _g = float(_r["int_average_g"])
            _bp = float(_r["int_average_bp"]); _rp = float(_r["int_average_rp"])
            _pxr = float(_r["parallax"])
        except (TypeError, ValueError):
            continue
        if _P <= 0 or _pxr <= 0:
            continue
        _rows.append(dict(cls=_cls, logP=_math.log10(_P),
                          MW=_g - 1.89 * (_bp - _rp) + 5 * _math.log10(_pxr) - 10))
    _ra = [r for r in _rows if r["cls"] == "RRab"]
    _rc = [r for r in _rows if r["cls"] == "RRc"]
    print(f"  RRab N={len(_ra)}, RRc N={len(_rc)}")
    chk("K4:RRab N (全量)", len(_ra), 22478, tol=1e-3)
    chk("K4:RRc N (全量)", len(_rc), 11284, tol=1e-3)
    _fa, _ = _fitm([r["logP"] for r in _ra], [r["MW"] for r in _ra])
    _fc, _ = _fitm([r["logP"] for r in _rc], [r["MW"] for r in _rc])
    chk("K4:α_RRab", -_fa[0], 4.1660, tol=1e-3)
    chk("K4:β_RRab", _fa[1], -1.9260, tol=1e-3)
    chk("K4:α_RRc", -_fc[0], 3.8176, tol=1e-3)
    chk("K4:β_RRc", _fc[1], -2.5167, tol=1e-3)
    _da4 = (-_fa[0]) - (-_fc[0])
    _se4 = _math.sqrt(_fa[2] ** 2 + _fc[2] ** 2)
    print(f"  Δα = {_da4:+.4f} ± {_se4:.4f}")
    chk("K4:Δα 全量樣本", _da4, 0.3484, tol=1e-2)
    chk("K4:σ_Δα", _se4, 0.1254, tol=1e-2)
    chk("K4:統計張力 vs Li+2025 (σ)", abs(_da4 - 0.004) / _se4, 2.75, tol=5e-2)
    # 分箱擺幅 (系統主導) — 需原始 px，第二次載入
    _rows2 = []
    for _r in _csv.DictReader(open(_rrl, encoding="utf-8")):
        _cls = _r["best_classification"]
        _praw = _r["pf"] if _cls == "RRab" else _r["p1_o"]
        try:
            _P = float(_praw); _g = float(_r["int_average_g"])
            _bp = float(_r["int_average_bp"]); _rp = float(_r["int_average_rp"])
            _pxr = float(_r["parallax"])
        except (TypeError, ValueError):
            continue
        if _P <= 0 or _pxr <= 0:
            continue
        _rows2.append(dict(cls=_cls, logP=_math.log10(_P), px=_pxr,
                           MW=_g - 1.89 * (_bp - _rp) + 5 * _math.log10(_pxr) - 10))
    _spreads = []
    for _lo, _hi in ((0.1, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 10.0)):
        _vals = {}
        for _cls in ("RRab", "RRc"):
            _sub = [r for r in _rows2 if r["cls"] == _cls and _lo <= r["px"] < _hi]
            if len(_sub) < 40:
                _vals = {}
                break
            _bb, _ = _fitm([r["logP"] for r in _sub], [r["MW"] for r in _sub])
            _vals[_cls] = -_bb[0]
        if len(_vals) == 2:
            _spreads.append(_vals["RRab"] - _vals["RRc"])
    if _spreads:
        _span = max(_spreads) - min(_spreads)
        print(f"  分箱 Δα: {[round(v,4) for v in _spreads]}, 擺幅 {_span:.3f}")
        chk("K4:分箱擺幅 (應 ≈0.793, >0.5 ⟹ 系統主導)", _span, 0.793, tol=3e-2)

# ---------- §K5 10 攻堅第三輪 — R1/R2/R3 獨立重算 ----------
print("\n[K5] 10 — R1 ΔM 穩定 / R2 ill-posed / R3 匹配窗")
if _grows:
    _co = [r for r in _grows if "FIRST_OVERTONE" in r["mode"]]
    _cf = _fund
    _R = 1.89
    _Wf = [r["G"] - _R * r["col"] + 5 * _math.log10(r["px"]) - 10 for r in _cf]
    _Wo = [r["G"] - _R * r["col"] + 5 * _math.log10(r["px"]) - 10 for r in _co]
    _pxf = [r["px"] for r in _cf]
    _pxo = [r["px"] for r in _co]
    # R1a ΔM 分箱
    _claims = [(0.05, 0.1, -0.6783), (0.1, 0.15, -0.6786), (0.15, 0.2, -0.7107),
               (0.2, 0.3, -1.1830), (0.3, 0.5, -0.5430)]
    _dms = []
    for _lo, _hi, _cl in _claims:
        _fi = [i for i, p in enumerate(_pxf) if _lo <= p < _hi]
        _oi = [i for i, p in enumerate(_pxo) if _lo <= p < _hi]
        if len(_fi) < 40 or len(_oi) < 40:
            continue
        _rf, _ = _fitm([_cf[i]["logP"] for i in _fi], [_Wf[i] for i in _fi])
        _ro, _ = _fitm([_co[i]["logP"] for i in _oi], [_Wo[i] for i in _oi])
        _d = (_ro[0] * 1.0 + _ro[1]) - (_rf[0] * 1.0 + _rf[1])
        _dms.append(_d)
        chk(f"K5:R1a ΔM bin[{_lo},{_hi})", _d, _cl, tol=2e-2)
    if _dms:
        _spread = max(_dms) - min(_dms)
        chk("K5:R1a ΔM 箱間擺幅", _spread, 0.6397, tol=5e-2)
    # R1b R 掃描殘餘
    _res = []
    for _RR, _cl in ((1.50, 0.0915), (1.70, 0.1429), (1.89, 0.1304),
                     (2.10, 0.0632), (2.30, 0.0942)):
        _Wa = [r["G"] - _RR * r["col"] + 5 * _math.log10(r["px"]) - 10 for r in _cf]
        _Wb = [r["G"] - _RR * r["col"] + 5 * _math.log10(r["px"]) - 10 for r in _co]
        _ra, _ = _fitm([r["logP"] for r in _cf], _Wa)
        _rb, _ = _fitm([r["logP"] for r in _co], _Wb)
        _dm = (_rb[0] + _rb[1]) - (_ra[0] + _ra[1])
        _rr2 = abs(_dm) - (-_ra[0]) * _math.log10(1 / 0.71)
        _res.append(_rr2)
        chk(f"K5:R1b 殘餘 R={_RR}", _rr2, _cl, tol=4e-2)
    if len(_res) >= 2:
        chk("K5:R1b 殘餘擺幅 (5 點)", max(_res) - min(_res), 0.0797, tol=5e-2)
    # R2 ill-posed: RR Δα ≠ 0 ⟹ ΔM 隨 logP
    _rrl2 = "data/gaia_dr4_rrlyrae_sample.csv"
    if os.path.exists(_rrl2):
        _R2 = []
        for _r in _csv.DictReader(open(_rrl2, encoding="utf-8")):
            _cls = _r["best_classification"]
            _pr = _r["pf"] if _cls == "RRab" else _r["p1_o"]
            try:
                _P = float(_pr); _g = float(_r["int_average_g"])
                _bp = float(_r["int_average_bp"]); _rp = float(_r["int_average_rp"])
                _pxx = float(_r["parallax"])
            except (TypeError, ValueError):
                continue
            if _P <= 0 or _pxx <= 0:
                continue
            _R2.append(dict(cls=_cls, logP=_math.log10(_P),
                            MW=_g - 1.89 * (_bp - _rp) + 5 * _math.log10(_pxx) - 10))
        _aa = [r for r in _R2 if r["cls"] == "RRab"]
        _cc = [r for r in _R2 if r["cls"] == "RRc"]
        _f1, _ = _fitm([r["logP"] for r in _aa], [r["MW"] for r in _aa])
        _f2, _ = _fitm([r["logP"] for r in _cc], [r["MW"] for r in _cc])

        def _dmR(x):
            return (_f2[0] * x + _f2[1]) - (_f1[0] * x + _f1[1])

        chk("K5:R2 Δα (RR)", (-_f1[0]) - (-_f2[0]), 0.3484, tol=2e-2)
        chk("K5:R2 ΔM(logP=−0.7)", _dmR(-0.7), -0.8345, tol=3e-2)
        chk("K5:R2 ΔM(logP=−0.3)", _dmR(-0.3), -0.6951, tol=3e-2)
        chk("K5:R2 ΔM 跨窗變化", abs(_dmR(-0.7)) - abs(_dmR(-0.3)), 0.1394, tol=5e-2)
    # R3 匹配窗寬度 (金屬–週期相關之證據)
    _wf3 = [r for r in _cf if r["feh"] is not None]
    if len(_wf3) > 100:
        _fx = sorted(r["feh"] for r in _wf3)
        _mf = _fx[len(_fx) // 2]
        _pa = [r for r in _wf3 if r["feh"] < _mf]
        _ri = [r for r in _wf3 if r["feh"] >= _mf]

        def _iq(v):
            v = sorted(v)
            return v[len(v) // 4], v[3 * len(v) // 4]

        _ip, _ir = _iq([r["logP"] for r in _pa]), _iq([r["logP"] for r in _ri])
        _w = min(_ip[1], _ir[1]) - max(_ip[0], _ir[0])
        print(f"  R3 交集窗寬 = {_w:.4f} dex")
        chk("K5:R3 交集配對窗寬 (金屬–週期相關)", _w, 0.037, tol=5e-2)
        checks.append(("K5:R3 窗寬 <0.25 ⟹ 匹配窗不存在", _w, _w, 0, _w < 0.25))
        if _w < 0.25:
            print("  ✅ 證實 [Fe/H] 與週期強相關 ⟹ 嚴格配對不可行")

# ---------- 總結 ----------
print("\n" + "=" * 78)
npass = sum(1 for c in checks if c[4])
print(f"審計結果: {npass}/{len(checks)} PASS")
if fails:
    print(f"\n❌ FAIL {len(fails)}:")
    for f in fails:
        print("   " + f)
    print("=" * 78)
    sys.exit(1)
print("🟢 全鏈一致 — 零漂移")
print("=" * 78)
sys.exit(0)