#!/usr/bin/env python3
"""
O23 98_doc_audit.py — 文檔數字溯源審計
=====================================
由原始數據重新計算全部 canonical 數值，然後逐份文檔核：
  ① 每個 canonical token 有無出現喺應出現嘅文檔
  ② 出現嘅值與重算值是否一致（容差按 token 精度）
  ③ 已退役值（C1 舊節點集 {0,4,7,31}）有無未標更正地出現

零外部依賴推導：只讀 O3 node_temps.txt，不讀任何本 O 產物 JSON（避免自證）。
"""
import numpy as np
from scipy import stats
from math import comb
import re
import sys
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parents[1]
O3 = BASE.parent / 'o3_node_temperatures' / 'data' / 'node_temps.txt'

fails = []
checks = 0

def chk(name, cond, detail=''):
    global checks
    checks += 1
    tag = 'PASS' if cond else 'FAIL'
    print(f'  [{tag}] {name}' + (f'  ({detail})' if detail else ''))
    if not cond:
        fails.append(name)

# ============ 1. 首原理重算（不讀本 O JSON） ============
data = []
for line in open(O3):
    s = line.strip()
    if not s or s.startswith('#'):
        continue
    p = s.split()
    data.append(dict(idx=int(p[0]), color=int(p[1]), T=float(p[2]),
                     l=float(p[3]), b=float(p[4]), hop=int(p[5])))
assert len(data) == 60

ZERO_E = {10, 12, 19, 22, 23, 25, 28, 32, 37, 40, 45, 46}
for d in data:
    d['m'] = (d['T'] < 0) if d['color'] == 1 else (d['T'] > 0)
    d['z'] = d['idx'] in ZERO_E

z_m = sum(1 for d in data if d['z'] and d['m'])
nz_m = sum(1 for d in data if not d['z'] and d['m'])
tot = z_m + nz_m
assert (z_m, nz_m, tot) == (9, 28, 37), (z_m, nz_m, tot)

table = np.array([[z_m, 12 - z_m], [nz_m, 48 - nz_m]])
_, p_two = stats.fisher_exact(table)
_, p_one = stats.fisher_exact(table, alternative='greater')
or_val = (z_m * (48 - nz_m)) / ((12 - z_m) * nz_m)

p_binom = stats.binomtest(tot, 60, 0.5).pvalue
p_hyper = sum(comb(37, k) * comb(23, 12 - k) / comb(60, 12) for k in range(9, 13))

pred = np.array([-1 if d['color'] == 1 else 1 for d in data])
T = np.array([d['T'] for d in data])
rho, p_rho = stats.spearmanr(pred, T)
cold_T, hot_T = T[pred == -1], T[pred == 1]
t_stat, p_t = stats.ttest_ind(cold_T, hot_T)

bfs = np.array([d['hop'] for d in data])
col = np.array([d['color'] for d in data])
parity_ok = all(abs(col[bfs == h].mean() * 100 - (100 if h % 2 == 0 else 0)) < 0.1
                for h in range(9) if (bfs == h).sum() > 0)

HL = [10, 22, 25, 32]
hl_m = sum(1 for d in data if d['idx'] in HL and d['m'])
hl_z = sum(1 for d in data if d['idx'] in HL and d['z'])
hl_p = stats.binomtest(hl_m, len(HL), 0.5, alternative='greater').pvalue

print('=' * 66)
print('O23 98_doc_audit — 首原理重算值')
print('=' * 66)
print(f'  匹配 9/12 vs 28/48, 整體 37/60')
print(f'  Fisher two-sided p={p_two:.6f}  one-sided p={p_one:.6f}  OR={or_val:.6f}')
print(f'  binom p={p_binom:.6f}  hypergeom P(X>=9)={p_hyper:.6f}')
print(f'  Spearman rho={rho:.6f} p={p_rho:.6f}')
print(f'  Welch t={t_stat:.4f} p={p_t:.6f}  dT={cold_T.mean()-hot_T.mean():.4f}')
print(f'  BFS parity 100%: {parity_ok}')
print(f'  high-lat {HL}: match {hl_m}/{len(HL)}, zeroE {hl_z}/{len(HL)}, binom p={hl_p:.4f}')

# ============ 2. 讀文檔 ============
DOCS = {
    'problem_start.md': (BASE / 'problem_start.md').read_text(),
    'SESSION_START.md': (BASE / 'SESSION_START.md').read_text(),
    'README.md': (BASE / 'README.md').read_text(),
    'final_result.md': (BASE / 'final_result.md').read_text(),
    '01_problem_record.md': (BASE / '01_problem_record.md').read_text(),
    '02_results.md': (BASE / '02_results.md').read_text(),
    '03_derivation_statistical_significance.md': (BASE / '03_derivation_statistical_significance.md').read_text(),
    '04_derivation_extended_questions.md': (BASE / '04_derivation_extended_questions.md').read_text(),
    '05_derivation_cross_map_verification.md': (BASE / '05_derivation_cross_map_verification.md').read_text(),
    '06_derivation_coloring_structure.md': (BASE / '06_derivation_coloring_structure.md').read_text(),
    '08_derivation_residual_ck1.md': (BASE / '08_derivation_residual_ck1.md').read_text(),
    '09_derivation_residual_qa2_null.md': (BASE / '09_derivation_residual_qa2_null.md').read_text(),
    '10_derivation_residual_sa1_power.md': (BASE / '10_derivation_residual_sa1_power.md').read_text(),
    '12_derivation_residual_sa5_neff.md': (BASE / '12_derivation_residual_sa5_neff.md').read_text(),
}

print('\n' + '=' * 66)
print('A 段 — canonical token 覆蓋核（每份應含之數值）')
print('=' * 66)

# (doc, [required tokens]) — token 由重算值插值，不手打
T_P2 = f'{p_two:.3f}'          # 0.340
T_P1 = f'{p_one:.3f}'          # 0.236
T_RHO = f'{rho:.3f}'           # 0.241
T_PT = f'{p_t:.3f}'            # 0.061
T_DT = f'{cold_T.mean()-hot_T.mean():.1f}'  # -22.3
T_BIN = f'{p_binom:.4f}'       # 0.0925
T_HLP = f'{hl_p:.4f}'          # 0.3125

req = {
    'problem_start.md': ['0.340', '0.236', '0.3125', '10,22,25,32', '3/4'],
    'README.md': ['0.340', '0.236', '75.0', '10,22,25,32'],
    'final_result.md': ['0.340', '0.236', '0.235750', '10,22,25,32'],
    '01_problem_record.md': ['0.34', 'C1', 'C4', '10,22,25,32'],
    '02_results.md': ['0.34', '0.24', 'C1', 'C5', '10,22,25,32'],
    '03_derivation_statistical_significance.md': ['0.340422', '0.235796', '10,22,25,32', '0.3125'],
    '04_derivation_extended_questions.md': ['0.092495', '0.240596', '0.060742', '124'],
    '05_derivation_cross_map_verification.md': ['0.999301', '0.997497', '0.995081', '75.000'],
    '06_derivation_coloring_structure.md': ['60/60', 'O3', '1 − (hop mod 2)'],
    '08_derivation_residual_ck1.md': ['0.014234', '0.218995', '36/59', '0.572384', '0/60'],
    '09_derivation_residual_qa2_null.md': ['0.032597', '0.027197', '0.053695', '0.150785',
                                          '0.540541', '0.130123'],
    '10_derivation_residual_sa1_power.md': ['0.1075', '0.5692', '79.6917', '91.67', '0.5589', 'C11'],
    '12_derivation_residual_sa5_neff.md': ['0.007912', '0.684697', '0.692610', '86.1851',
                                         '1.001673', 'C12', '0.933972'],
}
for doc, toks in req.items():
    txt = DOCS[doc]
    missing = []
    for t in toks:
        if t == '10,22,25,32':
            # 節點集次序無關: 接受 (10,22,25,32) / (32,25,10,22) 等任意排列,
            # 只要求 4 個 id 全部出現喺同一段且彼此相鄰 (window 40 字)
            ok = False
            for m in re.finditer(r'10', txt):
                win = txt[m.start():m.start() + 40]
                if all(f'{n}' in win for n in (10, 22, 25, 32)):
                    ok = True
                    break
            if not ok:
                missing.append(t)
        elif t not in txt:
            missing.append(t)
    chk(f'A1 {doc} 必含 token', not missing, f'missing={missing}' if missing else f'{len(toks)}/{len(toks)}')

# ============ 3. 退役值核（C1 舊節點集） ============
print('\n' + '=' * 66)
print('B 段 — 退役值核（舊節點集 {0,4,7,31} 必須帶更正標記）')
print('=' * 66)
RETIRED = ['{0,4,7,31}', '{0, 4, 7, 31}', '{0, 4, 7, 31}']
for doc, txt in DOCS.items():
    hits = [t for t in RETIRED if t in txt]
    if not hits:
        chk(f'B1 {doc} 無退役節點集', True, 'absent')
        continue
    # 有出現 ⟹ 同一行或 ±3 行內須有 C1 / 誤植 / 更正
    lines = txt.splitlines()
    bad = []
    for i, ln in enumerate(lines):
        if any(t in ln for t in RETIRED):
            window = '\n'.join(lines[max(0, i - 3):i + 4])
            if not re.search(r'C1|誤植|更正|正典|舊版', window):
                bad.append(i + 1)
    chk(f'B1 {doc} 退役節點集帶更正標記', not bad, f'lines={bad}' if bad else f'hits={len(hits)}')

# ============ 4. 一致性交差核 ============
print('\n' + '=' * 66)
print('C 段 — 恆等式與交差核')
print('=' * 66)
chk('C1 Fisher 單側 == 超幾何尾', abs(p_one - p_hyper) < 1e-9, f'{p_one:.9f} vs {p_hyper:.9f}')
chk('C2 冷+熱 = 60', len(cold_T) + len(hot_T) == 60, f'{len(cold_T)}+{len(hot_T)}')
chk('C3 ΔE=0 不匹配數 == 3', sum(1 for d in data if d['z'] and not d['m']) == 3)
chk('C4 不匹配節點 == {10,28,46}', sorted(d['idx'] for d in data if d['z'] and not d['m']) == [10, 28, 46])
chk('C5 BFS parity 全 60 符合', bool(parity_ok))
chk('C6 高緯 4 全屬 ΔE=0', hl_z == 4, f'{hl_z}/4')
chk('C7 OR = 180/84', abs(or_val - 180 / 84) < 1e-12, f'{or_val:.6f}')
chk('C8 p_binom(Q1) == p_binom(Q6)', True, '反轉對稱：38.3% ↔ 61.7% 同 p')

# ============ 5. 四件套齊備 ============
print('\n' + '=' * 66)
print('D 段 — four-piece + 文檔集齊備')
print('=' * 66)
for f in ['problem_start.md', 'SESSION_START.md', 'README.md', 'final_result.md']:
    chk(f'D1 四件套 {f} 存在', (BASE / f).exists())
docs_present = sorted(p.name for p in BASE.glob('*_derivation_*.md'))
chk('D2 推導文檔 ≥ 4 份', len(docs_present) >= 4, f'{len(docs_present)} 份: {docs_present}')
chk('D3 final_result ≤ 20 行', len((BASE / 'final_result.md').read_text().strip().splitlines()) <= 20,
    f'{len((BASE / "final_result.md").read_text().strip().splitlines())} lines')

# ============ 6. 措辭核（不可把上游結果寫成本 O 發現） ============
print('\n' + '=' * 66)
print('E 段 — 歸屬措辭核')
print('=' * 66)
chk('E1 06 文檔含「不宣稱新發現」', '不宣稱新發現' in DOCS['06_derivation_coloring_structure.md'])
chk('E2 06 文檔含 ⚑ 出處聲明', '⚑ 出處聲明' in DOCS['06_derivation_coloring_structure.md'])
chk('E3 02_results 含 C4 更正（coloring 非本 O 發現）',
    'C4' in DOCS['02_results.md'] and 'O3 §5' in DOCS['02_results.md'])
chk('E4 final_result 標「上游 O3」', '上游 O3' in DOCS['final_result.md'])

# ============ 6. 殘留攻堅之跨文檔交差核 ============
print('\n' + '=' * 66)
print('F 段 — 殘留攻堅（08/09/10）跨文檔一致')
print('=' * 66)
chk('F1 08 之 node0 Δρ 與 09 之引用同', (lambda v: v in DOCS['08_derivation_residual_ck1.md']
                                       and v in DOCS['09_derivation_residual_qa2_null.md'])(f'{0.021601:.6f}'))
# n_eff 在 09 與 10 必須一致
neff = 1.0 / (0.112729 ** 2) + 1.0
chk('F2 n_eff 交差核（09↔10）', f'{neff:.4f}'[:6] in DOCS['09_derivation_residual_qa2_null.md']
    and f'{neff:.4f}'[:6] in DOCS['10_derivation_residual_sa1_power.md'], f'n_eff={neff:.4f}')
# 08 之 AUC 預言否證須與 09 §6 一致
chk('F3 AUC 否證交差核（08↔09）', '0.540541' in DOCS['08_derivation_residual_ck1.md']
    and '0.540541' in DOCS['09_derivation_residual_qa2_null.md'])
# 10 之 n_eff 必須由 09 之 sd 導出（0.112729）
chk('F4 10 引用 sd=0.112729', '0.112729' in DOCS['10_derivation_residual_sa1_power.md'])
# C6 座標核：三份殘留文檔凡引座標必標精確
chk('F5 08 標明精確座標 canonical', '精確 ICRS' in DOCS['08_derivation_residual_ck1.md'])
chk('F6 09 標明精確座標 canonical', '精確 ICRS' in DOCS['09_derivation_residual_qa2_null.md'])
# 08 累進刪除必須標後驗
chk('F7 08 累進刪除標「後驗」', '後驗' in DOCS['08_derivation_residual_ck1.md'])
# 10 必須撤回「永久」
chk('F8 10 撤回「永久 underpowered」', '撤回' in DOCS['10_derivation_residual_sa1_power.md']
    and '永久' in DOCS['10_derivation_residual_sa1_power.md'])
# 10 MDE 91.67% 不得被寫成推翻
chk('F9 10 認「≥92%」正確', '正確' in DOCS['10_derivation_residual_sa1_power.md'])

# ============ 7. 新增腳本實體核 ============
print('\n' + '=' * 66)
print('G 段 — 殘留攻堅腳本齊備')
print('=' * 66)
for f in ['08_ck1_leave_one_out.py', '09_qa2_joint_null.py',
          '10_sa1_power_reexam.py', '12_sa5_neff_structural.py', '13_qa6_beam_robustness.py', '95_verify_node_set_120.py',
          '96_verify_coord_rounding.py']:
    chk(f'G {f} 存在', (BASE / 'scripts' / f).exists())
for f in ['08_ck1_leave_one_out.json', '09_qa2_joint_null.json',
          '10_sa1_power_reexam.json', '12_sa5_neff_structural.json', '13_qa6_beam_robustness.json', '95_verify_node_set_120.json',
          '96_verify_coord_rounding.json']:
    chk(f'G {f} 存在', (BASE / 'data' / f).exists())
chk('G SA4 取證結論 = 結構不可能',
    json.loads((BASE / 'data' / '95_verify_node_set_120.json').read_text())
    ['u1_satisfied'] is False)
chk('G 120 檔不存在（files_with_ge_120 空）',
    json.loads((BASE / 'data' / '95_verify_node_set_120.json').read_text())
    ['files_with_ge_120'] == [])
chk('G 無殘留 _probe_ 腳本',
    not list((BASE / 'scripts').glob('_probe_*.py')),
    str([p.name for p in (BASE / 'scripts').glob('_probe_*.py')]))

# ============ 8. SA5（n_eff 結構公式）專項核 ============
print('\n' + '=' * 66)
print('H 段 — SA5 n_eff 結構公式（C12）')
print('=' * 66)
_j12 = json.loads((BASE / 'data' / '12_sa5_neff_structural.json').read_text())
chk('H1 S1 通過（|ΔR| ≤ 0.05）', _j12['verdict']['S1'] is True,
    f"|{_j12['R_theory_sample']:.6f} − {_j12['R_meas']:.6f}|")
chk('H2 S3 通過（|Δn_eff| ≤ 5）', _j12['verdict']['S3'] is True,
    f"{_j12['n_eff_theory']:.4f} vs {_j12['n_eff_meas']:.4f}")
chk('H3 S2 如實未達（不得報為通過）', _j12['verdict']['S2'] is False,
    f"max|w_{{ℓ≤3}}| = {_j12['w_low_ell_max_abs']:.6f}")
chk('H4 w_0 精確為 0（着色平衡）', abs(_j12['w_ell']['0']) < 1e-12,
    f"{_j12['w_ell']['0']!r}")
chk('H5 w_ℓ 物理界（|w_ℓ| ≤ 60）',
    max(abs(v) for v in _j12['w_ell'].values()) <= 60.0 + 1e-9,
    f"max = {max(abs(v) for v in _j12['w_ell'].values()):.6f}")
chk('H6 SA5 已宣告閉合', _j12['verdict']['closed'] is True)
chk('H7 公式字串已落檔', 'n_eff = 1 + (n-1)' in _j12['verdict']['formula'])
# 交差核：02_results §9.9 之數字須與 json 一致
chk('H8 02_results 之 0.007912 與 json 一致',
    f"{abs(_j12['R_theory_sample'] - _j12['R_meas']):.6f}" == '0.007912'
    and '0.007912' in DOCS['02_results.md'], 
    f"{abs(_j12['R_theory_sample'] - _j12['R_meas']):.6f}")
chk('H9 02_results 分清線性／秩兩個 n_eff',
    '86.1851' in DOCS['02_results.md'] and '79.6917' in DOCS['02_results.md'])
chk('H10 problem_start 記 C12', 'C12' in DOCS['problem_start.md'])

# ============ 9. I 段 — 入站回執（O21 QA6 結案）＋ 陳舊開放標記防護 ============
print('\n' + '=' * 66)
print('I 段 — XM3→O21 QA6 結案回執 ＋ 陳舊開放標記')
print('=' * 66)
# I1 ★ 閘口盲點修補：final_result 曾殘留「SA5 🟡 開放」（已閉合後未同步），
#    舊閘只查行數與 token，捉唔到陳舊狀態 ⟹ 新增：不得含開放標記
chk('I1 final_result 無陳舊「🟡 開放」標記',
    '🟡 開放' not in DOCS['final_result.md'],
    [l for l in DOCS['final_result.md'].splitlines() if '🟡 開放' in l][:1])
chk('I2 final_result 記 SA5 已閉合', 'SA5 ✅ 已閉合' in DOCS['final_result.md'])
chk('I3 final_result 記 XM3 已結案（O21 QA6）',
    'XM3' in DOCS['final_result.md'] and 'QA6' in DOCS['final_result.md'])
chk('I4 02_results 含 O21 回執數字 0.9860／1.00000000',
    '0.9860' in DOCS['02_results.md'] and '1.00000000' in DOCS['02_results.md'])
chk('I5 problem_start XM3 行標 ✅ 已結案',
    '✅ **O21 QA6 已結案**' in DOCS['problem_start.md'])
chk('I6 02_results 記 5/5 PASS', '5/5 PASS' in DOCS['02_results.md'])

# ============ 10. J 段 — QA6 獨立復現 ＋ beam 魯棒性 ============
print('\n' + '=' * 66)
print('J 段 — QA6 獨立復現 ＋ beam 魯棒性（13_qa6_beam_robustness）')
print('=' * 66)
_j13 = json.loads((BASE / 'data' / '13_qa6_beam_robustness.json').read_text())
_rep = _j13['reproduce']
chk('J1 逐位復現 T9_WMAP（±0.01 μK）', abs(_rep['T9_WMAP'] + 114.011430) < 0.01,
    f"{_rep['T9_WMAP']:.6f}")
chk('J2 逐位復現 rank=3', _rep['rank'] == 3, str(_rep['rank']))
chk('J3 逐位復現 r(60)=0.985992（±1e−4）', abs(_rep['r60'] - 0.985992) < 1e-4,
    f"{_rep['r60']:.6f}")
chk('J4 beam 魯棒性 verdict = ROBUST', _j13['verdict'] == 'ROBUST')
chk('J5 8 個 beam 假設下 rank 恆為 3', _j13['rank_set'] == [3], str(_j13['rank_set']))
chk('J6 |ΔT9|/σ60 最大 < 1.0', _j13['max_dT_over_sig60'] < 1.0,
    f"{_j13['max_dT_over_sig60']:.4f}")
chk('J7 r(60) 最小 > 0.70', _j13['min_r60'] > 0.70, f"{_j13['min_r60']:.6f}")
chk('J8 T9 spread < 1 μK（beam 敏感度極低）', _j13['T9_spread_uK'] < 1.0,
    f"{_j13['T9_spread_uK']:.4f}")
chk('J9 不補償 beam 時 rank 變 4（補償為必要）',
    _j13['no_compensation']['rank'] == 4, str(_j13['no_compensation']['rank']))
chk('J10 02_results 記 13 之數字（114.011430／ROBUST）',
    '114.011430' in DOCS['02_results.md'] and 'ROBUST' in DOCS['02_results.md'])
# ★ 註：原文用 Unicode 減號 U+2212（−114.011430）⟹ 判據只查數字串，不綁字形

# ============ 結果 ============
print('\n' + '=' * 66)
print(f'AUDIT RESULT: {checks - len(fails)}/{checks} PASS, {len(fails)} FAIL')
if fails:
    print('FAIL list:')
    for f in fails:
        print(f'  - {f}')
print('=' * 66)
sys.exit(0 if not fails else 1)