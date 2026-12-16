# Repository map

- [AGENTS.md](../AGENTS.md) defines workspace engineering rules.
- [.gitignore](../.gitignore) excludes local credentials, private data directories, database artifacts, and development output.
- [features.md](../features.md) tracks PBIs, acceptance criteria, completion evidence, and journals.
- [features/](../features/) contains dated work and decision journals.
- [docs/standards/](standards/feature-documentation.md) defines the tracker, journal, and study guide conventions.
- [docs/study/](study/README.md) indexes technical guides, including wallet foundations, double-entry accounting, and future Copilot design topics.
- [wallet.py](../wallet.py) defines wallet construction, deposits, withdrawals, transfers, and immutable movement history.
- [test_wallet.py](../test_wallet.py) verifies construction, movement outcomes, history protection, and both sides of transfers.
- [ledger.py](../ledger.py) defines account registration, postings, immutable journal entries, and linked reversals.
- [test_ledger.py](../test_ledger.py) verifies registration, balanced posting, distinct entry IDs, and reversal behavior.
- [test_ledger_postgres.py](../test_ledger_postgres.py) exercises the repository under a restricted PostgreSQL role against a local test database.
- [db/migrations/](../db/migrations/001_ledger_schema.sql) holds PostgreSQL schema migrations. The first migration defines tenant-scoped ledger tables and row-level security policies.
- [db/session.py](../db/session.py) configures the PostgreSQL engine and sets tenant context per transaction.
- [db/models/ledger.py](../db/models/ledger.py) maps ledger tables for SQLAlchemy queries.
- [db/ledger_repository.py](../db/ledger_repository.py) saves and loads ledger records using a caller-owned transaction.
- [db/demo/001_synthetic_sale.sql](../db/demo/001_synthetic_sale.sql) inserts and displays a synthetic sale under the restricted role in pgAdmin.
- [requirements.txt](../requirements.txt) lists the Python database dependencies.

## Active checkpoint

The [language trade-offs guide](study/rust-and-python.md) documents the planned TypeScript frontend and when to consider Rust for a measured backend bottleneck.

The study guides include proposed FinCore architecture and ledger implementation details. [High-level design](study/high-level-design.md) · [Low-level design](study/low-level-design.md)

PBI-001 is closed. PBI-002 implementation is verified by nine ledger tests. The developer walkthrough is pending.

PBI-003 is closed. The migration and save/load adapter passed live PostgreSQL checks for persistence across reconnection, reversals, rollback, tenant isolation, and update/delete denial. The [database setup walkthrough](../features/2026-12-15_feature.md) records the restricted-role setup and verification.
