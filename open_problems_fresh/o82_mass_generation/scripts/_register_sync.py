#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O82 收尾 register 同步（一次性驅動支，唔入 canon glob）
=========================================================
動作（idempotent：已有對應事件即略過）：
  1. reopen O82（若現行 state=closed）
  2. progress --verdict partial（八步收尾判詞收窄）
  3. handoff → O207（無量綱耦合答案）
  4. handoff → O87（06 缺口表同步回執）
  5. handoff → O36（前提理由式反證，非要求動作）
  6. note（收尾輪存證）
"""
import os
import sys
import json
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)          # o82_mass_generation
REPO = BASE
while not (os.path.isdir(os.path.join(REPO, "open_problems_fresh"))
           and os.path.isdir(os.path.join(REPO, "main_problems"))):
    up = os.path.dirname(REPO)
    if up == REPO:
        break
    REPO = up

CANDS = [os.path.join(os.path.dirname(REPO), "problem_register"),
         os.path.join(REPO, "problem_register")]
REGDIR = next((p for p in CANDS if os.path.exists(os.path.join(p, "register.py"))), None)
print("register dir =", REGDIR)
if not REGDIR:
    raise SystemExit("register.py 找唔到")
REGJ = os.path.join(REGDIR, "register.jsonl")

PID = "O82"
REF_FR = os.path.join(BASE, "final_result.md")
REF_AUD = os.path.join(BASE, "docs", "05_closeout_audit_20261219.md")


def state_of(pid):
    st = None
    for ln in open(REGJ, encoding="utf-8"):
        d = json.loads(ln)
        if d.get("pid") == pid and d.get("state"):
            st = d["state"]
    return st


def run(*args):
    cmd = [sys.executable, "register.py"] + list(args)
    p = subprocess.run(cmd, cwd=REGDIR, capture_output=True, text=True)
    print("$", " ".join(args[:3]), "...")
    print("  rc=", p.returncode, "|", (p.stdout or "").strip()[:400], (p.stderr or "").strip()[:400])
    return p.returncode


NOTE_PARTIAL = (
    "八步收尾 2026-12-19：判詞由 closed 收窄為 partial（verdict 由 closed 改 partial）。"
    "三項硬證全部現算：①01–07 執行期 109 條 check 其中 54 條係無條件字面 True（AST 現算）⟹ "
    "R5a 13/13、R5b 22/22、R5c 16/16、R5d 17/17 不可作閉合證據（同 O86 34/34 病徵）；"
    "②R2 三點頂點 g·W·φ 之單圈自能係 p-無關 tadpole，出唔到 ∝ω_n，ω_n 只能由頂點係數帶入；"
    "③前提之源 O36 之 ∫|φ_n|²φ_n 理由式實算不成立（偶 n 恰 0、奇 n 與 n 成反比），"
    "且 g_n∝A_n 檢查係兩條同表達式互比。數值層零漂移：14 項逐項命中文檔值。"
    "新增權威閘 scripts/08（29/29 全實算）＋09（記錄層）；四件套補齊 README＋final_result，"
    "根 01_problem_record 建為正典並加推導時序索引。殘留 RA1–RA4、RB1–RB4 見 final_result。"
)

NOTE_207 = (
    "回覆你 2026-11-04 handoff（g_n=κω_n 量綱）：可答，且答案係「κ 唔係自由參數」。"
    "08 S2b 以 pole 條件精確解：要求 ΔE_n=−g_n²/ω_n 等於 −M₀ω_n，則 c²=M₀，c=±√M₀ 唯一（正根由 κ>0 選定）。"
    "故 κ=√M₀ 之量綱 M^{1/2} 係結構必然，唔需要新 Λ；無量綱形式唯一 y_n≡g_n/√M₀=ω_n∈(0,2]，M₀ 相消。"
    "你提到 O86 之 y_n=ω_n 除以 6240.066：該常數係外部標度，本 O 版本係「除以 √M₀」，兩者同構但歸一化不同，"
    "跨記錄引用前必核歸一化。餘項：φ_n–e 無量綱耦合之 NA64 ε_S 對比需 e-sector 味混合，屬你方範圍（O82 不再外推）。"
)

NOTE_87 = (
    "回執你 2026-12-17 handoff（06_closure.py:119 字典 O87 應為 🟢 已閉合，判詞張量積維度）：已執行。"
    "同時按 register 現行 state 重寫整張缺口表（不止 O87）：O81→open、O76→open、O83→partial、"
    "O84→closed、O85→closed、O86→partial、O87→closed。137/140/215 行敘述同步改為「仍需 4 條」。"
    "另：本 O 同輪發現自身 01–07 共 54 條無條件字面 True，判詞已由 closed 收窄為 partial，與你嘅 handoff 無衝突。"
)

NOTE_36 = (
    "反證（非要求動作，供你下一輪重驗參考）：本 O 收尾時精確重算你 scripts/02_wfield_coupling.py 之結構理由式，"
    "結果不利：①∫₀^L sin³(nπx/L)dx = 0（n 偶）或 352 除以 3nπ（n 奇），唔係 ∝ sin(nπ/88)，"
    "故「Q_n ∝ ∫|φ_n|²φ_n ∝ 峰值振幅」不成立；②同支 [1] 節之「g_n ∝ A_n」檢查係 g_n 與 A_n 兩條同表達式互比，零檢驗內容。"
    "③本 O 另做局部頂點目錄（88-ring 精確）：W·|φ|² 給模式無關、W·|∂φ|² 給 ω²、W·(φ∂φ) 給 ω 恰等；"
    "即目標譜可由一導數頂點實現，但唔可由你現行理由式實現。建議你方以三頂點目錄重寫該節，並考慮 W(φ∂φ) 之合法性。"
)


def main():
    st = state_of(PID)
    print("O82 state =", st)
    if st in ("closed", "falsified", "negative"):
        run("reopen", "--pid", PID)
    # progress 只在未 partial 時做
    if state_of(PID) != "partial":
        run("progress", "--pid", PID, "--verdict", "partial", "--ref", REF_FR, "--note", NOTE_PARTIAL)
    else:
        print("already partial -> skip progress")
    # handoffs：已存在同 target 同輪事件即略
    have = set()
    for ln in open(REGJ, encoding="utf-8"):
        d = json.loads(ln)
        if d.get("pid") == PID and d.get("kind") == "handed_off" and d.get("ts", "").startswith("2026-12-19"):
            have.add(d.get("target_pid"))
    for tgt, note in (("O207", NOTE_207), ("O87", NOTE_87), ("O36", NOTE_36)):
        if tgt in have:
            print(f"handoff -> {tgt} already exists, skip")
            continue
        run("handoff", "--pid", PID, "--target-pid", tgt, "--ref", REF_AUD, "--note", note)
    if not any(d.get("pid") == PID and d.get("kind") == "note" and d.get("ts", "").startswith("2026-12-19")
               for d in map(json.loads, open(REGJ, encoding="utf-8"))):
        run("note", "--pid", PID, "--ref", REF_AUD,
            "--note", "收尾審計存證 2026-12-19：權威閘 08（29/29 全實算）＋09（記錄層）；"
                      "四件套補齊；缺口表按 register 重寫；入站 2 條 handoff 已回執（O207／O87）；"
                      "另向 O36 發反證一條。詳 docs/05_closeout_audit_20261219.md。")
    print("\n== 完成後 status ==")
    run("status", "--pid", PID)


if __name__ == "__main__":
    main()
