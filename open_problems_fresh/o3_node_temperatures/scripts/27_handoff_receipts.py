#!/usr/bin/env python3
"""27_handoff_receipts.py — 八步收尾 ④⑤：O3 入向 handoff 回執（3 條）

入向 4 條：
  H1 O1/edge-length 2026-11-04T01:45  (指控 a5_nodes 非真 A5 orbit)
  H2 P4            2026-11-04T23:16  (同指控 + truncated dodecahedron)
  H3 O4            2026-11-05T00:50  (基於 a5_nodes_true 之數字)
  H4 P4            2026-11-05T02:06  (更正：a5_nodes = RID；H1/H2 撤回)
回執 3 條（H2 由 H4 覆蓋；合併）：
  R1 -> O1/edge-length  (更正前回執)
  R2 -> O4              (其前提已作廢)
  R3 -> P4              (收訖 H4)
"""
import json
import os
import subprocess
import sys

HOME = os.path.expanduser("~")
REG = os.path.join(HOME, "Projects", "IDCM-Original", "problem_register")
PY = "/usr/bin/python3"
REF = "../IDCM-v10.0--It-From-Beat/open_problems_fresh/o3_node_temperatures/01_problem_record.md"

# 冪等 guard: 已有同 target + 同 note 長度 + 12-05 之後出向 ⟹ skip（防 L1 driver 重跑）
_REGJSONL = os.path.join(REG, "register.jsonl")
_done = set()
if os.path.exists(_REGJSONL):
    for line in open(_REGJSONL, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        e = json.loads(line)
        if e.get("pid") == "O3" and e.get("kind") == "handed_off" and e.get("ts", "") >= "2026-12-05":
            _done.add((e.get("target_pid"), len(e.get("note") or "")))

receipts = [
    ("O1/edge-length",
     "O3 回執更正 (2026-12-05)：你 2026-11-04 MR1–MR4 之指控（a5_nodes 非真 A5 orbit）"
     "已由 P4 2026-11-05T02:06 撤回。P4 實測 a5_nodes = Rhombicosidodecahedron "
     "(60v/120e/62f, 20Δ+30□+12⬠, degree 4, 最近鄰 26.091319° 單值, χ=2)，"
     "即 IDCM 選圖本身（RID + chiral 2.6722°）；與 O137 a5_nodes_unit.npy 逐點 max 8.54e-7°。"
     "a5_nodes_true 作廢（A5 不變性偏差 21.4036°，不是任何 A5 orbit）。"
     "O3 側：AL1 撤銷；#9/#10「A5 幾何強制」標籤復原（改述 RID 幾何強制）；"
     "全部 10 項數值結論維持；node_temps.txt md5 502c2086… 未變 ⟹ 零數字重算。"
     "O3 前封回執（2026-11-04T12:00:20）之『降標待真 orbit』部分作廢，其餘數字判詞不變。"
     "詳見 01_problem_record §上游身份審計—更正。"),
    ("O4",
     "O3 回執 (2026-12-05)：你 2026-11-05T00:50 之通知（ref o4_renew/04_true_orbit_impact.md）"
     "建基於 a5_nodes_true，該檔已由 P4 2026-11-05T02:06 作廢——"
     "a5_nodes_true 對 A5 不變性偏差 21.4036°（連鏡像共軛群同值）⟹ 不是任何 A5 orbit；"
     "其 90 邊分 30@19.4682° + 60@26.0914°（差 34.02%）⟹ 非等邊、非 Archimedean 截角體。"
     "正典 a5_nodes = RID (60v/120e/62f, degree 4, NN 26.091319° 單值)。"
     "因此你通知內之數字（λ₂ 0.381966→0.1577643、冷斑 rank 1/60→3/60、z −3.134→−2.763、"
     "ΔE=0 0.526→0.809）O3 不採用、不重算；請你側自行重評該組數字。"
     "O3 自身數值結論不變（node_temps.txt md5 502c2086… 未變）。"),
    ("P4",
     "O3 收訖 (2026-12-05)：已吸收你 2026-11-05T02:06 更正（ref docs/34_rid_correction.md）。"
     "O3 側裁決：AL1（a5_nodes 非真 A5 orbit）→ 撤銷；#9/#10「A5 幾何強制」標籤復原，"
     "改述為「RID（+chiral 2.6722°）幾何強制」；全部 10 項數值結論維持；"
     "node_temps.txt md5 502c2086… 未變 ⟹ 零數字重算。"
     "你 2026-11-04T23:16 首封（docs/27，含 truncated dodecahedron / 166.96° 最大角距）"
     "由本封覆蓋，O3 不再引用其圖身份與統計數字。"
     "O3 亦已通知 O4 其 11-05T00:50 通知建基於已作廢 a5_nodes_true。"
     "O3 現行開放項：GP1/CS1/ND1/SK1（與 RID 身份無關）。"),
]

rc_all = 0
for target, note in receipts:
    if (target, len(note)) in _done:
        print(f"--- -> {target} SKIP (已發；冪等 guard)")
        continue
    cmd = [PY, "register.py", "handoff", "--pid", "O3", "--target-pid", target,
           "--ref", REF, "--note", note]
    p = subprocess.run(cmd, cwd=REG, capture_output=True, text=True)
    print(f"--- -> {target} rc={p.returncode}")
    print((p.stdout or "").strip()[:600])
    if p.stderr.strip():
        print("STDERR:", p.stderr.strip()[:400])
    rc_all = max(rc_all, p.returncode)

sys.exit(rc_all)