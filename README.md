# hedjr community plugins

The community plugin index for [hedjr](https://hedjr.com), a budgeting app. hedjr
reads the files in [`index/`](index) to list plugins under **Settings → Plugins →
Community**, and to turn off plugins that have been removed.

This repository doesn't contain any plugins, only their ids and addresses. Each plugin
is in its author's own public repository, and everything else that hedjr shows comes from
the plugin's latest release.

## Writing a plugin

Follow [Writing a plugin](https://hedjr.com/docs/writing-plugins.html), which goes from an
empty folder to a published plugin.

## Listing your plugin

You need:

- **A published release** with `plugin.wasm` and the `hedjr-plugin.json` that
  `hedjr-plugin package` writes. The release workflow that `hedjr-plugin init` creates
  does this for you.
- **An id that isn't listed yet**, also if your plugin is a fork.
- **An open-source licence** approved by the
  [Open Source Initiative](https://opensource.org/licenses), stated in
  `hedjr-plugin.json`, with its text in a file such as `LICENSE`. We recommend
  `MIT OR Apache-2.0`.
- **For a notification or price plugin:** only servers that it needs and that belong to the
  service or source it names, and the type `secret` for every password, token or key it asks for.

Then, in a fork of this repository:

1. Run `just add-plugin <id> <url>`, for example
   `just add-plugin my-bank https://github.com/you/hedjr-plugin-my-bank`. It downloads
   and checks your latest release the way hedjr does, and then adds the entry.
2. Commit `index/community.json` and open a pull request.

You can also add the entry by hand, sorted by id:

```json
{ "id": "my-bank", "url": "https://github.com/you/hedjr-plugin-my-bank" }
```

A maintainer reads the plugin's source once. After that, hedjr finds new releases by
itself, so you don't need another pull request.

## Taking over a plugin

If a plugin is abandoned, someone can continue it in a fork. Open a pull request that
changes the address of its entry, with the same command. Keep the id, and publish a
version that is higher than the last one, because hedjr never offers a lower version as
an update.

## Reporting a plugin

[Open an issue](../../issues/new?template=remove-plugin.md). Plugins that are removed go
into `index/removed.json` and are turned off on every hedjr server within about six
hours, with the reason shown to users.

## Files

| File | Changed with | Purpose |
|---|---|---|
| `index/community.json` | `just add-plugin`, `just remove-plugin` | Listed plugins |
| `index/removed.json` | `just remove-plugin` | Plugins turned off everywhere |

## Maintaining

There is no CI; run these from a checkout:

```sh
just validate                      # check index/, and the plugins of new or changed entries
just add-plugin <id> <url>         # check a plugin and add it, or change its address
just remove-plugin <id> <reason>   # remove a plugin, with a reason
```

hedjr reads `index/` from the `main` branch on GitHub, so a change is live once it's
there. hedjr 0.14 and older read an earlier copy of the index at another address, which
is no longer updated.

The [file formats](https://hedjr.com/docs/writing-plugins.html#file-formats) of the index
and of `hedjr-plugin.json` are on the website.

To check a pull request, check out its branch and run `just validate`. Then review what
the tools can't:

- **The source:** does it do what it says, and is the release built from it?
- **The licence:** is the text in the licence file the licence in `hedjr-plugin.json`? For
  hosts other than GitHub, Forgejo and Gitea, `just validate` warns that you also have to
  check that there is a licence file.
- **The servers** of a notification or price plugin, which `just validate` prints: does it
  need each one, and does it belong to the service or source the plugin names? Don't list a
  plugin whose name or server looks like that of another one.
- **The secrets:** `just validate` also prints each setting with its type. Every password,
  token, key or other private value has to be a `secret`. Don't list a plugin that asks for
  one as `text`, because hedjr would store it unencrypted and show it.
- **A takeover:** is the previous author really gone or in agreement, and is the fork's
  version higher than the last one? Otherwise existing users don't get its updates.

The commands need [just](https://just.systems), Python 3.10 or newer and `hedjr-plugin`:

```sh
mkdir -p ~/.local/bin
curl -fL -o ~/.local/bin/hedjr-plugin \
  https://github.com/hedjr/hedjr-plugin-sdk/releases/latest/download/hedjr-plugin-linux-x86_64
chmod +x ~/.local/bin/hedjr-plugin
```

On a Mac with Apple silicon, use `hedjr-plugin-macos-arm64` at the end of the address.
Without it on your `PATH`, the scripts build it from a checkout of
[hedjr-plugin-sdk](https://github.com/hedjr/hedjr-plugin-sdk) at `../hedjr-plugin-sdk`, or in
`HEDJR_PLUGIN_SDK_DIR`.
