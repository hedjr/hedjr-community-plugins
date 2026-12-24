## Plugin

- **Id:**
- **Address:**
- **What it imports** (bank, file format, country):

## Checklist

- [ ] I ran `just add-plugin <id> <url>` or `just validate`, and it passed.
- [ ] The latest release has `plugin.wasm` and the `hedjr-plugin.json` written by `hedjr-plugin package`.
- [ ] The licence in `hedjr-plugin.json` is [approved by the OSI](https://opensource.org/licenses), and the repository has a licence file with the same licence.
- [ ] The README says which exports it reads and how to get them from the bank.
- [ ] The repository has tests, with made-up or anonymised statements.
- [ ] If this changes the address of a listed plugin: the new project's version is higher than the last one.

[Writing a plugin](https://hedjr.com/docs/writing-plugins.html) explains each of these. Listing a
plugin means a maintainer looked at it once. Future releases aren't reviewed, and a plugin can be
removed from every hedjr server if it misbehaves.
