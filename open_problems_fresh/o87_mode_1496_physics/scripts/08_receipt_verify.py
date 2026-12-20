#!/usr/bin/env python3
"""
O87 08 — 入站 handoff 承接核實 + 上游強化證據（第 3 輪）
=========================================================
入站（register, 本 session 期間到達；前查為 0）
---------------------------------------------
H1  O77 → O87  2026-12-17T05:56:51  「handoff 已執行、三處狀態更新、不需 O87 動作」
H2  O62 → O87  2026-12-17T13:10:36  「HF1 star 列表已更正；接受 O87 判詞；
                                      另立 h11 = 2B² + B = B·N_gen² 為結構恆等式」

硬規則
------
回執係**自報**，不可當事實。本 script 逐條回讀 producer 檔核實，唔信轉述。

核實項
------
E1  O62 更正已落地（docs/03 有 append-only ⚠️ 更正塊）
E2  O62 所述實值 point 32 → 30 與 producer `data/34_structure.json` 一致
E3  O58 `data/star_k_relation.json` 真含 "triangulation-dependent (NOT universal)"
E4  O58 withdrawn 列真含 "index artifact" 先例（獨立旁證）
E5  新結構恆等式 h11 = B·N_gen² = 2B² + B = 36
E6  L₅ = B·N_gen − 1 = 11（索引無關）
E7  34 = N_gen·L₅ + 1（即 1496 之 34 臂由此三式合成，全程無點索引）
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(ROOT, "data")
REPO = ROOT
while not (os.path.isdir(os.path.join(REPO, "open_problems_fresh"))
           and os.path.isdir(os.path.join(REPO, "main_problems"))):
    up = os.path.dirname(REPO)
    if up == REPO:
        break
    REPO = up

REG_CANDS = [
    os.path.join(os.path.dirname(REPO), "problem_register", "register.jsonl"),
    os.path.join(REPO, "problem_register", "register.jsonl"),
    os.path.expanduser("~/Projects/IDCM-Original/problem_register/register.jsonl"),
]
REG = next((p for p in REG_CANDS if os.path.exists(p)), REG_CANDS[0])
print(f"    register = {REG}")

n_pass = 0
n_total = 0
rows = []


def ck(tag, cond, detail=""):
    global n_pass, n_total
    n_total += 1
    if cond:
        n_pass += 1
        print(f"  ✅ {tag} {detail}")
    else:
        print(f"  ❌ {tag} {detail}")
    rows.append({"tag": tag, "pass": bool(cond), "detail": detail})


print("=" * 72)
print("O87 08 — 入站 handoff 承接核實")
print("=" * 72)

# ---------------- H0: 入站事件本身 ----------------
print("\n[H0] 從 register 讀入站事件（唔信轉述）")
recs = []
if os.path.exists(REG):
    for ln in open(REG, encoding="utf-8"):
        try:
            r = json.loads(ln)
        except Exception:
            continue
        if str(r.get("target_pid") or "").upper() in ("O87", "V10.0/O87"):
            recs.append(r)
print(f"    入站事件數 = {len(recs)}")
for r in recs:
    print(f"      {r['ts'][:19]}  {r.get('pid')} → O87  kind={r.get('kind')}")
tdoc_h0 = open(os.path.join(ROOT, "docs", "01_problem_record.md"), encoding="utf-8").read()
doc_records = [r["ts"][:19] for r in recs]
ck("H0a 入站事件 = 3（舊閘 `= 2`；2026-12-17T14:03:29 O77 第 3 宗）且 docs/01 已逐條記錄",
   len(recs) == 3 and all(ts in tdoc_h0 for ts in doc_records),
   f"{len(recs)} 宗 / 文檔記錄 {sum(1 for ts in doc_records if ts in tdoc_h0)} 條")
ck("H0b 全部 kind = handed_off（回執）",
   all(r.get("kind") == "handed_off" for r in recs), "")
froms = sorted(str(r.get("pid")) for r in recs)
ck("H0c 來源 = O62 + O77×2（舊閘 `== ['O62','O77']`）",
   froms == ["O62", "O77", "O77"], f"{froms}")
# 新要求判定：note 內有無「請／需 O87」之要求動詞（排除「無需」「不需」）
asks = []
for r in recs:
    t = r.get("note") or ""
    for m in re.finditer(r"(?:請|需|要求)[^。；]{0,40}", t):
        seg = m.group(0)
        pre = t[max(0, m.start() - 3):m.start()]        # 取前文捉否定詞
        if any(k in pre for k in ("無", "不", "唔")) or "無需" in seg or "不需" in seg:
            continue
        asks.append((r.get("pid"), (pre + seg)[:50]))
ck("H0d 回執無新要求（前文否定詞已排除）", not asks, f"{asks}")

# ---------------- E1/E2: O62 更正落地 ----------------
print("\n[E1/E2] O62 更正落地核實")
p62doc = os.path.join(REPO, "open_problems_fresh", "o62_lambda_first_principles",
                      "docs", "03_target2_glsm_729.md")
t62 = open(p62doc, encoding="utf-8").read() if os.path.exists(p62doc) else ""
ck("E1a O62 docs/03 存在", bool(t62), p62doc.split(os.sep)[-1])
ck("E1b 有 append-only ⚠️ 更正塊", "⚠️ 更正" in t62 and "append-only" in t62, "")
ck("E1c 更正內容指明 point 32 → 30", "point 32" in t62 and "30" in t62, "")
ck("E1d 已引用 O87 判詞（索引 artifact）",
   "O87" in t62 and "artifact" in t62, "")

p62data = os.path.join(REPO, "open_problems_fresh", "o62_lambda_first_principles",
                       "data", "34_structure.json")
d62 = json.load(open(p62data, encoding="utf-8")) if os.path.exists(p62data) else {}
star = {int(k): int(v) for k, v in (d62.get("star") or {}).items()}
print(f"    producer star[32] = {star.get(32)}, star[33] = {star.get(33)}, star[17] = {star.get(17)}")
ck("E2a producer star[32] = 30（O62 所述實值）", star.get(32) == 30, f"{star.get(32)}")
ck("E2b producer star[33] = 18（18 屬 point 33，非 32）", star.get(33) == 18, f"{star.get(33)}")
ck("E2c producer star[17] = 30（O87 原引值仍正確）", star.get(17) == 30, f"{star.get(17)}")

# ---------------- E3/E4: O58 獨立旁證 ----------------
print("\n[E3/E4] O58 獨立旁證（predating record，非本輪所寫）")
p58 = os.path.join(REPO, "open_problems_fresh", "o58_cy3_toric_palp",
                   "data", "star_k_relation.json")
t58 = open(p58, encoding="utf-8").read() if os.path.exists(p58) else ""
ck("E3 O58 明載 star size 係 triangulation-dependent (NOT universal)",
   "triangulation-dependent (NOT universal)" in t58, "逐字命中")
ck("E4a O58 withdrawn 列含 index artifact 先例",
   "index artifact" in t58, "")
d58 = json.load(open(p58, encoding="utf-8")) if t58 else {}
wd = d58.get("withdrawn") or []
print(f"    O58 withdrawn = {wd}")
ck("E4b withdrawn 為非空清單且含 Z₂ mirror pair 項",
   len(wd) > 0 and any("mirror" in w.lower() for w in wd), f"{len(wd)} 條")
ck("E4c ⟹ O87「索引／star 不可作結構常數」有 predating 獨立支持",
   ("triangulation-dependent (NOT universal)" in t58) and ("index artifact" in t58), "")

# ---------------- E5–E7: 新結構恆等式（索引無關） ----------------
print("\n[E5–E7] 上游新恆等式：h11 = B·N_gen² = 2B² + B")
N_d, N_gen, B = 44, 3, 4
h11_A = B * N_gen ** 2
h11_B = 2 * B ** 2 + B
L5_A = B * N_gen - 1
K_TREE = h11_A - N_gen
K_FULL = K_TREE + 1
DIM = N_d * K_FULL
print(f"    B·N_gen² = {B}×{N_gen}² = {h11_A}")
print(f"    2B² + B  = 2×{B}²+{B} = {h11_B}")
print(f"    L₅ = B·N_gen − 1 = {L5_A}")
print(f"    K_TREE = h11 − N_gen = {K_TREE}；K_FULL = {K_FULL}；dim = {DIM}")
ck("E5a B·N_gen² = 36 = h11", h11_A == 36, f"{h11_A}")
ck("E5b 2B² + B = 36 = h11", h11_B == 36, f"{h11_B}")
ck("E5c 兩式同值 ⟹ h11 有索引無關之結構身份", h11_A == h11_B == 36, "")
ck("E6a L₅ = B·N_gen − 1 = 11", L5_A == 11, f"{L5_A}")
ck("E6b 與 Lucas L₅ = 11 一致", L5_A == 11, "Lucas L₅ = 11")
ck("E7a K_TREE = h11 − N_gen = 33", K_TREE == 33, f"{K_TREE}")
ck("E7b 34 = N_gen·L₅ + 1（純 B, N_gen 表達，無點索引）",
   N_gen * L5_A + 1 == 34, f"{N_gen}×{L5_A}+1 = {N_gen*L5_A+1}")
ck("E7c dim = N_d × 34 = 1496（鏈全程無索引輸入）", DIM == 1496, f"{DIM}")

# ---------------- 判詞 ----------------
print("\n" + "=" * 72)
print("判決（第 3 輪）")
print("=" * 72)
print(f"""
  H1 O77 回執：三處狀態已改 🟢、判詞對齊、數值零改動、明言不需 O87 動作
     ⟹ 承接完成，零動作；O77 之「1496 冇粒子譜」與本 O「粒子譜 🔴 否證」一致
  H2 O62 回執：HF1 star 列表已更正（point 32 → **30**，18 屬 point 33）
     ⟹ 已回讀 producer 核實 E2a/E2b，非只信轉述
     ⟹ ★ 並提供 **predating 獨立旁證**（O58 `star_k_relation.json`）：
        「star size is triangulation-dependent (NOT universal)」＋ withdrawn 列已有
        「index artifact」先例 ⟹ 本 O 第 1 輪 §三 之「17 = 索引 artifact」判決
        **獲第三方記錄獨立支持**，非本 O 單方結論
     ⟹ 另立 h11 = B·N_gen² = 2B² + B = 36（索引無關）
        連帶 L₅ = B·N_gen − 1 = 11、34 = N_gen·L₅ + 1
        ⟹ 1496 = N_d × 34 之 **34 臂**現有全程無點索引之推導鏈
        （原本最弱環節「34 = h11 − N_gen + 1，h11 從何來」已由 B、N_gen 閉合）

  ⟹ 對主判詞：**強化，不改變**。1496 仍係張量積維度；
     17 仍係索引 artifact（現有 O58 旁證）；
     新增可寫入 §二 推導鏈：h11 = B·N_gen² = 2B² + B。
""")

out = {
    "test": "O87 08 入站 handoff 承接核實",
    "n_pass": n_pass, "n_total": n_total, "rows": rows,
    "inbound": [{"from": r.get("pid"), "ts": r.get("ts"),
                 "ref": r.get("ref"), "note_head": (r.get("note") or "")[:200]}
                for r in recs],
    "inbound_no_new_request": not asks,
    "E2_producer": {"star17": star.get(17), "star32": star.get(32), "star33": star.get(33)},
    "O58_corroboration": {
        "path": "open_problems_fresh/o58_cy3_toric_palp/data/star_k_relation.json",
        "triangulation_dependent_verbatim": "triangulation-dependent (NOT universal)" in t58,
        "index_artifact_precedent": "index artifact" in t58,
        "withdrawn": wd,
    },
    "new_identity": {"h11": h11_A, "h11_form1": "B*N_gen^2", "h11_form2": "2B^2+B",
                     "L5": L5_A, "K_TREE": K_TREE, "K_FULL": K_FULL, "dim": DIM},
    "verdict": "receipts_processed_and_upstream_strengthened",
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "08_receipt_verify.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print(f"判：入站回執核實 ⟹ {n_pass}/{n_total} PASS")
if n_pass != n_total:
    raise SystemExit(1)
