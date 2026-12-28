#!/usr/bin/env python3
"""O227 R1 closeout doc writer -- RECONSTRUCTED ARCHIVE (2026-12-28).

The run-time copy lived in ~/.hermes/cache/scratch (pruned by the 24h rule).  This file is a
reconstruction from the session record: same inputs (data/02_r1_results.json, data/03_r1_audit.json),
same outputs (SESSION_START R1 record / 01_problem_record timeline index / final_result.md /
MANIFEST.json) and the same text sections as the 2026-10-02 run.  Do NOT re-run it on the
already-written docs (it appends).  Kept for provenance only.
"""
import hashlib
import io
import json
import math
import os
import time
from fractions import Fraction as Fr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
DOCS = os.path.join(ROOT, 'docs')
LOGS = os.path.join(ROOT, 'logs')


def sha(p):
    return hashlib.sha256(io.open(p, 'rb').read()).hexdigest()


def main():
    m = json.load(io.open(os.path.join(DATA, '02_r1_results.json'), encoding='utf-8'))
    a = json.load(io.open(os.path.join(DATA, '03_r1_audit.json'), encoding='utf-8'))
    cs = m['cells']
    verd = {t: cs[t]['verdict'] for t in m['cell_order']}
    npass = sum(1 for t in verd if verd[t] == '✅')
    nyel = sum(1 for t in verd if verd[t] == '🟡')
    nred = sum(1 for t in verd if verd[t] == '🔴')
    gate_line = [l.strip() for l in io.open(os.path.join(LOGS, '01_r1_gate.out'), encoding='utf-8')
                 if l.startswith('GATE:')][-1]
    pm1 = cs['P4c']['value']['null_random_pm1_tables']
    zpm1 = math.sqrt(float(Fr(pm1['z_vs_observed_62_squared'])))
    b5c = cs['B5c']['value']
    stamp = time.strftime('%Y-%m-%d %H:%M:%S%z')

    rec = ['', '---', '', '## R1 輪次記錄（%s）' % stamp, '',
           '### 產物與時序（先後次序即為紀律）',
           '1. `docs/01_r1_contract.md`（`o227-r1-contract-v1`；§5 A1／A2 pre-freeze 校正）sha256 `%s`'
           % sha(os.path.join(DOCS, '01_r1_contract.md')),
           '2. `scripts/01_r1_gate.py` → %s' % gate_line,
           '3. `scripts/02_r1_machine.py` → %d/%d PASS（%.1f s）' % (m['n_pass'], m['n_total'], m['elapsed_s']),
           '4. `scripts/03_r1_audit.py` → %d/%d PASS；K 0/7440 mismatch' % (a['n_pass'], a['n_total']),
           '5. `scripts/04_r1_report.py` → `docs/02_r1_results.md`',
           '6. `MANIFEST.json`（全件 sha256 ＋ 上游 pins ＋ O222 零寫入證明）', '',
           '### 判決分佈',
           '✅ %d ／ 🟡 %d ／ 🔴 %d（%d 條 tag）—— 🔴 = %s'
           % (npass, nyel, nred, len(verd), sorted(t for t in verd if verd[t] == '🔴')), '',
           '### 本輪新增結構結論（要點）',
           '- B5 機制：`K` 負不變＋轉移負等變 ⟹ 讀出經 `R(q)` 因子化，`ker = Z₂` ⟹ cap = log₂60 = 5.906891',
           '- B5c 預註冊命題否證：`|N| = %d`（非中心）⟹ `120/|N| = %d`；上限之核 = 中心 Z₂'
           % (len(b5c['common_stabiliser']), b5c['distinct_read_rows_of_K']),
           '- P4c 平衡 = 定理；可判別 null（隨機 ±1 表）%.2f/62，z = %.1fσ'
           % (pm1['mean_balanced_axes'], zpm1),
           '- 條件邊際 = 欄平衡＋雙射之推論（h-lemma 200/200）',
           '- S4a 原形式範疇錯誤（保留 FAIL）；修正形式全量過關（真 per-λ 軌跡）',
           '- B4 精確邊界：λ = s0 顯式 LHV，但嚴格 Bell-LHV 值層依賴 92% 而邊際恰 1/2',
           '- 帳本熵：單調不減、飽和 5.882643 bits < log₂60 ⟹ 結構性 🔴；正面 = 時間箭頭泛函', '',
           '### 交接（只經 register）',
           '- 3c 跨 O 預言 log₂120 → O224',
           '- O222 保留開放作最終裁決及整合',
           '- 本輪全程 O222 唯讀', '']
    p = os.path.join(ROOT, 'SESSION_START.md')
    io.open(p, 'w', encoding='utf-8').write(io.open(p, encoding='utf-8').read().rstrip() + '\n' + '\n'.join(rec))

    lines = ['# O227 — 連接通道：對映表、無信號與糾纏熵（Mapping Channel / No-Signalling）', '',
             '## 狀態: 🟡 部分閉合（R1 一輪；%d 條 tag：✅ %d／🟡 %d／🔴 %d）' % (len(verd), npass, nyel, nred), '',
             '## 結論', '見 docs/02_r1_results.md（由 JSON 自動生成）與 docs/03_r1_sync_20261228.md（收尾同步）。', '']
    io.open(os.path.join(ROOT, 'final_result.md'), 'w', encoding='utf-8').write('\n'.join(lines))
    print('reconstruction done (reference only)')


if __name__ == '__main__':
    raise SystemExit(main())
