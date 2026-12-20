#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O82 — 零觸碰 ＋ 路徑衛生 證明支（一次性，唔入 canon glob）
==========================================================
本支掃描三組數字作交付證據：
  1. 上游三個 O（O36／O80／O86）之總檔數 ＋ 今日（2026-12-19）改動檔數（應為 0）
  2. 本 O scripts/ 內舊 ghost 樹硬路徑殘留數（應為 0）
  3. 本 O 目錄今日改動清單（供報告對帳）
"""
import os
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
REPO = BASE
while not (os.path.isdir(os.path.join(REPO, "open_problems_fresh"))
           and os.path.isdir(os.path.join(REPO, "main_problems"))):
    up = os.path.dirname(REPO)
    if up == REPO:
        break
    REPO = up
OPS = os.path.join(REPO, "open_problems_fresh")
TODAY = datetime.date(2026, 12, 19)
GHOST = "Projects" + os.sep + "IDCM" + os.sep + "IDCM-v10.0"

print("repo =", REPO)
print()
print("== 1. 上游零觸碰 ==")
for slug in ("o36_wfield_resonance_dynamics", "o80_wfield_lagrangian", "o86_sm_gr_coupling"):
    p = os.path.join(OPS, slug)
    n = 0
    mod = []
    for root, _ds, fs in os.walk(p):
        for f in fs:
            fp = os.path.join(root, f)
            n += 1
            if datetime.datetime.fromtimestamp(os.path.getmtime(fp)).date() == TODAY:
                mod.append(os.path.relpath(fp, p))
    print(f"  {slug}: 總檔數={n} 今日改動={len(mod)} {mod[:5]}")

print()
print("== 2. ghost 硬路徑殘留 ==")
bad = []
for f in sorted(os.listdir(HERE)):
    if not f.endswith(".py"):
        continue
    for i, line in enumerate(open(os.path.join(HERE, f), encoding="utf-8"), 1):
        if GHOST in line:
            bad.append(f"{f}:{i}")
print(f"  殘留 = {len(bad)} {bad}")

print()
print("== 3. 本 O 今日改動清單 ==")
cnt = 0
for root, _ds, fs in os.walk(BASE):
    for f in sorted(fs):
        fp = os.path.join(root, f)
        if datetime.datetime.fromtimestamp(os.path.getmtime(fp)).date() == TODAY:
            cnt += 1
            print("   ", os.path.relpath(fp, BASE))
print(f"  合計 {cnt} 檔")
