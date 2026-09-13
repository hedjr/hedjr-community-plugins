#!/usr/bin/env python3
"""Rewrites index/stats.json with each listed plugin's total plugin.wasm
release downloads, read from the GitHub API.

A repository that can't be read keeps its previous count, so a GitHub outage
or rate limit doesn't zero anyone's numbers. Set GITHUB_TOKEN for the higher
API rate limit.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
TOKEN = os.environ.get("GITHUB_TOKEN")


def releases(repo: str) -> list:
    results, page = [], 1
    while True:
        request = urllib.request.Request(
            f"{API}/repos/{repo}/releases?per_page=100&page={page}",
            headers={
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            batch = json.load(response)
        if not batch:
            return results
        results.extend(batch)
        page += 1


community = json.loads(Path("index/community.json").read_text(encoding="utf-8"))
stats_path = Path("index/stats.json")
previous = json.loads(stats_path.read_text(encoding="utf-8")).get("downloads", {})

downloads = {}
for entry in community.get("plugins", []):
    plugin_id, repo = entry["id"], entry["repo"]
    try:
        downloads[plugin_id] = sum(
            asset.get("download_count", 0)
            for release in releases(repo)
            for asset in release.get("assets", [])
            if asset.get("name") == "plugin.wasm"
        )
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        print(f"warning: could not read releases of {repo}: {e}", file=sys.stderr)
        if plugin_id in previous:
            downloads[plugin_id] = previous[plugin_id]

stats = {"schema": 1, "downloads": dict(sorted(downloads.items()))}
stats_path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
print(f"Wrote download counts for {len(downloads)} plugin(s)")
