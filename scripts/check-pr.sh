#!/usr/bin/env bash
# Check a pull request the way hedjr servers will see it: validate the PR's
# index/ files, then download and load each new or changed plugin with
# `hedjr-plugin check-repo`.
#
# Only the PR's index/ files are used. The checks run this checkout's own
# scripts, so a PR that edits scripts/ can't change what gets checked; files
# it touches outside index/ are listed for you to review by hand.
#
# Usage: scripts/check-pr.sh <pr-number>
#
# Uses hedjr-plugin from PATH, or builds it from the hedjr checkout in
# HEDJR_DIR (default: ../hedjr). FORGEJO_URL overrides the server.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FORGEJO_URL="${FORGEJO_URL:-https://forgejo.example.com}"
HEDJR_DIR="${HEDJR_DIR:-$REPO_DIR/../hedjr}"

[[ "${1:-}" =~ ^[0-9]+$ ]] || { echo "Usage: $0 <pr-number>" >&2; exit 2; }
PR="$1"
PR_REF="refs/check-pr/$PR"

cd "$REPO_DIR"
WORK="$(mktemp -d)"
cleanup() {
	rm -rf "$WORK"
	git update-ref -d "$PR_REF" 2>/dev/null || true
}
trap cleanup EXIT

echo "==> Fetching PR #$PR"
git fetch --quiet origin main "+pull/$PR/head:$PR_REF"

outside="$(git diff --name-only "origin/main...$PR_REF" | grep -v '^index/' || true)"
if [[ -n "$outside" ]]; then
	echo "Note: the PR also changes files outside index/ (review these by hand):"
	sed 's/^/    /' <<<"$outside"
fi

mkdir "$WORK/pr"
git archive "$PR_REF" index | tar -x -C "$WORK/pr"
git show origin/main:index/community.json >"$WORK/base.json" 2>/dev/null || echo '{}' >"$WORK/base.json"

echo "==> Validating index/"
(cd "$WORK/pr" && python3 "$REPO_DIR/scripts/validate_index.py")

repos="$(python3 scripts/changed_repos.py "$WORK/base.json" "$WORK/pr/index/community.json")"
if [[ -z "$repos" ]]; then
	echo "No new or changed entries to check."
	exit 0
fi

if command -v hedjr-plugin >/dev/null 2>&1; then
	HEDJR_PLUGIN="hedjr-plugin"
else
	echo "==> Building hedjr-plugin from $HEDJR_DIR"
	cargo build --quiet --release --manifest-path "$HEDJR_DIR/Cargo.toml" -p hedjr --bin hedjr-plugin
	HEDJR_PLUGIN="${CARGO_TARGET_DIR:-$HEDJR_DIR/target}/release/hedjr-plugin"
fi

status=0
while read -r repo; do
	echo "==> $repo"
	listed_id="$(REPO="$repo" python3 -c 'import json, os, sys; print(next((p["id"] for p in json.load(open(sys.argv[1]))["plugins"] if p["repo"] == os.environ["REPO"]), ""))' "$WORK/pr/index/community.json")"
	manifest_id="$(curl -fsSL "$FORGEJO_URL/api/v1/repos/$repo/raw/hedjr-plugin.json" |
		python3 -c 'import json, sys; print(json.load(sys.stdin)["id"])')" || manifest_id=""
	if [[ "$listed_id" != "$manifest_id" ]]; then
		echo "FAIL: the index lists id '$listed_id' but hedjr-plugin.json says '$manifest_id'" >&2
		status=1
	elif ! "$HEDJR_PLUGIN" check-repo "$repo"; then
		echo "FAIL: $repo failed validation" >&2
		status=1
	fi
done <<<"$repos"

if [[ $status -eq 0 ]]; then echo "PR #$PR passes."; else echo "PR #$PR has failures." >&2; fi
exit $status
