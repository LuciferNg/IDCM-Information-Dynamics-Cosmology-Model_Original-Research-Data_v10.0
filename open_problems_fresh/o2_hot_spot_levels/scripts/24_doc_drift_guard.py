#!/usr/bin/env python3
"""24_doc_drift_guard.py — O2 文檔數字漂移 / 引用斷鏈守衛（2026-11-06）

覆蓋 L3 未覆蓋之 6 份新文檔（docs/07–12）＋ 全 O2 文檔之引用完整性。

硬規則
------
· 期望值**只**來自 producer 輸出（`data/*.txt`，由 L1 腳本產生），**禁**由文檔抄入
· 唔改任何 doc（本支唯讀）
· 每條 claim 記 (doc, anchor, expected, tol)：anchor 必須在文檔真實出現

三類檢查
--------
C 類（doc ↔ data 數字）：docs/07–12 之關鍵數字必須等於 producer 輸出
S 類（stale 掃描）：已被取代之數值若出現，必須在 ±120 字內帶標註詞
L 類（引用斷鏈）：所有 `docs/*.md`、`scripts/*.py`、`data/*.txt|json`、`../<dir>/` 引用必須存在

輸出：data/doc_drift_guard.json（rc=1 若有任何 FAIL）
"""
import os
import re
import json
import sys
import glob

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, 'data')
OUT = os.path.join(DATA, 'doc_drift_guard.json')


def rd(name):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        sys.exit(f'FATAL producer 輸出缺失: {name}（先跑 L1）')
    return open(p, encoding='utf-8').read().replace('\u2212', '-')


def need(pat, txt, tag, grp=1, cast=float):
    m = re.search(pat, txt)
    if not m:
        sys.exit(f'FATAL 解析失敗 [{tag}]：producer 輸出格式已變 ⟹ 本支需同步更新')
    return cast(m.group(grp))


# ── producer 輸出解析 ───────────────────────────────────────
g = rd('grf_sigma_ceiling.txt')
E = {}
E['sigma_node'] = need(r'σ_node\(GRF\) =\s*([\d.]+) μK', g, 'sigma_node')
E['neff'] = need(r'N_eff ≈\s*([\d.]+)', g, 'neff')
E['gap'] = need(r'觀測 GAP =\s*\+([\d.]+) μK', g, 'gap')
E['grf_sd'] = need(r'GRF null\s+SD =\s*([\d.]+) μK', g, 'grf_sd')
E['grf_z'] = need(r'GRF null\s+SD =\s*[\d.]+ μK\s+⟹ z =\s*\+([\d.]+)σ', g, 'grf_z')
E['perm_sd'] = need(r'permutation null\s+SD =\s*([\d.]+) μK', g, 'perm_sd')
E['perm_z'] = need(r'permutation null\s+SD =\s*[\d.]+ μK\s+⟹ z =\s*\+([\d.]+)σ', g, 'perm_z')
E['perm_p'] = need(r'\(p=([\d.]+),', g, 'perm_p')
E['n5sig'] = need(r'達 5σ 需 N_total ≈ (\d+)', g, 'n5sig', cast=int)
E['cold_z'] = need(r'冷斑深度 \|-134\.19\| μK / σ_node =\s*([\d.]+)σ', g, 'cold_z')
E['node_max_z'] = need(r'最極端節點 \|T\| =\s*[\d.]+ μK（node 0）⟹ z =\s*([\d.]+)σ', g, 'node_max_z')

r_ = rd('readout_extension.txt')
for tag, key in (('S_V', 'V'), ('S_W', 'W'), ('S_F', 'F')):
    E[f'ro_val_{key}'] = need(rf'{tag} [^\n]*?值=\s*([+-][\d.]+) μK', r_, f'ro_val_{tag}')
    E[f'ro_sd_{key}'] = need(rf'{tag} [^\n]*?null SD=\s*([\d.]+)', r_, f'ro_sd_{tag}')
    E[f'ro_z_{key}'] = need(rf'{tag} [^\n]*?z=\s*([+-][\d.]+)σ', r_, f'ro_z_{tag}')
E['ro_gls'] = need(r'GLS 聯合（最優權重 [^)]*）=\s*([+-][\d.]+)σ', r_, 'ro_gls')
E['ro_opt'] = need(r'N_total 之樂觀|若全部同向同振幅：樂觀 z ≈ [^=]*= ([+-][\d.]+)σ', r_, 'ro_opt')
E['ro_nread'] = need(r'讀數總數 = 60 \+ 120 \+ (\d+) =', r_, 'ro_nread', cast=int)

p_ = rd('phase_derivation.txt')
for h in ('H1', 'H2', 'H3', 'H4', 'H5'):
    E[f'ph_{h}'] = need(rf'{h} [^\n]*?z=\s*([+-][\d.]+)σ', p_, f'ph_{h}')
E['ph_bonf'] = need(r'Bonferroni 校正 p =\s*([\d.]+)', p_, 'ph_bonf')
E['ph_k'] = need(r'假設族 k =\s*(\d+)', p_, 'ph_k', cast=int)

q_ = rd('prereg_h5_test.txt')
def _f(line):
    return [x.strip() for x in line.split('|')]
def _num(cell):
    m = re.search(r'[+-]?\d+\.?\d*(?:[eE][-+]?\d+)?', cell)
    if not m:
        sys.exit(f'FATAL prereg 欄位無數字: {cell!r}')
    return float(m.group(0))
for nm, key in (('SMICA (primary)', 'smica'), ('NILC', 'nilc'), ('Commander', 'comm')):
    ln = next((l for l in q_.splitlines() if l.startswith(nm)), None)
    if ln is None:
        sys.exit(f'FATAL prereg 缺 {nm} 行')
    c = _f(ln)                                  # [0]=map [1]=S_V [2]=Q [3]=null [4]=z [5]=p [6]=判定
    E[f'pr_sv_{key}'] = _num(c[1])
    E[f'pr_q_{key}'] = _num(c[2])
    E[f'pr_z_{key}'] = _num(c[4])
    E[f'pr_p_{key}'] = _num(c[5])
E['pr_nwuK'] = need(r'wall=(\d+) nonwall', q_, 'pr_wall', cast=int)

rb_ = rd('frame_robustness.txt')
_m = re.search(r'orig\s+5\.0\s+([+-][\d.]+)\s+([\d.]+)', rb_)
E['rb_sv5'] = float(_m.group(1)); E['rb_p5'] = float(_m.group(2))
_m2 = re.search(r'鏡像手性 p_frame 範圍（3–7°）：([\d.]+) – ([\d.]+)', rb_)
E['rb_pmir_lo'] = float(_m2.group(1)); E['rb_pmir_hi'] = float(_m2.group(2))
_m3 = re.search(r'原手性 p_frame 範圍（3–7°）：([\d.]+) – ([\d.]+)', rb_)
E['rb_pori_lo'] = float(_m3.group(1)); E['rb_pori_hi'] = float(_m3.group(2))

jn_ = rd('frame_joint_null.txt')
E['jn_pjoint'] = need(r'\*\*p_joint = \d+/(\d+) = ([\d.]+)\*\*', jn_, 'jn_pjoint', grp=2)
E['jn_mean'] = need(r'mean \+([\d.]+)｜SD', jn_, 'jn_mean') if re.search(r'mean \+[\d.]+｜SD', jn_) else need(r'mean ([+-][\d.]+)', jn_, 'jn_mean')
E['jn_med'] = need(r'分位 50/90/99% = \+([\d.]+)', jn_, 'jn_med')

fp_ = rd('face_planarity_check.txt')
E['fp_quad'] = need(r'4-邊面（n=30）：max ([\d.eE+-]+)', fp_, 'fp_quad')
E['fp_tri'] = need(r'3-邊面（n=20）：max ([\d.eE+-]+)', fp_, 'fp_tri')
E['fp_p2p'] = need(r'峰谷值（2×max）= ([\d.eE+-]+)', fp_, 'fp_p2p')
E['fp_ang'] = need(r'角距 = ([\d.]+)°', fp_, 'fp_ang')

m3_ = rd('max3_location.txt')
E['m3_pN'] = need(r'節點\s*: 中位 [\d.]+°｜5% 分位 [\d.]+°｜觀測 [\d.]+°\s*⟹ p = ([\d.]+)', m3_, 'm3_pN')
E['m3_pE'] = need(r'邊中點\s*: 中位 [\d.]+°｜5% 分位 [\d.]+°｜觀測 [\d.]+°\s*⟹ p = ([\d.]+)', m3_, 'm3_pE')
E['m3_pC'] = need(r'面心\s*: 中位 [\d.]+°｜5% 分位 [\d.]+°｜觀測 [\d.]+°\s*⟹ p = ([\d.]+)', m3_, 'm3_pC')
E['m3_dN'] = need(r'最近節點 #20 = ([\d.]+)°', m3_, 'm3_dN')

tg_ = rd('true_orbit_group_sym.txt')
_tgd = re.findall(r'最大偏差 = ([\d.eE+-]+)°（中位 ([\d.eE+-]+)°）', tg_)
E['tg_dev_rid'] = float(_tgd[0][0])
E['tg_dev_true'] = float(_tgd[1][0])

wm_ = rd('wmap_independent.txt')
E['wm_p'] = need(r'p₅\^WMAP = \d+/\d+ = ([\d.]+)', wm_, 'wm_p')
E['wm_d'] = need(r'd₅\^min（WMAP，本支 PRIMARY）= ([\d.]+)%', wm_, 'wm_d')
E['wm_s'] = need(r'd₅\^min（SMICA，對照）= ([\d.]+)%', wm_, 'wm_s')
E['wm_ps'] = need(r'p₅\^SMICA（同 ensemble）= \d+/\d+ = ([\d.]+)', wm_, 'wm_ps')
E['wm_r'] = need(r'r\(SMICA, WMAP\) @3\.0°（\|b\|≥25°）= ([\d.]+)', wm_, 'wm_r')
E['wm_sep'] = need(r'3\.0° 極大點角距 = ([\d.]+)°', wm_, 'wm_sep')
E['wm_ratio'] = need(r'WMAP / SMICA 之 d₅ 比 = ([\d.]+)×', wm_, 'wm_ratio')

ss2_ = rd('single_scale_struct.txt')
E['ss2_p5'] = need(r'\*\*p₅\^struct = \d+/\d+ = ([\d.]+)\*\*', ss2_, 'ss2_p5')
E['ss2_d5'] = need(r'PRIMARY d₅\^min（結構值）= ([\d.]+)', ss2_, 'ss2_d5')
E['ss2_min'] = need(r'd₅\^GRF（結構值）：mean [\d.]+%｜SD [\d.]+%｜min ([\d.]+)%', ss2_, 'ss2_min')
cm_ = rd('single_scale_crossmap.txt')
E['cm_smica'] = need(r'smica2\s+[\d.]+\s+([\d.]+)%', cm_, 'cm_smica')
E['cm_comm'] = need(r'commander\s+[\d.]+\s+([\d.]+)%', cm_, 'cm_comm')

ss_ = rd('single_scale_null.txt')
E['ss_p5'] = need(r'p_5 = \d+/\d+ = ([\d.]+)', ss_, 'ss_p5')
E['ss_d5'] = need(r'PRIMARY d₅\^min = ([\d.eE+-]+)', ss_, 'ss_d5')
E['ss_min'] = need(r'd\^GRF mean [\d.]+%｜SD [\d.]+%｜min ([\d.]+)%', ss_, 'ss_min')
E['ss_mean'] = need(r'd\^GRF mean ([\d.]+)%', ss_, 'ss_mean')

ld_ = rd('ladder_null.txt')
E['ld_p4'] = need(r'\*\*p_ladder\(D₄\) = \d+/\d+ = ([\d.]+)\*\*', ld_, 'ld_p4')
E['ld_d4obs'] = need(r'PRIMARY   D₄\^obs = ([\d.]+)', ld_, 'ld_d4obs')
E['ld_mean'] = need(r'D₄\^GRF：mean ([\d.]+)', ld_, 'ld_mean')

ch_ = rd('chirality_null.txt')
E['ch_p'] = need(r'\*\*p_chi = \d+/\d+ = ([\d.]+)\*\*', ch_, 'ch_p')
E['ch_tobs'] = need(r'T_chi\^obs = ([+-][\d.]+) pp', ch_, 'ch_tobs')
E['ch_sd'] = need(r'SD ([\d.]+)｜', ch_, 'ch_sd')

fl_ = rd('frame_lookelsewhere.txt')
E['fl_pframe'] = need(r'\*\*p_frame = ([\d.]+)\*\*', fl_, 'fl_pframe')
E['fl_zframe'] = need(r'z_frame = \+([\d.]+)σ', fl_, 'fl_zframe')
E['fl_nconf'] = need(r'配置總數 = \d+ 錨點 × \d+ 方位角 = (\d+)', fl_, 'fl_nconf', cast=float)
E['fl_maxcfg'] = need(r'最大配置：S_V = \+([\d.]+) μK', fl_, 'fl_maxcfg')

e_ = rd('ell_route.txt')
def _floats(line):
    out = []
    for tok in line.split():
        try:
            out.append(float(tok))
        except ValueError:
            pass
    return out
for nm, key in (('F5 coldspot', 'f5'), ('F6 hotspot', 'f6'), ('F7 hotspot', 'f7')):
    ln = next((l for l in e_.splitlines() if l.startswith(nm)), None)
    if ln is None:
        sys.exit(f'FATAL ell_route 缺 {nm} 行')
    v = _floats(ln)     # leff A CV noise tot z p npatch pN
    if len(v) < 9:
        sys.exit(f'FATAL ell_route 行欄數異常: {ln!r}')
    E[f'el_leff_{key}'] = v[0]
    E[f'el_A_{key}'] = v[1]
    E[f'el_cv_{key}'] = v[2]
    E[f'el_noise_{key}'] = v[3]
    E[f'el_z_{key}'] = v[5]
    E[f'el_npatch_{key}'] = v[7]
    E[f'el_pcorr_{key}'] = v[8]
E['el_naive'] = need(r'naive 合成 √Σz²\s*=\s*([\d.]+)σ', e_, 'el_naive')
E['el_gls'] = need(r'\*\*GLS 合成（已計相關）\*\* =\s*\*\*([\d.]+)σ', e_, 'el_gls')

# ── docs/10 凍結規格：字串級 claim（hash / seed / N / 幾何 / 門檻）──
spec_txt = rd('prereg_h5_spec.txt')
E['spec_hash16'] = re.search(r'spec_sha256[^=]*=\s*([0-9a-f]{16})', spec_txt).group(1)
STR_CLAIMS = [
    ('docs/10_prereg_h5_wall_node.md', '凍結規格 hash', E['spec_hash16'], 'spec hash 前16'),
    ('docs/10_prereg_h5_wall_node.md', 'seed', '20261107', 'MC seed'),
    ('docs/10_prereg_h5_wall_node.md', 'N = 100000', '100000', 'MC N'),
    ('docs/10_prereg_h5_wall_node.md', '26.5', '26.5', '邊閾值'),
    ('docs/10_prereg_h5_wall_node.md', 'FWHM', '5.0', 'FWHM'),
]

# docs/15 凍結規格：hash / N / seed
_spec2 = rd('prereg_frame_joint_spec.txt')
_h15 = re.search(r'spec_sha256\s*=\s*([0-9a-f]{64})', _spec2).group(1)
_h18 = re.search(r'spec_sha256_v2\s*=\s*([0-9a-f]{64})', rd('prereg_ladder_spec_v2.txt')).group(1)
_h20 = re.search(r'spec_sha256\s*=\s*([0-9a-f]{64})', rd('prereg_chirality_spec.txt')).group(1)
_h22a = re.search(r'spec_sha256\s*=\s*([0-9a-f]{64})', rd('prereg_single_scale_spec.txt')).group(1)
_h22b = re.search(r'spec_sha256_v2\s*=\s*([0-9a-f]{64})', rd('prereg_single_scale_struct_spec.txt')).group(1)
_n_scripts = len([f for f in os.listdir(os.path.join(BASE, 'scripts')) if f.endswith('.py')])
_n_data = len([f for f in os.listdir(os.path.join(BASE, 'data')) if f.endswith(('.txt', '.json'))])
STR_CLAIMS += [
    ('docs/15_prereg_frame_joint.md', 'hash', _h15[:16], 'frame-joint spec hash 前16'),
    ('docs/15_prereg_frame_joint.md', 'N = 200', '200', 'MC N'),
    ('docs/15_prereg_frame_joint.md', 'seed', '20261108', 'MC seed'),
    ('docs/18_prereg_ladder_null.md', 'hash', _h18[:16], 'ladder spec v2 hash 前16'),
    ('docs/18_prereg_ladder_null.md', 'N = 100', '100', 'MC N'),
    ('docs/18_prereg_ladder_null.md', 'seed = 20261109', '20261109', 'MC seed'),
    ('docs/20_prereg_chirality_null.md', 'hash', _h20[:16], 'chirality spec hash 前16'),
    ('docs/20_prereg_chirality_null.md', 'N = 200', '200', 'MC N'),
    ('docs/20_prereg_chirality_null.md', 'seed = 20261110', '20261110', 'MC seed'),
    ('docs/22_prereg_single_scale.md', 'hash', _h22a[:16], 'single-scale v1 hash 前16'),
    ('docs/22_prereg_single_scale.md', 'hash', _h22b[:16], 'single-scale v2 結構值 hash 前16'),
    ('docs/22_prereg_single_scale.md', 'N = 300', '300', 'MC N'),
    ('docs/22_prereg_single_scale.md', 'seed = 20261111', '20261111', 'v1 MC seed'),
    ('docs/22_prereg_single_scale.md', 'seed = 20261112', '20261112', 'v2 MC seed'),
    ('docs/24_script_doc_registry.md', '腳本', f'腳本 **{_n_scripts}** 支', '登記表腳本數'),
    ('docs/24_script_doc_registry.md', '產物', f'產物 **{_n_data}** 個', '登記表產物數'),
    ('README.md', '狀態', '部分閉合', 'README 狀態文字'),
    ('README.md', 'scripts', 'scripts/01', 'README 腳本範圍'),
]

# ── C 類 claims：(doc, anchor, key, tol, label) ──────────────
CLAIMS = [
    # docs/07
    ('docs/07_grf_sigma_ceiling.md', 'σ_node(GRF)', 'sigma_node', 1e-3, 'σ_node'),
    ('docs/07_grf_sigma_ceiling.md', 'GRF null SD', 'grf_sd', 1e-3, 'GRF null SD'),
    ('docs/07_grf_sigma_ceiling.md', 'z = +2.24σ', 'grf_z', 1e-2, 'GRF z'),
    ('docs/07_grf_sigma_ceiling.md', 'permutation null SD', 'perm_sd', 1e-3, 'perm SD'),
    ('docs/07_grf_sigma_ceiling.md', 'p=0.0337', 'perm_p', 1e-3, 'perm p'),
    ('docs/07_grf_sigma_ceiling.md', 'N_eff', 'neff', 5e-3, 'N_eff'),
    ('docs/07_grf_sigma_ceiling.md', '420', 'n5sig', 1e-3, '5σ 讀數需求'),
    ('docs/07_grf_sigma_ceiling.md', '3.18σ', 'cold_z', 1e-2, '冷斑上限'),
    # docs/08
    ('docs/08_readout_extension_negative.md', 'S_V', 'ro_val_V', 1e-3, 'S_V 值'),
    ('docs/08_readout_extension_negative.md', 'S_W', 'ro_val_W', 1e-3, 'S_W 值'),
    ('docs/08_readout_extension_negative.md', 'S_F', 'ro_val_F', 1e-3, 'S_F 值'),
    ('docs/08_readout_extension_negative.md', 'GLS 聯合', 'ro_gls', 5e-3, 'GLS'),
    ('docs/08_readout_extension_negative.md', '212', 'ro_nread', 1e-3, '讀數數'),
    # docs/09
    ('docs/09_phase_derivation_nogo.md', 'H1', 'ph_H1', 1e-2, 'H1'),
    ('docs/09_phase_derivation_nogo.md', 'H2', 'ph_H2', 1e-2, 'H2'),
    ('docs/09_phase_derivation_nogo.md', 'H3', 'ph_H3', 1e-2, 'H3'),
    ('docs/09_phase_derivation_nogo.md', 'H4', 'ph_H4', 1e-2, 'H4'),
    ('docs/09_phase_derivation_nogo.md', 'H5', 'ph_H5', 1e-2, 'H5'),
    ('docs/09_phase_derivation_nogo.md', 'Bonferroni', 'ph_bonf', 2e-2, 'Bonferroni p'),
    # docs/11
    ('docs/11_prereg_h5_result.md', 'SMICA（primary）', 'pr_q_smica', 1e-3, 'SMICA Q'),
    ('docs/11_prereg_h5_result.md', 'SMICA（primary）', 'pr_z_smica', 1e-2, 'SMICA z'),
    ('docs/11_prereg_h5_result.md', 'NILC', 'pr_z_nilc', 1e-2, 'NILC z'),
    ('docs/11_prereg_h5_result.md', 'Commander', 'pr_z_comm', 1e-2, 'Commander z'),
    # docs/12
    ('docs/12_ell_route.md', 'F₅ 冷斑', 'el_z_f5', 1e-2, 'F5 z'),
    ('docs/12_ell_route.md', 'F₆', 'el_z_f6', 1e-2, 'F6 z'),
    ('docs/12_ell_route.md', 'F₇', 'el_z_f7', 1e-2, 'F7 z'),
    ('docs/12_ell_route.md', 'F₅ 冷斑', 'el_A_f5', 1e-3, 'F5 A'),
    ('docs/12_ell_route.md', 'F₆', 'el_A_f6', 1e-3, 'F6 A'),
    ('docs/12_ell_route.md', 'F₇', 'el_A_f7', 1e-3, 'F7 A'),
    ('docs/12_ell_route.md', 'F₇ 熱斑', 'el_npatch_f7', 1e-3, 'F7 N_patch'),
    ('docs/12_ell_route.md', 'GLS', 'el_gls', 5e-3, 'GLS 6.25'),
    ('docs/12_ell_route.md', 'naive', 'el_naive', 5e-3, 'naive 6.32'),
    # docs/13
    ('docs/13_frame_lookelsewhere.md', 'p_frame', 'fl_pframe', 1e-2, 'p_frame'),
    ('docs/13_frame_lookelsewhere.md', 'z_frame', 'fl_zframe', 1e-2, 'z_frame'),
    ('docs/13_frame_lookelsewhere.md', '21,600', 'fl_nconf', 1e-3, '配置數'),
    ('docs/13_frame_lookelsewhere.md', '最大配置', 'fl_maxcfg', 1e-3, 'max 配置'),
    # docs/14
    ('docs/14_open_problems.md', 'p_frame', 'fl_pframe', 1e-2, 'p_frame'),
    ('docs/14_open_problems.md', 'z = +1.76σ', 'fl_zframe', 1e-2, 'z_frame'),
    # docs/15（凍結規格，字串級）
    # docs/16（穩健性）
    ('docs/16_frame_robustness.md', 'fiducial', 'rb_p5', 1e-2, 'fiducial p_frame'),
    ('docs/16_frame_robustness.md', '鏡像手性', 'rb_pmir_hi', 1e-2, 'mirror p 上界'),
    # docs/17（聯合 null）
    ('docs/17_prereg_joint_null_result.md', 'p_joint = 72 / 200', 'jn_pjoint', 1e-2, 'p_joint'),
    ('docs/17_prereg_joint_null_result.md', 'p_joint = 0.360', 'jn_pjoint', 1e-2, 'p_joint 摘要'),
    ('docs/17_prereg_joint_null_result.md', 'mean   +18.66', 'jn_mean', 1e-2, 'M_GRF mean'),
    ('docs/17_prereg_joint_null_result.md', '分位 50% +18.26', 'jn_med', 1e-2, 'M_GRF 中位'),
    # docs/21（手性對照結果）
    ('docs/21_prereg_chirality_result.md', 'p_chi = 51/200', 'ch_p', 1e-2, 'p_chi'),
    ('docs/21_prereg_chirality_result.md', 'T_chi^obs', 'ch_tobs', 1e-2, 'T_chi^obs'),
    ('docs/21_prereg_chirality_result.md', 'SD 41.1', 'ch_sd', 1e-2, 'T_chi SD'),
    # docs/19（振幅階梯結果）
    ('docs/19_prereg_ladder_result.md', 'p_ladder(D₄) = 64/100', 'ld_p4', 1e-2, 'p_ladder'),
    ('docs/19_prereg_ladder_result.md', 'D₄^obs', 'ld_d4obs', 1e-2, 'D4 obs'),
    ('docs/19_prereg_ladder_result.md', 'mean 0.6663', 'ld_mean', 1e-2, 'D4 null mean'),
    # docs/23（單尺度結果 v1）
    ('docs/23_prereg_single_scale_result.md', 'p₅ = 0/300', 'ss_p5', 1e-2, 'p₅'),
    ('docs/23_prereg_single_scale_result.md', 'd₅^min,obs', 'ss_d5', 1e-2, 'd₅ obs'),
    ('docs/23_prereg_single_scale_result.md', 'min 0.053%', 'ss_min', 1e-2, 'GRF min'),
    ('docs/23_prereg_single_scale_result.md', 'mean 6.597%', 'ss_mean', 1e-2, 'GRF mean'),
    # docs/25（結構值單尺度結果）
    ('docs/25_prereg_single_scale_struct_result.md', 'p₅^struct = 1/300', 'ss2_p5', 5e-3, 'p₅ struct'),
    ('docs/25_prereg_single_scale_struct_result.md', 'mean 6.420%', 'ss2_min', 1e-2, 'GRF min'),
    ('docs/25_prereg_single_scale_struct_result.md', 'NILC d = 0.2146%', 'cm_smica', 1e-2, 'NILC d'),
    ('docs/25_prereg_single_scale_struct_result.md', 'Commander d = 1.9518%', 'cm_comm', 1e-2, 'Commander d'),
    # docs/26（四邊面非平面）
    ('docs/26_face_planarity_check.md', '四邊（n=30）：max', 'fp_quad', 1e-2, '四邊非平面 max'),
    ('docs/26_face_planarity_check.md', '峰谷值（2×max）= 2.879078e', 'fp_p2p', 1e-2, '峰谷值'),
    ('docs/26_face_planarity_check.md', '角距 0.8248°', 'fp_ang', 1e-2, '四邊非平面 角距'),
    ('docs/26_face_planarity_check.md', '三角（n=20）：max', 'fp_tri', 1e-2, '三角非平面'),
    # docs/27（WMAP 獨立儀器重測）
    ('docs/27_wmap_independent_test.md', 'p₅^WMAP', 'wm_p', 1e-2, 'p₅ WMAP'),
    ('docs/27_wmap_independent_test.md', 'd₅^min（WMAP，本支 PRIMARY）', 'wm_d', 1e-2, 'd₅ WMAP'),
    ('docs/27_wmap_independent_test.md', 'd₅^min（SMICA，對照）', 'wm_s', 1e-2, 'd₅ SMICA'),
    ('docs/27_wmap_independent_test.md', 'p₅^SMICA（同 ensemble）', 'wm_ps', 5e-2, 'p₅ SMICA 交叉核'),
    ('docs/27_wmap_independent_test.md', 'r(SMICA, WMAP)', 'wm_r', 1e-3, 'r 兩圖'),
    ('docs/27_wmap_independent_test.md', '3.0° 極大點角距', 'wm_sep', 2e-2, '極大點角距'),
    ('docs/27_wmap_independent_test.md', 'WMAP / SMICA 之 d₅ 比', 'wm_ratio', 5e-2, 'd₅ 比'),
    # docs/28（a5_nodes_true 自生群核）
    ('docs/28_true_orbit_group_check.md', '最大偏差 1.589e-04°', 'tg_dev_rid', 2e-2, 'a5_nodes 保集群偏差'),
    ('docs/28_true_orbit_group_check.md', '最大偏差 1.207e-06°', 'tg_dev_true', 2e-2, 'a5_nodes_true 保集群偏差'),
    # docs/29（M(3.0°) 極大點位置）
    ('docs/29_max3_location_vs_skeleton.md', 'p = 0.3330', 'm3_pN', 1e-2, 'p 節點'),
    ('docs/29_max3_location_vs_skeleton.md', 'p = 0.5366', 'm3_pE', 1e-2, 'p 邊中點'),
    ('docs/29_max3_location_vs_skeleton.md', 'p = 0.8652', 'm3_pC', 1e-2, 'p 面心'),
    ('docs/29_max3_location_vs_skeleton.md', '8.645°', 'm3_dN', 1e-2, '最近節點距離'),
]

# ── S 類 stale 掃描：(值, 必要標註詞) ────────────────────────
STALE = [
    ('6.32', ['naive', '忽略', '偏大']),
    ('1.83', ['舊', 'permutation', '歷史', 'HEAD', '撤回', '與舊記']),
    ('13.4767', ['O137', 'bug', 'frame', '錯', '報告']),
    ('0.99%', ['更正', '原文', '誤']),
]
TAGWORDS = ['bug', '錯', '舊', '失效', '更正', '撤回', '⚠️', 'caveat', '候選', '未見', '≈',
            '原文', '誤', 'naive', '忽略', '偏大']

DOCS_MD = ['01_problem_record.md', 'final_result.md', 'NN_results.md', 'SESSION_START.md',
           'literature_comparison.md', 'independent_audit_20260909.md'] + \
          [os.path.basename(p) for p in sorted(glob.glob(os.path.join(BASE, 'docs', '*.md')))]
TEXT = {}
for d in DOCS_MD:
    rel = d if d.startswith('docs') else d
    p = os.path.join(BASE, 'docs', d) if not d.startswith('docs') and os.path.exists(
        os.path.join(BASE, 'docs', d)) else os.path.join(BASE, d)
    if os.path.exists(p):
        TEXT[(('docs/' + d) if not d.startswith('docs') and p.find('/docs/') > 0 else d)] = \
            open(p, encoding='utf-8').read().replace('\u2212', '-')

# 統一 key 命名：docs 前綴
NORM = {}
for k, v in TEXT.items():
    NORM[k if k.startswith('docs') else k] = v
# 對 docs/xx.md 用帶前綴 key
for f in glob.glob(os.path.join(BASE, 'docs', '*.md')):
    NORM['docs/' + os.path.basename(f)] = open(f, encoding='utf-8').read().replace('\u2212', '-')
for f in glob.glob(os.path.join(BASE, '*.md')):
    NORM[os.path.basename(f)] = open(f, encoding='utf-8').read().replace('\u2212', '-')


def toks(text):
    out = set()
    text = re.sub(r'(?<=\d),(?=\d{3}\b)', '', text)      # 千分位 28,613 -> 28613
    for m in re.finditer(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?', text):
        try:
            out.add(float(m.group(0)))
        except ValueError:
            pass
    return out


PASS = FAIL = 0
fails = []
print('=' * 84)
print('24 — O2 文檔數字漂移 / 引用斷鏈守衛')
print('=' * 84)
print(f'producer 輸出解析：{len(E)} 個數值 key')
for doc, anchor, sval, label in STR_CLAIMS:
    txt = NORM.get(doc)
    if txt is None or sval not in txt:
        FAIL += 1; fails.append((doc, label, f'缺字串 {sval}'))
        print(f'[FAIL] {doc.split("/")[-1]}:{label} 需含 {sval}')
    else:
        PASS += 1
        print(f'[PASS] {doc.split("/")[-1]}:{label} 含 {sval}')

for doc, anchor, key, tol, label in CLAIMS:
    txt = NORM.get(doc)
    if txt is None:
        FAIL += 1; fails.append((doc, label, 'doc 缺失')); continue
    exp = E[key]
    idx = txt.find(anchor.replace('\u2212', '-'))
    win = txt[max(0, idx - 400): idx + 500] if idx >= 0 else txt
    hit = any(abs(v - exp) <= max(tol * abs(exp), 1e-9) for v in toks(win))
    if idx < 0:
        FAIL += 1; fails.append((doc, label, f'anchor 未找到 {anchor!r}')); continue
    if hit:
        PASS += 1
        print(f'[PASS] {doc.split("/")[-1]}:{label} = {exp}')
    else:
        FAIL += 1; fails.append((doc, label, f'exp={exp}（窗內無匹配）'))
        print(f'[FAIL] {doc.split("/")[-1]}:{label} exp={exp}')

# ── S 類 ───────────────────────────────────────────────────
stale_bad = []
CURRENT_DOCS = {'final_result.md', 'docs/07_grf_sigma_ceiling.md', 'docs/08_readout_extension_negative.md',
                'docs/09_phase_derivation_nogo.md', 'docs/10_prereg_h5_wall_node.md',
                'docs/11_prereg_h5_result.md', 'docs/12_ell_route.md'}
HIST_ONLY = {'1.83', '0.99%'}          # 只掃 current docs（歷史 doc 之原文值屬合法記錄）
for val, extra in STALE:
    for doc, txt in NORM.items():
        if val in HIST_ONLY and doc not in CURRENT_DOCS:
            continue
        for m in re.finditer(re.escape(val), txt):
            ctx = txt[max(0, m.start() - 130): m.start() + 170]
            if any(w in ctx for w in TAGWORDS) or any(w in ctx for w in extra):
                continue
            stale_bad.append((doc, val))
print(f'\nS 類 stale 掃描：未標註 {len(stale_bad)} 處')
for d, v in stale_bad[:10]:
    print(f'  [UNTAGGED] {d}: {v}')

# ── L 類 引用斷鏈 ──────────────────────────────────────────
refs = set()
for doc, txt in NORM.items():
    refs |= {m.group(0) for m in re.finditer(r'docs/[\w\-]+\.md', txt)}
    refs |= {m.group(0) for m in re.finditer(r'scripts/[\w\-]+\.(?:py|sh)', txt)}
    refs |= {m.group(0) for m in re.finditer(r'data/[\w\-]+\.(?:txt|json)', txt)}
    refs |= {m.group(0) for m in re.finditer(r'open_problems_fresh/[\w\-]+/[\w\-/\.]+', txt)}
    refs |= {m.group(0) for m in re.finditer(r'main_problems/[\w\-]+/[\w\-/\.]+', txt)}
V10 = os.path.dirname(os.path.dirname(BASE))       # .../IDCM-v10.0--It-From-Beat（BASE=…/open_problems_fresh/o2_…）
P4DATA = os.path.join(V10, 'main_problems', 'p4_cmb_cold_spot')
bad_links = []
upstream_ok = []
for ref in sorted(refs):
    cands = [os.path.join(BASE, ref), os.path.join(V10, ref),
             os.path.join(P4DATA, ref), os.path.join(P4DATA, os.path.basename(ref)),
             os.path.join(os.path.dirname(BASE), ref),
             os.path.join(os.path.dirname(os.path.dirname(BASE)), ref)]
    if any(os.path.exists(c) for c in cands):
        if not os.path.exists(os.path.join(BASE, ref)):
            upstream_ok.append(ref)
        continue
    # basename 全樹 fallback（跨 O 引用）
    hits = [h for h in glob.glob(os.path.join(V10, '**', os.path.basename(ref)), recursive=True)]
    if len(hits) == 1:
        upstream_ok.append(ref)
        continue
    bad_links.append(ref)
print(f'\nL 類 引用掃描：{len(refs)} 個引用（其中 {len(upstream_ok)} 個解析到上游/跨 O），斷鏈 {len(bad_links)}')
for b in bad_links[:12]:
    print(f'  [DANGLING] {b}')

# ── 覆蓋率（每份 md 必須被 C 類或 L3 覆蓋）────────────────
L3_DOCS = {'01_problem_record.md', 'final_result.md', 'NN_results.md', 'SESSION_START.md',
           'literature_comparison.md', 'independent_audit_20260909.md', 'docs/06_f7_foreground_diagnosis.md'}
C_DOCS = {c[0] for c in CLAIMS} | {c[0] for c in STR_CLAIMS}
all_md = set(NORM.keys())
uncovered = sorted(all_md - L3_DOCS - C_DOCS)
print(f'\n覆蓋率：全部 md {len(all_md)} 份 ｜ L3 {len(L3_DOCS & all_md)} ｜ drift {len(C_DOCS)} ｜ **未覆蓋 {len(uncovered)}**')
for u in uncovered:
    print(f'  [UNCOVERED] {u}')

ok = (FAIL == 0 and not stale_bad and not bad_links and not uncovered)
print('\n' + '=' * 84)
print(f'DRIFT GUARD: claims {PASS}/{PASS+FAIL} ｜ stale 未標註 {len(stale_bad)} ｜ 斷鏈 {len(bad_links)} '
      f'｜ 未覆蓋 md {len(uncovered)} ⟹ {"✅ PASS" if ok else "🔴 FAIL"}')
print('=' * 84)
for f in fails:
    print(f'  FAIL {f[0]} {f[1]}: {f[2]}')

json.dump({'claims_pass': PASS, 'claims_fail': FAIL, 'fails': fails,
           'stale_untagged': stale_bad, 'dangling': bad_links,
           'uncovered_docs': uncovered, 'n_refs': len(refs), 'producer_keys': len(E),
           'drift_docs': sorted(C_DOCS), 'l3_docs': sorted(L3_DOCS),
           'all_docs': sorted(all_md)},
          open(OUT, 'w'), indent=2, ensure_ascii=False)
sys.exit(0 if ok else 1)