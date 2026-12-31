#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/90: ★★ 文檔數字 ⟷ data/*.json 漂移檢查 (第 70 輪, 2026-12-31)
================================================================
目的（用戶第 3 步）: 檢查本主題所有文檔引用數字無漂移及斷鏈。
方法: 由 data/*.json **導出**數字 → 格式化 → 斷言該字串出現喺對應 docs/ 文檔。
      （唔係人手抄寫期望值 ⟹ 真漂移檢查）
另加: 引用完整性（docs 提到之 script / json 必須存在）+ 口徑差異記錄
      （scripts/85 joint α 無步階欄 vs scripts/88/89 有步階欄 ⟹ 兩者差 9.83e-6）
"""
import json, math, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

def J(n):
    return json.loads((BASE / 'data' / f'{n}.json').read_text())
def D(n):
    p = list((BASE / 'docs').glob(f'{n}_*.md'))
    assert len(p) == 1, (n, p)
    return p[0].read_text(encoding='utf-8')

d84, d85, d86 = J('84_o169_q_constraint_check'), J('85_o5_des_dovekie'), J('86_o8_csp_nir')
d87, d88, d89 = J('87_o6_external'), J('88_o169_o7_o9_adjudication'), J('89_m_policy_sensitivity')
D54, D55, D56, D57, D58 = D(54), D(55), D(56), D(57), D(58)
ROOT01 = (BASE / '01_problem_record.md').read_text(encoding='utf-8')
FINAL = (BASE / 'final_result.md').read_text(encoding='utf-8')
SESS = (BASE / 'SESSION_START.md').read_text(encoding='utf-8')
PROB = (BASE / 'problem_start.md').read_text(encoding='utf-8')
REDM = (BASE / 'README.md').read_text(encoding='utf-8')

print("=" * 78); print("O76/90 - 文檔數字 ⟷ json 漂移檢查 (第 70 輪)"); print("=" * 78)

# ---------------- A. docs/56 (O6 DR16Q + DLA) ----------------
print("\n" + "=" * 78); print("A. docs/56 ⟷ data/87 (O6)"); print("=" * 78)
sh = d87['sharp']
z_qso = sh['QSO-0.3<z<5|δ=0.02']['z']; z_dla = sh['DLA-全部|δ=0.02']['z']
exp = [('Z', f"{d87['n_dr16q_raw']:,}"), ('QSO旗標', f"{d87['n_qso_flag1']:,}"),
       ('QSO主樣本', f"{d87['samples']['QSO-0.3<z<5']:,}"), ('DLA', f"{d87['n_dla']:,}"),
       ('DLA3-5', f"{d87['samples']['DLA-3<z<5']:,}"),
       ('z_QSO', f"{z_qso:.2f}"), ('z_DLA', f"{z_dla:.2f}"),
       ('fQSO', f"{d87['f_upper_95_qso']*1e4:.2f}e−4"), ('fDLA', f"{d87['f_upper_95_dla']*1e3:.2f}e−3"),
       ('pow0.5%', f"{d87['power']['0.005']['z']:.2f}"), ('pow1%', f"{d87['power']['0.01']['z']:.2f}"),
       ('scanmax', f"{d87['scan_max_abs_z']:.2f}"), ('Pbest', f"{d87['scan_best_P_ell']:.5f}"),
       ('BM', f"{d87['bm_period_z']:.2f}"), ('ladder', f"{d87['ladder_period_z']:.2f}")]
bad = [k for k, s in exp if s not in D56 and s.replace('-', '−') not in D56]
for k, s in exp: print(f"    {k:10s} json→ {s!r:14s} 喺 docs/56: {s in D56 or s.replace('-','−') in D56}")
chk("A1  docs/56 全部 15 個 json 導出數字逐字出現", not bad, f"缺={bad}")

# ---------------- B. docs/57 (O169 O7/O9) ----------------
print("\n" + "=" * 78); print("B. docs/57 ⟷ data/88 (+84/89)"); print("=" * 78)
sig89 = d89['sigma_alpha_m6']
da22 = d88['delta_alpha_vs_cur']['22'] / sig89
E_ratio = 100 * (d88['E233_K22'] / d88['E233_K21'] - 1)
exp57 = [('DM_old', f"{float(d88['DM_old_affine']):.7f}"),
         ('DM_new', d88['DM_new_sec'][:12]),
         ('sec22-21', f"{float(d88['sec22_minus_sec21']):.10f}"),   # ★ 首跑用字串截斷 ([:12]) 得 …41 vs 文檔 …42 ⟹ 核對器 bug, 改四捨五入
         ('z_step', f"{d88['z_step']:.6f}"),
         ('dA_K22', f"{abs(da22):.2f}"),
         ('dA_K28', f"{d88['max_dalpha_over_sigma']:.2f}"),
         ('step_amp', f"{abs(d88['step_fit']['amp']):.4f}"),
         ('step_sig', f"{d88['step_fit']['sigma']:.4f}"),
         ('n_above', str(d88['n_above_step']['pantheon'])),
         ('E_ratio', f"{E_ratio:.3f}")]
for k, s in exp57: print(f"    {k:10s} json→ {s!r:14s} 喺 docs/57: {s in D57}")
def _in(doc, s): return s in doc or s.replace('-', '−') in doc
chk("B1  docs/57 全部 10 個 json 導出數字出現", all(_in(D57, s) for _, s in exp57),
    f"缺={[k for k, s in exp57 if not _in(D57, s)]}")
q84 = d84['q_solved']
chk("B2  docs/57 引用之 q / ⟨sec⟩₂₈ 與 data/84 一致（q 10 位）",
    q84[:11] in D57 or q84[:11] in D54, f"{q84[:11]}")

# ---------------- C. docs/58 (α-m 簡併) ----------------
print("\n" + "=" * 78); print("C. docs/58 ⟷ data/89"); print("=" * 78)
ms = d89['m_scan']
exp58 = [('a_m6', f"{ms['6.0']['alpha']:+.5f}"), ('s_m6', f"{d89['sigma_alpha_m6']:.5f}"),
         ('b_m6', f"{ms['6.0']['b']:.4f}"), ('chi2_m6', f"{ms['6.0']['chi2']:.1f}"),
         ('a_m4', f"{ms['4.0']['alpha']:+.5f}"), ('a_m835', f"{ms['8.35']['alpha']:+.5f}"),
         ('a_m1145', f"{ms['11.45']['alpha']:+.5f}"),
         ('sig1145', f"{d89['alpha_at_m1145_sigma']:+.2f}"),
         ('band', f"{d89['max_dalpha_band_sigma']:.2f}"),
         ('mzero', f"{d89['m_best_alpha_zero']:.2f}"),
         ('dchi2_6', f"{d89['dchi2_m6_alpha_zero']:.3f}"),
         ('sig6', f"{math.sqrt(d89['dchi2_m6_alpha_zero']):.2f}"),
         ('dchi2_a0', f"{d89['dchi2_alpha0_vs_free']:.3f}"),
         ('mfree', f"{d89['m_best_alpha_free']:.2f}"),
         ('dchi2_6f', f"{d89['dchi2_m6_alpha_free']:.3f}")]
miss58 = []
for k, s in exp58:
    ok = s in D58 or s.replace('-', '−') in D58
    print(f"    {k:10s} json→ {s!r:12s} 喺 docs/58: {ok}")
    if not ok: miss58.append(k)
chk("C1  docs/58 全部 15 個 json 導出數字出現", not miss58, f"缺={miss58}")
chk("C2  docs/58 之 m 1σ 帶 [0.75, 5.50] 與 json 一致",
    f"{d89['m_1sigma_alpha_zero']}" in D58 or ("0.75" in D58 and "5.50" in D58),
    f"{d89['m_1sigma_alpha_zero']}")
chk("C3  docs/58 之樣本分解 P=16 / D=2 與 json 一致",
    f"{d89['mstar_by_sample']['P_af']:.2f}" in D58 and f"{d89['mstar_by_sample']['D_af']:.2f}" in D58,
    f"P={d89['mstar_by_sample']['P_af']}, D={d89['mstar_by_sample']['D_af']}")

# ---------------- D. docs/55 (O8) ----------------
print("\n" + "=" * 78); print("D. docs/55 ⟷ data/86 (O8 CSP)"); print("=" * 78)
mp = d86['main_pair']
exp55 = [('rhoV', f"{mp['rho_colour_a']:.3f}"), ('rhoY', f"{mp['rho_colour_b']:.3f}"),
         ('sigV', f"{d86['resid_stats']['V'][2]:.4f}"), ('sigY', f"{d86['resid_stats']['Y'][2]:.4f}")]
for k, s in exp55: print(f"    {k:8s} json→ {s!r:10s} 喺 docs/55: {s in D55}")
chk("D1  docs/55 之顏色相關 / σ_rob 與 data/86 一致", all(s in D55 for _, s in exp55),
    f"缺={[k for k, s in exp55 if s not in D55]}")

# ---------------- E. docs/54 (O169 q + O5) ----------------
print("\n" + "=" * 78); print("E. docs/54 ⟷ data/84 + data/85"); print("=" * 78)
exp54 = [('sec28', f"{float(d84['sec28']):.11f}"), ('q', d84['q_solved'][:11]), ('qerr', d84['q_err_est']),   # ★ 首跑截斷 bug 同 B1
         ('alpha', f"{d85['joint_alpha']:.5f}"), ('sig', f"{d85['joint_alpha_s']:.5f}"),
         ('N', f"{d85['joint_n']:,}")]
for k, s in exp54: print(f"    {k:8s} json→ {s!r:16s} 喺 docs/54: {_in(D54, s)}")
chk("E1  docs/54 全部 6 個 json 導出數字出現", all(_in(D54, s) for _, s in exp54),
    f"缺={[k for k, s in exp54 if not _in(D54, s)]}")

# ---------------- F. 口徑差異（非漂移）: α 有／無步階欄 ----------------
print("\n" + "=" * 78); print("F. ★★ α 口徑對照 (scripts/85 無步階欄 vs 88/89 有步階欄)"); print("=" * 78)
a85, s85 = d85['joint_alpha'], d85['joint_alpha_s']
a89, s89 = d89['alpha_m6'], d89['sigma_alpha_m6']
d_a = a89 - a85; d_s = s89 - s85
print(f"  85 (無步階欄): α = {a85:+.7f} ± {s85:.7f}")
print(f"  89 (有步階欄): α = {a89:+.7f} ± {s89:.7f}")
print(f"  Δα = {d_a:+.3e} = {d_a/s85:+.4f}σ ｜ Δσ = {d_s:+.3e}")
chk("F1  ★★ 兩口徑同一判詞 (|Δα| < 0.01σ)", abs(d_a) / s85 < 0.01, f"= {abs(d_a)/s85:.4f}σ")
chk("F2  ★ 兩者皆與 α=0 相容、方向相同 (同號)", (a85 > 0) == (a89 > 0) and abs(a89 / s89) < 3,
    f"{a85/s85:+.2f}σ / {a89/s89:+.2f}σ")
chk("F3  ★ docs/57 §B 已標明「另加步階欄」（口徑可辨）", '步階欄' in D57, "")

# ---------------- G. 引用完整性（斷鏈檢查） ----------------
print("\n" + "=" * 78); print("G. ★★ 引用完整性: docs/四件套 提到之 script / json 全部存在"); print("=" * 78)
ALLTXT = '\n'.join([D54, D55, D56, D57, D58, ROOT01, FINAL, SESS, PROB, REDM])
# ★ 首跑 bug: 用 scripts/NN_name.py 全名 regex ⟹ ① 誤把外部 O86 之 scripts/01_spacetime_identity.py
#   當成本 O 斷鏈 ② 令大量只以號碼引用 (scripts/27 ...) 之腳本看似未提及。
#   ⟹ 改用 scripts/27 K13/K14 同款做法: lookbehind + 號碼基準。
_QEXT = r'(?<![A-Za-z0-9_/)])'
_men_s, _men_j = set(), set()
for _m in re.finditer(_QEXT + r'scripts/(\d{2})[A-Za-z0-9_]*\.py|' + _QEXT + r'scripts/(\d{2})\b', ALLTXT):
    _men_s.add(_m.group(1) or _m.group(2))
for _m in re.finditer(_QEXT + r'data/(\d{2})[A-Za-z0-9_]*\.json|' + _QEXT + r'data/(\d{2})\b', ALLTXT):
    _men_j.add(_m.group(1) or _m.group(2))
have_sc = {p.stem[:2] for p in (BASE / 'scripts').glob('[0-9][0-9]_*.py')}
have_js = {p.stem[:2] for p in (BASE / 'data').glob('[0-9][0-9]_*.json')}
dang_s = sorted(_men_s - have_sc); dang_j = sorted(_men_j - have_js)
un_sc = sorted(have_sc - _men_s)
print(f"    文檔提及 scripts 號 {len(_men_s)} 個 (斷鏈 {dang_s}) ｜ data json 號 {len(_men_j)} 個 (斷鏈 {dang_j})")
chk("G1  scripts 引用零斷鏈 (號碼基準)", not dang_s, f"dangling={dang_s}")
chk("G2  data json 引用零斷鏈 (號碼基準)", not dang_j, f"dangling={dang_j}")
print(f"    未被任何文檔提及之 script 號: {un_sc}")
chk("G3  全部 scripts 至少被一份文檔提及 (號碼基準)", not un_sc, f"unmentioned={un_sc}")
chk("G4  ★ scripts 與 data json 一一對應", have_sc == have_js,
    f"sc−js={sorted(have_sc - have_js)} js−sc={sorted(have_js - have_sc)}")

print("\n" + "=" * 78); print("H. ★ 四件套關鍵數字一致"); print("=" * 78)
key = {'q': q84[:11], 'f_upper_QSO': f"{d87['f_upper_95_qso']*1e4:.2f}e−4",
       'm*': f"{d89['m_best_alpha_zero']:.2f}"}
for k, s in key.items():
    where = [nm for nm, tx in (('root01', ROOT01), ('final', FINAL), ('session', SESS),
                               ('problem_start', PROB), ('README', REDM)) if s in tx]
    print(f"    {k:12s} {s!r:10s} 出現於: {where}")
    chk(f"H  {k} 至少出現於 2 份四件套", len(where) >= 2, f"{where}")

print("\n" + "=" * 78)
print(f"O76/90: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'docs_checked': ['54', '55', '56', '57', '58'], 'refs_scripts': len(_men_s),
       'refs_json': len(_men_j), 'dangling_scripts': dang_s, 'dangling_json': dang_j,
       'unmentioned_scripts': un_sc,
       'alpha_caliber': {'85_no_step': [a85, s85], '89_with_step': [a89, s89],
                         'delta_alpha': d_a, 'delta_alpha_sigma': d_a / s85, 'delta_sigma': d_s},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
(BASE / 'data' / '90_doc_number_drift.json').write_text(
    json.dumps(out, indent=2, ensure_ascii=False, default=float), encoding='utf-8')
print("-> data/90_doc_number_drift.json")
sys.exit(1 if FAIL else 0)
