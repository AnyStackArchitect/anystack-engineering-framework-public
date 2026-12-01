# P2.1 Installed skill release registry

Use the small local inventory utility when asked to inspect what versions/dependencies are actually installed, or before/after an explicit skill-update wave. Do not maintain a second router/controller. The inventory records a deterministic content hash and optional declared release version for each local installed skill. It does **not** test that a tool executable works, verify its upstream provenance, or prove that a user's remote skill installations match this runtime.

```bash
python3 scripts/skill_registry.py snapshot --skills-root /home/oai/skills --out /mnt/data/skill-registry.json
python3 scripts/skill_registry.py verify --skills-root /home/oai/skills --registry /mnt/data/skill-registry.json
```

The installed skills root must reflect the actual environment. When not accessible, report BLOCKED instead of guessing. Snapshot includes any directory containing a `SKILL.md`, not plugin-provided metadata that lacks a file backing. Only `references/skill-release.json` with exact matching skill name supplies an explicit `release_label` and `required_skills` list. A null value means **not declared**, never latest/no dependencies. Any later package modification requires resnapshot/verification. Test evidence remains explicitly unknown until separately verified; do not infer current test status from a ZIP filename or a prior chat.

Recommended manifest syntax for *updated* skills (do not inject into all installed skills as fake metadata):

```json
{"skill":"software-build-controller", "release_label":"EXAMPLE-ONLY", "required_skills":["software-build-core"]}
```

The release label above is illustrative; substitute a release value verified from the actual installed skill metadata. The snapshot is a user-visible working artifact outside the skill ZIP. It does not contain credentials or source files, but it exposes exact installed skill names and hashes; do not publish it as a public release without user permission.
