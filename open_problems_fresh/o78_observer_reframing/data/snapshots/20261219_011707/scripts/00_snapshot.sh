#!/usr/bin/env bash
# O78 — 0 層：四件套自動快照 (in-record autosave)
# ================================================
# 目的: 2026-12-17 13:50:36 曾發生「四件套被外部回滾至 .git HEAD scaffold」事故，
#       而 ~/.hermes/backups/ 當時零個 o78 備份 ⟹ 無備份可還原，只能手工重建。
#       本支令每次跑鏈前**自動**留一個可 diff 嘅還原點，唔依賴 agent 記性。
#
# 產物: data/snapshots/<YYYYmmdd_HHMMSS>/{四件套 + docs/*.md + MANIFEST.txt}
# 保留: 最近 KEEP=10 個快照 (舊者自動刪)
#
# 用法: bash scripts/00_snapshot.sh [--quiet]
set -u
cd "$(dirname "$0")/.." || exit 1

KEEP=10
TS=$(date +%Y%m%d_%H%M%S)
DEST="data/snapshots/$TS"
QUIET="${1:-}"

mkdir -p "$DEST/docs" || exit 1

FILES="01_problem_record.md SESSION_START.md final_result.md README.md"
for f in $FILES; do
    [ -f "$f" ] && cp -p "$f" "$DEST/$f"
done
for f in docs/*.md; do
    [ -f "$f" ] && cp -p "$f" "$DEST/docs/"
done
# 腳本亦入快照 (2026-12-19 加): 審計輪曾改 04/07/99, 修正前版本只存於 E: 備份
mkdir -p "$DEST/scripts"
for f in scripts/*.py scripts/*.sh; do
    [ -f "$f" ] && cp -p "$f" "$DEST/scripts/"
done

{
    echo "# O78 四件套快照 $TS"
    echo "# 產生: scripts/00_snapshot.sh (run_chain.sh 自動呼叫)"
    echo "# 用途: 外部回滾/誤寫時之還原點 (diff 用)"
    echo "#"
    echo "# sha256                                                            bytes  path"
    for p in $DEST/01_problem_record.md $DEST/SESSION_START.md \
             $DEST/final_result.md $DEST/README.md $DEST/docs/*.md \
             $DEST/scripts/*.py $DEST/scripts/*.sh; do
        [ -f "$p" ] || continue
        rel="${p#$DEST/}"
        printf "%s  %7d  %s\n" "$(sha256sum "$p" | cut -c1-64)" "$(stat -c%s "$p")" "$rel"
    done
} > "$DEST/MANIFEST.txt"

# 只保留最近 KEEP 個
ls -1dt data/snapshots/*/ 2>/dev/null | tail -n +$((KEEP + 1)) | while read -r old; do
    rm -rf "$old"
done

n=$(ls -1 "$DEST" "$DEST/docs" 2>/dev/null | grep -c '\.md$')
if [ "$QUIET" != "--quiet" ]; then
    echo "  [SNAP] data/snapshots/$TS  ($n 份 md 已存證)"
    echo "         MANIFEST: $DEST/MANIFEST.txt"
    echo "         現存快照數: $(ls -1d data/snapshots/*/ 2>/dev/null | wc -l) (上限 $KEEP)"
fi
exit 0
