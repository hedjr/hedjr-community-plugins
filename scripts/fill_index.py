#!/usr/bin/env python3
"""Fill index entries with the metadata of the loaded plugins.

Usage: scripts/fill_index.py [--quiet] <community.json> <plugin-json-dir>

For every <owner>_<repo>.json in plugin-json-dir (written by
`hedjr-plugin check-repo --json`), finds the entry with that repo in
community.json, fails if the ids don't match, and fills in name, author,
description and kind from the plugin. The updated community.json is written
back. The filled entries are printed unless --quiet is passed; validate.sh
uses the printout so the maintainer can show them to the contributor,
while fill-entry.sh passes --quiet because the file is already updated.
"""

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="don't print the filled entries",
    )
    parser.add_argument("community_json")
    parser.add_argument("plugin_json_dir")
    args = parser.parse_args()

    community_path = Path(args.community_json)
    plugin_dir = Path(args.plugin_json_dir)
    community = json.loads(community_path.read_text(encoding="utf-8"))
    entries = community.get("plugins", [])
    filled = []
    status = 0
    for plugin_file in sorted(plugin_dir.glob("*.json")):
        plugin = json.loads(plugin_file.read_text(encoding="utf-8"))
        repo, plugin_id = plugin["repo"], plugin["id"]
        entry = next((e for e in entries if e.get("repo") == repo), None)
        if entry is None:
            print(f"FAIL: no index entry names repo '{repo}'", file=sys.stderr)
            status = 1
            continue
        if entry.get("id") != plugin_id:
            print(
                f"FAIL: the index lists id '{entry.get('id')}' for {repo} "
                f"but the loaded plugin is '{plugin_id}'",
                file=sys.stderr,
            )
            status = 1
            continue
        for field in ("name", "author", "description", "kind"):
            entry[field] = plugin[field]
        filled.append(entry)
    community_path.write_text(json.dumps(community, indent=2) + "\n", encoding="utf-8")
    if filled and not args.quiet:
        print("Filled entries — copy these into the pull request:")
        print(json.dumps(filled, indent=2))
    return status


if __name__ == "__main__":
    sys.exit(main())
