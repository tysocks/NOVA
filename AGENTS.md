# NOVA agent instructions

NOVA is a local desktop telemetry viewer. The FastAPI backend serves a single-page UI. There is no authentication.

Before changing application code, APIs, UI, ingest, query, libraries, packaging, or tests, load the project skill:

- Skill: `.agents/skills/feature-tree/SKILL.md`
- Feature IDs and source locations: `.agents/skills/feature-tree/references/FEATURE_TREE.md`

The feature tree is authoritative for UI hierarchy and navigation. Before changing visual design, layout, components, theme, or interaction, also load:

- Skill: `.agents/skills/ui-design/SKILL.md`

Load only the reference files that match the task. Source code is authoritative. Do not treat the ui-design skill as a second feature registry. After a code change, update the feature-tree docs in the same commit or pull request and run:

```bash
python .agents/skills/feature-tree/scripts/validate_feature_tree.py
```

Do not invent undocumented behavior. Mark uncertain findings.
