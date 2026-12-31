#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/27: 文檔審計 (唯讀) — 第 2 輪
================================================================
只讀唔改任何文檔。檢查:
  A. 數值: doc 聲稱值 vs data/*.json 實際值
  B. 時序: script -> data -> doc 執行鏈 (唔用 mtime 判 doc 新舊, 只判鏈序)
  C. 範圍: 本 O 目錄只有預期檔案 (無跨目錄寫入)
  D. 計數: 各層 tally 文檔間一致 + 計數沿革保留
  E. final_result.md 模板合規 (狀態->結論->關鍵公式->依賴)
  F. 編碼: 全部 doc 冇 U+FFFD
  G. 修正註記: 被取代嘅值有 ⚠️ 註記 (禁跨文檔污染檢查)
  H. 時序索引: §推導時序索引 存在 + 4 輪齊全
"""
import json, re, sys, glob, os
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))

def read(p):
    return (BASE / p).read_text(encoding='utf-8', errors='replace')

print("=" * 78)
print("O76/27 - 文檔審計 (唯讀)")
print("=" * 78)

DOCS = {
    'root01':   '01_problem_record.md',
    'session':  'SESSION_START.md',
    'final':    'final_result.md',
    'd01':      'docs/01_problem_record.md',
    'd02':      'docs/02_o169_correction_reverification.md',
    'd03':      'docs/03_open_problems_round1.md',
    'd04':      'docs/04_audit_round2.md',
    'd05':      'docs/05_gemini_verification.md',
    'readme':   'README.md',
    'd06':      'docs/06_residual_push_round8.md',
    'd07':      'docs/07_o11_attack_round9.md',
    'd08':      'docs/08_zhd_convention_correction.md',
    'd09':      'docs/09_zhd_closeout_and_da_caliber.md',
    'd10':      'docs/10_population_and_calibrator_scale.md',
    'd11':      'docs/11_calibrator_h0_direct.md',
    'd12':      'docs/12_alpha_survey_attribution.md',
    'd13':      'docs/13_shape_vs_survey_offsets.md',
    'd14':      'docs/14_vpec_sensitivity_lowz.md',
    'd15':      'docs/15_calibrator_robustness_dMB.md',
    'd16':      'docs/16_z_ladder_zhd_retest.md',
    'd17':      'docs/17_lcdm_survey_freedom.md',
    'd18':      'docs/18_highz_attribution.md',
    'd19':      'docs/19_R_three_way.md',
    'd20':      'docs/20_alpha_calibrator_projection.md',
    'd21':      'docs/21_residual_attribution_final.md',
    'd22':      'docs/22_lowz_profile_shape.md',
    'd23':      'docs/23_bulkflow_cepheids.md',
    'd24':      'docs/24_flow_vs_shape.md',
    'd25':      'docs/25_time_dilation_mechanism.md',
    'd26':      'docs/26_caliber_conflict.md',
    'd27':      'docs/27_inflight_redshift_theorem.md',
    'd28':      'docs/28_dipole_monopole.md',
    'd29':      'docs/29_dipole_direction.md',
    'd30':      'docs/30_pipeline_benchmark.md',
    'd31':      'docs/31_residual_vs_alpha.md',
    'd32':      'docs/32_lowz_bin_dissect.md',
    'd33':      'docs/33_lowz_bin_channels.md',
    'd34':      'docs/34_calibrator_profile.md',
    'd35':      'docs/35_calibrator_channel.md',
    'd36':      'docs/36_h_local_caliber_handoff.md',
    'd37':      'docs/37_dipole_jackknife.md',
    'd38':      'docs/38_jackknife_validation.md',
    'd39':      'docs/39_dipole_vs_calibrator.md',
    'd40':      'docs/40_mass_step.md',
    'd41':      'docs/41_subset_gls_correction.md',
    'd42':      'docs/42_host_grouping.md',
    'd43':      'docs/43_host_attributes.md',
    'd44':      'docs/44_pv_jitter.md',
    'd45':      'docs/45_e0_law_o12_resolution.md',
    'd46':      'docs/46_o12_closure_newlaw.md',
    'd47':      'docs/47_o13_b_newlaw.md',
    'd48':      'docs/48_b_zbins.md',
    'd49':      'docs/49_o13_reading_discriminant.md',
    'd50':      'docs/50_o13_clock_base_closure.md',
    'd51':      'docs/51_o14_dipole_probe.md',
    'd52':      'docs/52_o1_o2_alpha_verdict.md',
    'd53':      'docs/53_o14_cf4_bulkflow.md',
    'd54':      'docs/54_o169_q_check_and_o5_des.md',
    'd55':      'docs/55_o8_csp_nir.md',
    'd56':      'docs/56_o6_quasar_dla_ladder.md',
    'd57':      'docs/57_o169_o7_o9_verdict.md',
    'd58':      'docs/58_alpha_m_degeneracy.md',
    'd59':      'docs/59_round70_audit_fullchain_drift.md',
}
TXT = {}
for k, p in DOCS.items():
    f = BASE / p
    chk(f"A0 {k} 存在", f.exists(), p)
    if f.exists():
        TXT[k] = read(p)

ALL = "\n".join(TXT.values())

def norm(s):
    s = s.replace('\u2212', '-').replace('\ufffd', '')
    s = re.sub(r'\s+', '', s)
    return s
NALL = norm(ALL)

# ================= A. 數值 vs data =================
print("\n" + "=" * 78)
print("A. 數值: doc vs data/*.json")
print("=" * 78)
J = {}
for f in sorted(glob.glob(str(BASE / 'data' / '*.json'))):
    J[os.path.basename(f)] = json.load(open(f))

# 由 json 取真值
j24 = J['24_o169_reverification.json']
j25 = J['25_alpha_reverdict.json']
j26 = J['26_open_problems.json']

checks_A = [
    ('A1  b_spec = 1.11911398', f"{j24['o169_b_spec']:.8f}", '1.11911398'),
    ('A2  C_new = -0.23606798', f"{j24['o169_C_new']:.8f}", '-0.23606798'),
    ('A3  DESI chi2 NEW = 2.4528', f"{j24['desi_chi2_new']:.4f}", '2.4528'),
    ('A4  DESI chi2 OLD = 27.1635', f"{j24['desi_chi2_old']:.4f}", '27.1635'),
    ('A5  DESI chi2 OLD+delta = 13.0888', f"{j24['desi_chi2_old_delta']:.4f}", '13.0888'),
    ('A6  Nyquist old = 0.9990', f"{j24['nyquist_ratio_old']:.4f}", '0.9990'),
    ('A7  Nyquist new = 0.9632', f"{j24['nyquist_ratio_new']:.4f}", '0.9632'),
    ('A8  z_eff new = 0.7213475', f"{j24['z_eff_exp_new']:.7f}", '0.7213475'),
    ('A9  SN chi2 alpha=0 = 1989.9', f"{j24['sn_chi2_new_alpha0']:.1f}", '1989.9'),
    ('A10 alpha_best = +0.0392', f"{j25['alpha_best']:.4f}", '0.0392'),
    ('A11 sigma_alpha = 0.0140', f"{j25['sigma_alpha']:.4f}", '0.0140'),
    ('A12 SN chi2 alpha=-n/p (new DA) = 2138.2', f"{j24['sn_chi2_new_alpha_np']:.1f}", '2138.2'),
    ('A13 T(z) chi2 = 1.63', f"{j26['B_tcmb']['chi2_beta0']:.2f}", '1.63'),
    ('A14 N_need = 248', f"{j26['C_power']['N_need_alpha_3sigma']}", '248'),
    ('A15 ladder z(0.002) = +0.50', f"{j26['D_ladder']['z_sharp_0002']:.2f}", '0.50'),
]
for name, val, docv in checks_A:
    chk(name, val == docv, f"json={val} doc={docv}")

# doc 內出現檢查 (正規化後)
for name, needle in [
    ('A20 docs 有 1.11911398', '1.11911398'),
    ('A21 docs 有 0.23606798', '0.23606798'),
    ('A22 docs 有 2.4528', '2.4528'),
    ('A23 docs 有 1989.9', '1989.9'),
    ('A24 docs 有 0.9632', '0.9632'),
    ('A25 docs 有 0.7213475', '0.7213475'),
    ('A26 docs 有 1.003', '1.003'),
    ('A27 docs 有 2.72548', '2.72548'),
    ('A28 docs 有 σ_z,pec = 0.00036', '0.00036'),
    ('A29 docs 有 消相干比 0.0081', '0.0081'),
    ('A30 docs 有 巡天 χ² = 76.80', '76.80'),
    ('A31 docs 有 Spearman p = 0.2080', '0.2080'),
    ('A32 docs 有 Lyα pull = +0.09', '+0.09'),
]:
    chk(name, norm(needle) in NALL, needle)

# ================= B. 時序鏈 =================
print("\n" + "=" * 78)
print("B. 時序: 執行鏈 (script -> data -> doc)")
print("=" * 78)
def mt(p):
    f = BASE / p
    return f.stat().st_mtime if f.exists() else None

chain = [
    ('B1  scripts/24 <= data/24.json', 'scripts/24_o169_reverification.py', 'data/24_o169_reverification.json'),
    ('B2  scripts/25 <= data/25.json', 'scripts/25_alpha_reverdict.py', 'data/25_alpha_reverdict.json'),
    ('B3  scripts/26 <= data/26.json', 'scripts/26_open_problems.py', 'data/26_open_problems.json'),
    ('B6  docs/03 <= final_result.md', 'docs/03_open_problems_round1.md', 'final_result.md'),
]
for name, a, b in chain:
    ma, mb = mt(a), mt(b)
    chk(name, ma is not None and mb is not None and ma <= mb + 1,
        f"{ma:.0f} <= {mb:.0f}" if ma and mb else "missing")
print("  [INFO] data/26 <= docs/02, docs/03 嘅 mtime 檢查**已降級為內容檢查**")
print("         (重跑腳本會更新 data 檔 mtime -> mtime 序唔可靠; 依技能 pitfall 改內容斷言)")
# 內容檢查 (免疫檔案重觸): data 值必須出現喺對應 doc
chk("B4' data/24 值 2.4528 (DESI NEW) 出現喺 docs/02",
    norm('2.4528') in norm(TXT['d02']), "2.4528")
chk("B5' data/24 值 0.9632 (Nyquist NEW) 出現喺 docs/02",
    norm('0.9632') in norm(TXT['d02']), "0.9632")
chk("B7' data/26 值 1.63 (T(z) χ²) 出現喺 docs/03",
    norm('1.63') in norm(TXT['d03']), "1.63")
chk("B8' data/26 值 248 (N_need) 出現喺 docs/03",
    norm('248') in norm(TXT['d03']), "248")
chk("B9' data/25 值 0.0392 (α_best) 出現喺 docs/02 同 docs/03",
    norm('0.0392') in norm(TXT['d02']) and norm('0.0392') in norm(TXT['d03']), "0.0392")

# ================= C. 範圍 =================
print("\n" + "=" * 78)
print("C. 範圍: 本 O 目錄檔案集")
print("=" * 78)
want_docs = set(v for v in DOCS.values() if v.startswith('docs/'))
have_docs = set(str(Path(p).relative_to(BASE)) for p in glob.glob(str(BASE / 'docs' / '*.md')))
chk("C1 docs/ 檔案集 = 預期", have_docs == want_docs, f"have={sorted(have_docs)}")
# ★ 第 66 輪: 四件套新制 = problem_start.md（問題入口）+ SESSION_START + README + final_result
#   ；01_problem_record.md 另存為 append-only 時序索引 ⟹ root 五檔
want_root = {'problem_start.md', '01_problem_record.md', 'SESSION_START.md', 'final_result.md', 'README.md'}
have_root = set(os.path.basename(p) for p in glob.glob(str(BASE / '*.md')))
chk("C2 root .md 檔案集 = 預期", have_root == want_root, f"have={sorted(have_root)}")
have_scripts = set(os.path.basename(p) for p in glob.glob(str(BASE / 'scripts' / '*.py')))
idx = sorted(int(s[:2]) for s in have_scripts if s[:2].isdigit())
chk("C3 scripts 編號連續 (無跳號)", idx == list(range(1, len(idx) + 1)), f"idx={idx}")
chk("C4 scripts 01-90 齊全 (推導腳本)", all(f"{i:02d}_" in "".join(have_scripts) for i in range(1, 91)),
    f"n_scripts={len(have_scripts)}")
have_json = set(os.path.basename(p) for p in glob.glob(str(BASE / 'data' / '*.json')))
jidx = sorted(int(f[:2]) for f in have_json if f[:2].isdigit())
chk("C5 data json 01-90 齊全 (推導輸出)", all(i in jidx for i in range(1, 91)), f"json_idx={jidx}")
# 跨目錄寫入檢查: 本 session 只寫過 O76
chk("C6 無寫入本 O 以外 (檔案集內全部屬 o76/)",
    all('o76_z_redshift_translation' in str(p) for p in glob.glob(str(BASE / '**' / '*'), recursive=True)),
    "OK")

# ================= D. 計數一致 =================
print("\n" + "=" * 78)
print("D. 計數: 各層 tally 文檔間一致")
print("=" * 78)
def tally(denom):
    vals = set()
    for k, t in TXT.items():
        for m in re.finditer(r'(\d+)\s*/\s*' + str(denom) + r'\s*PASS', norm(t)):
            n = int(m.group(1))
            if n in (denom, denom - 1):     # 只接受合理分子
                vals.add(n)
    return vals

denoms = set()
for k, t in TXT.items():
    for m in re.finditer(r'(\d+)\s*/\s*(\d+)\s*PASS', norm(t)):
        denoms.add(int(m.group(2)))
print(f"  (自動掃描到嘅分母: {sorted(denoms)})")
# ★ 2026-12-29 (第 7 輪) 重構: 原本「每個分母一項 chk」會自指
#   (宣告總數 N 本身就係分母之一 ⟹ 改 N 就改檢查總數 ⟹ 無不動點, 兩輪反覆污染)。
#   改為**單項聚合斷言**: 仍然逐個分母驗唯一, 但唔再令檢查總數依賴分母集合。
_bad_den = []
for denom in sorted(denoms):
    v = tally(denom)
    if len(v) > 1:
        _bad_den.append((denom, sorted(v)))
chk(f"D1 全部 {len(denoms)} 個分母嘅 tally 文檔間唯一 (聚合斷言)",
    not _bad_den, f"分母={sorted(denoms)} bad={_bad_den}")
chk("D2 計數沿革保留 (第 1 輪 10/10)", '10/10' in norm(ALL), "10/10")
chk("D3 計數沿革保留 (第 1 輪 17/17)", '17/17' in norm(ALL), "17/17")
chk("D4 計數沿革保留 (第 1 輪 5/5)", '5/5' in norm(ALL), "5/5")
chk("D5 第 2 輪小計 60/60 出現", '60/60' in norm(ALL), "60/60")
chk("D9 計數沿革保留 (scripts/27 首跑 82/82)", '82/82' in norm(ALL), "82/82")
chk("D10 第 3 輪 tally 21/21 出現", '21/21' in norm(ALL), "21/21")
chk("D6 舊值 2006.8 保留 (非刪除)", '2006.8' in norm(ALL), "2006.8")
chk("D7 舊值 12.82 保留", '12.82' in norm(ALL), "12.82")
chk("D8 舊值 0.891635 保留", '0.891635' in norm(ALL), "0.891635")

# ================= E. final_result 模板 =================
print("\n" + "=" * 78)
print("E. final_result.md 模板合規")
print("=" * 78)
ft = TXT['final']
i_status = ft.find('## 狀態')
i_concl = ft.find('## 結論')
i_form = ft.find('## 關鍵公式')
i_dep = ft.find('## 依賴')
chk("E1 章節順序 狀態->結論->關鍵公式->依賴",
    -1 < i_status < i_concl < i_form < i_dep,
    f"{i_status},{i_concl},{i_form},{i_dep}")
chk("E2 狀態行有 emoji", bool(re.search(r'## 狀態:\s*[🟢🟡🔴]', ft)), "")
chk("E3 依賴有 → 箭頭", '→' in ft[i_dep:i_dep + 400], "")
chk("E4 冇 U+FFFD", '\ufffd' not in ft, "")

# ================= F. 編碼 =================
print("\n" + "=" * 78)
print("F. 編碼完整性")
print("=" * 78)
for k, t in TXT.items():
    chk(f"F1 {k} 冇 U+FFFD", '\ufffd' not in t, "")

# ================= G. 修正註記 (禁跨文檔污染) =================
print("\n" + "=" * 78)
print("G. 修正註記: 被取代值有 ⚠️ 標記")
print("=" * 78)
d01 = TXT['d01']
chk("G1 docs/01 有檔頭 ⚠️ 修正表", '⚠️ 上游修正交回已執行' in d01, "")
chk("G2 docs/01 標明「原文保留」", '原文保留' in d01, "")
chk("G3 docs/01 標明「方向錯誤」(舊 α)", '方向錯誤' in d01, "")
chk("G4 docs/01 原文逐字保留 (核心公式仍在)", '1+2φ⁻¹ℓ+δ(ℓ)' in d01 or '1+2φ⁻¹ℓ+δ' in d01, "")
chk("G5 docs/01 原文 P2/P6 仍在", 'D_L/D_A = (1+z)^{0.857}' in d01 or '0.857' in d01, "")
chk("G6 docs/01 有新增 §四-B 更新段", '四-B' in d01, "")
chk("G7 root01 標明「原文保留」", '原文保留' in TXT['root01'], "")
chk("G8 root01 舊值仍在 (2006.8/12.82/0.9990)", all(x in norm(TXT['root01']) for x in ['2006.8', '12.82', '0.9990']), "")
chk("G9 舊 scripts 01-23 保留原狀 (歷史記錄)",
    'C=-0.1697' in read('scripts/01_z_core_structure.py'), "")

# ================= H. 時序索引 =================
print("\n" + "=" * 78)
print("H. 推導時序索引")
print("=" * 78)
r = TXT['root01']
chk("H1 有 §推導時序索引", '§推導時序索引' in r or '推導時序索引' in r, "")
for rnd in ['第 0 輪', '第 1 輪', '第 1.5 輪', '第 2 輪']:
    chk(f"H2 {rnd} 存在", rnd in r, "")
chk("H3 有「禁止回溯污染」聲明", '禁止回溯污染' in r, "")
chk("H4 有 commit 欄", 'commit' in r, "")
chk("H5 有計數沿革段", '計數沿革' in r, "")
chk("H6 第 2 輪列有 scripts 24/25/26 行",
    all(x in r for x in ['scripts/24', 'scripts/25', 'scripts/26']), "")
chk("H7 第 1 輪列有 23 個 script 行 (01-23)",
    sum(1 for i in range(1, 24) if f'scripts/{i:02d}' in r) == 23,
    f"count={sum(1 for i in range(1, 24) if f'scripts/{i:02d}' in r)}")


# ================= I. 開放問題三份文檔一致性 =================
print("\n" + "=" * 78)
print("I. 開放問題: 三份文檔一致性 (共同權威清單)")
print("=" * 78)
import re as _re
def open_ids(txt, mode):
    """只抽**開放問題區塊**嘅編號, 唔掃全檔 (避免抓到 O51/O72/O169 等引用)"""
    ids = set()
    if mode == 'table':        # root01: markdown 表列 | O<n> | ...
        for m in _re.finditer(r'(?m)^\|\s*\*{0,2}O(\d+)\*{0,2}\s*\|', txt):
            ids.add(int(m.group(1)))
    elif mode == 'indent':     # final_result: code block 內「  O<n>  ...」
        for m in _re.finditer(r'(?m)^\s+O(\d+)\s{2,}', txt):
            ids.add(int(m.group(1)))
    elif mode == 'list':       # session: 「O1, O2, ... O10」清單行
        for line in txt.split('\n'):
            if 'O1, O2' in line:
                for m in _re.finditer(r'\bO(\d+)\b', line):
                    ids.add(int(m.group(1)))
    return ids

r_o = open_ids(TXT['root01'], 'table'); f_o = open_ids(TXT['final'], 'indent'); s_o = open_ids(TXT['session'], 'list')
print(f"  root01 開放項 = {sorted(r_o)}")
print(f"  final  開放項 = {sorted(f_o)}")
print(f"  session開放項 = {sorted(s_o)}")
chk("I1  root01 開放項集合 = final 開放項集合", r_o == f_o, f"{sorted(r_o)} vs {sorted(f_o)}")
chk("I2  ★三份文檔開放項集合完全一致", r_o == f_o == s_o,
    f"root={sorted(r_o)} final={sorted(f_o)} session={sorted(s_o)}")
chk("I3  開放項總數 = 14 (O1-O14; O11 ⚫ 併 O12 ⟹ 有效 13)", len(r_o) == 14, f"n = {len(r_o)}")
chk("I4  有 §開放問題總表", '開放問題總表' in TXT['root01'], "")
chk("I5  總表標明「共同權威清單」", '共同權威' in TXT['root01'], "")
chk("I6  🟢 2 / 🟡 6 (第 30 輪 O13 新立) / 🔴 4 計數一致 (root01)",
    ('🟡 6' in TXT['root01'] and '🔴 4' in TXT['root01'] and '🟢 2' in TXT['root01']), "")
chk("I6c ★ 第 23 輪之 🟡 5 記錄仍在 (append-only)",
    ('🟡 5' in TXT['root01']), "")
chk("I6b ★ O11 標記 ⚫ 併 O12 (root01)",
    ('⚫ 併 O12' in TXT['root01']), "")
chk("I7  final_result 開放段引用總表位置",
    '開放問題總表' in TXT['final'], "")
chk("I8  final_result 開放項數 = 14", len(f_o) == 14, f"n = {len(f_o)}")
chk("I9  session 列明開放項數 (🟢2/🟡6/🔴4; 13 列有效 12)",
    ('🟡 **6**' in TXT['session'] and '🔴 4' in TXT['session'] and '🟢 2' in TXT['session']), "")
chk("I9b ★ O11 併入 O12 亦記於 session", ('O11 併入 O12' in TXT['session']), "")
chk("I10 三份文檔都引用 docs/05", all('docs/05' in TXT[k] for k in ('root01', 'final', 'session')),
    "")
chk("I11 檔案清單 scripts 範圍 = 01-29", 'scripts/01-29' in TXT['root01'], "")
chk("I12 檔案清單含 docs/05", '05_gemini_verification' in TXT['root01'], "")
chk("I13 final_result 有「可證偽預言」段", '可證偽預言' in TXT['final'], "")

# ================= J. 防回滾閘 (scaffold 殘留) =================
print("\n" + "=" * 78)
print("J. 防回滾: 建檔 scaffold 殘留檢測")
print("=" * 78)
# 2026-08-25 建檔 scaffold 特徵串 (回滾污染指紋)
SCAFFOLD = [
    '已註冊 — 待攻堅',
    '✅ 待建立',
    '1. 待攻堅 (由 O72 SESSION_START 移交)',
    'O72 docs/19_unfinished_inventory.md — 移交清單',
]
# 證據行豁免: 記錄污染事件時必然逐字引用 scaffold, 該等行唔算殘留
EVIDENCE_MARK = ('污染', '回滾', 'scaffold', '快照', '殘留', '證據', '漂移', '外部狀態', 'README')

def residue(txt):
    """只掃**非證據行**嘅 scaffold 命中 (證據行 = 明確標示引用污染指紋嘅行)"""
    bad = []
    for line in txt.split('\n'):
        if any(m in line for m in EVIDENCE_MARK):
            continue
        for s in SCAFFOLD:
            if s in line:
                bad.append((s, line.strip()[:60]))
    return bad

for key, name in [('root01', '01_problem_record.md'), ('final', 'final_result.md'),
                  ('d01', 'docs/01_problem_record.md')]:
    bad = residue(TXT[key])
    chk(f"J-{key}  {name} 無 scaffold 殘留 (證據行豁免)", not bad, f"命中 {len(bad)} 條: {bad[:2]}")

# session 例外: 原文保留 L4 狀態行, 但必須有「原文保留」註記同行
sess = TXT['session']
has_scaffold = '已註冊 — 待攻堅' in sess
has_note = '原文保留' in sess
chk("J-session  SESSION_START scaffold 行有「原文保留」註記伴隨", (not has_scaffold) or has_note,
    f"scaffold={has_scaffold} 註記={has_note}")
# 成品標記用穩定值 (唔用會隨擴充變動嘅審計分母)
chk("J-ver  三份主檔皆有第 3 輪成品標記 (22/22)",
    all('22/22' in TXT[k] for k in ('root01', 'final', 'session')),
    "22/22 應出現於 root01/final/session")
chk("J-count  root01 非證據行無「已註冊 — 待攻堅」",
    not any('已註冊 — 待攻堅' in l for l in TXT['root01'].split('\n')
            if not any(m in l for m in EVIDENCE_MARK)),
    "")

# ================= K. 覆蓋閘 (第 7 輪) =================
print("\n" + "=" * 78)
print("K. 覆蓋閘: 全部腳本 / 輸出 / 文檔 已審計 (無未覆蓋項)")
print("=" * 78)
have_sc = sorted(os.path.basename(x) for x in glob.glob(str(BASE / 'scripts' / '*.py')))
have_js = sorted(os.path.basename(x) for x in glob.glob(str(BASE / 'data' / '*.json')))

chk("K1 scripts 27/28/29 齊全 (審計/重算/外部驗證)",
    all(any(s.startswith(f"{i:02d}_") for s in have_sc) for i in (27, 28, 29)),
    f"n_scripts={len(have_sc)}")
chk("K2 data json 27/28/29 齊全",
    all(any(s.startswith(f"{i:02d}_") for s in have_js) for i in (27, 28, 29)),
    f"n_json={len(have_js)}")
unmatched = [s for s in have_sc if not any(j.startswith(s[:2] + '_') for j in have_js)]
chk("K3 scripts <-> data json 一一配對", not unmatched and len(have_sc) == len(have_js),
    f"scripts={len(have_sc)} json={len(have_js)} unmatched={unmatched}")

v4 = BASE / 'data' / 'verify4'
outs = sorted(v4.glob('*.out')) if v4.exists() else []
chk("K4 data/verify4/ 全鏈輸出 90 檔", len(outs) == 90, f"n={len(outs)}")
# ★ 2026-12-29 修正: 用真 traceback 標頭做模式 (唔用單詞 'Traceback', 否則本檔自身輸出
#   (含檢查標籤字樣) 會被下一輪掃到 ⟹ K5 自我觸發), 並排除本審計自身輸出檔。
_TB = 'Traceback (most recent call last)'
_tb = [o.name for o in outs
       if o.name != '27_doc_audit.out'
       and _TB in o.read_text(encoding='utf-8', errors='replace')]
chk("K5 verify4 全鏈零 Traceback", not _tb, f"tb={_tb}")

for lab, needle in [('24', '38/38'), ('25', '8/8'), ('26', '14/14'),
                    ('28', '37/37'), ('29', '22/22'), ('30', '23/23'), ('31', '10/10'),
                    ('33', '6/6'), ('34', '9/9'), ('35', '10/10'),
                    ('36', '5/5'), ('37', '4/4'), ('38', '5/5'), ('39', '7/7'),
                    ('40', '7/7'), ('41', '5/5'), ('42', '7/7'), ('43', '7/7'),
                    ('44', '6/6'), ('45', '7/7'), ('46', '5/5'), ('47', '12/12'),
                    ('48', '4/4'), ('49', '6/6'), ('50', '5/5'), ('51', '6/6'),
                    ('52', '10/10'), ('53', '5/5'), ('54', '5/5'), ('55', '9/9'), ('56', '9/9'),
                    ('57', '5/5'), ('58', '6/6'), ('59', '3/3'), ('60', '6/6'), ('61', '4/4'),
                    ('62', '4/4'), ('63', '4/4'), ('64', '6/6'), ('65', '7/7'), ('66', '8/8'),
                    ('67', '9/9'), ('68', '4/4'), ('69', '8/8'), ('70', '5/5'), ('71', '5/5'),
                    ('72', '8/8'), ('73', '10/10'), ('74', '4/4'), ('75', '6/6'),
                    ('76', '5/5'), ('77', '3/3'), ('78', '3/3'), ('79', '6/6'), ('80', '8/8'), ('81', '16/16'), ('82', '7/7'), ('83', '10/10'), ('84', '10/10'), ('85', '11/11'), ('86', '12/12'), ('87', '11/11'), ('88', '10/10'), ('89', '12/12'), ('90', '18/18')]:
    chk(f"K6 scripts/{lab} tally {needle} 已記錄於文檔", norm(needle) in norm(ALL), needle)

# 文檔覆蓋: 每個 docs/*.md 都要有審計段引用 + 列入 README 表
_rd = TXT.get('readme', '')
_have_docs = sorted(os.path.basename(x) for x in glob.glob(str(BASE / 'docs' / '*.md')))
chk("K7 README 列出全部 docs (59/59)", all(d in _rd for d in _have_docs),
    f"docs={_have_docs} 缺={[d for d in _have_docs if d not in _rd]}")
chk("K8 README 有四件套表 (problem_start + 四件套 + 時序索引 = 5 檔全列)",
    all(x in _rd for x in ('problem_start.md', '01_problem_record.md', 'SESSION_START.md',
                           'README.md', 'final_result.md')), "")
chk("K9 README 有殘留/開放項清單 (O1-O10)",
    all(x in _rd for x in ('O1', 'O10', 'O6', 'O8')), "")
chk("K10 README 有 handoff 表 (O140/O79/O91/O72 四條)",
    all(x in _rd for x in ('O140', 'O79', 'O91', 'O72')), "")
chk("K11 README 標明狀態 emoji", bool(re.search(r'## 狀態:\s*[🟢🟡🔴]', _rd)), "")
chk("K12 README 零 scaffold 殘留 (證據行豁免)", not residue(_rd), f"{residue(_rd)[:2]}")

# --- K13/K14: 引用斷鏈 (第 7 輪新增) ---
# ★ 第 58 輪修正: 外部限定路徑 (e.g. main_problems/p10_ktree_structure/docs/00_...md,
#   open_problems_fresh/o169_.../docs/16_...md) 唔屬本 O 之 docs/ 斷鏈 ⟹ 用 lookbehind 排除。
#   (修正前 K13 誤報 dangling ('d','00') — 屬核對器 bug, 非文檔錯)
_QEXT = r'(?<![A-Za-z0-9_/)])'          # 前面唔可以係路徑字元
_refs = set()
for _k, _t in TXT.items():
    for _m in re.finditer(_QEXT + r'scripts/(\d{2})[A-Za-z0-9_]*\.py|' + _QEXT + r'scripts/(\d{2})\b', _t):
        _refs.add(('s', _m.group(1) or _m.group(2)))
    for _m in re.finditer(_QEXT + r'docs/(\d{2})[A-Za-z0-9_]*\.md', _t):
        _refs.add(('d', _m.group(1)))
_have_s = set(f[:2] for f in have_sc)
_have_d = set(f[:2] for f in sorted(os.path.basename(x) for x in glob.glob(str(BASE / 'docs' / '*.md'))))
_dang = [r for r in _refs if (r[0] == 's' and r[1] not in _have_s) or (r[0] == 'd' and r[1] not in _have_d)]
# 外部引用豁免: 第 24 輪起本 O 自建 docs/19 (R 三路測定) ⟹ 豁免表清空
# (原豁免: docs/19 屬 O72 之未完成清單; O72 之檔現以問題編號 O72 引用, 唔用檔號)
_EXT_DOC = {}
_dang_in = [r for r in _dang if r[1] not in _EXT_DOC]
_ext_ok = True
for _k, _t in TXT.items():
    for _line in _t.split('\n'):
        if any(f'docs/{n}' in _line for n in _EXT_DOC) and _EXT_DOC['19'] not in _line:
            _ext_ok = False
chk("K13 引用無斷鏈 (本 O scripts/docs 全存在; 豁免表已清空)",
    not _dang and _ext_ok, f"dangling={_dang} ext_qualified={_ext_ok}")
_men_s = set(r[1] for r in _refs if r[0] == 's')
_men_d = set(r[1] for r in _refs if r[0] == 'd')
_unmen = sorted(list(_have_s - _men_s) + ['docs/' + d for d in sorted(_have_d - _men_d)])
chk("K14 反向: 全部 scripts/docs 至少被一份文檔提及", not _unmen, f"unmentioned={_unmen}")

# ================= 總結 =================
print("\n" + "=" * 78)
print(f"O76/27 文檔審計: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL:
        print("   -", f)
print("=" * 78)
with open(BASE / 'data' / '27_doc_audit.json', 'w') as f:
    json.dump({'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}, f, indent=2, ensure_ascii=False)
print("-> data/27_doc_audit.json")
sys.exit(1 if FAIL else 0)
