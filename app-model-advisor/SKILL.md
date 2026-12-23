---
name: app-model-advisor
description: >-
  Recommends the Google Antigravity model and thinking level phase by phase, with
  verification switching and a local calibration log. Use when asked which model to
  use for any general software, app, website, API or library. For Moodle plugins use moodle-plugin-model-advisor.
---

# General app advisor

1. Split the plan into phases (keep the user's own phases). Always add `verification_tests` and `verification_audit`.
2. For each phase, collect the facts in [references/general-risk-rubric.md](references/general-risk-rubric.md) from the plan and the repository. If a fact is unknown, inspect the repo or ask; never guess it.
3. Run the evaluator (`<skill_dir>` is the folder holding this file):

```bash
python3 <skill_dir>/scripts/advisor.py evaluate <<'JSON'
{"task_name": "Example", "phases": [{"name": "Schema", "phase_type": "db_migration_data", "kind": "feature",
  "files": 3, "layers": 2, "precedent": "similar", "requirements_clear": true,
  "static_types": false, "tests_cover": false, "touches": ["db_schema"]}]}
JSON
```

4. Reply with:
   - Option A: table `| Phase | Model | Switch | Why (facts, gates) | Evidence |`
   - Option B: Orchestrator with the returned planner and executor.
   - Any `notes` and `try_cheaper`. Mention `alternative` (Claude) only if the user's plan includes it.
5. When the user reports a result, log it:

```bash
python3 <skill_dir>/scripts/advisor.py log --phase-type db_migration_data \
  --recommended "Gemini 4 Carbon (Medium)" --pass true --rework 0 --tokens 40000
```
