# hedjr-plugins

The community plugin index for [hedjr](https://hedjr.com). hedjr
reads the files in [`index/`](index) to list plugins under Settings → Plugins →
Community, show their download counts, and turn off plugins that have been
removed.

This repository doesn't contain any plugins, only the list. Each plugin lives
in its author's own public repository on the same Forgejo server and
publishes `plugin.wasm` in its releases.

## Writing a plugin

Follow hedjr's
[Writing a plugin](https://hedjr.com/docs/writing-plugins.html).

## Listing your plugin

1. Publish at least one release with `plugin.wasm` attached.
2. Open a pull request adding your entry to `index/community.json`, keeping
   the list sorted by `id`.
3. A maintainer downloads your newest release, loads it the way hedjr does,
   and reviews your plugin once.

Every entry needs a `kind` field: `transactions` if the plugin imports bank
transactions, `trades` if it imports investment trades. The website's Plugins
page uses it for the card's colour, label and type filter.

After it's merged, hedjr picks up new releases you tag automatically; you don't
need another pull request.

## Reporting a plugin

[Open an issue](../../issues/new?template=remove-plugin.md). Plugins that are
removed go into `index/removed.json` and are turned off on every hedjr server
within about six hours, with the reason shown to users.

## Files

| File | Written by | Purpose |
|---|---|---|
| `index/community.json` | Pull requests | Listed plugins |
| `index/removed.json` | Maintainers | Plugins turned off everywhere |
| `index/stats.json` | `scripts/update-stats.sh` | Download counts |

## Maintaining

There is no CI; run these from a checkout of `main`:

```sh
scripts/check-pr.sh <number>   # validate a PR and load each new or changed plugin
scripts/update-stats.sh        # refresh download counts, commit and push if changed
```

`check-pr.sh` needs `hedjr-plugin` on your PATH, or a hedjr checkout at `../hedjr`
(override with `HEDJR_DIR`) to build it from. Both need `python3`.
