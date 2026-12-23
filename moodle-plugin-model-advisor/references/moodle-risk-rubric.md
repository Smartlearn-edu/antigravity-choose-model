# Moodle Plugin Risk Rubric & Decision Rules

This reference defines the exact observable signals, expected-cost economics, hard escalation gates, and verification-switching rules used by `moodle-plugin-model-advisor`.

## 1. Observable Risk Axes (0–3 Scale)

Score each phase strictly from concrete facts in the plan—never vibes.

### `blast_radius` (Irreversibility & Failure Cost)
- **0 (Trivial):** Language strings, docblocks, CSS spacing, comments. Instantly reversible.
- **1 (Low):** Isolated UI template, non-critical settings, helper method with local scope.
- **2 (Medium):** External API contract, plugin business logic, state transitions, AMD JS module behavior, Moodle event handlers.
- **3 (Critical):** `db/install.xml`, `db/upgrade.php` (XMLDB migrations), `db/access.php` / capability checks, `sesskey` / CSRF, raw SQL, file serving (`pluginfile`), Privacy API data deletion, Backup/Restore data integrity.

### `coupling` (Simultaneous Cross-Layer State)
- **0 (Isolated):** 1 file or independent repetitive files (e.g., `lang/en/` + `lang/ar/`).
- **1 (Local):** 2–3 files in one layer (e.g., form class + page script).
- **2 (Multi-layer):** 2–3 layers interacting (e.g., PHP output class + Mustache + AMD JS, or DB table + service class + unit tests).
- **3 (System-wide):** 4+ layers or deep Moodle core subsystem integration (e.g., DB + External API + Moodle Mobile App + Capabilities + Backup/Restore + AMD JS).

### `novelty` (Specification Ambiguity & Precedent)
- **0 (Mechanical):** Exact template/pattern already exists in this plugin or standard Moodle boilerplate.
- **1 (Routine):** Standard Moodle pattern (mform, settings page, simple renderer) with minor customization.
- **2 (Moderate):** New feature combining multiple Moodle APIs, custom data flow, or non-trivial UX/state.
- **3 (High):** Greenfield plugin architecture, ambiguous requirements, subtle Moodle 5.x core APIs/hooks, or complex algorithmic/concurrency logic.

### `verification_strength` (Automated Oracle Quality)
*Note: Higher verification strength REDUCES model requirement because tools catch errors cheaply.*
- **3 (Strong oracle):** Automated PHPUnit/Behat tests + strict PHPCS/moodle-cs + exact spec verify correctness objectively.
- **2 (Good oracle):** Partial unit tests or deterministic validator/linter + straightforward manual check.
- **1 (Weak oracle):** Mostly visual/behavioral or DB-state dependent; easy for subtle bugs (like N+1 queries or missing capability checks) to pass basic smoke tests.
- **0 (No oracle):** Pure architecture/design, security threat modeling, or upgrade-path safety where bugs only surface in production.

## 2. Expected Total Cost Model

We do not optimize for cheapest single turn; we minimize:
$$\text{Expected Cost} = \text{Model Cost} + P(\text{fail}) \times \text{Rework Cost}$$

- When `blast_radius >= 2` or `verification_strength <= 1`, **Rework Cost is high** (broken DB upgrades, subtle Moodle permission bugs, multi-round debugging loops).
- Therefore, paying for `Carbon` or `Neon (High)` upfront is **cheaper in both time and quota** than retrying 3 times with `Hydrogen`.
- Conversely, when `blast_radius <= 1`, `novelty <= 1`, and `verification_strength >= 2`, $P(\text{fail})$ for `Hydrogen`/`Helium` is low and rework is trivial—burning `Carbon` wastes quota for zero accuracy gain.

## 3. Hard Escalation Gates (Moodle-Specific)

Regardless of composite score, these observable flags enforce a minimum floor:

| Flag | Minimum Floor | Why |
| :--- | :--- | :--- |
| `db_migration` | `Gemini 4 Carbon (Medium)` (or `Neon (High)` if trivial single-column add) | XMLDB `install.xml` + `upgrade.php` + savepoints are irreversible on live Moodle sites. |
| `security_auth` | `Gemini 4 Neon (High)` (or `Carbon (Medium)` if `blast_radius == 3`) | Missing `require_capability`, context mismatch, `sesskey`, or `PARAM_*` cleaning causes silent security vulnerabilities. |
| `n_plus_one_risk` | `Gemini 4 Neon (High)` | Bulk SQL (`get_in_or_equal`, JOINs, pre-fetching contexts) requires holding query plans across loops. |
| `privacy_or_backup` | `Gemini 4 Neon (High)` | Moodle GDPR Privacy Provider and Backup2/Restore2 have strict, subtle XML/context mapping contracts. |
| `moodle_core_compat` | `Gemini 4 Neon (High)` | Moodle 5.x deprecations, Bootstrap 5.3 classes, and new PSR-14 hooks trip up smaller models relying on Moodle 3.x/4.x patterns. |
| `cross_model_audit` | At least 1 tier above builder (minimum `Gemini 4 Neon (High)`) | Breaks confirmation bias when reviewing code written by a faster/cheaper model. |

## 4. Verification & Testing Model Switching

Never default to keeping the exact same model for verification without checking the **type** of verification:

1. **Adversarial / High-Rigor Verification (`verification_audit`)**:
   - Auditing for N+1 queries inside loops, capability/context leaks, SQL injection, `sesskey`, `upgrade.php` savepoints, Privacy API completeness, and architectural edge cases.
   - **Rule:** **Switch UP** to `Gemini 4 Carbon (Medium)` (for critical/high-blast-radius plugins) or `Gemini 4 Neon (High)` (for standard plugins). Especially important if `Hydrogen` or `Neon (Medium)` wrote the implementation.
2. **Tool-Gated Verification (`verification_tests`)**:
   - Writing straightforward PHPUnit test boilerplate, running `moodle-plugin-ci` / PHPCS / PHPDoc fixes, fixing deterministic syntax/type/lint failures.
   - **Rule:** **Switch DOWN** to `Gemini 4 Hydrogen (High)` or `Gemini 4 Neon (Low/Medium)` because the test runner / validator acts as an objective oracle.

## 5. Calibration Override Policy

The local calibration log (`~/.gemini/config/model-advisor/moodle-plugin-outcomes.jsonl`) tracks real outcomes per `(phase_type, model)`:
- **`n < 3`:** Insufficient data. Use the theoretical prior and label `Prior (uncalibrated, n=...)`.
- **`n >= 3` and `pass_rate < 65%` or `avg_rework >= 1.5`:** Automatically **escalate** one tier above that model and cite your real failure rate.
- **`n >= 5` and `pass_rate >= 90%` and `avg_rework <= 0.2`:** Confirm that tier is empirically validated (or allow safe downgrade on non-gated phases) and cite your real pass rate.
