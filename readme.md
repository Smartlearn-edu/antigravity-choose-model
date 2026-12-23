# How to Use: Antigravity Model Advisor Skills

Two skills that scientifically recommend the optimal **Google Antigravity** model and thinking level (`Gemini 4 Carbon`, `Neon`, `Hydrogen`, `Helium`, `Orchestrator`) **phase by phase**—including when to switch models for **verification and testing**—backed by a local empirical calibration log.

| Skill | Use For |
| :--- | :--- |
| **`moodle-plugin-model-advisor`** | Strictly **Moodle plugin code** (`mod_*`, `local_*`, `block_*`, `theme_*`, `qtype_*`, DB upgrades, capabilities, External APIs, Privacy/Backup APIs, AMD JS, Mustache, Mobile App, PHPUnit/Behat). *Excludes server/Nginx/aaPanel/infra setup.* |
| **`app-model-advisor`** | Any **general software, app, website, API, or library** (PHP, Node/TS, React/Next/Vue, Python, Rust, .NET/C#, Go, Java, SQL/NoSQL, etc.). |
| **`logit`** | **One-word logger.** Type **`/logit`** after finishing a task to auto-detect the domain, task class, model pair, pass/fail, and rework from the chat, save it, and reply with one short line. |

---

## 1. Quick Start (Chat Prompts)

Just paste your plan or task description and ask naturally:

- **Moodle plugin plan:**
  > *"Which Antigravity model should I use for this Moodle plugin plan? Break it down phase by phase and tell me when to switch models."*
- **General app / website plan:**
  > *"Use `app-model-advisor` to recommend the best Antigravity models phase by phase for building this Next.js + Postgres app."*
- **Single-feature check:**
  > *"Should I use Neon, Carbon, or Hydrogen for adding Stripe webhook handling to my Node API?"*

### What You'll Get Back
1. **Executive Choice:**
   - **Option A — Manual Phase Switching:** Exact model sequence across phases for maximum accuracy and quota efficiency.
   - **Option B — Single-Session (`Orchestrator`):** Whether `Orchestrator (Carbon)` or `Orchestrator (Neon)` fits best if you prefer not to switch manually.
2. **Phase-by-Phase Routing Table:** Includes explicit switch markers (`START`, `KEEP`, `SWITCH UP ↑`, `SWITCH DOWN ↓`), triggered risk gates, and evidence basis (`Prior (uncalibrated)` vs. `Calibrated`).
3. **Verification & Testing Switch Strategy:**
   - **Tool-gated tests/linting (`verification_tests`):** Switches **DOWN** (e.g., `Gemini 4 Hydrogen (High)`) because the test runner/compiler catches errors cheaply.
   - **Adversarial audit (`verification_audit`):** Switches **UP** (e.g., `Gemini 4 Neon (High)` or `Gemini 4 Carbon (Medium)`) to catch security, capability, N+1 query, race-condition, or migration bugs.

---

## 2. Empirical Calibration Log (Learning From Real Runs)

Both skills store your real outcomes outside the skill folder so they persist across updates:
- Moodle plugin log: `~/.gemini/config/model-advisor/moodle-plugin-outcomes.jsonl`
- General app log: `~/.gemini/config/model-advisor/general-app-outcomes.jsonl`

### Logging via Chat (Easiest: `/logit`)
After finishing any task, just type:
- **`/logit`**
  - Automatically picks `moodle-plugin-model-advisor` (for Moodle plugins) or `app-model-advisor` (for everything else).
  - Auto-infers `task_class`, `pair` (`planner -> executor`), `first_try_pass`, and `rework_rounds` from the conversation.
  - Replies with one short line only:
    ```text
    Logged: normal | Neon -> Hydrogen | passed (0 rework)
    ```

Or describe it manually:
- *"Log that Phase 2 (`core_backend_api`) on Gemini 4 Neon (Medium) passed on the first try with 0 rework."*
- *"Log that `frontend_amd_mustache` failed on Gemini 4 Hydrogen (High) and took 2 rework rounds."*

### Checking Your Stats via Chat
- *"Show my Moodle model calibration stats."*
- *"Show my general app model calibration stats."*

### How Calibration Affects Recommendations
- **`n < 3`:** labelled `Prior (uncalibrated)`.
- **`n >= 3` and (pass rate < 65% or average rework >= 1.5):** climbs tier by tier until one is not failing.
- **Cheaper tier with a healthy record:** moves down, unless a risk gate forbids it.

Plan input is now a list of facts, not scores. See each skill's `references/` file.

---

## 3. Direct CLI Usage (Optional)

You can also run the evaluator scripts directly from the terminal.

### Evaluate a Plan
```bash
# Moodle plugin
python3 ~/.agents/skills/moodle-plugin-model-advisor/scripts/advisor.py evaluate --input plan.json

# General app
python3 ~/.agents/skills/app-model-advisor/scripts/advisor.py evaluate --input plan.json
```

### Log an Outcome
```bash
# Moodle plugin
python3 ~/.agents/skills/moodle-plugin-model-advisor/scripts/advisor.py log \
  --phase-type core_backend_api \
  --recommended "Gemini 4 Neon (Medium)" \
  --actual "Gemini 4 Neon (Medium)" \
  --pass true \
  --rework 0 \
  --tokens 40000 \
  --notes "Clean first-try pass"

# General app
python3 ~/.agents/skills/app-model-advisor/scripts/advisor.py log \
  --stack "Rust / Axum" \
  --phase-type core_backend_api \
  --recommended "Gemini 4 Neon (Medium)" \
  --actual "Gemini 4 Neon (Medium)" \
  --pass true \
  --rework 0 \
  --tokens 40000 \
  --notes "Compiled cleanly after 1 cargo check fix"
```

### View Calibration Stats
```bash
python3 ~/.agents/skills/moodle-plugin-model-advisor/scripts/advisor.py stats
python3 ~/.agents/skills/app-model-advisor/scripts/advisor.py stats
```

---

## 4. Folder Layout

```text
antigravity-choose-model/
├── readme.md
├── claude.txt
├── logit/
│   └── SKILL.md
├── moodle-plugin-model-advisor/
│   ├── SKILL.md
│   ├── config.json
│   ├── references/moodle-risk-rubric.md
│   └── scripts/advisor.py
└── app-model-advisor/
    ├── SKILL.md
    ├── config.json
    ├── references/general-risk-rubric.md
    └── scripts/advisor.py
```
