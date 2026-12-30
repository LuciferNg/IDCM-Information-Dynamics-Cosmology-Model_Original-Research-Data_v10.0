#!/usr/bin/env python3
"""l3_doc_crosscheck.py — O1/edge-length 文檔 claim 對賬 (L3) + A8a 舊值標註掃描
================================================================================
硬規則:
  · 期望值**只可來自 L2**（data/l2_independent_verify.json）— 禁抄 docs 內數字（自我確認）
  · 唯讀：唔改任何 doc
  · 細整數 claim 用 anchor 窗口（§3.6 零鑑別力閘）
  · 分兩類 report: (A) 真值 claims  (B) 舊值出現點是否帶標註（§4.7b / A8a）
"""
import os, re, json, sys
from mpmath import mp, mpf

mp.dps = 40
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L2 = json.load(open(os.path.join(BASE, "data", "l2_independent_verify.json")))
D = {}
for k, v in L2["derived"].items():
    if isinstance(v, list):
        continue
    try:
        D[k] = mpf(v)
    except (ValueError, TypeError):
        continue  # 布林／字串類（如 vertex_to_face_center_all_equal）不入數值池

DOCS = ["01_problem_record.md", "02_results.md", "03_delta_closure.md",
        "04_audit_full.md", "05_closeout.md", "06_open_problems.md",
        "SESSION_START.md", "final_result.md", "07_r2_upstream_fix_spec.md",
        "problem_start.md", "README.md"]

def txt(fn):
    p = os.path.join(BASE, fn)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

def norm(s):
    return s.replace("\u2212", "-")

def toks(s):
    """抽數（保留符號；e-記法歸一；千分位）"""
    s = norm(s)
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", s)
    out = []
    for m in re.finditer(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d{1,3})?", s):
        try: out.append(mpf(m.group()))
        except Exception: pass
    return out

def near(t, tt, tol, mode="rel"):
    if mode == "rel":
        if tt == 0: return any(abs(v) == 0 for v in t)
        return any(abs(v - tt) / abs(tt) <= tol for v in t)
    if mode == "abs":
        return any(abs(v - tt) <= tol for v in t)
    raise ValueError(mode)

# ══════════ (A) 真值 claims ══════════
# (doc, L2key, 顯示值字串樣式, tol, mode, anchor)
CLAIMS = [
    # ── 06_open_problems.md §10 核心數值表（全部 L2 真值）
    ("06_open_problems.md", "coldspot_delta3_deg", "15.108515743685", "1e-6", "rel", "δ3（到最近頂點）"),
    ("06_open_problems.md", "coldspot_delta5_true_deg", "26.092793263299", "1e-6", "rel", "δ5（到最近**真** 5-fold 軸）"),
    ("06_open_problems.md", "theta_120_deg", "26.091357144485", "1e-6", "rel", "θ = arccos(cos²δ3 − sin²δ3/2)"),
    ("06_open_problems.md", "axis_3_5_angle_deg", "37.377368140650", "1e-6", "rel", "頂點→最近真面中心"),
    ("06_open_problems.md", "old_axis_to_true_face_min_deg", "26.565051177", "1e-6", "rel", "舊軸 `(0,±1,±φ)` → 最近真面中心"),
    ("06_open_problems.md", "old_axis_to_vertex_min_deg", "10.8123", "1e-5", "rel", "舊軸 `(0,±1,±φ)` → 最近頂點"),
    ("06_open_problems.md", "true_orbit_nn_deg", "19.468188878198", "1e-6", "rel", "**真 A₅ orbit**"),
    ("06_open_problems.md", "d3_plus_d5_true_deg", "41.201309007", "1e-6", "rel", "δ3 + δ5（真）"),
    ("06_open_problems.md", "d3_plus_d5_oldaxis_deg", "37.759454", "1e-6", "rel", "δ3 + δ5（舊軸）"),
    ("06_open_problems.md", "a5_nodes_nn_mean_deg", "26.091345605050", "1e-6", "rel", "現存 `a5_nodes.txt`"),
    ("06_open_problems.md", "a5_cycles", None, None, None, None),
    ("06_open_problems.md", "true_group_size", "60", "0", "abs", "真 A₅ 群大小"),
    ("06_open_problems.md", "a5_nodes_delta3_cluster_count", "4", "0", "abs", "a5_nodes_delta3_cluster_count"),
    ("06_open_problems.md", "group_angle_distinct_count", "37", "0", "abs", "真 A₅ 群角距離相異值"),
    ("06_open_problems.md", "dodeca_edge_angle_deg", "41.8103148957786", "1e-6", "rel", "dodecahedron 邊長角"),
    ("06_open_problems.md", "a5_short_edge_count", "60", "0", "abs", "短邊數 / 長邊數"),
    ("06_open_problems.md", "a5_cycle3_count", "20", "0", "abs", "3-cycle 數（長度）"),
    ("06_open_problems.md", "a5_cycle5_count", "12", "0", "abs", "5-cycle 數（長度）"),
    # ── 02_results.md（歷史：真值 26.091346 / 26.091357 / 15.1085）
    ("02_results.md", "a5_nodes_nn_mean_deg", "26.091346", "1e-6", "rel", "26.091346"),
    ("02_results.md", "theta_120_deg", "26.091357", "1e-6", "rel", "26.091357"),
    ("02_results.md", "coldspot_delta3_deg", "15.1085", "1e-4", "rel", "15.1085"),
    # ── 03_delta_closure.md（原文 + §7 更正節真值）
    ("03_delta_closure.md", "coldspot_delta3_deg", "15.108516", "1e-6", "rel", "δ3 (到頂點)"),
    ("03_delta_closure.md", "axis_3_5_angle_deg", "37.3774", "1e-5", "rel", "軸角 3-5"),
    ("03_delta_closure.md", "coldspot_delta5_true_deg", "26.09279326", "1e-6", "rel", "δ5 (到面) = 22.650938"),
    ("03_delta_closure.md", "d3_plus_d5_true_deg", "41.201309", "1e-5", "rel", "δ3+δ5 = **41.201309"),
    # ── 01_problem_record.md（§開放問題整理真值表）
    ("01_problem_record.md", "coldspot_delta3_deg", "15.108515744", "1e-6", "rel", "15.108515744"),
    ("01_problem_record.md", "coldspot_delta5_true_deg", "26.09279326", "1e-6", "rel", "26.09279326"),
    ("01_problem_record.md", "a5_nodes_nn_mean_deg", "26.091346", "1e-6", "rel", "26.091346"),
    ("01_problem_record.md", "theta_120_deg", "26.091357", "1e-6", "rel", "26.091357"),
    ("01_problem_record.md", "true_orbit_nn_deg", "19.4682", "1e-4", "rel", "19.4682"),
    # ── 05_closeout.md（cross-reference 真值）
    ("05_closeout.md", "old_axis_to_true_face_min_deg", "26.5651", "1e-4", "rel", "26.5651"),
    ("05_closeout.md", "coldspot_delta5_true_deg", "26.09279326", "1e-6", "rel", "26.09279326"),
    ("05_closeout.md", "true_orbit_nn_deg", "19.4682", "1e-4", "rel", "19.4682"),
    ("05_closeout.md", "d3_plus_d5_true_deg", "41.2013", "1e-4", "rel", "41.2013"),
    # ── SESSION_START.md（⚠️ 更正對照表）
    ("SESSION_START.md", "coldspot_delta5_true_deg", "26.09279326", "1e-6", "rel", "26.09279326"),
    ("SESSION_START.md", "true_orbit_nn_deg", "19.4682", "1e-4", "rel", "19.4682"),
    ("SESSION_START.md", "old_axis_to_true_face_min_deg", "26.565", "1e-4", "rel", "26.565"),
    ("SESSION_START.md", "d3_plus_d5_true_deg", "41.2013", "1e-4", "rel", "41.2013"),
    # ── final_result.md（附註真值）
    ("final_result.md", "a5_nodes_nn_mean_deg", "26.091346", "1e-6", "rel", "26.091346"),
    # ── 04_audit_full.md（原文 + 2026-11-04 補充節）
    ("04_audit_full.md", "a5_nodes_nm_mean_deg" if False else "a5_nodes_nn_mean_deg", "26.091346", "1e-6", "rel", "26.091346"),
    ("04_audit_full.md", "coldspot_delta5_true_deg", "26.09279326", "1e-6", "rel", "26.09279326"),
    ("04_audit_full.md", "d3_plus_d5_true_deg", "41.201309", "1e-5", "rel", "41.201309"),
    # ── 06 §10.4b MR4/MR5 解答
    ("06_open_problems.md", "coldspot_delta2_deg", "9.7340944390991", "1e-6", "rel", "δ2（冷斑到最近 **2-fold 邊中點軸**）"),
    ("06_open_problems.md", "mr4_2delta2_deg", "19.4681888781982", "1e-6", "rel", "2δ2（= 真 orbit 最近鄰 = 180° 旋轉角距離）"),
    ("06_open_problems.md", "input_edge_axis_count", "30", "0", "abs", "邊中點軸數（2-fold）"),
    # ── final_result.md 重寫後（最終態）
    # ── 07_r2_upstream_fix_spec.md（O1R2 規格）
    ("07_r2_upstream_fix_spec.md", "axis_3_5_angle_deg", "37.377368140650", "1e-6", "rel", "單一值 **37.377368140650°**"),
    ("07_r2_upstream_fix_spec.md", "old_axis_to_true_face_min_deg", "26.5651", "1e-4", "rel", "距最近**真**面中心"),
    ("07_r2_upstream_fix_spec.md", "coldspot_delta3_deg", "15.108515743685", "1e-6", "rel", "單一值 15.108515743685°"),
    # ── 06 §7b（O1R1 判定）
    ("06_open_problems.md", "r1_pool_size", "143", "0", "abs", "143 個**事前指定**無量綱結構池"),
    ("06_open_problems.md", "r1_total_checks", "858", "0", "abs", "**858 次檢驗**"),
    # ── 2026-11-04 audit r4 新增（Q2 更正 + 首階殼層 + 偏差精算）──
    ("01_problem_record.md", "theta_144_from_d5_deg", "49.454559", "1e-7", "rel",
     "α=144° → **49.454559**"),
    ("04_audit_full.md", "theta_120_minus_obs_deg", "0.00001114", "5e-4", "rel",
     "偏差 0.00001114°"),
    # ── 四件套補齊（problem_start.md / README.md）──
    ("problem_start.md", "theta_120_deg", "26.0913571445", "1e-6", "rel", "26.0913571445°"),
    ("problem_start.md", "coldspot_delta3_deg", "15.108515743685", "1e-6", "rel", "δ3 = 15.108515743685°"),
    ("problem_start.md", "a5_nodes_nn_mean_deg", "26.091346", "1e-6", "rel", "26.091346 ± 0.000022°"),
    # ── RID 三軸三式（scripts/24；P4 撤回後重算）──
    ("final_result.md", "rid_theta_120_deg", "26.091332455", "1e-8", "rel", "26.091332455°"),
    ("final_result.md", "rid_theta_180_deg", "26.091320605", "1e-8", "rel", "26.091320605°"),
    ("final_result.md", "rid_theta_72_deg", "26.166387426", "1e-8", "rel", "26.166387426°"),
    ("final_result.md", "rid_delta3_deg", "15.108501360", "1e-8", "rel", "15.108501360°"),
    ("final_result.md", "rid_delta2_deg", "13.045660302", "1e-8", "rel", "13.045660302°"),
    ("final_result.md", "rid_delta5_deg", "22.650952532", "1e-8", "rel", "22.650952532°"),
    ("final_result.md", "rid_axis_3_5_angle_deg", "37.377322356", "1e-8", "rel", "37.377322356°"),
    ("06_open_problems.md", "rid_axis_3_5_angle_deg", "37.377322356", "1e-8", "rel", "**37.377322356°**"),
    ("README.md", "rid_theta_120_deg", "26.091332455", "1e-8", "rel", "26.091332455°"),
    ("README.md", "rid_theta_72_deg", "26.166387426", "1e-8", "rel", "26.166387426°"),
    ("README.md", "rid_delta3_deg", "15.108501360", "1e-8", "rel", "δ3 = 15.108501360°"),
    ("06_open_problems.md", "rid_theta_120_deg", "26.091332455", "1e-8", "rel", "**26.091332455°**"),
    ("06_open_problems.md", "rid_theta_180_deg", "26.091320605", "1e-8", "rel", "**26.091320605°**"),
    ("06_open_problems.md", "rid_theta_72_deg", "26.166387426", "1e-8", "rel", "**26.166387426°**"),
    ("01_problem_record.md", "rid_theta_120_deg", "26.091332", "1e-7", "rel", "**26.091332**"),
    ("01_problem_record.md", "rid_theta_72_deg", "26.166387", "1e-7", "rel", "**26.166387**"),
    # 26/27 殘留攻堅
    ("06_open_problems.md", "axis35_ideal_closed_deg", "37.377368140649696", "1e-8", "rel", "3-5 : **37.377368140649696**"),
    ("06_open_problems.md", "axis32_ideal_closed_deg", "20.905157447889299", "1e-8", "rel", "3-2 : **20.905157447889299**"),
    ("06_open_problems.md", "axis52_ideal_closed_deg", "31.717474411461005", "1e-8", "rel", "5-2 : **31.717474411461005**"),
]

# ══════════ (B) 舊值掃描（A8a：每出現點須帶標註詞）══════════
# ⚠️ 只放**真錯值**。26.0913 係 a5_nodes 正確測量值（身份層問題見 §4.9，非值錯）⟹ 不入此表。
OLD_VALUES = {
    "37.7595":   ("δ3+δ5 舊值（用錯軸）→ 真值 41.201309", ),
}
MARKERS = ["⚠️", "更正", "錯", "舊", "作廢", "撤回", "推翻", "真值", "MR1", "MR2", "MR3",
           "MR4", "TRUE", "真 ", "已作廢", "superseded", "artifact", "舊定義", "唔係",
           "真 δ5", "**26.0927", "❌"]

# ══════════ (C) 身份層掃描（§4.9：值不變、斷言已假）══════════
IDENTITY_CLAIMS = [
    # (短語, 容許標註詞)  — 該短語出現處 ±3 行內須有標註
    ("冷斑自由軌道", ["MR3", "唔係真", "❌", "⚠️", "推翻", "更正"]),
    ("一般位置 A₅ 軌道", ["MR3", "唔係真", "❌", "⚠️", "推翻", "更正"]),
    ("冷斑自由軌道，一般位置", ["MR3", "唔係真", "❌", "⚠️", "推翻", "更正"]),
]

# ══════════ 執行 ══════════
print("=" * 78)
print("L3 文檔 claim 對賬（期望值只來自 L2）")
print("=" * 78)

PASS = FAIL = 0
per_doc = {}
fails = []
for doc, key, disp, tol, mode, anchor in CLAIMS:
    if key == "a5_cycles":  # 特殊：count 對
        t = txt(doc)
        ok = ("20 個 3-cycle" in t or "20 個 3-cycle" in t.replace(" ", "")) and \
             ("12 個 5-cycle" in t or "12 個 5-cycle" in t.replace(" ", ""))
        c3, c5 = D["a5_cycle3_count"], D["a5_cycle5_count"]
        ok = ok and c3 == 20 and c5 == 12
        print(f"[{'PASS' if ok else 'FAIL'}] {doc}: 20 個 3-cycle / 12 個 5-cycle "
              f"(L2 c3={int(c3)}, c5={int(c5)})")
        per_doc.setdefault(doc, [0, 0]); per_doc[doc][0 if ok else 1] += 1
        if ok: PASS += 1
        else: FAIL += 1; fails.append((doc, key, "cycles"))
        continue
    if key not in D:
        print(f"[SKIP] {doc}: L2 無 key {key}")
        continue
    t = norm(txt(doc))
    tt = D[key]
    if anchor:
        i = t.find(norm(anchor))
        if i < 0:
            print(f"[FAIL] {doc}: 錨點唔存在 {anchor!r}  (claim {key})")
            per_doc.setdefault(doc, [0, 0]); per_doc[doc][1] += 1
            FAIL += 1; fails.append((doc, key, "anchor-missing")); continue
        seg = t[max(0, i - 70): i + 70]
    else:
        seg = t
    ok = near(toks(seg), tt, mpf(tol), mode)
    per_doc.setdefault(doc, [0, 0]); per_doc[doc][0 if ok else 1] += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {doc}: {key} = {disp} "
          f"(L2={mp.nstr(tt, 12)}, mode={mode}, tol={tol})")
    if ok: PASS += 1
    else: FAIL += 1; fails.append((doc, key, disp))

print("\n" + "=" * 78)
print("A8a 舊值標註掃描（每出現點須帶標註詞）")
print("=" * 78)
a8_pass = a8_fail = 0
a8_hits = []
def a8_window(lines, idx0):
    """A8a 窗口（表格-aware，定義明寫於交付 §交付）：
       同行 ＋ 整個 markdown 表格（上溯至非 | 行）＋ 表格前 3 行 ＋ 下方 6 行。
       理由：表格行／code block 行無法行內塞標註詞，指針慣例放喺表頭或表上方 blockquote。"""
    w = [lines[idx0]]
    j = idx0 - 1
    while j >= 0 and lines[j].lstrip().startswith("|"):
        w.append(lines[j]); j -= 1
    for k in range(max(0, j - 2), j + 1):
        w.append(lines[k])
    for k in range(idx0 + 1, min(len(lines), idx0 + 7)):
        w.append(lines[k])
    return "\n".join(w)

for doc in DOCS:
    lines = txt(doc).splitlines()
    for val in OLD_VALUES:
        for i, ln in enumerate(lines, 1):
            if val in ln:
                win = a8_window(lines, i - 1)
                has = any(m in win for m in MARKERS)
                a8_hits.append((doc, i, val, has))
                if has: a8_pass += 1
                else: a8_fail += 1
for doc, i, val, has in a8_hits:
    if not has:
        print(f"[FAIL] {doc}:{i} 舊值 {val} 未標註")
print(f"舊值出現 {len(a8_hits)} 處：已標註 {a8_pass}、未標註 {a8_fail}")

# ══════════ (C) 身份層掃描（§4.9）══════════
print("\n" + "=" * 78)
print("(C) 身份層掃描（值不變、斷言已假 ⟹ 短語出現處 ±3 行須有標註）")
print("=" * 78)
id_pass = id_fail = 0
id_untagged = []
for doc in DOCS:
    lines = txt(doc).splitlines()
    for phrase, allowed in IDENTITY_CLAIMS:
        for i, ln in enumerate(lines):
            if phrase not in ln:
                continue
            window = "\n".join(lines[max(0, i - 3): min(len(lines), i + 4)])
            has = any(m in window for m in allowed)
            if has:
                id_pass += 1
            else:
                id_fail += 1
                id_untagged.append([doc, i + 1, phrase])
                print(f"[FAIL] {doc}:{i+1} 身份短語 {phrase!r} 未標註（±3 行內無 MR3/⚠️/推翻）")
print(f"身份短語出現 {id_pass + id_fail} 處：已標註 {id_pass}、未標註 {id_fail}")

# ══════════ 逐檔命中率 + 分母斷言（§3.6 空集假綠閘）══════════
print("\n" + "=" * 78)
print("逐檔命中率")
print("=" * 78)
docs_with_claim = set(per_doc)
disk_docs = [d for d in DOCS if os.path.exists(os.path.join(BASE, d))]
for d in sorted(disk_docs):
    p, f = per_doc.get(d, [0, 0])
    rate = (p / (p + f) * 100) if (p + f) else 0
    print(f"  {d:26s} {p}/{p+f}  {rate:5.1f}%  {'✅' if f == 0 else '❌'}")
missing = set(disk_docs) - docs_with_claim
print(f"\n磁碟 doc 數 = {len(disk_docs)}；有 claim 的 doc 數 = {len(docs_with_claim)}")
print(f"無 claim 的 doc：{sorted(missing) if missing else '無'}")
assert len(disk_docs) > 0, "空集掃描假綠：磁碟 doc 數 = 0"

print("\n" + "=" * 78)
print(f"L3 CLAIMS: {PASS}/{PASS+FAIL} PASS   FAIL={FAIL}")
print(f"A8a: 已標註 {a8_pass} / 未標註 {a8_fail}")
print(f"(C) 身份層: 已標註 {id_pass} / 未標註 {id_fail}")
print("=" * 78)
if fails:
    print("FAIL 明細：")
    for f in fails: print("  ", f)
out = {"claims_pass": PASS, "claims_fail": FAIL, "a8_pass": a8_pass,
       "a8_fail": a8_fail, "id_pass": id_pass, "id_fail": id_fail,
       "per_doc": per_doc, "fails": [list(f) for f in fails],
       "a8_untagged": [[d, i, v] for d, i, v, h in a8_hits if not h],
       "id_untagged": id_untagged}
json.dump(out, open(os.path.join(BASE, "data", "l3_doc_crosscheck.json"), "w"),
          ensure_ascii=False, indent=1)
sys.exit(0 if (FAIL == 0 and a8_fail == 0 and id_fail == 0) else 1)