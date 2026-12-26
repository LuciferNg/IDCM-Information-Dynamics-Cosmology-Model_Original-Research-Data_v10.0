#!/usr/bin/env python3
"""探針：定位 --rerun「byte 同、內容異」之真實差異（唯讀，不改任何 log）"""
import subprocess, pathlib, difflib, sys

BASE = pathlib.Path('/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/'
                    'open_problems_fresh/o23_zeroE_sign_match')
SCRIPTS, LOGS = BASE / 'scripts', BASE / 'logs'

for name in ['08_ck1_leave_one_out.py', '09_qa2_joint_null.py', '96_verify_coord_rounding.py']:
    r = subprocess.run(['/usr/bin/python3', str(SCRIPTS / name)],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, cwd=str(BASE))
    new = r.stdout
    stored = (LOGS / (name[:-3] + '.txt')).read_text()
    print('=' * 74)
    print(f'{name}   new={len(new)}B  stored={len(stored)}B  equal={new == stored}')
    if new != stored:
        a, b = stored.splitlines(), new.splitlines()
        print(f'  lines: stored={len(a)}  new={len(b)}')
        sm = difflib.SequenceMatcher(None, a, b)
        n = 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                continue
            n += 1
            print(f'  [{tag}] stored[{i1}:{i2}] vs new[{j1}:{j2}]')
            for ln in a[i1:i2][:4]:
                print(f'    - {ln!r}')
            for ln in b[j1:j2][:4]:
                print(f'    + {ln!r}')
            if n >= 3:
                print('    ... (truncated)')
                break
        # 次序差異偵測：多重集是否相等
        from collections import Counter
        print(f'  行多重集相等？ {Counter(a) == Counter(b)}')