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

1. Publish at least one release with `plugin.wasm` attached. Your crate must
   be named `hedjr-plugin-<id>`: the plugin's id is the crate name without
   the prefix.
2. On your branch, run `just add-plugin <id> <owner/repo>`. It adds
   the entry to `index/community.json`, loads your newest release the way
   hedjr does, fills in `name`, `author`, `description` and `kind`, and
   fails if the id doesn't match your plugin.
3. Review and commit the updated `index/community.json`.
4. Run `just validate` to validate your changes locally.
5. Open a pull request. A maintainer can also check out your branch and run
   `just validate` to verify it.

`kind` is `transactions` if the plugin imports bank transactions, `trades`
if it imports investment trades. The website's Plugins page uses it for the
card's colour, label and type filter.

After it's merged, hedjr picks up new releases you tag automatically; you don't
need another pull request.

## Reporting a plugin

[Open an issue](../../issues/new?template=remove-plugin.md). Plugins that are
removed go into `index/removed.json` and are turned off on every hedjr server
within about six hours, with the reason shown to users. Maintainers remove a
plugin with `just remove-plugin <id> <reason>`.

## Files

| File | Written by | Purpose |
|---|---|---|
| `index/community.json` | `just add-plugin` / `just remove-plugin` | Listed plugins |
| `index/removed.json` | `just remove-plugin` | Plugins turned off everywhere |
| `index/stats.json` | `just update-stats` / `just remove-plugin` | Download counts |

## Maintaining

There is no CI; run these from a checkout:

```sh
just add-plugin <id> <owner/repo>  # add and fill in a plugin entry
just remove-plugin <id> <reason>   # remove a plugin, with a reason
just validate                      # validate index/ in the working tree
just update-stats                  # refresh download counts, commit and push if changed
```

All recipes work entirely on the local checkout — no pull request or server
fetch needed. To check a pull request, check out its branch and run
`just validate`.

The recipes wrap scripts in `scripts/`; they need `hedjr-plugin` on your PATH,
or a checkout of [hedjr-plugin-sdk](https://github.com/hedjr/hedjr-plugin-sdk)
at `../hedjr-plugin-sdk` (override with `HEDJR_PLUGIN_SDK_DIR`) to build it from.
They also need `python3` and `just`.
