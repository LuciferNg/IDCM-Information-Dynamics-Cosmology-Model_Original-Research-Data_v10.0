#!/usr/bin/env python3
"""批量發 P4 更正 handoff（2026-11-05）— 撤回 11-04 錯前提 handoff

⚠️ ONE-OFF（2026-11-06 對賬標記）：本檔為一次性批次工具，已執行完畢
   （4 條 handoff 於 2026-11-05T23:5x 發出，回執見 docs/51、docs/66）。
   現行 handoff 程序用 `problem_register/register.py handoff|note`，勿再執行本檔
   （會重複發送）。保留作歷史記錄。
"""
import subprocess, sys, json

REG = "/home/wsl/Projects/IDCM-Original/problem_register"
REF = "main_problems/p4_cmb_cold_spot/docs/34_rid_correction.md"

BASE = (
    "P4 更正 (2026-11-05, 撤回 11-04 前次 handoff): "
    "①「a5_nodes.txt 非真 A5 orbit」判斷錯誤 — 實測 a5_nodes = Rhombicosidodecahedron "
    "(60v/120e/62f, 20Δ+30□+12⬠, degree 4, 最近鄰 26.091319° 單值, χ=2), 即 IDCM 原選圖本身; "
    "δ3 四群僅點位微擾, 不影響圖拓撲。 "
    "②「真圖 = truncated dodecahedron (degree 3 / 90 邊 / 166.96° 最大角距)」🔴 撤回 — "
    "該圖係以冷斑方向作 A5 種子所得 orbit, 非 IDCM 選圖 (IDCM 選圖 = RID + 手性偏轉)。 "
    "③ 新統計 (RID + BFS 錨定著色): 阻挫邊 |ΔT| 34.48 vs 正常 53.12, "
    "打亂溫度重跑同流程 null (−0.61±7.39) → p=0.0050 (2.6σ); 前報 z=+1.14σ / p=0.7525 作廢。 "
    "④ RID 最大角距 174.6599° (節點0↔節點57), 180−max=5.34°。 "
)

PER = {
    "O2": "★ 若你採用 truncated dodecahedron 之圖/譜數字, 須回退 RID。",
    "O3": "★ 圖身份 (degree/邊數/面結構) 以 RID 為準: 4-regular, 120 邊, 62 面。",
    "O4": "★ 你據 P4 11-04 handoff 已向 O1/O3/O5/O7/O137/O223 發出 6 條通知, 內容前提錯誤, 請自行更正 (P4 不寫入 O4)。",
    "O5": "★ 若引用 δ3 單值 15.1085° 作結構常數, 請改註『RID 點位含微擾, δ3 非單值』。",
    "O7": "★ Ising 位元/阻挫邊對應以 RID 120 邊為準, 非 90 邊。",
    "O26": "★ 節點57 相關分析: RID 下節點0↔57 = 174.6599° (非 166.96°)。",
    "O136": "★ 若引用 min frustration 20, 請注意該數字屬 truncated dodecahedron; RID (BFS 錨定) 阻挫 32/120。",
    "O137": "★ 圖譜/邊數引用以 RID 為準 (120 邊, degree 4)。",
    "O143": "★ 若引用 60 點圖結構, 請用 RID (degree 4, 120 邊, 62 面)。",
    "O150": "★ 幾何常數 (最近鄰 26.0913°, 最大角距 174.6599°) 以 RID 為準。",
    "O182": "★ 若採用 truncated dodecahedron 之角度/結構, 須回退 RID。",
    "O223": "★ 手性/自同構分析: IDCM 選圖係 RID + 手性偏轉; truncated dodecahedron 非原選圖。",
    "O6": "★ 對徑結論【仍成立】: RID 最大角距 174.659949°, 節點0↔節點57 = 174.659897° ⟹ 原 174.66° 對徑關係在 RID 下有效。前次「對徑前提消失」通知🔴撤回 (該結論源自錯誤的 truncated dodecahedron 166.96°)。",
    "O1/edge-length": "★ 你之前指控 P4 上游軸錯誤: 指控本身成立 (5-fold 軸 (0,±1,±φ) 確錯), 但結論「應改用 truncated dodecahedron」錯誤 — a5_nodes 圖拓撲本身就是 RID (正確選圖), 只是點位有微擾。請勿再要求下游改用 truncated dodecahedron。",
}

ok, fail = 0, []
for tgt, extra in PER.items():
    note = BASE + extra
    r = subprocess.run(["/usr/bin/python3", "register.py", "handoff", "--pid", "P4",
                        "--target-pid", tgt, "--note", note, "--ref", REF],
                       cwd=REG, capture_output=True, text=True)
    tag = "OK " if r.returncode == 0 else "FAIL"
    print(f"{tag} P4 → {tgt}: {(r.stdout or r.stderr).strip().splitlines()[-1][:100] if (r.stdout or r.stderr) else ''}")
    if r.returncode == 0:
        ok += 1
    else:
        fail.append((tgt, (r.stdout or r.stderr)[-300:]))
print(f"\n發送成功 {ok}/{len(PER)}")
for t, e in fail:
    print(f"  FAIL {t}: {e}")