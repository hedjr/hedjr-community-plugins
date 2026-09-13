## Plugin

- **Id:**
- **Repository:**
- **What it imports** (bank, file format, country):

## Checklist

- [ ] The entry is added to `index/community.json`, kept sorted by `id`.
- [ ] The repository is public and has a licence.
- [ ] `bdgt-plugin.json` is on the default branch, and its `id` matches the entry.
- [ ] Releases are tagged with the plain version (`1.0.0`) and carry `plugin.wasm`,
      for example via the release workflow in bdgt's `plugin-template/`.
- [ ] The README says which exports it reads and how to get them from the bank.
- [ ] The repository has tests, ideally with an anonymised sample export.

Listing a plugin means a maintainer looked at it once. Future releases aren't
reviewed, and a plugin can be removed from every bdgt server if it misbehaves.
