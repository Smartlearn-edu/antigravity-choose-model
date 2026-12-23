---
name: moodle-plugin-model-advisor
description: >-
  Scientifically recommends the optimal Google Antigravity model and thinking level
  (Gemini 4 Carbon, Neon, Hydrogen, Helium, Orchestrator) for Moodle plugin development
  plans—phase by phase, including when to switch models for verification and testing,
  backed by an empirical local calibration log. Use whenever the user asks which model
  to use for building a Moodle plugin, adding plugin features, refactoring plugin code,
  writing DB upgrades, AMD JS, Mustache templates, external services, or Moodle tests,
  or wants to log a model outcome. Strictly for Moodle plugin code only (never server
  setup, Nginx, aaPanel, hosting, or infra).
---

# Moodle Plugin Model Advisor (Antigravity Only)

Recommend the most accurate, cost-effective **Google Antigravity** model and thinking level for a **Moodle plugin** task or plan using observable engineering risk signals, expected rework economics, phase-level model switching, and your local empirical calibration log.

## Strict Scope Boundary

- **IN SCOPE:** Moodle plugin development (`mod_*`, `local_*`, `block_*`, `auth_*`, `enrol_*`, `theme_*`, `qtype_*`, `report_*`, `tool_*`, etc.): architecture, `db/install.xml`, `db/upgrade.php`, `db/access.php`, `db/services.php`, `db/events.php`, `db/hooks.php`, PHP classes/renderers/forms, External APIs, Privacy API, Backup/Restore API, Moodle Mobile App (`db/mobile.php`, `classes/output/mobile.php`), AMD JS (`amd/src/`), Mustache templates, SCSS, language strings, PHPUnit/Behat tests, and Moodle code validation.
- **OUT OF SCOPE:** Moodle server installation, Nginx/Apache configs, aaPanel, PHP-FPM, MySQL/Postgres server tuning, Docker, SSL, cron/OS setup, or general non-Moodle apps. If the user asks about those, tell them this skill is strictly for Moodle plugin code and direct them to `app-model-advisor` for general software/app tasks.

## Available Antigravity Models (Only)

Never recommend external CLIs or non-Antigravity models. Choose strictly from:

| Model | Thinking Levels | Core Role |
| :--- | :--- | :--- |
| **Gemini 4 Carbon** | `Low`, `Medium`, `High` | Frontier reasoning: greenfield plugin architecture, irreversible DB schemas/upgrades, security/capability design, complex Moodle core/API invariants, adversarial code/security audits. |
| **Gemini 4 Neon** | `Low`, `Medium`, `High`, `xhigh` | Sweet-spot engineering model: multi-file plugin features, External APIs, AMD JS + Mustache integration, non-trivial debugging, thorough code review. |
| **Gemini 4 Hydrogen** | `Low`, `Medium`, `High`, `xhigh` | Fast execution: well-patterned CRUD, Moodle forms/settings, Mustache/SCSS tweaks, language strings, boilerplate, tool-gated test/lint fixes. |
| **Gemini Helium** | `Minimal`, `Low`, `Medium`, `High`, `xhigh` | Ultra-fast mechanical edits: trivial renames, docblocks, repetitive string translations, simple scaffolding. |
| **Orchestrator (Carbon)** | Auto (Carbon planner + fast executor) | Single-session multi-phase plugin builds containing high-risk phases (architecture, DB migrations, security, backup/restore) mixed with routine implementation. |
| **Orchestrator (Neon)** | Auto (Neon planner + fast executor) | Single-session medium/large multi-phase plugin features with moderate complexity and clear Moodle patterns. |

## Scientific Workflow

Follow these steps in order—never guess or give vague "feels complex" advice.

### Step 1: Decompose the Plan into Phases
- If the user provides a plan with phases, preserve them.
- If the user provides a flat task or feature description, break it into logical Moodle plugin phases (typically 3–6 phases), for example:
  1. **Architecture & Data Model** (`install.xml`, `upgrade.php`, `access.php`, class design)
  2. **Core Backend & APIs** (business logic, `external/` services, events/hooks, Privacy/Backup APIs)
  3. **Frontend & UI** (renderers, Mustache templates, `amd/src/` JS, SCSS/RTL)
  4. **Boilerplate & Localization** (`lang/` strings, `settings.php`, `version.php`, docblocks)
  5. **Verification & Testing** (PHPUnit/Behat tests, zero-N+1 DB audit, security/capability audit, Moodle validator checks)
- **Always include a Verification & Testing phase** at the end, even if the user's plan omitted it. Verification often requires **switching models** from the builder model.

### Step 2: Score Each Phase on Observable Signals
Read [references/moodle-risk-rubric.md](references/moodle-risk-rubric.md) for the exact scoring definitions and hard escalation gates. For each phase, determine:
- `phase_type`: one of `architecture`, `db_schema_upgrade`, `security_capabilities`, `core_backend_api`, `privacy_backup_api`, `mobile_app`, `frontend_amd_mustache`, `forms_settings_crud`, `boilerplate_lang`, `verification_audit`, `verification_tests`
- `blast_radius` (`0..3`): Irreversibility & damage if wrong (0 = cosmetic, 3 = DB schema corruption / security / data loss).
- `coupling` (`0..3`): Cross-layer coordination required simultaneously (0 = 1 file, 3 = 4+ interacting layers like DB + External API + AMD + Mustache + capabilities).
- `novelty` (`0..3`): Ambiguity / lack of precedent in the repo (0 = copy existing pattern, 3 = greenfield design / undocumented Moodle 5.x quirk).
- `verification_strength` (`0..3`): Strength of automated oracle (3 = strong automated PHPUnit/Behat/validator catches errors; 0 = relies purely on human/AI reasoning).
- `moodle_risk_flags` (list of any triggered hard gates):
  - `db_migration` (`install.xml` / `upgrade.php` / `xmldb`)
  - `security_auth` (`access.php`, `require_capability`, `sesskey`, raw SQL, file serving)
  - `n_plus_one_risk` (bulk queries, loops over courses/users/records)
  - `privacy_or_backup` (GDPR Privacy API, Backup2/Restore2)
  - `moodle_core_compat` (Moodle 5.x breaking changes, Bootstrap 5.3 migration, new hooks)
  - `cross_model_audit` (verifying code written by a weaker/faster model)

### Step 3: Run the Deterministic Evaluator (With Calibration)
Write a temporary JSON payload (or pipe via stdin) into `scripts/advisor.py evaluate` so the scoring, expected-cost math, hard escalation gates, and empirical calibration adjustments are computed deterministically:

```bash
python3 /home/mohammad/.agents/skills/moodle-plugin-model-advisor/scripts/advisor.py evaluate <<'EOF'
{
  "task_name": "Add certificate bulk issuer to mod_myplugin",
  "phases": [
    {
      "name": "Phase 1: Schema & capabilities",
      "phase_type": "db_schema_upgrade",
      "blast_radius": 3,
      "coupling": 2,
      "novelty": 2,
      "verification_strength": 1,
      "moodle_risk_flags": ["db_migration", "security_auth"]
    }
  ]
}
EOF
```

### Step 4: Present the Recommendation Clearly
Always output using this exact structure:
1. **Executive Choice (Two Options):**
   - **Option A — Manual Phase Switching (Maximum Accuracy & Quota Control):** Exact model sequence across phases.
   - **Option B — Single-Session Hands-Off (`Orchestrator`):** Whether `Orchestrator (Carbon)` or `Orchestrator (Neon)` fits best if the user doesn't want to switch manually.
2. **Phase-by-Phase Routing Table:**
   `| Phase | Recommended Model & Thinking | Switch Reason / Triggered Gates | Evidence Basis |`
   - Clearly mark **Switch points** (e.g., `Switch → Gemini 4 Hydrogen (High)` for boilerplate, `Switch ↑ Gemini 4 Carbon (Medium)` for security/N+1 audit).
   - Clearly label **Evidence Basis** on every row: `Prior (uncalibrated, n=0)` vs. `Calibrated (n=X, pass=Y%, avg_rework=Z)`.
3. **Verification & Testing Switch Strategy:**
   - Explicitly explain whether verification should **escalate** (adversarial audit for security, capabilities, N+1 queries, DB upgrade safety—especially if a faster model wrote the code) or **downgrade** (tool-gated PHPUnit/Behat/codechecker fixes where the test runner is the oracle).
4. **Calibration Prompt (1 line):**
   - Remind the user they can log the result afterward (e.g., *"After finishing a phase, tell me how it went so I can log it to your calibration history"*).

## Logging Outcomes (Empirical Calibration Loop)

Whenever the user reports how a phase or task actually went (e.g., *"log that Neon Medium passed Phase 2 on the first try"* or *"Hydrogen failed on AMD JS and took 2 rework rounds"*), run:

```bash
python3 /home/mohammad/.agents/skills/moodle-plugin-model-advisor/scripts/advisor.py log \
  --phase-type frontend_amd_mustache \
  --recommended "Gemini 4 Neon (Medium)" \
  --actual "Gemini 4 Hydrogen (High)" \
  --pass false \
  --rework 2 \
  --quota-feel low \
  --notes "Missed Moodle AMD ES6 export and Mustache context mismatch"
```

To inspect accumulated empirical stats at any time:
```bash
python3 /home/mohammad/.agents/skills/moodle-plugin-model-advisor/scripts/advisor.py stats
```

The calibration log is stored outside the skill folder at `~/.gemini/config/model-advisor/moodle-plugin-outcomes.jsonl` so it persists across workspaces and skill updates.
