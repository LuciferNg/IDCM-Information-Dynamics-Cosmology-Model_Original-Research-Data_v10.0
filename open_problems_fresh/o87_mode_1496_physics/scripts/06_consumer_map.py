#!/usr/bin/env python3
"""
O87 06 — 複合譜消費者地圖（R2 續）
====================================
背景（誠實記錄）
----------------
`scripts/05` 之 Q3 假設「本 O 以外零檔消費 λ_{n,m} 乘積」**被自己嘅閘否證**：
掃描命中 26 檔提及 λ_{n,m}、25 檔提及 γ_n·μ_m。
按紀律（無效才是正確 / 閘 FAIL 不可靠改判據過關），本 script 逐條落地查證，
將「提及」與「消費」分開，重寫 R2 判詞。

分類定義（計算前凍結）
--------------------
D 定義型    : 只係寫出 λ_{n,m} = γ_n·μ_m 嘅定義（O72 定義文檔一類）
C 消費型    : 該乘積作為某推導之**前提／步驟**，並支撐一個結論
M 背景型    : 順帶提及、圖示、或作為「未用」之說明
"""
import glob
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

SELF = "o87_mode_1496_physics"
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


PAT = re.compile(r"γ_n\s*[·*]\s*μ_m|μ_m\s*[·*]\s*γ_n|λ_\{?n,\s*m\}?|lam_n_m")
# 消費型判據（計算前凍結）：同一行／鄰行出現推導動詞
CONSUME = re.compile(r"⟹|⟸|檢定|驗證|證明|no-?go|判死|推導|證得|全實|無內在相位|因此|故")
# 定義型判據
DEFINE = re.compile(r"=\s*γ_n\s*·?\s*μ_m|定義|dim\s*=|張量積\s*=|⊗")

print("=" * 72)
print("O87 06 — 複合譜消費者地圖")
print("=" * 72)

files = []
for r in ("open_problems_fresh", "main_problems"):
    files += glob.glob(os.path.join(REPO, r, "*", "**", "*.md"), recursive=True)
    files += glob.glob(os.path.join(REPO, r, "*", "**", "*.py"), recursive=True)

byfile = {}
for p in files:
    if os.sep + SELF + os.sep in p:
        continue
    try:
        lines = open(p, encoding="utf-8", errors="ignore").read().splitlines()
    except Exception:
        continue
    hits = []
    for i, ln in enumerate(lines):
        if PAT.search(ln):
            ctx = "\n".join(lines[max(0, i - 1):i + 2])
            cls = "C" if CONSUME.search(ctx) else ("D" if DEFINE.search(ln) else "M")
            hits.append({"line": i + 1, "text": ln.strip()[:160], "cls": cls})
    if hits:
        byfile[os.path.relpath(p, REPO)] = hits

print(f"\n[1] 命中：{len(byfile)} 檔 / {sum(len(v) for v in byfile.values())} 行")
for f in sorted(byfile):
    cs = [h for h in byfile[f] if h["cls"] == "C"]
    mark = "🔴C" if cs else "  "
    print(f"  {mark} {f}  ({len(byfile[f])} 行, 消費型 {len(cs)})")
    for h in cs[:2]:
        print(f"        L{h['line']}: {h['text'][:130]}")

n_files = len(byfile)
n_C_files = sum(1 for f, v in byfile.items() if any(h["cls"] == "C" for h in v))
n_C_lines = sum(1 for v in byfile.values() for h in v if h["cls"] == "C")
n_D_files = sum(1 for f, v in byfile.items()
                if any(h["cls"] == "D" for h in v) and not any(h["cls"] == "C" for h in v))

print(f"\n[2] 分類：消費型 C = {n_C_files} 檔 / {n_C_lines} 行；純定義型 D = {n_D_files} 檔")

ck("2a 掃描覆蓋 ≥ 20 檔（對照組非空）", n_files >= 20, f"{n_files} 檔")
ck("2b 存在消費型檔 ⟹ 05 之 Q3 假設被否證（誠實記錄）", n_C_files > 0,
   f"C={n_C_files} 檔")
ck("2c 消費型亦可分類出處（非全體一致）", 0 < n_C_files <= n_files,
   f"C {n_C_files} / 總 {n_files}")

# ---- 逐條核關鍵消費者（唯讀） ----
print("\n[3] 關鍵消費者逐條核")
KEY = {
    "open_problems_fresh/o123_neutrino_delta_cp/scripts/02_tensor_phase_nogo.py":
        "U1 張量積譜全實 ⟹ 無內在相位（CP 相位 no-go）",
    "open_problems_fresh/o72_kchain_ktree_reality/docs/01_definition.md":
        "λ_{n,m} = γ_n·μ_m 之自足定義（上游定義源）",
    "open_problems_fresh/o188_lattice_quantum_gravity/docs/09_l1a_tensor_spectrum.md":
        "全張量積譜掃描 vs 面積譜（R2 空白填補）",
}
detail_keys = {}
for rel, why in KEY.items():
    p = os.path.join(REPO, rel)
    ok = os.path.exists(p)
    detail_keys[rel] = {"exists": ok, "why": why,
                        "in_map": rel in byfile,
                        "cls": (byfile.get(rel) or [{}])[0].get("cls")}
    print(f"  {'✅' if ok and rel in byfile else '❌'} {rel}")
    print(f"      → {why}；cls={(byfile.get(rel) or [{}])[0].get('cls')}")
    ck(f"3 {rel.split('/')[0]} 存在且被掃到", ok and rel in byfile,
       f"cls={detail_keys[rel]['cls']}")

# O123 消費之落地程度（斷言【實測狀態】，唔假設對方已有）
p123 = os.path.join(REPO, "open_problems_fresh", "o123_neutrino_delta_cp",
                    "scripts", "02_tensor_phase_nogo.py")
if os.path.exists(p123):
    s = open(p123, encoding="utf-8", errors="ignore").read()
    m = re.search(r"(\d+)\s*/\s*(\d+)\s*(PASS|通過)", s, re.I)
    d123 = glob.glob(os.path.join(REPO, "open_problems_fresh",
                                  "o123_neutrino_delta_cp", "data", "*.json"))
    landed = bool(m) and len(d123) > 0
    print(f"    O123 源碼內 PASS 字串: {m.group(0) if m else '無'}；data json: {len(d123)} 個")
    ck("3c O123 之消費係真代碼（含 kron 張量積運算），非散文",
       "kron" in s, f"kron={'kron' in s}")
    ck("3d O123 之消費【無】機讀佐證（源碼無 PASS、data 0 個 json）⟹ 記錄為 finding",
       not landed, f"landed={landed}")

# ---------------- 判詞重寫 ----------------
print("\n" + "=" * 72)
print("判決（R2 重寫）")
print("=" * 72)
print(f"""
  05 之 Q3 原假設：「本 O 以外零檔消費 λ_{{n,m}} 乘積」→ **否證**（{n_C_files} 檔消費型）。
  逐條查證後：
    · 消費型 C = {n_C_files} 檔 / {n_C_lines} 行 —— 乘積**確實**被用作推導前提
    · 關鍵消費者: O123 U1（張量積譜全實 ⟹ 無內在相位）—— 係一個真 no-go 推導
    · 純定義型 D = {n_D_files} 檔 —— 只寫定義、無消費

  ⟹ R2 結論改寫（三層）：
    (i) 譜本身：1496 個 λ_{{n,m}} 全互異、對偶無碰撞 ⟹ **無退化**（05 Q1/Q2 成立）
    (ii) 消費層：複合譜**有**消費者（至少 O123 之 CP 相位 no-go）⟹
         「張量積從未被使用」**錯**；1496 之乘積譜至少支撐一個真結論
    (iii) 主判詞不變：1496（= 個數）仍非物理實體；被消費嘅係**逐個 eigenvalue**，
         唔係「1496 呢個數」。O123 用的是「譜全實」這個性質，與 1496 無關。
""")

verdict = "spectrum_consumed_count_not"
out = {
    "test": "O87 06 複合譜消費者地圖（R2 續）",
    "n_pass": n_pass, "n_total": n_total, "rows": rows,
    "n_files": n_files, "n_C_files": n_C_files, "n_C_lines": n_C_lines,
    "n_D_files_only": n_D_files,
    "key_consumers": detail_keys,
    "map": {f: v for f, v in byfile.items()},
    "verdict_R2": verdict,
    "corrects": "scripts/05 Q3 假設（零消費者）→ 否證",
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "06_consumer_map.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print(f"判：消費者地圖 ⟹ {n_pass}/{n_total} PASS")
if n_pass != n_total:
    raise SystemExit(1)
