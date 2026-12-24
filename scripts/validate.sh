#!/usr/bin/env bash
# Validate index/ changes the way hedjr servers will see them: validate the
# index/ files (entries may have only id and repo), download and load each
# new or changed plugin with `hedjr-plugin check-repo --json`, fill in the
# entry's name, author, description and kind from the loaded plugin, then
# validate the filled index again. Fails if an entry's id doesn't match the
# plugin.
#
# Works entirely on the local checkout's working tree, including uncommitted
# changes. The base for change detection is origin/main (override with BASE).
#
# Usage: scripts/validate.sh
#
# Uses hedjr-plugin from PATH, or builds it from the hedjr-plugin-sdk checkout
# in HEDJR_PLUGIN_SDK_DIR (default: ../hedjr-plugin-sdk). FORGEJO_URL overrides
# the server (passed on to hedjr-plugin as HEDJR_PLUGIN_FORGE_URL).
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FORGEJO_URL="${FORGEJO_URL:-https://forgejo.example.com}"
HEDJR_PLUGIN_SDK_DIR="${HEDJR_PLUGIN_SDK_DIR:-$REPO_DIR/../hedjr-plugin-sdk}"
BASE="${BASE:-origin/main}"
export HEDJR_PLUGIN_FORGE_URL="${HEDJR_PLUGIN_FORGE_URL:-$FORGEJO_URL}"

cd "$REPO_DIR"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "==> Checking working tree"
mkdir "$WORK/check"
cp -r index "$WORK/check/"
CHECK_DIR="$WORK/check"

git show "$BASE:index/community.json" >"$WORK/base.json" 2>/dev/null || echo '{}' >"$WORK/base.json"

echo "==> Validating index/ (entries may have only id and repo)"
(cd "$CHECK_DIR" && python3 "$REPO_DIR/scripts/validate_index.py" --partial)

repos="$(python3 scripts/changed_repos.py "$WORK/base.json" "$CHECK_DIR/index/community.json")"
if [[ -z "$repos" ]]; then
	echo "No new or changed entries to check."
	exit 0
fi

if command -v hedjr-plugin >/dev/null 2>&1; then
	HEDJR_PLUGIN="hedjr-plugin"
else
	echo "==> Building hedjr-plugin from $HEDJR_PLUGIN_SDK_DIR"
	cargo build --quiet --release --manifest-path "$HEDJR_PLUGIN_SDK_DIR/Cargo.toml" -p hedjr-plugin
	HEDJR_PLUGIN="${CARGO_TARGET_DIR:-$HEDJR_PLUGIN_SDK_DIR/target}/release/hedjr-plugin"
fi

mkdir "$WORK/plugins"
status=0
while read -r repo; do
	echo "==> $repo"
	plugin_json="$WORK/plugins/$(echo "$repo" | tr '/' '_').json"
	if ! "$HEDJR_PLUGIN" check-repo --json "$repo" >"$plugin_json"; then
		echo "FAIL: $repo failed validation" >&2
		status=1
	fi
done <<<"$repos"

if [[ $status -eq 0 ]]; then
	echo "==> Filling index entries from the loaded plugins"
	python3 "$REPO_DIR/scripts/fill_index.py" "$CHECK_DIR/index/community.json" "$WORK/plugins" || status=1
fi

if [[ $status -eq 0 ]]; then
	echo "==> Validating the filled index/"
	(cd "$CHECK_DIR" && python3 "$REPO_DIR/scripts/validate_index.py") || status=1
fi

if [[ $status -eq 0 ]]; then echo "Check passes."; else echo "Check has failures." >&2; fi
exit $status
