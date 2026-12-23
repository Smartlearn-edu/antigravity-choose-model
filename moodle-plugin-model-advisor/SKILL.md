---
name: moodle-plugin-model-advisor
description: >-
  Recommends the Google Antigravity model and thinking level phase by phase, with
  verification switching and a local calibration log. Use when asked which model to
  use for Moodle plugin code only (mod, local, block, theme, qtype, format), OR when
  the user writes "logit" to log a finished task outcome. Not server, Nginx or aaPanel setup.
---

# Moodle plugin advisor

Moodle plugin code only. For server, Nginx, aaPanel, hosting or other non-plugin work, say it is out of scope and use `app-model-advisor`.

1. Split the plan into phases (keep the user's own phases). Always add `verification_tests` and `verification_audit`.
2. For each phase, collect the facts in [references/moodle-risk-rubric.md](references/moodle-risk-rubric.md) from the plan and the repository. If a fact is unknown, inspect the repo or ask; never guess it.
3. Run the evaluator (`<skill_dir>` is the folder holding this file):

```bash
python3 <skill_dir>/scripts/advisor.py evaluate <<'JSON'
{"task_name": "Example", "phases": [{"name": "Schema", "phase_type": "db_schema_upgrade", "kind": "feature",
  "files": 3, "layers": 2, "precedent": "similar", "requirements_clear": true,
  "static_types": false, "tests_cover": false, "touches": ["db_schema"]}]}
JSON
```

4. By default reply in three lines: the Orchestrator pair (planner -> executor), the task class, and `review_by_hand` items to check after the run. Include any `notes`. No phase table.
5. Only if the user says they are not using Orchestrator, run `evaluate --single` and show the per-phase table.
6. When the user writes **`logit`** (or reports a result), auto-infer `task_class`, `pair` (from the active model/conversation), `first_try_pass`, and `rework_rounds` from the current chat, then run:

```bash
python3 <skill_dir>/scripts/advisor.py log-task --task-class normal \
  --pair "Neon -> Hydrogen" --pass true --rework 0
```

Reply with **one short plain-text line only** (no JSON block, no extra explanation), e.g.:
`Logged: trivial | Neon -> Neon | passed (0 rework)`
