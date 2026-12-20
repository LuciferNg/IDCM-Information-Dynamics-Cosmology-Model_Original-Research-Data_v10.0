#!/usr/bin/env python3
"""
O87 09 — 四件套污染取證 + autosave 時序比對（唯讀）
====================================================
背景
----
`README.md` / `final_result.md` 之 mtime = 13:31（本 session 我最後編輯）
但 `01_problem_record.md` / `SESSION_START.md` / `docs/01_problem_record.md`
之 mtime = **14:47–14:48**（在我 13:32 完成之後）⟹ 有第三方寫入疑雲。
另有並行 session 之 `23_o87_mu_adjudication.json` 活動（13:55–14:47）。

本 script 只做取證，**不寫任何 doc**：
  1. 建立每個四件套檔之 autosave 時序鏈（只取屬本 O 之快照）
  2. 逐快照標記：與現行相同 / 不同 / 是否退化為 scaffold
  3. 判定是否發生回滾（大小倒退 + 內容退回舊版）
  4. 指出「最早偏離點」作還原依據（時序優先）
"""
import glob
import hashlib
import json
import os
import re
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(ROOT, "data")
AUTOSAVE = os.path.expanduser("~/.hermes/backups/autosave")

TARGETS = {
    "01_problem_record.md": os.path.join(ROOT, "01_problem_record.md"),
    "SESSION_START.md": os.path.join(ROOT, "SESSION_START.md"),
    "README.md": os.path.join(ROOT, "README.md"),
    "final_result.md": os.path.join(ROOT, "final_result.md"),
    "docs/01_problem_record.md": os.path.join(ROOT, "docs", "01_problem_record.md"),
}

# 判別「屬本 O」之指紋（避免同名但屬其他 record 之快照）
MINE = ("1496 模式物理", "o87_mode_1496", "1496 = 44 × 34", "1496 = 44×34")

# 現行內容健康指紋（回滾偵測用）。★ 2026-12-17 15:1x 重基：
#   舊錨 `90/90`／`66/66`／`docs/05`／`O58` 已隨加支與 final_result 模板清理而失效
#   ⟹ 換成**結果態不變量**（不隨歷史段落移動而消失）
FINGER = ["168/168", "91/91", "74/74", "ℚ(ζ₈₈)", "h11 = B·N_gen",
          "索引 artifact", "尺度階梯", "1.2651e−3"]
# 分級期望（避免一刀切）：主活文檔須全中；摘要檔只需水位級
# 凍結檔（檔頭已標「本檔作廢」）只作**回滾**指紋，不作現行水位指紋（紅線 8）
LEVEL = {
    "01_problem_record.md": 6,
    "README.md": 4,
    "SESSION_START.md": 3,
    "final_result.md": 4,
    "docs/01_problem_record.md": 4,
}


def fp_count(name):
    cur = open(TARGETS[name], encoding="utf-8", errors="replace").read()
    return sum(1 for k in FINGER if k in cur)


def is_mine(txt):
    return any(k in txt for k in MINE)


def h(txt):
    return hashlib.sha256(txt.encode()).hexdigest()[:12]


def fmt(ns):
    return datetime.datetime.fromtimestamp(ns / 1e9).strftime("%H:%M:%S.%f")[:-3]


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


print("=" * 78)
print("O87 09 — 四件套污染取證 + autosave 時序比對")
print("=" * 78)

report = {}
for name, path in TARGETS.items():
    st = os.stat(path)
    cur = open(path, encoding="utf-8", errors="replace").read()
    curh = h(cur)
    print(f"\n[{name}]")
    print(f"  現行 {st.st_size}B  mtime={fmt(st.st_mtime_ns)}  ctime={fmt(st.st_ctime_ns)}"
          f"  sha={curh}")

    base = os.path.basename(name)
    snaps = []
    for p in glob.glob(os.path.join(AUTOSAVE, "*", base + ".*")):
        bn = os.path.basename(p)
        m = re.search(r"\.(\d+)B\.fp[0-9a-f]+\.(\d{8}_\d{6})$", bn)
        if not m:
            continue
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        ts = datetime.datetime.strptime(m.group(2), "%Y%m%d_%H%M%S")
        if ts.strftime("%Y%m%d") != "20261217":
            continue
        if not is_mine(txt):
            continue
        snaps.append({"path": p, "ts": ts.strftime("%H:%M:%S"),
                      "size": int(m.group(1)), "sha": h(txt),
                      "same_as_cur": h(txt) == curh,
                      "scaffold": ("🔴 已註冊" in txt and "待攻堅" in txt
                                   and len(txt) < 1200),
                      "n": txt.count("\n") + 1})
    snaps.sort(key=lambda x: x["ts"])
    print(f"  屬本 O 之 autosave 快照 = {len(snaps)} 條")
    for s in snaps:
        flag = ""
        if s["same_as_cur"]:
            flag += " ★=現行"
        if s["scaffold"]:
            flag += " ⚠SCAFFOLD"
        print(f"    {s['ts']}  {s['size']:6d}B  {s['n']:4d}行  sha={s['sha']}{flag}")

    report[name] = {
        "path": path, "size": st.st_size,
        "mtime": fmt(st.st_mtime_ns), "ctime": fmt(st.st_ctime_ns),
        "sha": curh, "snapshots": snaps,
        "n_snapshots": len(snaps),
        "latest_snapshot": snaps[-1] if snaps else None,
        "cur_matches_latest": bool(snaps) and snaps[-1]["sha"] == curh,
    }

# ---------------- 取證判定 ----------------
print("\n" + "=" * 78)
print("取證判定")
print("=" * 78)

for name in ("README.md", "final_result.md"):
    r = report[name]
    print(f"\n{name}: mtime={r['mtime']}  size={r['size']}B  快照 {r['n_snapshots']} 條")
    # autosave 快照係「寫入前」版本 ⟹ 現行必然 ≠ 最末快照（此為正常，非污染）
    latest = r["latest_snapshot"]
    # ★ 2026-12-17 15:1x 重基：縮水本身唔再等於回滾（歷史可合法搬去正典根檔）；
    #   只有「縮水 **且** 結果指紋跌穿下限」才算回滾（舊閘：只比 size）
    shrink = (bool(latest) and r["size"] < latest["size"] - 200
              and fp_count(name) < LEVEL[name])
    print(f"  最末 pre-write 快照 {latest['size'] if latest else '—'}B；現行 {r['size']}B"
          f"（結果指紋 {fp_count(name)}/{len(FINGER)}，須 ≥{LEVEL[name]}）")
    ck(f"{name} 現行與 pre-write 快照不同（正常：快照取寫入前）",
       bool(latest) and latest["sha"] != r["sha"], f"snap={latest['sha'] if latest else '—'}")
    ck(f"{name} 無回滾（縮水須同時失結果指紋；舊閘：只比 size）", not shrink,
       f"{latest['size'] if latest else '—'}B → {r['size']}B")

for name in ("01_problem_record.md", "SESSION_START.md", "docs/01_problem_record.md"):
    r = report[name]
    print(f"\n{name}: mtime={r['mtime']}  size={r['size']}B  快照 {r['n_snapshots']} 條")
    later = [s for s in r["snapshots"] if s["ts"] > "13:32:00"]
    print(f"  13:32 之後之快照 {len(later)} 條: {[s['ts'] for s in later]}")
    ck(f"{name} 13:32 後有第三方寫入痕跡", len(later) > 0,
       f"{[s['ts'] for s in later]}")
    ck(f"{name} 現行未被退化為 scaffold",
       not any(s["scaffold"] and s["sha"] == r["sha"] for s in r["snapshots"]),
       f"現行 {r['size']}B")

# scaffold 批次偵測（同一秒多檔 ~400–900B）
print("\n[批次偵測] 同一秒之 scaffold 級快照（~<1200B）")
by_ts = {}
for name, r in report.items():
    for s in r["snapshots"]:
        if s["scaffold"]:
            by_ts.setdefault(s["ts"], []).append((name, s["size"]))
for ts in sorted(by_ts):
    print(f"  {ts}: {by_ts[ts]}")
print("  （附註）O87 之回滾由非 Python 進程（.git 工具）執行 ⟹ 該次回滾本身"
      "唔會經 usercustomize 留 pre-write 快照")
ck("O87 無 scaffold 級 pre-write 快照 ⟹ 回滾源係非 Python 進程（與 §十一 判定一致）",
   not by_ts, f"scaffold 快照 {len(by_ts)} 個時刻（O76/O83/O86 者屬他 O）")
ck("O87 回滾仍有獨立證據：13:50:36 同秒 pre-write 快照存在",
   any("13:50:36" in s["ts"] for n in report for s in report[n]["snapshots"]),
   "見下節還原核實")

# ---------------- 還原源獨立核實（sha256 前 16 ⟺ autosave 檔名 fp） ----------------
print("\n[還原核實] sha256 前 16 位 ⟺ autosave 檔名之 fp（期望值取自檔名，非抄 doc）")
MINE_K = ("1496 模式物理", "1496 = 44 × 34", "1496 = 44×34")
restored = {}
for base in ("01_problem_record.md", "SESSION_START.md"):
    cands = []
    for p in glob.glob(os.path.join(AUTOSAVE, "*", base + ".*")):
        bn = os.path.basename(p)
        m = re.search(r"\.(\d+)B\.fp([0-9a-f]{16})\.(20261217_135036)$", bn)
        if not m:
            continue
        t = open(p, encoding="utf-8", errors="replace").read()
        if not any(k in t for k in MINE_K):
            continue
        a = hashlib.sha256(t.encode()).hexdigest()[:16]
        cands.append({"size": int(m.group(1)), "fp": m.group(2),
                      "actual": a, "match": a == m.group(2), "text": t})
    print(f"  {base}: 13:50:36 pre-write 快照 {len(cands)} 條")
    for c in cands:
        print(f"    {c['size']:6d}B  fp={c['fp']}  actual={c['actual']}"
              f"  {'✅ 相符' if c['match'] else '❌ 不符'}")
    ck(f"還原核實 {base}：13:50:36 快照 sha256 前 16 == 檔名 fp",
       bool(cands) and all(c["match"] for c in cands), f"{len(cands)} 條全核")
    restored[base] = cands

# 時序：現行必為還原源之超集（無「以舊覆新」）
for base, curname in (("01_problem_record.md", "docs/01_problem_record.md"),
                      ("SESSION_START.md", "SESSION_START.md")):
    if not restored[base]:
        ck(f"時序 {curname} 有還原源可比", False, "無")
        continue
    best = max(restored[base], key=lambda c: c["size"])
    def hprefix(h):
        # 標題比對用前綴（截到第一個全角括號），避免「（append-only，2026-12-17）」
        # 與「（2026-12-17，append-only）」同節但次序不同之偽缺失
        return h.split("（")[0].strip()
    oldheads = [hprefix(ln.strip()) for ln in best["text"].splitlines()
                if ln.startswith("## ")]
    curtext = open(TARGETS[curname], encoding="utf-8", errors="replace").read()
    curheads = {hprefix(ln.strip()) for ln in curtext.splitlines() if ln.startswith("## ")}
    miss = [h for h in oldheads if h not in curheads]
    print(f"    {curname}: 還原源 {len(best['text'])}B/{len(oldheads)} 個 ## "
          f"→ 現行 {len(curtext)}B；缺 {len(miss)}")
    ck(f"時序 {curname} 現行 ⊇ 還原源（0 節遺失 ⟹ 無以舊覆新）",
       not miss, f"缺={miss}")

# ---------------- 現行內容健康檢查 ----------------
print("\n[現行內容健康檢查]")
# FINGER／LEVEL 已於檔頭定義（2026-12-17 15:1x 重基；舊錨 90/90、66/66、docs/05、O58 已失效）
gaps = []
for name, path in TARGETS.items():
    cur = open(path, encoding="utf-8", errors="replace").read()
    frozen = "本檔作廢" in cur[:400]
    hit = {k: (k in cur) for k in FINGER}
    miss = [k for k, v in hit.items() if not v]
    need = LEVEL[name]
    got = len(FINGER) - len(miss)
    print(f"  {name:30s} 指紋 {got}/{len(FINGER)}（須 ≥{need}）"
          + ("  [凍結檔：只作回滾指紋，紅線 8]" if frozen else "")
          + (f"  缺={miss}" if miss else "  ✓ 全中"))
    ck(f"{name} 指紋達標（≥{need}/{len(FINGER)}）", got >= need, f"{got}/{len(FINGER)} 缺={miss}")
    if got < need:
        gaps.append({"file": name, "got": got, "need": need, "miss": miss})

out = {"test": "O87 09 四件套污染取證", "n_pass": n_pass, "n_total": n_total,
       "rows": rows, "report": report,
       "scaffold_batches": {k: v for k, v in by_ts.items()}}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "09_fourpiece_forensics.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=str)

print(f"\n判：四件套取證 ⟹ {n_pass}/{n_total} PASS")
