#!/usr/bin/env python3
"""O227 R1 register events (append-only, archived 2026-12-28).

ARCHIVE NOTE: the run-time copy lived in ~/.hermes/cache/scratch (pruned by the 24h rule).
This copy is the text as used for the 2026-10-02 closeout run (event list verified against
problem_register/register.jsonl: 26 sub-pid notes + R1 close + O227 close + handoff -> O224).
It is kept for provenance; re-running it would append duplicate events, so do NOT re-run.
"""
import io
import json
import os
import subprocess

REPO = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
ROOT = os.path.join(REPO, 'open_problems_fresh', 'o227_mapping_channel_no_signalling')
REF = 'open_problems_fresh/o227_mapping_channel_no_signalling/docs/02_r1_results.md'


def ev(*args):
    r = subprocess.run(['/usr/bin/python3', 'problem_register/register.py'] + list(args),
                       capture_output=True, text=True, cwd=REPO)
    out = ((r.stdout or '') + (r.stderr or '')).strip().split('\n')
    return (r.returncode, out[-1] if out else '(no output)')


def main():
    m = json.load(io.open(os.path.join(ROOT, 'data', '02_r1_results.json'), encoding='utf-8'))
    cs = m['cells']
    rc = 0
    for t in m['cell_order']:
        note = 'R1 結果：%s；核心值 %s' % (cs[t]['verdict'],
                                          json.dumps(cs[t]['value'], ensure_ascii=False)[:300])
        code, last = ev('note', '--pid', 'O227/R1-%s' % t, '--ref', REF, '--note', note)
        rc |= code
        print('%-10s %s' % (t, last[:80]))
    code, last = ev('close', '--pid', 'O227/R1', '--verdict', 'closed', '--ref', REF, '--note',
                    'R1 一輪完成：26 條 tag（24 PASS／2 FAIL，FAIL 全屬預註冊原形式）；四項交付全部出值')
    rc |= code
    code, last = ev('close', '--pid', 'O227', '--verdict', 'partial', '--ref', REF, '--note',
                    'R1 判決：13 格／B4／B5／序列-多方；B5c 原命題否證並更正；殘留見 docs/03')
    rc |= code
    code, last = ev('handoff', '--pid', 'O227', '--target-pid', 'O224', '--ref', REF, '--note',
                    '3c 跨 O 預言：sign-blind 上限 log₂60；sign-sensitive 層 ⟹ log₂120（可證偽檢驗）')
    rc |= code
    for x in (last,):
        print('last:', x[:100])
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
