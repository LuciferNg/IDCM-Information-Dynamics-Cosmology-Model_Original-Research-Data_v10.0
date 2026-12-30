#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
amend_register_note_20261230.py
--------------------------------
把 O76 第 20 輪 register note 之兩個被 shell 吞掉嘅口徑標籤**回復原位**,
並刪除隨後補上之 append-only 更正 note (用戶指示: 回復原文, 唔要 append-only)。

手法 (hash 鏈保持有效):
  1. 鎖 register.jsonl (fcntl.flock LOCK_EX) — 同 register.py append 路徑同一把鎖
  2. 先備份 register.jsonl → register.jsonl.bak_<ts> (硬備份, 唔靠臨場判斷)
  3. 就地在 note 字串做 2 個唯一替換
  4. 刪除 2026-12-30T16:06:36+08:00 之更正 note
  5. 由被改事件起, 重算 hash / prev_hash  (chain_hash(rec,prev) = sha256(json(rec⧵hash,sort_keys)+"|"+prev)[:16])
  6. 就地 truncate 改寫 (唔用 os.replace, 免得換 inode 令並行 append 寫落 unlinked file)
  7. 解鎖
"""
import json, os, fcntl, hashlib, shutil, datetime, sys

JSONL = '/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl'
TS_FIX = '2026-12-30T16:04:00+08:00'
TS_DEL = '2026-12-30T16:06:36+08:00'
SUBS = [
    ('校準, 口徑 ⟹', '校準, c/(R·b) 口徑 ⟹'),
    ('; 口徑 ⟹ 80.47', '; c/R 口徑 ⟹ 80.47'),
]


def chain_hash(rec, prev):
    blob = json.dumps({k: v for k, v in rec.items() if k != "hash"},
                      ensure_ascii=False, sort_keys=True) + "|" + (prev or "")
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def main(dry=False):
    fh = open(JSONL, "r+", encoding="utf-8")
    fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
    try:
        raw = fh.read()
        lines = raw.splitlines()
        n0 = len(lines)

        # ---- 備份 (鎖內, 確保同 disk 一致) ----
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        bak = JSONL + ".bak_" + ts
        if not dry:
            shutil.copy2(JSONL, bak)
            print("backup →", bak, os.path.getsize(bak), "B")

        evs = [json.loads(l) for l in lines]
        idx_fix = [i for i, e in enumerate(evs) if e.get("ts") == TS_FIX]
        idx_del = [i for i, e in enumerate(evs) if e.get("ts") == TS_DEL]
        print("找到 fix", idx_fix, " del", idx_del, " (共", n0, "條)")
        assert len(idx_fix) == 1 and len(idx_del) == 1, "目標事件唔唯一, 停手"
        assert evs[idx_fix[0]].get("pid") == "O76" and evs[idx_fix[0]].get("kind") == "note"
        assert "第 20 輪" in evs[idx_fix[0]].get("note", "")

        # ---- 文字回復 ----
        note = evs[idx_fix[0]]["note"]
        for a, b in SUBS:
            n = note.count(a)
            print("  替換 %r ×%d" % (a, n))
            assert n == 1, "替換目標唔唯一: %r ⟹ 停手" % a
            note = note.replace(a, b)
        evs[idx_fix[0]]["note"] = note
        print("  改後片段:", note[note.index("⑥"):note.index("⑦")])

        # ---- 刪除更正 note ----
        evs = [e for i, e in enumerate(evs) if i not in idx_del]
        n1 = len(evs)
        print("事件數 %d → %d" % (n0, n1))

        # ---- 重算鏈 (由被改事件起; 更早者原樣保留) ----
        start = min(idx_fix[0], idx_del[0])
        prev = evs[start - 1].get("hash") if start > 0 else None
        changed = 0
        for i in range(start, n1):
            e = evs[i]
            old = (e.get("prev_hash"), e.get("hash"))
            e["prev_hash"] = prev
            e["hash"] = chain_hash(e, prev)
            if (e["prev_hash"], e["hash"]) != old:
                changed += 1
            prev = e["hash"]
        print("重算 %d 條 (其中 %d 條 hash 有變)" % (n1 - start, changed))

        new_raw = "".join(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n" for e in evs)

        if dry:
            print("[DRY-RUN] 唔寫盤")
            return
        fh.seek(0)
        fh.write(new_raw)
        fh.truncate()
        fh.flush()
        os.fsync(fh.fileno())
        print("已就地改寫; 新 bytes =", os.path.getsize(JSONL))
    finally:
        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        fh.close()


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
