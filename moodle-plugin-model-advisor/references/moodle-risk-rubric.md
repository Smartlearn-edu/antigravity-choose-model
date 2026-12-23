# Moodle plugin advisor: facts and rules

Report facts only. The script computes every score.

| Fact | Value |
| :--- | :--- |
| `phase_type` | architecture, db_schema_upgrade, security_capabilities, core_backend_api, privacy_backup_api, mobile_app, frontend_amd_mustache, forms_settings_crud, boilerplate_lang, verification_audit, verification_tests |
| `kind` | cosmetic, internal, feature |
| `files` | number of files the phase changes |
| `layers` | number of layers touched (layers: db/XMLDB, PHP classes, External API, Mustache/AMD, tasks, Privacy/Backup, mobile) |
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

## Moodle mapping
- Bulk queries or loops over courses, users or records: `n_plus_one`.
- Privacy API or Backup/Restore: `privacy_backup`.
- Moodle 5.x deprecations, Bootstrap 5 changes, new hooks: `core_compat`.
- `db/install.xml` or `db/upgrade.php` changes: `db_schema`; data moved in upgrade steps: `data_backfill`.
- `db/access.php`, `require_capability`, context checks: `auth`.
- Request parameters, file uploads, External API input: `untrusted_input`.
- Adhoc/scheduled tasks or locks on shared rows: `concurrency`.
- Functions or hooks other plugins call: `public_api`.
- `static_types` is normally false for PHP unless PHPStan runs. `tests_cover` is true only if PHPUnit/Behat tests exercise this behaviour.
