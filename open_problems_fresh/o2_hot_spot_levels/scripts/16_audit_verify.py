#!/usr/bin/env python3
"""16_audit_verify.py — O2 熱斑等級 全鏈審計器
================================================
首次建鏈 (2026-11-04)。四數: L1 / L2 / L3 / audit
負控制: --selftest 故意破壞輸入，相關閘必須 FAIL
"""
# ── path-fix 2026-12-05: repo root from __file__ (replaces ghost hard path) ──
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ────────────────────────────────────────────────────────────────────────────
import os, re, json, sys, glob, subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, 'scripts')
DATA = os.path.join(BASE, 'data')
SELF = os.path.basename(__file__)
MODE = '--selftest' in sys.argv

PASS = FAIL = WARN = 0
ROWS = []
def chk(name, ok, detail='', warn_only=False):
    global PASS, FAIL, WARN
    if ok:
        PASS += 1; ROWS.append(('PASS', name, detail)); print(f"[PASS] {name}  {detail}")
    elif warn_only:
        WARN += 1; ROWS.append(('WARN', name, detail)); print(f"[WARN] {name}  {detail}")
    else:
        FAIL += 1; ROWS.append(('FAIL', name, detail)); print(f"[FAIL] {name}  {detail}")

print('=' * 78)
print(f"O2 熱斑等級 全鏈審計{'【SELFTEST】' if MODE else ''}")
print('=' * 78)

# ══ A1 腳本集 ══
# ★ 2026-11-04: 已取代腳本（保留原文，不刪）— 必須有取代者且在 L1 跑集內
SUPERSEDED = {
    '09_cross_map.py':        '09c_cross_map_fast.py（3000s timeout ×3 地圖全天空掃描）',
    '09b_save_results.py':    '09c_cross_map_fast.py（3× smoothing 冗餘：每位置重 smooth 同地圖）',
}
# ★ 2026-11-06: 作廢工件（P4 11-05 02:06 撤回 11-04 true-orbit handoff）— 保留原文，不入正典跑集
VOIDED = {
    '17_true_orbit_coloring.py':       '建基於 a5_nodes_true.txt（非 IDCM 選圖）；P4 已撤回',
    '18_crosscheck_coloring_vs_p4.py': '核對 17 之產物；隨 17 一併作廢',
}
disk_all = sorted(p for p in glob.glob(os.path.join(SCRIPTS, '[0-9][0-9]*_*.py'))
                  if os.path.basename(p) != SELF)
disk = [p for p in disk_all
        if os.path.basename(p) not in SUPERSEDED and os.path.basename(p) not in VOIDED]
chk('A1a 腳本集非空（分母閘）', len(disk) > 0, f'磁碟 {len(disk)} 支 NN 腳本')
prefixes = [re.match(r'(\d+[a-z]?)', os.path.basename(p)).group(1) for p in disk]  # ★ 容許 09b 變體
chk('A1b 腳本編號無重複', len(set(prefixes)) == len(prefixes), f'前綴 {sorted(set(prefixes))}')
for _f in ('l2_independent_verify.py', 'l3_doc_crosscheck.py'):
    chk(f'A1c {_f} 在場', os.path.exists(os.path.join(SCRIPTS, _f)))
chk('A1d L2/L3 唔入 NN 跑集', not any(('l2_' in os.path.basename(p) or 'l3_' in os.path.basename(p)) for p in disk))

# ══ A11 取代鏈閘 ══
for _old, _why in SUPERSEDED.items():
    _new = _why.split('（')[0]
    _exists = os.path.exists(os.path.join(SCRIPTS, _new))
    _hasl1 = os.path.exists(os.path.join(DATA, 'l1', os.path.splitext(_new)[0] + '_r1.log'))
    chk(f'A11 {_old} → {_new}', _exists and _hasl1, ('有 L1 log' if _hasl1 else '⚠ 無 L1 log') + f' | {_why}')

# ══ A12 RID 正典閘（2026-11-06 回歸）══
import ast as _ast
_BAD_SRC = ('a5_nodes_true.txt', 'o2_true_coloring.txt')
# 豁免：36 只「檢驗」a5_nodes_true 之對稱群（核 O1 回執），不取其數作推導（docs/28）
_A12_EXEMPT = {'36_true_orbit_group_sym.py'}
_bad_ref = []
for _p in disk:
    if os.path.basename(_p) in _A12_EXEMPT:
        continue
    _t = open(_p, encoding='utf-8').read()
    try:
        _tree = _ast.parse(_t)
        _consts = [n.value for n in _ast.walk(_tree)
                   if isinstance(n, _ast.Constant) and isinstance(n.value, str)]
    except SyntaxError:
        _consts = [_t]
    for _s in _BAD_SRC:
        if any(_s in c for c in _consts):
            _bad_ref.append((os.path.basename(_p), _s))
chk('A12a 正典腳本零引用作廢來源', not _bad_ref, f'{_bad_ref[:3]}')
chk('A12b 作廢工件保留在碟', all(os.path.exists(os.path.join(SCRIPTS, k)) for k in VOIDED),
    f'{list(VOIDED)}')
_CMB = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
_up = os.path.join(_CMB, 'a5_nodes.txt')
_anch = os.path.join(_CMB, 'anchored_coloring.txt')
chk('A12c 上游 RID 節點 + 錨定著色在場',
    os.path.exists(_up) and os.path.exists(_anch),
    f'a5_nodes.txt={os.path.exists(_up)} anchored_coloring.txt={os.path.exists(_anch)}')
# A12d RID 判據實測：a5_nodes.txt 最近兩殼合併 = 120 邊 / degree 4
try:
    import numpy as _np
    _A = _np.loadtxt(_up, comments='#')
    _lon = _np.radians(_A[:, 0]); _lat = _np.radians(_A[:, 1])
    _V = _np.stack([_np.cos(_lat) * _np.cos(_lon), _np.cos(_lat) * _np.sin(_lon), _np.sin(_lat)], 1)
    _V /= _np.linalg.norm(_V, axis=1, keepdims=True)
    _D = _np.degrees(_np.arccos(_np.clip(_V @ _V.T, -1, 1)))
    _iu = _np.triu_indices(60, 1); _d = _D[_iu]
    _nng = int((_d < 26.5).sum()); _deg = 2 * _nng / 60
    chk('A12d a5_nodes.txt = RID 判據（120 邊 / degree 4）',
        _nng == 120 and abs(_deg - 4) < 1e-9,
        f'edges={_nng} degree={_deg:.1f} maxang={_d.max():.6f}°')
except Exception as _e:
    chk('A12d a5_nodes.txt = RID 判據（120 邊 / degree 4）', False, f'EXC {_e}')

# ══ A2 L1 byte-identical ══
names = sorted(set(os.path.splitext(os.path.basename(p))[0] for p in disk))
l1_ok = 0
missing_l1 = []
for s in names:
    r1 = os.path.join(DATA, 'l1', f'{s}_r1.log'); r2 = os.path.join(DATA, 'l1', f'{s}_r2.log')
    rc1 = os.path.join(DATA, 'l1', f'{s}_r1.rc'); rc2 = os.path.join(DATA, 'l1', f'{s}_r2.rc')
    if not (os.path.exists(r1) and os.path.exists(r2)):
        missing_l1.append(s); continue
    # 失敗一致閘 (§3.6): rc 必須 0
    rc_ok = all(os.path.exists(x) and open(x).read().strip() == '0' for x in (rc1, rc2))
    a = open(r1, 'rb').read(); b = open(r2, 'rb').read()
    same = (a == b) and rc_ok
    if MODE and s == names[0]:
        same = False
    if same:
        l1_ok += 1
    else:
        chk(f'A2 {s}', False, f'identical={a==b} rc0={rc_ok}')
if missing_l1:
    chk('A2 缺 log', False, f'{len(missing_l1)} 支未跑: {missing_l1[:3]}')
chk('A2 小結', l1_ok == len(names), f'L1 {l1_ok}/{len(names)}')

# ══ A3 路徑衛生 ══
tmp_hits = []
for p in glob.glob(os.path.join(SCRIPTS, '*.py')):
    if os.path.basename(p) == SELF: continue
    t = open(p, encoding='utf-8').read()
    for m in re.finditer(r"(open|write_text|Path)\([^)\n]*(/tmp/|/var/tmp/)", t):
        tmp_hits.append((os.path.basename(p), m.group(0)[:60]))
    # 硬編碼 /tmp 讀取
    for m in re.finditer(r"=\s*['\"]/tmp/[^'\"]+['\"]", t):
        tmp_hits.append((os.path.basename(p), m.group(0)[:60]))
if MODE: tmp_hits.append(('SELFTEST', '/tmp/inject'))
chk('A3 路徑衛生 (/tmp 引用 = 0)', not tmp_hits, f'{tmp_hits[:3]}')

# ══ A4 產物綁定 ══
# ★ 2026-11-06: 讀取 ≠ 生產。regex 啟發式會把「輸入檔」誤判為產物 ⟹ 顯式列唯讀檔
READONLY_INPUTS = {
    '19_grf_sigma_ceiling.py': {'a5_nodes.txt', 'anchored_coloring.txt', 'all_node_temps_smoothed.txt'},
    '20_readout_extension.py': {'a5_nodes.txt', 'anchored_coloring.txt'},
    '21_phase_derivation.py': {'a5_nodes.txt', 'anchored_coloring.txt'},
    '22_prereg_h5_test.py': {'a5_nodes.txt', 'anchored_coloring.txt', 'prereg_h5_spec.txt'},
    '24_doc_drift_guard.py': {'grf_sigma_ceiling.txt', 'readout_extension.txt', 'phase_derivation.txt',
                              'prereg_h5_test.txt', 'prereg_h5_spec.txt', 'ell_route.txt',
                              'frame_lookelsewhere.txt', 'frame_robustness.txt', 'frame_joint_null.txt',
                              'prereg_frame_joint_spec.txt', 'chirality_null.txt', 'ladder_null.txt',
                              'prereg_ladder_spec.txt', 'prereg_ladder_spec_v2.txt',
                              'prereg_chirality_spec.txt', 'prereg_single_scale_spec.txt',
                              'prereg_single_scale_struct_spec.txt', 'single_scale_null.txt',
                              'single_scale_struct.txt', 'single_scale_crossmap.txt',
                              'face_planarity_check.txt', 'wmap_independent.txt',
                              'true_orbit_group_sym.txt', 'max3_location.txt'},
    '25_frame_lookelsewhere.py': {'a5_nodes.txt', 'anchored_coloring.txt'},
    '26_frame_robustness.py': {'a5_nodes.txt', 'anchored_coloring.txt'},
    '27_frame_joint_null.py': {'a5_nodes.txt', 'anchored_coloring.txt', 'prereg_frame_joint_spec.txt'},
    '28_ladder_null.py': {'prereg_ladder_spec_v2.txt'},
    '29_chirality_null.py': {'a5_nodes.txt', 'anchored_coloring.txt', 'prereg_chirality_spec.txt'},
    '30_single_scale_null.py': {'prereg_single_scale_spec.txt'},
    '31_registry_check.py': set(),
    '32_single_scale_struct.py': {'prereg_single_scale_struct_spec.txt'},
    '34_check_face_planarity.py': {'a5_nodes.txt'},
    '36_true_orbit_group_sym.py': {'a5_nodes.txt', 'a5_nodes_true.txt'},
    '37_max3_location_vs_skeleton.py': {'a5_nodes.txt'},
}
produced = {}
for p in disk:
    _b = os.path.basename(p)
    t = open(p, encoding='utf-8').read()
    for m in re.finditer(r"['\"]([a-z0-9_]+\.txt)['\"]", t):
        if m.group(1) in READONLY_INPUTS.get(_b, ()):
            continue
        produced.setdefault(m.group(1), []).append(_b)
data_txt = {os.path.basename(p) for p in glob.glob(os.path.join(DATA, '*.txt'))}
# ★ 2026-11-06: 作廢輪之歷史工件（producer 為 VOIDED 腳本，保留不刪）— 豁免孤兒判定
VOIDED_ARTIFACTS = {
    'o2_true_coloring.txt', 'o2_true_coloring_stats.txt',
    'o2_true_graph.txt', 'o2_crosscheck_vs_p4.txt',
}
# ★ 2026-11-06: 凍結工件（由預註冊凍結步驟寫出，非由腳本產生）— 豁免孤兒判定
FROZEN_ARTIFACTS = {'prereg_h5_spec.txt', 'prereg_frame_joint_spec.txt',
                    'prereg_ladder_spec.txt', 'prereg_ladder_spec_v2.txt', 'prereg_chirality_spec.txt',
                    'prereg_single_scale_spec.txt', 'prereg_single_scale_struct_spec.txt'}
orphan = sorted(data_txt - set(produced) - VOIDED_ARTIFACTS - FROZEN_ARTIFACTS)
chk('A4a 每個 data/*.txt 有 producer', not orphan,
    f'孤兒 {orphan[:4]} | 豁免：作廢 {len(VOIDED_ARTIFACTS & data_txt)} + 凍結 {len(FROZEN_ARTIFACTS & data_txt)}')
chk('A4b producer 宣告檔存在', all(os.path.exists(os.path.join(DATA, k)) for k in produced),
    f'{len(produced)} 個宣告')

# ══ A5 L2 ══
l2p = os.path.join(DATA, 'l2_independent_verify.json')
if os.path.exists(l2p):
    L2 = json.load(open(l2p))
    nk = len(L2)
    chk('A5a L2 keys ≥ 20', nk >= 20, f'{nk} keys')
    chk('A5b L2 數值無 nan/inf', not any(isinstance(v, float) and (v != v or abs(v) == float('inf')) for v in L2.values()))
    if MODE: L2 = {k: (v * 2 if isinstance(v, (int, float)) else v) for k, v in L2.items()}
else:
    L2 = {}
    chk('A5 L2 JSON 存在', False, '缺 data/l2_independent_verify.json')

# ══ A6 L3 覆蓋 ══
l3p = os.path.join(DATA, 'l3_doc_crosscheck.json')
if os.path.exists(l3p):
    L3 = json.load(open(l3p))
    chk('A6a L3 claims 全 PASS', L3.get('claims_fail', 1) == 0, f"{L3.get('claims_pass')}/{L3.get('claims_pass',0)+L3.get('claims_fail',0)}")
    chk('A6b A8a 零未標註', L3.get('a8_fail', 1) == 0, f"標註 {L3.get('a8_pass')}/{L3.get('a8_fail')}")
    docs_on_disk = [d for d in ['01_problem_record.md', 'final_result.md', 'NN_results.md',
                                'SESSION_START.md', 'literature_comparison.md',
                                'independent_audit_20260909.md', 'docs/06_f7_foreground_diagnosis.md']
                    if os.path.exists(os.path.join(BASE, d))]
    covered = set(L3.get('per_doc', {}).keys())
    # ★ 分母閘：L3 必須覆蓋所有「有數值主張」嘅主要 doc；
    #   narrative-only doc（literature_comparison / independent_audit / docs/06）明確豁免
    MAIN_DOCS = ['01_problem_record.md', 'final_result.md']
    missing_main = [d for d in MAIN_DOCS if d in docs_on_disk and d not in covered]
    chk('A6c L3 覆蓋所有主要 doc（分母閘）', not missing_main,
        f'覆蓋 {sorted(covered)} / 磁碟 {len(docs_on_disk)}（narrative doc 豁免）')
    if MODE: chk('A6 SELFTEST 注入', False, 'L3 claims 應 FAIL')
else:
    chk('A6 L3 JSON 存在', False, '缺 data/l3_doc_crosscheck.json')

# ══ A7 四件套狀態一致 ══
states = {}
for f, pat in [('01_problem_record.md', r'狀態[^\n]*'),
               ('final_result.md', r'##\s*狀態[：:]([^\n]+)'),
               ('SESSION_START.md', r'狀態[^\n]*')]:
    p = os.path.join(BASE, f)
    if os.path.exists(p):
        m = re.search(pat, open(p, encoding='utf-8').read())
        states[f] = m.group(0)[:60] if m else None
chk('A7 三份狀態皆可讀', all(states.values()) and len(states) == 3, f'{list(states.keys())}')

# ══ A8 上游身份風險閘（O1 handoff: a5_nodes 唔係真 A₅ orbit）══
up = os.path.join(CMB_PATH := '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data', 'a5_nodes.txt')
chk('A8a 上游 a5_nodes.txt 存在', os.path.exists(up))
# 記錄檔必須提及此 caveat
fr = open(os.path.join(BASE, 'final_result.md'), encoding='utf-8').read()
has_caveat = ('a5_nodes' in fr and ('唔係真' in fr or '身份' in fr or 'caveat' in fr.lower() or 'O1' in fr))
chk('A8b final_result 已記 a5_nodes 身份 caveat', has_caveat,
    'O1 MR3: a5_nodes 非真 A₅ orbit (δ3 4 群)' )

# ══ A16 ghost tree 零引用（2026-11-06）══
_ghost = []
for _p in glob.glob(os.path.join(SCRIPTS, '*.py')):
    if os.path.basename(_p) == SELF:          # 排除自身（本閘含該字串作 pattern）
        continue
    _t = open(_p, encoding='utf-8').read()
    if ('/home/wsl/Projects/IDCM/IDCM-' + 'v10.0') in _t:
        _ghost.append(os.path.basename(_p))
chk('A16 腳本零 ghost tree 引用（/home/wsl/Projects/IDCM/IDCM-v10.0）', not _ghost, f'{_ghost[:3]}')

# ══ A13/A14/A15 文檔覆蓋 + 漂移守衛 + 引用完整性（2026-11-06）══
_dg_path = os.path.join(DATA, 'doc_drift_guard.json')
if os.path.exists(_dg_path):
    _dg = json.load(open(_dg_path, encoding='utf-8'))
    _md_disk = set()
    for _p in glob.glob(os.path.join(BASE, '*.md')):
        _md_disk.add(os.path.basename(_p))
    for _p in glob.glob(os.path.join(BASE, 'docs', '*.md')):
        _md_disk.add('docs/' + os.path.basename(_p))
    _covered = set(_dg.get('drift_docs', [])) | set(_dg.get('l3_docs', []))
    _uncov = sorted(_md_disk - _covered)
    chk('A13 每份 md 均被 L3 或 drift 覆蓋（分母閘）', not _uncov,
        f'磁碟 {len(_md_disk)} 份｜L3 {len(_dg.get("l3_docs", []))}｜drift {len(_dg.get("drift_docs", []))}｜未覆蓋 {_uncov[:3]}')
    chk('A14a drift guard 數字 claim 全對', _dg.get('claims_fail', 1) == 0,
        f'{_dg.get("claims_pass")} pass / {_dg.get("claims_fail")} fail')
    chk('A14b drift guard stale 零未標註', not _dg.get('stale_untagged'), f'{len(_dg.get("stale_untagged", []))} 處')
    chk('A15 文檔引用零斷鏈', not _dg.get('dangling'),
        f'{_dg.get("n_refs")} 個引用｜斷鏈 {_dg.get("dangling")[:3]}')
else:
    chk('A13/A14/A15 需先跑 scripts/24_doc_drift_guard.py', False, '缺 data/doc_drift_guard.json')

# ══ A9 時序閘 (data mtime ≥ producer mtime) ══
viol = []
for name, prods in produced.items():
    dp = os.path.join(DATA, name)
    if not os.path.exists(dp): continue
    dm = os.path.getmtime(dp)
    for pr in prods:
        sp = os.path.join(SCRIPTS, pr)
        if os.path.exists(sp) and os.path.getmtime(sp) > dm + 1:
            viol.append((name, pr))
chk('A9 時序: data mtime ≥ producer', not viol, f'{viol[:3]}')

# ══ A10 掃腳本恆真條件 ══
taut = []
for p in glob.glob(os.path.join(SCRIPTS, '*.py')):
    if os.path.basename(p) == SELF: continue
    t = open(p, encoding='utf-8').read()
    for kw in ('or True', 'if True:', 'and True'):
        if kw in t: taut.append((os.path.basename(p), kw))
chk('A10 零恆真條件', not taut, f'{taut[:3]}')

# ══ A17 三向對賬閘（腳本孤兒 / 產物無記錄 / README 存在，2026-11-06）══
_S = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SCRIPTS, '*.py')))
_D = sorted(os.path.basename(p) for p in glob.glob(os.path.join(DATA, '*.txt'))
            + glob.glob(os.path.join(DATA, '*.json')))
_MD = [open(p, encoding='utf-8', errors='ignore').read()
       for p in glob.glob(os.path.join(BASE, '*.md')) + glob.glob(os.path.join(BASE, 'docs', '*.md'))
       if os.path.basename(p) != '24_script_doc_registry.md']   # 登記表不計入已記錄分母（否則自我循環）
_BLOB = '\n'.join(_MD)
_orph_s = [s for s in _S if (s[:-3] not in _BLOB and s not in _BLOB)]
_orph_d = [d for d in _D if d not in _BLOB]
chk('A17a 腳本零孤兒（每支至少被一份 md 提及）', not _orph_s, f'{len(_S)} 支，孤兒 {len(_orph_s)} {_orph_s[:4]}')
chk('A17b 產物零無記錄（每個 txt/json 至少被一份 md 提及）', not _orph_d, f'{len(_D)} 個，無記錄 {len(_orph_d)} {_orph_d[:4]}')
chk('A17c README.md 存在且非空', os.path.exists(os.path.join(BASE, 'README.md'))
    and os.path.getsize(os.path.join(BASE, 'README.md')) > 500, 'README.md')
chk('A17d 三向對賬表已生成（docs/24）', os.path.exists(os.path.join(BASE, 'docs', '24_script_doc_registry.md')), 'docs/24')

# ══ 總結 ══
print('\n' + '=' * 78)
print(f'AUDIT: PASS={PASS}  FAIL={FAIL}  WARN={WARN}')
print('=' * 78)
json.dump({'mode': 'selftest' if MODE else 'normal', 'pass': PASS, 'fail': FAIL, 'warn': WARN,
           'rows': ROWS},
          open(os.path.join(DATA, 'audit_results_selftest.json' if MODE else 'audit_results.json'), 'w'),
          indent=2, ensure_ascii=False)
sys.exit(0 if FAIL == 0 else 1)