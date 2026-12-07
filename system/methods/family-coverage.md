# Record the collection's subject coverage

The 33 families in `subjects.json` are a coverage map, not mandatory folders. `kb.json` owns local selections made by `area`; the catalogue supplies the available recipes. A coverage manifest adds the missing record of families whose primary owner is elsewhere. It does not create those owners or grant access to them.

After setup and selection, create the manifest in the selected owner, for example at the personal collection root:

```sh
python3 system/scripts/subject_coverage.py . subject-coverage.json
```

For an adopted collection, use `.kb-template/scripts/subject_coverage.py` and a path under its selected owner. Each family starts as `selected` with its `kb.json` route, or `available when needed` with a recipe route. Edit a row to `owned elsewhere` only when there is an actual owner; supply its route and the reason. Do not include credentials. The file is a human-maintained map, not an access-control mechanism or proof that an external route is reachable.

After choosing more local subjects, inspect the file and run the same command with `--refresh`. Reconciliation derives selected routes from `kb.json`, retains external routes and reasons, and rejects conflicting local/external ownership or a removed selection until a person resolves it. The tool does not follow external links or verify their authority. Preserve meaningful reasons when editing; do not use it to silently move knowledge.

For acceptance, inspect a representative selected subject, its owner and sources and demonstrate its relevant return or outcome. For an available family verify the recipe is discoverable; for an external family verify its actual route and authority. A row alone is not evidence that any workflow succeeded. Specialized owners define their own acceptance.
