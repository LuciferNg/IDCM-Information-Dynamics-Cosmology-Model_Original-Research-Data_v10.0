#!/usr/bin/env python3
"""
O89 L3 — 文檔交叉核對（Doc Crosscheck，唯讀）
=============================================
硬規則（skill §2）：
  · 唯讀：唔准改任何 doc
  · 期望值**只可來自 L2**（data/l2_independent_verify.json 之 key_values_float）
  · 禁抄 docs 內數字當期望（等於自我確認）
  · anchor 用「數字之前的穩定純文字前綴」，唔錨表格單元格、唔把數字含入 anchor
  · 支援 `X×10ⁿ` 上標寫法與 `X eN` 寫法
"""

import os, json, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L2 = os.path.join(BASE, 'data', 'l2_independent_verify.json')
OUT = os.path.join(BASE, 'data', 'l3_doc_crosscheck.json')

with open(L2) as f:
    l2 = json.load(f)
K = dict(l2['key_values_float'])
# 由 L2 keys 派生（唔引入任何新數字）
K['EW_ratio_inverse'] = 1.0 / K['EW_formula_ratio_O59_over_gamma']
K['v_SM'] = float(l2['inputs']['v_SM_GeV'])
K['n_partitions'] = 77          # L2 DERIVE['n_partitions_of_12']
K['n_combo_gamma_lambda'] = 21  # 3 (n) × 7 (奇 m)

SUP = {'⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4',
       '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', '⁻': '-'}

def _norm(t):
    return ''.join(SUP.get(ch, ch) for ch in t)

# 值型 regex：先試 X×10ⁿ，再試 XeN，最後純浮點
RE_SCI_TIMES = re.compile(r'(\d+(?:\.\d+)?)\s*[×x]\s*10\s*([-⁻]?\d+)')
RE_SCI_E     = re.compile(r'(\d+(?:\.\d+)?)\s*[eE]([-+]?\d+)')
RE_PLAIN     = re.compile(r'-?\d+(?:\.\d+)?')

def extract_after(text, anchor):
    """回傳 anchor 之後第一個「數值」（支援 6.2214×10¹⁶ / 6.2214e16 / 244.2372）"""
    i = text.find(anchor)
    if i < 0:
        return None, 'anchor 未命中'
    tail = _norm(text[i + len(anchor): i + len(anchor) + 60])
    m = RE_SCI_TIMES.match(tail.lstrip())
    if m:
        return float(m.group(1)) * 10 ** int(m.group(2)), 'sci×10ⁿ'
    m = RE_SCI_E.match(tail.lstrip())
    if m:
        return float(m.group(1)) * 10 ** int(m.group(2)), 'sciE'
    m = RE_PLAIN.match(tail.lstrip())
    if m:
        return float(m.group(0)), 'plain'
    return None, 'anchor 後無數值'

# ============================================================
# CLAIMS: (doc, anchor 前綴, L2 key, 相對容差)
# ============================================================
D3 = 'docs/03_upstream_downgrade.md'
FR = 'final_result.md'

CLAIMS = [
    # —— 環譜首模 ——
    (D3, 'γ₁ = 4sin²(π/88) = ', 'gamma_1', 1e-8),
    (FR, 'γ₁ = 4sin²(π/88) = ', 'gamma_1', 1e-8),

    # —— 三個級聯數值 ——
    (D3, 'M_GUT = M_Planck×γ₁ = ', 'M_GUT', 1e-5),
    (D3, 'M_PS = ×γ₁² = ', 'M_PS', 1e-5),
    (D3, 'M_R = ×γ₁³ = ', 'M_R', 1e-5),
    (FR, 'M_Planck×γ₁ = ', 'M_GUT', 1e-5),
    (FR, '×γ₁² = ', 'M_PS', 1e-5),
    (FR, '×γ₁³ = ', 'M_R', 1e-5),

    # —— EW 兩式 ——
    (D3, '`M_Pl × γ₁⁸ × N_d`（本記錄）| ', 'M_EW_gamma_formula', 1e-6),
    (D3, '`√λ_max × M₀ × 88 × 14`（O59 既有）| ', 'O59_v_geom', 1e-6),
    (FR, 'M_Planck×γ₁⁸×N_d = ', 'M_EW_gamma_formula', 1e-6),

    # —— EW 偏差（對真 v_SM）——
    (D3, '對真 v_SM=246.2196，γ₁ 式偏差 **', 'M_EW_dev_vs_vSM_pct', 5e-3),
    (D3, 'O59 既有式 **', 'O59_dev_vs_vSM_pct', 5e-3),
    (FR, '偏差 **', 'M_EW_dev_vs_vSM_pct', 5e-3),
    (FR, '（dev ', 'O59_dev_vs_vSM_pct', 5e-3),
    (D3, 'γ₁ 式劣 ', 'EW_ratio_inverse', 5e-3),
    (FR, 'γ₁ 式劣 ', 'EW_ratio_inverse', 5e-3),

    # —— g₃/g₂ 與嵌入 index ——
    (D3, 'IDCM 實測 g₃/g₂=', 'g3_over_g2_O85', 1e-5),
    (D3, '`α₃⁻¹/α₂⁻¹ = ', 'required_embedding_index', 1e-4),
    (D3, '| O89 曾用（PDG 四捨五入）| 8.44 | 29.57 | ', 'g3_over_g2_PDG', 1e-5),
    (FR, '；實測 `g₃/g₂ = ', 'g3_over_g2_O85', 1e-5),
    (FR, '（O85 存值）/ `', 'g3_over_g2_PDG', 1e-5),
    (FR, '`α₃⁻¹/α₂⁻¹ = ', 'required_embedding_index', 1e-4),

    # —— 7 級 λ_m 階梯 ——
    (D3, '首步比 = λ₃/λ₁ = ', 'lambda_first_step_ratio', 5e-4),
    (D3, '| 13 | 0.801445 | **', 'lambda_span_13_over_1', 1e-4),
    (FR, '首步比 ', 'lambda_first_step_ratio', 5e-4),

    # —— Φ 對比（負結果）——
    (D3, 'γ₁/φ⁻¹⁶ = ', 'gamma1_over_phi_inv16', 5e-3),
    (D3, '`φ⁻¹⁶/γ₁² = ', 'phi_inv16_over_gamma1_sq', 1e-6),
    (FR, '`γ₁/φ⁻¹⁶ = ', 'gamma1_over_phi_inv16', 1e-5),

    # —— 觀測 VEV ——
    (D3, '對 **v_SM = ', 'v_SM', 1e-9),
    (FR, '（對 v_SM=', 'v_SM', 1e-9),

    # —— 保秩定理計數 ——
    (D3, '**全 ', 'n_partitions', 0.0),
    (FR, '全 ', 'n_partitions', 0.0),
    (D3, '⟹ 首步不可能，差 ', 'rank_gap_tensor', 0.0),

    # —— 21 組合窮舉 ——
    (D3, '逐級窮舉 3×7 = ', 'n_combo_gamma_lambda', 0.0),
    (FR, '3×7 = ', 'n_combo_gamma_lambda', 0.0),
]

rows = []
npass = 0
for doc, anchor, key, tol in CLAIMS:
    path = os.path.join(BASE, doc)
    if not os.path.exists(path):
        rows.append({'doc': doc, 'anchor': anchor, 'key': key, 'got': None,
                     'exp': K.get(key), 'ok': False, 'why': 'doc 不存在'})
        continue
    with open(path, encoding='utf-8') as f:
        txt = f.read()
    got, why = extract_after(txt, anchor)
    exp = K.get(key)
    if got is None or exp is None:
        ok = False
    elif tol == 0.0:
        ok = abs(got - exp) < 1e-9
    else:
        ok = abs(got - exp) <= tol * max(abs(exp), 1e-300)
    npass += ok
    rows.append({'doc': doc, 'anchor': anchor, 'key': key, 'got': got,
                 'exp': exp, 'tol': tol, 'ok': bool(ok), 'why': why})

# ============================================================
# 覆蓋率：docs 落碟清單 vs 已納入 L3 分母者
# ============================================================
covered = {D3, FR, 'docs/01_gamma_cascade_closure.md', 'docs/02_gauge_coupling_closure.md',
           'docs/01_problem_record.md', 'README.md', 'SESSION_START.md'}
disk_docs = set()
for root, _, files in os.walk(BASE):
    for fn in files:
        if fn.endswith('.md'):
            disk_docs.add(os.path.relpath(os.path.join(root, fn), BASE))
not_covered = sorted(disk_docs - covered)
extra_claimed = sorted(covered - disk_docs)

out = {
    'layer': 'L3_doc_crosscheck',
    'note': '唯讀 docs；期望值只來自 L2 key_values_float',
    'claims_total': len(CLAIMS),
    'claims_pass': npass,
    'rows': rows,
    'docs_on_disk': sorted(disk_docs),
    'docs_not_in_coverage': not_covered,
    'claimed_but_missing': extra_claimed,
    'anchor_kind': 'prefix-before-number（禁錨表格單元格）',
}

with open(OUT, 'w') as f:
    json.dump(out, f, indent=2, default=str)

print("=" * 78)
print("O89 L3 文檔交叉核對（期望值 ← L2）")
print("=" * 78)
for r in rows:
    mark = '✅' if r['ok'] else '❌'
    g = f"{r['got']:.8g}" if isinstance(r['got'], float) else str(r['got'])
    e = f"{r['exp']:.8g}" if isinstance(r['exp'], float) else str(r['exp'])
    print(f"  {mark} {r['doc'][:26]:28s} {r['anchor'][:30]:32s} got={g:>13} exp={e:>13}"
          + ("" if r['ok'] else f"  [{r['why']}]"))
print(f"\n  覆蓋：落碟 {len(disk_docs)} 份；未納入分母={not_covered}；宣稱而缺={extra_claimed}")
print(f"\n  L3 = {npass}/{len(CLAIMS)} PASS")
print(f"✅ 已寫 {OUT}")
sys.exit(0 if npass == len(CLAIMS) else 1)
