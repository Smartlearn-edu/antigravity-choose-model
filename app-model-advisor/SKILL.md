---
name: app-model-advisor
description: >-
  Scientifically recommends the optimal Google Antigravity model and thinking level
  (Gemini 4 Carbon, Neon, Hydrogen, Helium, Orchestrator) for building any software
  application, website, API, or library in any tech stack (PHP, Node/TS, React/Next/Vue,
  Python, Rust, .NET/C#, Go, Java, mobile, SQL/NoSQL)—phase by phase, including when
  to switch models for verification and testing, backed by an empirical local calibration
  log. Use whenever the user asks which Antigravity model to use for a project plan,
  feature build, refactor, architecture design, or testing phase. (For Moodle plugins,
  use moodle-plugin-model-advisor instead.)
---

# General App & Software Model Advisor (Antigravity Only)

Recommend the most accurate, cost-effective **Google Antigravity** model and thinking level for any software, app, or website plan across any technology stack (PHP, Node/TypeScript, Python, Rust, .NET/C#, Go, Java, frontend frameworks, mobile, databases, APIs) using observable risk signals, expected rework economics, phase-level model switching, and your local empirical calibration log.

> **Routing Note:** If the task is specifically a **Moodle plugin**, use `moodle-plugin-model-advisor` instead, which encodes Moodle-specific XMLDB, capability, Privacy/Backup, and AMD/Mustache gates.

## Available Antigravity Models (Only)

Never recommend external CLIs or non-Antigravity models. Choose strictly from:

| Model | Thinking Levels | Core Role |
| :--- | :--- | :--- |
| **Gemini 4 Carbon** | `Low`, `Medium`, `High` | Frontier reasoning: greenfield system architecture, irreversible DB/schema migrations, auth/security/crypto/payments, concurrency/distributed state, Rust unsafe/lifetimes or hard systems bugs, adversarial security & logic audits. |
| **Gemini 4 Neon** | `Low`, `Medium`, `High`, `xhigh` | Sweet-spot engineering model: multi-file full-stack features, APIs, state management, complex UI interactions, non-trivial debugging, thorough code review. |
| **Gemini 4 Hydrogen** | `Low`, `Medium`, `High`, `xhigh` | Fast execution: well-patterned CRUD endpoints, standard UI components, styling/responsive tweaks, forms, config wiring, boilerplate, tool-gated test/typecheck/lint fixes. |
| **Gemini Helium** | `Minimal`, `Low`, `Medium`, `High`, `xhigh` | Ultra-fast mechanical edits: trivial renames, copy/text updates, docstrings, simple scaffolding, repetitive data/translation edits. |
| **Orchestrator (Carbon)** | Auto (Carbon planner + fast executor) | Single-session multi-phase builds containing high-risk phases (architecture, DB migrations, auth/payments, concurrency) mixed with routine implementation. |
| **Orchestrator (Neon)** | Auto (Neon planner + fast executor) | Single-session medium/large multi-phase app/website builds with moderate complexity and clear stack conventions. |

## Scientific Workflow

Follow these steps in order—never guess or give vague "feels complex" advice.

### Step 1: Decompose the Plan into Phases
- If the user provides a phased plan, preserve those phases.
- If the user provides a flat task or feature spec, decompose it into logical software engineering phases (typically 3–6 phases), for example:
  1. **Architecture & Data Modeling** (system boundaries, DB schema/migrations, auth/permissions, API contracts)
  2. **Core Backend / Domain Logic** (services, business rules, concurrency/async, external integrations)
  3. **Frontend / UI & Client State** (pages, interactive components, state management, accessibility/RTL)
  4. **Glue, Config & Boilerplate** (DTOs, validation schemas, i18n copy, seed scripts, docs)
  5. **Verification & Testing** (automated unit/integration/E2E tests, build/typecheck/lint fixes, security & edge-case audit)
- **Always include a Verification & Testing phase** at the end, even if the plan omitted it. Verification frequently benefits from **switching models** compared to the implementation model.

### Step 2: Score Each Phase on Observable Signals
Read [references/general-risk-rubric.md](references/general-risk-rubric.md) for the exact scoring criteria, stack-specific modifiers (e.g., Rust borrow checker/unsafe, distributed transactions, strict TypeScript/C# compiler oracles), and hard escalation gates. For each phase, extract:
- `phase_type`: one of `architecture`, `db_migration_data`, `security_auth_payments`, `concurrency_systems`, `core_backend_api`, `frontend_complex_ui`, `crud_standard_ui`, `boilerplate_docs_i18n`, `verification_audit`, `verification_tests`
- `blast_radius` (`0..3`): Irreversibility & failure cost (0 = cosmetic, 3 = data corruption, security breach, payment/billing bug, production outage).
- `coupling` (`0..3`): Simultaneous cross-layer coordination (0 = 1 file, 3 = 4+ layers/services e.g. DB + backend + queue + frontend + auth).
- `novelty` (`0..3`): Ambiguity / lack of codebase precedent (0 = mirror existing file, 3 = greenfield architecture or unfamiliar algorithm/protocol).
- `verification_strength` (`0..3`): Objective automated oracle quality (3 = strong static types/compiler like Rust/TS/C# + full unit/integration test suite; 0 = relies purely on reasoning).
- `risk_flags` (list of any triggered hard gates):
  - `db_migration` (schema changes, destructive migrations, backfills)
  - `security_auth_payments` (auth, RBAC/ACL, JWT/OAuth, encryption, Stripe/billing, untrusted input/SQLi/XSS)
  - `concurrency_distributed` (async races, locks, queues, idempotency, caching invalidation, multi-tenant isolation)
  - `systems_memory_perf` (Rust `unsafe`/lifetimes, C++/native FFI, hot-path performance, memory leaks, complex query optimization)
  - `breaking_public_api` (versioned APIs, SDK contracts, backward compatibility)
  - `cross_model_audit` (auditing code written by a faster/cheaper model)

### Step 3: Run the Deterministic Evaluator (With Calibration)
Run `scripts/advisor.py evaluate` via stdin (or `--input <file>`) so the risk math, hard gates, model transitions, and calibration history are computed deterministically:

```bash
python3 /home/mohammad/.agents/skills/app-model-advisor/scripts/advisor.py evaluate <<'EOF'
{
  "task_name": "Build multi-tenant SaaS billing + dashboard (Next.js + Postgres)",
  "stack": "TypeScript / Next.js / PostgreSQL",
  "phases": [
    {
      "name": "Phase 1: Schema, tenant isolation & billing architecture",
      "phase_type": "architecture",
      "blast_radius": 3,
      "coupling": 3,
      "novelty": 2,
      "verification_strength": 0,
      "risk_flags": ["db_migration", "security_auth_payments", "concurrency_distributed"]
    }
  ]
}
EOF
```

### Step 4: Present the Recommendation Clearly
Always output using this exact structure:
1. **Executive Choice (Two Options):**
   - **Option A — Manual Phase Switching (Maximum Accuracy & Quota Control):** Exact model sequence across phases.
   - **Option B — Single-Session Hands-Off (`Orchestrator`):** Whether `Orchestrator (Carbon)` or `Orchestrator (Neon)` fits best if the user prefers one continuous session.
2. **Phase-by-Phase Routing Table:**
   `| Phase | Recommended Model & Thinking | Switch Reason / Triggered Gates | Evidence Basis |`
   - Explicitly mark **Switch points** (`START`, `KEEP`, `SWITCH UP ↑`, `SWITCH DOWN ↓`).
   - Clearly label **Evidence Basis** on every row: `Prior (uncalibrated, n=0)` vs. `Calibrated (n=X, pass=Y%, avg_rework=Z)`.
3. **Verification & Testing Switch Strategy:**
   - Clearly distinguish **Adversarial Audit** (**switch UP** to `Carbon (Medium)` or `Neon (High)` to catch security, race conditions, logic/edge cases—especially after a faster model wrote the code) vs. **Tool-Gated Testing** (**switch DOWN** to `Hydrogen (High)` or `Neon (Low/Medium)` when the compiler, typechecker, linter, or test suite is the objective oracle).
4. **Calibration Prompt (1 line):**
   - Remind the user they can log the actual outcome afterward to improve future recommendations.

## Logging Outcomes (Empirical Calibration Loop)

Whenever the user reports how a phase or task went, record it:

```bash
python3 /home/mohammad/.agents/skills/app-model-advisor/scripts/advisor.py log \
  --stack "Rust / Axum" \
  --phase-type core_backend_api \
  --recommended "Gemini 4 Neon (Medium)" \
  --actual "Gemini 4 Neon (Medium)" \
  --pass true \
  --rework 0 \
  --quota-feel low \
  --notes "Compiled cleanly after 1 cargo check fix"
```

To inspect accumulated empirical stats:
```bash
python3 /home/mohammad/.agents/skills/app-model-advisor/scripts/advisor.py stats
```

The calibration log is stored outside the skill folder at `~/.gemini/config/model-advisor/general-app-outcomes.jsonl` so it persists across workspaces and skill updates.
