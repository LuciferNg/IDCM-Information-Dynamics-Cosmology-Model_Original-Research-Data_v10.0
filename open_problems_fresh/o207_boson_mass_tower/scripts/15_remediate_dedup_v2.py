#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O207 修復 v2 — 內容級去重（從備份重建）
================================================================
問題: marker split 後 parts[1] 內仍藏多份重複塊 (O82 殘留 5 份)。
方案: 用寬鬆 marker 切塊, 對每塊內容 strip 後去重 (保留首次出現),
      所有獨有內容按原序保留 ⟹ 零內容損失, 只刪完全重複。
================================================================
"""
import os, glob, re

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
BACKUP = os.path.join(BASE, 'o207_boson_mass_tower', 'data', 'backup')
LOOSE = '# 移交跟進（append-only；2026-09-22 記錄，以上原文一字不刪）'

for bp in sorted(glob.glob(os.path.join(BACKUP, '*.md'))):
    name = os.path.basename(bp)
    o = name.split('_SESSION_START')[0]
    path = os.path.join(BASE, o, 'SESSION_START.md')
    txt = open(bp, encoding='utf-8').read()
    idx = txt.find(LOOSE)
    if idx < 0:
        print(f'  {o}: 無 marker, skip'); continue
    # 原文 = marker 之前 (去掉緊鄰嘅 "---\n\n")
    original = txt[:idx]
    original = re.sub(r'\n---\s*$', '', original.rstrip()) + '\n'
    body = txt[idx:]
    # 切塊: 每塊以 LOOSE 開頭
    chunks = body.split(LOOSE)
    seen = set()
    kept = []
    for c in chunks[1:]:  # chunks[0] == ''
        key = c.strip()
        if key in seen:
            continue
        seen.add(key)
        kept.append(c)
    out = original + '\n' + ''.join(LOOSE + c for c in kept)
    if not out.endswith('\n'):
        out += '\n'
    open(path, 'w', encoding='utf-8').write(out)
    print(f'  {o}: 原 {len(chunks)-1} 塊 → {len(kept)} 塊; 檔案 {len(out)} chars')

print('\n完成 (內容級去重, 零獨有內容損失)')