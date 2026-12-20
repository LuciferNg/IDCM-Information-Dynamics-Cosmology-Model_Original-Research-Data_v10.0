#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L1 — 原樣可重現性（O171；idcm-audit-verify §2.3）
================================================================================
對每個 L1 腳本（scripts/[0-9][0-9]_*.py）：
  · 跑兩次，各 capture stdout
  · 要求 rc = 0（兩次）
  · 要求兩次 stdout **逐位元組相同**（time-elapsed 類行先剝除）
輸出
  data/l1_reproducibility.json ＋ data/run_l1.log
本檔唔屬 L1 集（檔名唔符 [0-9][0-9]_ 前綴）⇒ 唔會自我遞歸。
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
PY = "/usr/bin/python3"

# 剝除不穩定行（耗時 / 隨機無關）
VOLATILE = re.compile(r"(耗時|elapsed|time[:：]\s*[\d.]+|took\s+[\d.]+|¥\s*\d+\.\d+\s*s)", re.I)


def stable(text):
    keep = [ln for ln in text.splitlines() if not VOLATILE.search(ln)]
    return "\n".join(keep)


def run1(path):
    p = subprocess.run([PY, str(path)], capture_output=True, text=True,
                       cwd=str(ROOT), timeout=900, env={"PYTHONDONTWRITEBYTECODE": "1",
                                                         "PATH": "/usr/bin:/bin"})
    return p.returncode, p.stdout, p.stderr


def main():
    scripts = sorted(HERE.glob("[0-9][0-9]_*.py"))
    print(f"L1 腳本數 = {len(scripts)}")
    rows, nfail = [], 0
    for i, sc in enumerate(scripts, 1):
        rc1, so1, se1 = run1(sc)
        rc2, so2, se2 = run1(sc)
        s1, s2 = stable(so1), stable(so2)
        h1 = hashlib.sha256(s1.encode()).hexdigest()[:16]
        h2 = hashlib.sha256(s2.encode()).hexdigest()[:16]
        ident = h1 == h2
        ok = (rc1 == 0 and rc2 == 0 and ident)
        if not ok:
            nfail += 1
        rows.append({"script": sc.name, "rc1": rc1, "rc2": rc2,
                     "md5_1": h1, "md5_2": h2, "identical": ident,
                     "stdout_lines": len(s1.splitlines()),
                     "stderr_tail": (se1 or se2 or "")[-200:]})
        print(f"[{'PASS' if ok else 'FAIL'}] {sc.name:44s} rc={rc1}/{rc2} "
              f"identical={ident} ({h1} vs {h2}) ({i}/{len(scripts)})")
        if not ok:
            print(f"        stderr: {(se1 or se2)[:300]}")

    out = {"n_scripts": len(scripts), "n_fail": nfail, "rows": rows}
    (DATA / "l1_reproducibility.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nL1 RESULT: {len(scripts) - nfail}/{len(scripts)} PASS")
    print(f"寫出: {DATA / 'l1_reproducibility.json'}")
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())