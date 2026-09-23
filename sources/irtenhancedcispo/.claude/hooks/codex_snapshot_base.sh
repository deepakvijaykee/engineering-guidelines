#!/usr/bin/env bash
# Snapshot the editable base so an aborted Codex execute run can be restored
# cleanly (the gitignored test trees can't be git-restored). Run this right
# before an execute launch; the pre-launch gate requires a FRESH stamp — i.e.
# no irt_grpo/scripts/misc-tests .py file newer than .git/codex_base_snapshot.stamp.
set -e
SNAP="${1:-/tmp/codex_base_snapshot}"
rm -rf "$SNAP"
mkdir -p "$SNAP"
cp -a irt_grpo "$SNAP/irt_grpo"
[ -d misc/tests ] && cp -a misc/tests "$SNAP/misc_tests"
[ -d scripts ] && cp -a scripts "$SNAP/scripts"
touch .git/codex_base_snapshot.stamp
echo "Base snapshotted to $SNAP; stamp touched ($(date '+%F %T'))."
