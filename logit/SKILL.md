---
name: logit
description: >-
  Instantly logs the finished task outcome from the current conversation to the
  model advisor calibration log (auto-selecting moodle-plugin-model-advisor for
  Moodle plugins or app-model-advisor otherwise). Replies with one short line only.
---

# Logit (One-Word Task Logger)

Immediately log the most recently completed task in this conversation — **do not ask clarifying questions and do not output JSON.**

1. Detect the domain from the conversation:
   - Moodle plugin code (`mod_*`, `local_*`, `block_*`, `theme_*`, `qtype_*`, `enrol_*`, `version.php`, `db/install.xml`, Mustache/AMD) → use `~/.agents/skills/moodle-plugin-model-advisor/scripts/advisor.py`
   - Anything else → use `~/.agents/skills/app-model-advisor/scripts/advisor.py`
2. Auto-infer from the conversation:
   - `--task-class`: `trivial`, `normal`, or `high`
   - `--pair`: planner -> executor (e.g. `"Neon -> Hydrogen"`, `"Carbon -> Neon"`, `"Neon -> Neon"`)
   - `--pass`: `true` if it succeeded without major fixes, else `false`
   - `--rework`: integer count of rework rounds in this chat (usually `0`)
3. Run:
   ```bash
   python3 <advisor_script> log-task --task-class <class> --pair "<pair>" --pass <true|false> --rework <n>
   ```
4. Reply with **one short plain-text line only**, e.g.:
   `Logged: trivial | Neon -> Neon | passed (0 rework)`
