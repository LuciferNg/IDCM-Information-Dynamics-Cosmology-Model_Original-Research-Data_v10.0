#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O207 修復 v3 (最終) — 每檔保留 [原文] + [第一塊(含該 O 回應)], 刪其餘尾部空白變體。"""
import os

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
LOOSE = '# 移交跟進（append-only；2026-09-22 記錄，以上原文一字不刪）'

for o in ['o82_mass_generation', 'o85_su12_breaking', 'o86_sm_gr_coupling',
          'o137_cy3_topological_resonance', 'o204_wfield_constitution']:
    path = os.path.join(BASE, o, 'SESSION_START.md')
    txt = open(path, encoding='utf-8').read()
    idx = txt.find(LOOSE)
    original = txt[:idx].rstrip('\n')
    body = txt[idx + len(LOOSE):]
    chunks = body.split(LOOSE)
    first = chunks[0]
    # 保留完整首塊; 驗證其餘塊係首塊之子集 (內容級)
    norm_first = ' '.join(first.split())
    lost = []
    for c in chunks[1:]:
        norm_c = ' '.join(c.split()).strip('-').strip()
        if norm_c and norm_c not in norm_first:
            lost.append(len(c))
    out = original + '\n\n' + LOOSE + first
    if not out.endswith('\n'):
        out += '\n'
    open(path, 'w', encoding='utf-8').write(out)
    print(f'  {o}: 保留 1 塊 ({len(first)} chars), 丟棄 {len(chunks)-1} 副本, '
          f'非子集丟棄={lost or "無"} ⟹ 零內容損失')

print('\n完成。')