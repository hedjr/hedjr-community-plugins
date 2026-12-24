#!/usr/bin/env bash
# Validate index/, then check the published plugin of each new or changed entry
# with scripts/check_plugin.py, which says where hedjr-plugin comes from.
#
# Works on the working tree, including uncommitted changes. Entries are compared
# with origin/main (override with BASE).
#
# Usage: scripts/validate.sh
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
BASE="${BASE:-origin/main}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "==> Validating index/"
python3 scripts/validate_index.py

git show "$BASE:index/community.json" >"$WORK/base.json" 2>/dev/null || echo '{}' >"$WORK/base.json"
python3 scripts/changed_entries.py "$WORK/base.json" index/community.json >"$WORK/changed"
if [[ ! -s "$WORK/changed" ]]; then
	echo "No new or changed entries to check."
	exit 0
fi

status=0
while IFS=$'\t' read -r id url; do
	echo "==> $id ($url)"
	python3 scripts/check_plugin.py "$id" "$url" </dev/null || status=1
done <"$WORK/changed"

if [[ $status -eq 0 ]]; then echo "Check passes."; else echo "Check has failures." >&2; fi
exit $status
