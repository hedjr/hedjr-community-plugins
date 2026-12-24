#!/usr/bin/env python3
"""Prints the id and URL of every community.json entry that is new or changed
between two versions of the file, separated by a tab, one entry per line.

Usage: python3 scripts/changed_entries.py BASE_JSON HEAD_JSON
"""

import json
import sys


def entries(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            plugins = json.load(f).get("plugins", [])
    except (FileNotFoundError, json.JSONDecodeError):
        plugins = []
    return {e["id"]: e for e in plugins if isinstance(e, dict) and "id" in e}


base, head = entries(sys.argv[1]), entries(sys.argv[2])
for plugin_id, entry in sorted(head.items()):
    if base.get(plugin_id) != entry:
        print(plugin_id, entry["url"], sep="\t")
