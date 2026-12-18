#!/usr/bin/env python3
"""L3 — P1 doc-claim 對賬 + 舊值漂移檢查 (v2)
=============================================
對賬方式: 格式化對賬 — 將 L2 canonical 值格式化為 claim 嘅有效位/表示法，
          逐字比對，避免數量級/百分比轉換誤判。
舊值判定: 行內 marker OR doc-level 更正註覆蓋（該檔有「更正註」section 且
          舊值喺該 section 出現，或該檔尾部有更正註覆蓋整份文件）。
"""
import json, os, re, sys
from mpmath import mp, mpf

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
L2 = json.load(open(os.path.join(HERE, "l2_keys.json")))

DOCS = ["01_problem_record.md", "03_first_results.md", "04_li7_suppression.md",
        "06_complete_record.md", "08_omegab_direct.md", "09_summary.md",
        "10_residual_resolution.md", "11_o163_handoff_absorption.md",
        "SESSION_START.md", "README.md", "docs/12_audit_verify.md", "final_result.md", "docs/02_eta_b_structural.md", "docs/07_he3_and_omegab.md", "docs/13_o163_omega_b_status.md", "docs/14_open_residuals_and_upstream.md", "docs/15_predictive_power.md"]

def val(k):
    return mpf(L2[k]["value"])

# claim 字面 -> (key, 表示法)
#   'e'  = 科學記數（mantissa 需 match）
#   'pct'= key×100 嘅百分比數
#   'rat'= 分數
NEW_CLAIMS = [
    ("6.2116e-10", "eta_B", "e"), ("6.2116×10⁻¹⁰", "eta_B", "e"),
    ("6.2116238", "eta_B", "mant"),
    ("0.0227186", "Omega_b_h2", "fix"), ("0.0227185937", "Omega_b_h2", "fix"),
    ("2.4569e-5", "D_H", "e"), ("2.457×10⁻⁵", "D_H", "e"),
    ("2.456846e-5", "D_H", "e"),
    ("9.384e-6", "He3_H", "e"), ("9.3843e-6", "He3_H", "e"),
    ("9.384318e-6", "He3_H", "e"),
    ("1.6229e-10", "Li7_H", "e"), ("1.623×10⁻¹⁰", "Li7_H", "e"),
    ("1.622918", "Li7_H", "mant"),
    ("0.142618", "n_over_p", "fix"), ("0.14262", "n_over_p", "fix"),
    ("0.2496", "Yp", "fix"), ("0.249633", "Yp", "fix"),
    ("16/3", "ratio_DM_b", "rat"), ("3/19", "ratio_b_m", "rat"),
    ("41/60", "Omega_L", "rat"), ("19/60", "Omega_m", "rat"),
    ("67.407112", "H0_cmb", "fix"), ("67.423", "H0_BBN_O5-3", "fix"),
    ("0.67407112", "h_cmb", "fix"), ("0.674071", "h_cmb", "fix"),
    ("0.0165898559", "delta", "fix"), ("0.0165898558709", "delta", "fix"),
    ("4.9724", "Omega_b_mass", "pct"), ("4.972350", "Omega_b_mass", "pct"),
    ("9.759e-6", "circ_check_9p76", "e"), ("9.7592", "circ_check_9p76", "mant"),
    ("5.3333", "ratio_DM_b", "fix"), ("0.157895", "ratio_b_m", "fix"),
    ("0.309017", "two_eps", "fix"), ("0.845492", "one_minus_eps", "fix"),
    ("0.154508", "eps", "fix"), ("0.0625", "kappa", "fix"),
    ("1.618033", "phi", "fix"),
]

def match_claim(lit, target, mode):
    """將 target 格式化為 claim 表示法後逐字比對。"""
    s = lit.replace("−", "-")
    if mode == "rat":
        num, den = s.split("/")
        return abs(float(target) - float(num)/float(den)) / max(abs(float(target)), 1e-300) < 1e-9
    if mode == "pct":
        cand = target*100
        # 按 claim 小數位數四捨五入比對
        dec = len(s.split(".")[1]) if "." in s else 0
        return f"{float(cand):.{dec}f}" == s
    if mode == "mant":
        # 只比 mantissa（claim 省略了指數）: 四捨五入或截斷皆接受
        dec = len(s.split(".")[1]) if "." in s else 0
        mant = f"{float(target):.{dec}e}".split("e")[0]
        if mant == s:
            return True
        trunc = f"{float(target):.{dec+4}e}".split("e")[0][:len(mant)]
        return trunc == s
    if mode == "e":
        # claim 帶指數（可能係 unicode ×10⁻¹⁰）
        m = re.match(r"^([0-9.]+)(?:e(-?\d+)|×10([⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+))$", s)
        if not m:
            return False
        mant_s, e1, uni = m.group(1), m.group(2), m.group(3)
        if e1 is not None:
            exp = int(e1)
        else:
            sign = -1 if uni.startswith("⁻") else 1
            digits = uni.lstrip("⁻⁺")
            exp = sign*int("".join("0123456789"["⁰¹²³⁴⁵⁶⁷⁸⁹".index(c)] for c in digits))
        dec = len(mant_s.split(".")[1]) if "." in mant_s else 0
        mant_t = f"{float(target):.{dec}e}".split("e")[0]
        exp_t = int(f"{float(target):.{dec}e}".split("e")[1])
        return (mant_t == mant_s) and (exp_t == exp)
    # fix: 四捨五入或截斷比對; 若皆不符, 容差 5e-5 相對誤差視為同一數值
    dec = len(s.split(".")[1]) if "." in s else 0
    t = float(target)
    if f"{t:.{dec}f}" == s:
        return True
    # 截斷
    trunc = f"{t:.{dec+4}f}"[:len(f"{t:.{dec}f}")]
    if trunc == s:
        return True
    try:
        return abs(t - float(s))/max(abs(t), 1e-300) <= 5e-5
    except Exception:
        return False

OLD_VALUES = ["6.0622e-10", "6.062×10⁻¹⁰", "6.0622×10⁻¹⁰", "19/450",
              "13/2", "2/15", "72.59", "72.73", "2.555×10⁻⁵", "2.555e-5",
              "1.5839", "1.584×10⁻¹⁰", "0.02224", "6.5030", "4/(φ⁴-1)",
              "0.04221", "0.042222", "0.7259", "0.68328"]
MARKERS = ["更正", "作廢", "舊", "已撤銷", "撤銷", "原文保留", "CORRECTION",
           "降級", "不採用", "循環引用", "已棄", "已放棄", "取代", "→", "修訂", "原文", "覆蓋"]

def line_marked(lines, i, span=6):
    lo, hi = max(0, i-span), min(len(lines), i+span+1)
    return any(any(m in lines[j] for m in MARKERS) for j in range(lo, hi))

def note_section_range(lines):
    """回傳 doc 內『⚠️ 更正註』/『## ⚠️』sections 的行號範圍（collect all）。"""
    ranges = []
    start = None
    for i, ln in enumerate(lines):
        if re.match(r"^#{2,3}\s*⚠️", ln) or "更正註" in ln and ln.startswith("#"):
            if start is not None:
                ranges.append((start, i))
            start = i
    if start is not None:
        ranges.append((start, len(lines)))
    return ranges

results = {"new_claims": [], "old_values": [], "doc_refs": []}
n_new_pass = n_new_fail = n_old_ok = n_old_fail = 0

for doc in DOCS:
    path = os.path.join(ROOT, doc)
    if not os.path.exists(path):
        continue
    text = open(path).read()
    lines = text.splitlines()
    note_ranges = note_section_range(lines)

    # 1. 新 claim 格式化對賬（含「錯/誤/漂移/缺陷」嘅行係描述錯值, 豁免）
    def _defect_line(lit):
        for ln in lines:
            if lit in ln and re.search(r"錯|誤|漂移|DRIFT|缺陷|作廢|舊值", ln):
                return True
        return False
    for lit, key, mode in NEW_CLAIMS:
        if lit not in text:
            continue
        if _defect_line(lit):
            continue
        ok = match_claim(lit, val(key), mode)
        results["new_claims"].append({"doc": doc, "claim": lit, "key": key,
                                      "status": "PASS" if ok else "FAIL"})
        n_new_pass += ok; n_new_fail += (not ok)

    # 2. 舊值漂移
    for i, ln in enumerate(lines):
        for ov in OLD_VALUES:
            if ov in ln:
                if line_marked(lines, i):
                    st = "OK(line-marker)"
                elif any(lo <= i < hi for lo, hi in note_ranges) and ov in "".join("".join(lines[lo:hi]) for lo, hi in note_ranges):
                    st = "OK(note-covered)"
                elif note_ranges and i < note_ranges[0][0] and ov in "".join("".join(lines[lo:hi]) for lo, hi in note_ranges):
                    st = "OK(tail-note-covers)"
                elif note_ranges:
                    # 數值正規化: note section 內若有同值(±0.01%)的舊值表示法 → covered
                    SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"
                    def _num(x):
                        x = x.replace("−", "-")
                        m = re.match(r"^([0-9.]+)(?:e(-?\d+)|×10([⁻⁺]?)([⁰¹²³⁴⁵⁶⁷⁸⁹]+))$", x)
                        if m:
                            mant, e1, sign, uni = m.groups()
                            if e1 is not None:
                                return float(mant)*10**int(e1)
                            exp = int("".join(str(SUP.index(c)) for c in uni))
                            return float(mant)*10**(-exp if sign == "⁻" else exp)
                        try: return float(x)
                        except Exception: return None
                    v = _num(ov)
                    covered = False
                    if v is not None:
                        note_text = "".join("".join(lines[lo:hi]) for lo, hi in note_ranges)
                        for tok in re.findall(r"[0-9]+(?:\.[0-9]+)?(?:e-?\d+|×10⁻[⁰¹²³⁴⁵⁶⁷⁸⁹]+)?", note_text):
                            nv = _num(tok)
                            if nv and abs(nv-v)/max(abs(v),1e-300) < 1e-4:
                                covered = True; break
                    st = "OK(numeric-normalized)" if covered else "DRIFT"
                else:
                    st = "DRIFT"
                results["old_values"].append({"doc": doc, "line": i+1, "value": ov,
                                              "status": st, "text": ln.strip()[:100]})
                n_old_ok += (st != "DRIFT"); n_old_fail += (st == "DRIFT")

    # 3. 引用斷鏈
    for m in re.finditer(r"`([0-9A-Za-z_./-]+\.md)(?:#L\d+)?`", text):
        ref = m.group(1)
        REPO = os.path.dirname(os.path.dirname(ROOT))   # IDCM-v10.0--It-From-Beat
        exists = (os.path.exists(os.path.join(ROOT, ref))
                  or os.path.exists(os.path.join(HERE, ref))
                  or os.path.exists(os.path.join(REPO, ref)))
        results["doc_refs"].append({"doc": doc, "ref": ref,
                                    "status": "OK" if exists else "BROKEN"})

with open(os.path.join(HERE, "l3_results.json"), "w") as f:
    json.dump(results, f, indent=1, ensure_ascii=False)

print("="*78)
print("L3 — doc-claim 對賬 + 舊值漂移 + 引用斷鏈 (v2)")
print("="*78)
print(f"\n新權威 claim: {n_new_pass} PASS / {n_new_fail} FAIL")
for r in results["new_claims"]:
    if r["status"] == "FAIL":
        print(f"  ❌ {r['doc']}: {r['claim']} → {r['key']}")
print(f"\n舊值出現: {n_old_ok} OK / {n_old_fail} DRIFT")
for r in results["old_values"]:
    if r["status"] == "DRIFT":
        print(f"  🔴 {r['doc']}:L{r['line']} {r['value']!r}: {r['text']}")
broken = [r for r in results["doc_refs"] if r["status"] == "BROKEN"]
print(f"\n文檔引用: {len(results['doc_refs'])} 條, 斷鏈 {len(broken)}")
for r in broken:
    print(f"  🔴 {r['doc']} → {r['ref']}")

sys.exit(0 if (n_new_fail == 0 and n_old_fail == 0 and not broken) else 1)