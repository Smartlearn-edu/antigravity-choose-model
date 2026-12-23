# General Software & App Risk Rubric

This reference defines the observable risk axes, stack-aware oracle rules, hard escalation gates, and verification-switching rules used by `app-model-advisor`.

## 1. Observable Risk Axes (0–3 Scale)

Score each phase strictly from concrete facts in the plan:

### `blast_radius` (Irreversibility & Failure Cost)
- **0 (Trivial):** Copy, comments, CSS polish, static docs, simple config. Instantly reversible.
- **1 (Low):** Isolated UI component, non-critical helper, internal admin page, dev tooling.
- **2 (Medium):** Core feature logic, API contracts, client state flows, third-party integrations.
- **3 (Critical):** Production DB migrations/backfills, authentication/authorization/RBAC, payments/billing, cryptography, multi-tenant data isolation, destructive operations, public breaking APIs.

### `coupling` (Simultaneous Cross-Layer State)
- **0 (Isolated):** Single file or independent mechanical files.
- **1 (Local):** 2–3 files within one module/layer.
- **2 (Multi-layer):** 2–3 interacting layers (e.g., DB model + API route + frontend component).
- **3 (System-wide):** 4+ layers or services interacting (e.g., DB + backend + async worker/queue + cache + frontend + auth).

### `novelty` (Ambiguity & Codebase Precedent)
- **0 (Mechanical):** Exact pattern already exists in the repo; copy-and-adapt.
- **1 (Routine):** Well-known stack pattern (REST/GraphQL CRUD, standard React/Vue form, EF Core/Prisma query).
- **2 (Moderate):** Custom business rules, complex UI interactions, non-trivial state machine, or new integration.
- **3 (High):** Greenfield architecture, ambiguous requirements, novel algorithm, complex concurrency/distributed protocol, or unfamiliar framework internals.

### `verification_strength` (Automated Oracle Quality)
*Higher verification strength REDUCES the required model tier because fast feedback loops catch mistakes cheaply.*
- **3 (Strong oracle):** Strict static compiler/typechecker (`rustc`, `tsc --strict`, C#/.NET, Go) **plus** automated unit/integration tests that directly verify the behavior.
- **2 (Good oracle):** Static types or linter + partial tests, or clear deterministic runtime output.
- **1 (Weak oracle):** Dynamic language (PHP/JS/Python) with no/minimal tests, or subtle runtime/visual behavior that passes basic smoke tests.
- **0 (No oracle):** Pure architecture design, security threat modeling, concurrency invariants, or production data-migration safety.

## 2. Stack-Aware Oracle Notes

Different tech stacks shift `verification_strength` in predictable ways:
- **Rust / Go / C# (.NET) / strict TypeScript:** Strong compile-time checks raise `verification_strength` for routine implementation (making `Neon (Medium)` or `Hydrogen (High)` very effective for CRUD/refactoring), **except** for Rust `unsafe`/complex async lifetimes or subtle concurrency where reasoning depth still dominates (`systems_memory_perf` / `concurrency_distributed` gates).
- **PHP / JavaScript / Python (untyped or loosely typed):** Lower compile-time safety means bugs hide until runtime—unless PHPStan/Mypy + tests exist, treat `verification_strength` as `1` rather than `2–3` for non-trivial logic.

## 3. Hard Escalation Gates

| Flag | Minimum Floor | Why |
| :--- | :--- | :--- |
| `db_migration` | `Gemini 4 Carbon (Medium)` | Schema changes, index locks, and data backfills are hard or impossible to reverse safely. |
| `security_auth_payments` | `Gemini 4 Neon (High)` (or `Carbon (Medium)` if `blast_radius == 3`) | Auth bypasses, tenant leaks, injection, and billing bugs fail silently and carry severe cost. |
| `concurrency_distributed` | `Gemini 4 Carbon (Medium)` | Race conditions, deadlocks, idempotency, and cache invalidation rarely show up in simple tests. |
| `systems_memory_perf` | `Gemini 4 Neon (High)` (or `Carbon (Medium)` if `blast_radius == 3`) | `unsafe` Rust, memory leaks, native FFI, and query-plan optimization need deep invariant tracking. |
| `breaking_public_api` | `Gemini 4 Neon (High)` | Backward-compatibility contracts affect external callers permanently. |
| `cross_model_audit` | At least `Gemini 4 Neon (High)` (or `Carbon (Medium)` if `blast_radius == 3`) | Reviewing code with a stronger model than the implementer breaks confirmation bias. |

## 4. Verification & Testing Model Switching

Always choose the verification model based on **what kind of verification** is happening:
1. **Adversarial Audit (`verification_audit`):** Checking for security flaws, tenant isolation, race conditions, edge cases, N+1 queries, or migration safety. **Switch UP** to `Gemini 4 Carbon (Medium)` (critical blast radius) or `Gemini 4 Neon (High)` (medium blast radius)—especially when `Hydrogen` or `Neon (Medium)` wrote the code.
2. **Tool-Gated Test & Fix (`verification_tests`):** Running unit/integration/E2E tests, fixing compiler/typechecker/linter errors, or writing straightforward test cases. **Switch DOWN** to `Gemini 4 Hydrogen (High)` or `Gemini 4 Neon (Low/Medium)` because the compiler and test runner provide an objective oracle.

## 5. Calibration Override Policy

Stored at `~/.gemini/config/model-advisor/general-app-outcomes.jsonl`:
- **`n < 3`:** Report as `Prior (uncalibrated, n=...)`.
- **`n >= 3` and (`pass_rate < 65%` or `avg_rework >= 1.5`):** Escalate +1 tier automatically and cite your empirical data.
- **`n >= 3` and healthy pass rate:** Report `Calibrated (n=X, pass=Y%, avg_rework=Z)`.
