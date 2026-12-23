# General app advisor: facts and rules

Report facts only. The script computes every score.

| Fact | Value |
| :--- | :--- |
| `phase_type` | architecture, db_migration_data, security_auth_payments, concurrency_systems, core_backend_api, frontend_complex_ui, crud_standard_ui, boilerplate_docs_i18n, verification_audit, verification_tests |
| `kind` | cosmetic, internal, feature |
| `files` | number of files the phase changes |
| `layers` | number of layers touched (layers: database, backend, API, frontend, queue/cache, external service) |
| `precedent` | exact (copy a file in the repo), similar, none |
| `requirements_clear` | true / false |
| `static_types` | true if a compiler or type checker runs |
| `tests_cover` | true only if existing automated tests check this behaviour |
| `touches` | list from: db_schema, data_backfill, auth, payments, untrusted_input, concurrency, public_api, memory_perf, n_plus_one, privacy_backup, core_compat |

## Rules
- Risk = 2 x blast + coupling + novelty - verification. Only `touches` sets a minimum tier.
- An audit goes one tier above the builder (up to Neon High) and is never weaker than it.
- A tier fails when n >= 3 and pass rate < 65% or average rework >= 1.5 (last 10 runs). The script climbs until a tier is not failing.
- It moves down to the cheapest tier with a healthy record (3 runs, or 5 to go below a gate), and suggests a trial (`try_cheaper`) after 5 healthy runs on low-blast work.
- Model names and order live in `config.json`. The order is an assumption; test it with your own logs.
