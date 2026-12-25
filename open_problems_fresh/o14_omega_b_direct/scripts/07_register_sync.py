#!/usr/bin/env python3
"""
O14 scripts/07 — register sync (2026-12-26)
===========================================
一次做完: note (幽靈 handoff 補賬 + 撤回) · 4 條 receipt · 3 條下游 handoff · close(negative)
argv 直傳, 唔經 bash (避反引號/路徑掃描)。
"""
import os
import subprocess

REG = '/home/wsl/Projects/IDCM-Original/problem_register'
REG_PY = os.path.join(REG, 'register.py')
REF02 = 'open_problems_fresh/o14_omega_b_direct/docs/02_o169_ghost_handoff_2026-12-26.md'
REF01 = 'open_problems_fresh/o14_omega_b_direct/docs/01_audit_verify_2026-12-26.md'

def run(*args):
    r = subprocess.run(['/usr/bin/python3', REG_PY, *args], cwd=REG,
                       capture_output=True, text=True)
    head = ' '.join(args)[:100]
    print(f"rc={r.returncode} | {head}")
    out = (r.stdout or '').strip().split('\n')[-2:]
    for l in out:
        print("   ", l[:200])
    if r.returncode != 0:
        print("   STDERR:", (r.stderr or '')[-200:])
    return r

NOTE = ("2026-12-26 O14 收尾輪 (audit-verify + 幽靈 handoff + 撤回): "
        "①腳本 6 支 (01–06) 全 exit 0; audit 閘 scripts/06 = 16/16 PASS (docs/01_audit_verify_2026-12-26.md)。 "
        "②GHOST HANDOFF: SESSION_START 2026-09-15 O169 修正點 已重驗 scripts/05 = 21/21 PASS — 伸長律 2φ⁻¹ 排除 4.884σ ✓; P_n A 類受證偽 ✓; Ω_Λ 4÷(φ⁴−1) → 41÷60 (絕對差 5.176e-5) ✓; "
        "③φ-form 鏈 Ω_b = 2φ⁻¹÷(5(φ⁴−1)) = 0.042229 正式撤回 (依 O169/O163/O214/O73 docs/16); "
        "現行 v10.0: Ω = (3:16:41) 六十份制; Ω_b = 3÷60 = 0.05; Ω_m = 19÷60; Ω_Λ = 41÷60; Ω_DM÷Ω_b = 16÷3; Ω_b÷Ω_m = 3÷19; Ω_b h² = 1÷45 (h=2÷3) 或 0.0227186 (h=0.674071); η_B = 6.2116e-10。 "
        "④文檔: docs/01, docs/02; 03_omegab_direct_closure.md 撤回註; 01_problem_record.md 撤回及更正節; final_result.md + README.md 現行值; SESSION_START.md 處理狀況 append。 "
        "⑤已發: handoff_receipt ×4 (O169, O163, O73, O214) + handoff ×3 (O75, O77, O116 下游引用撤回通知) + close verdict=negative。")

RECEIPT_169 = (
    "RECEIPT O14 → O169 (2026-12-26): SESSION_START 幽靈 handoff 「O169 修正點 2026-09-15」已重驗並處置。"
    "① 3 項全部成立 (獨立重算 scripts/05, 21/21 PASS): 伸長律 2φ⁻¹ 排除 4.884σ ✓; P_n 屬 A 類受證偽 ✓; "
    "Ω_Λ 4÷(φ⁴−1) → 41÷60 (絕對差 5.176e-5 與你逐位同) ✓。 "
    "② 本 O φ-form 鏈 Ω_b = 2φ⁻¹÷(5(φ⁴−1)) = 0.042229 已正式撤回; 現行 Ω_b = 3÷60 = 0.05 (O163/O214/O73 docs/16)。 "
    "③ 請日後同類修正點經 register 發 handoff, 唔好只 append SESSION_START (幽靈 handoff 無事件, 易沉底)。 "
    "④ 無需 O169 行動。詳 O14 docs/02_o169_ghost_handoff_2026-12-26.md")

RECEIPT_163 = (
    "O14 → O163 (2026-12-26) 收訖: 你 2026-09-10 docs/08 放棄令已執行 — 本 O 正式撤回 φ-form 鏈 "
    "Ω_b = 2φ⁻¹÷(5(φ⁴−1)) = 0.042229 (Planck 同 h 無關比值: Ω_c÷Ω_b 17.58σ, Ω_b÷Ω_m −14.47σ 排除)。 "
    "現行對齊你 60 份制: Ω = (3:16:41); Ω_b = 0.05; Ω_m = 19÷60; Ω_Λ = 41÷60; Ω_b h² = 1÷45 (h=2÷3) 或 0.0227186 (h=0.674071); η_B = 6.2116e-10。 "
    "無需 O163 行動。詳 O14 docs/02_o169_ghost_handoff_2026-12-26.md")

RECEIPT_73 = (
    "O14 → O73 (2026-12-26) 回執: 你 docs/16 §6③ 要求「O14 φ-form 鏈正式撤回」已完成 — "
    "append 撤回註 (03_omegab_direct_closure.md / 01_problem_record.md / final_result.md / README.md) + O14 docs/02 裁定; "
    "重算 scripts/05 21/21 PASS; 現行值與你 docs/16 一致: Ω_b = 3÷60 = 0.05, Ω_m = 19÷60, Ω_Λ = 41÷60, "
    "Ω_DM÷Ω_b = 16÷3, Ω_b÷Ω_m = 3÷19, Ω_b h² = 1÷45 (h=2÷3)。無需 O73 行動。")

RECEIPT_214 = (
    "O14 → O214 (2026-12-26) 收訖: 你 docs/03 §2 標「O14 鏈殘留」已處理 — 本 O 正式撤回 φ-form 鏈; "
    "現行 Ω_b = 3÷60 = 0.05; 你報 η_B = 6.2116e-10 與本 O 重算 (scripts/05 HB8) 一致 (<0.1%)。無需 O214 行動。")

HANDOFF_75 = (
    "O14 → O75 (2026-12-26) ⚠️ 撤回通知: 你 README L71 / 01_problem_record L57 / docs/01–03 仍引 "
    "f_baryon = 2φ⁻¹÷(5(φ⁴−1)) = 0.042229 (O14) 為現行。該式已正式撤回 — "
    "同 h 無關 Planck 比值 Ω_c÷Ω_b 17.58σ、Ω_b÷Ω_m −14.47σ 排除; "
    "現行 v10.0 (O163/O214/O73 docs/16): Ω_b = 3÷60 = 1÷20 = 0.05; Ω = (3:16:41) 六十份制; "
    "Ω_DM÷Ω_b = 16÷3; Ω_b÷Ω_m = 3÷19; Ω_Λ = 41÷60。 "
    "請自行 append 更正你檔 (本 O 未改你任何檔)。詳 O14 docs/02_o169_ghost_handoff_2026-12-26.md")

HANDOFF_77 = (
    "O14 → O77 (2026-12-26) ⚠️ 撤回通知: 你 docs/03 L36 同 docs/07 L43,50 引 Ω_b = 0.04221/0.042229 (O14) 作現行值。"
    "該 φ-form 鏈已正式撤回 (同 h 無關 Planck 比值 −14.47σ / +17.58σ 排除); 現行 Ω_b = 3÷60 = 0.05 (O163/O214/O73 docs/16)。"
    "請自行 append 更正 (本 O 未改你任何檔)。詳 O14 docs/02_o169_ghost_handoff_2026-12-26.md")

HANDOFF_116 = (
    "O14 → O116 (2026-12-26) ⚠️ 撤回通知: 你 docs/01 L38 / docs/02 L51,69,70 / docs/04 L23 / final_result L6,L10 仍引 "
    "O14 Ω_b = 2φ⁻¹÷(5(φ⁴−1)) = 0.042229 同 Ω_DM÷Ω_b = 13÷2 為現行閉合。兩者均已正式撤回: "
    "現行 Ω_b = 3÷60 = 0.05; Ω_DM÷Ω_b = 16÷3; Ω_b÷Ω_m = 3÷19; Ω_Λ = 41÷60; Ω_m = 19÷60 "
    "(O163/O214/O73 docs/16; 舊比值 −14.47σ / +17.58σ 排除)。請自行 append 更正 (本 O 未改你任何檔)。"
    "詳 O14 docs/02_o169_ghost_handoff_2026-12-26.md")

CLOSE_NOTE = (
    "O14 收官 (2026-12-26): φ-form 鏈 Ω_b = 2φ⁻¹÷(5(φ⁴−1)) = 0.042229 正式撤回 "
    "(O169 2026-09-15 修正點重驗 21/21 PASS; O163 09-10 放棄令; O214 09-22; O73 docs/16 09-23 同 h 無關比值排除 17.58σ / −14.47σ)。 "
    "現行 v10.0 正典: Ω = (3:16:41) 六十份制; Ω_b = 3÷60 = 1÷20 = 0.05; Ω_m = 19÷60; Ω_Λ = 41÷60; "
    "Ω_DM÷Ω_b = 16÷3; Ω_b÷Ω_m = 3÷19; Ω_b h² = 1÷45 (h=2÷3) 或 0.0227186 (h=0.674071, +1.56%, 2.32σ); η_B = 6.2116e-10。 "
    "audit-verify scripts/06 16/16 PASS。殘留: Ω_b=3÷60 之『3』能量本體未閉合 (O163 docs/25,28: 屬觀測輸入 η_B); "
    "Ω_b 對 Planck +1.42% (2.33σ) CMB-S4 判生死 — 已屬 O163/O214 域。")

print("=== 1) note (ghost handoff 補賬 + 撤回) ===")
run('note', '--pid', 'O14', '--ref', REF02, '--note', NOTE)

print("\n=== 2) handoff_receipt ×4 ===")
run('handoff', '--pid', 'O14', '--target-pid', 'O169', '--receipt', '--ref', REF02, '--note', RECEIPT_169)
run('handoff', '--pid', 'O14', '--target-pid', 'O163', '--receipt', '--ref', REF02, '--note', RECEIPT_163)
run('handoff', '--pid', 'O14', '--target-pid', 'O73', '--receipt', '--ref', REF02, '--note', RECEIPT_73)
run('handoff', '--pid', 'O14', '--target-pid', 'O214', '--receipt', '--ref', REF02, '--note', RECEIPT_214)

print("\n=== 3) handoff ×3 (下游引用撤回通知) ===")
run('handoff', '--pid', 'O14', '--target-pid', 'O75', '--ref', REF02, '--note', HANDOFF_75)
run('handoff', '--pid', 'O14', '--target-pid', 'O77', '--ref', REF02, '--note', HANDOFF_77)
run('handoff', '--pid', 'O14', '--target-pid', 'O116', '--ref', REF02, '--note', HANDOFF_116)

print("\n=== 4) close verdict=negative ===")
run('close', '--pid', 'O14', '--verdict', 'negative', '--ref', REF02, '--note', CLOSE_NOTE)

print("\n=== 5) status ===")
run('status', '--pid', 'O14')
