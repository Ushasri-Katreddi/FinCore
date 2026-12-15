# FinCore PBI tracker

## PBI-001 · In-Memory Financial Wallet Engine

**Status** — Closed on December 11, 2026. All 12 unit tests passed.

**User story** — As a developer testing simulated financial flows, I want to open wallets and move funds so I can verify balance and history changes.

**Dependencies and scope** — Python and a unit test runner. In-memory, single-currency, single-threaded domain behavior. Database persistence, HTTP, concurrent writes, and ledger postings are later scope.

### Acceptance criteria

- Accept nonnegative integer opening balances. Reject negative balances, floats, strings, and booleans.
- Deposit, withdraw, and transfer positive integer amounts. Reject invalid amounts and distinguish insufficient funds. Spending the exact available balance succeeds.
- Transfers between distinct wallets preserve their combined balance. Reject self-transfers.
- Record successful movements in order. Use a shared transfer reference and protect published history from mutation.
- Rejected operations preserve all affected balances and histories. Unit tests cover success, invalid inputs, insufficient funds, exact balances, history protection, and both sides of a transfer.

### Completion

Reviewed the wallet rules against the implementation and tests. The developer confirmed the successful transfer balances. The remaining rollback path is documented in the closing walkthrough.

- [2026-12-08 feature journal](features/2026-12-08_feature.md)
- [2026-12-09 feature journal](features/2026-12-09_feature.md)
- [2026-12-10 feature journal](features/2026-12-10_feature.md)
- [2026-12-11 feature journal](features/2026-12-11_feature.md)
- [Study guides](docs/study/README.md)

## PBI-002 · Double-Entry Ledger Foundations

**Status** — Implementation verified. All 21 unit tests pass. Developer walkthrough is pending before closure.

**User story** — As a developer testing simulated financial flows, I want to record balanced journal entries so I can trace where funds came from and where they went.

**Scope and dependencies** — Define the accounting rules and implement an in-memory, single-currency ledger after PBI-001. Use integer minor units. PostgreSQL persistence, concurrency controls, and APIs belong to later work.

### Acceptance criteria

- Define ledger accounts and record a journal entry with debit and credit postings.
- Accept an entry only when its debits and credits balance. Reject invalid or unbalanced entries without changing the ledger.
- Keep posted entries immutable. Correct an entry with a separate reversal linked to the original.
- Verify balanced posting, rejected entries, and reversals with unit tests.

**Completion** — Tests pass and the developer can explain how postings balance, why a reversal preserves history, and how a balance follows from the postings.

- [December 10 planning note](features/2026-12-10_feature.md#pbi-002--double-entry-ledger-foundations)
- [December 11 design checkpoint](features/2026-12-11_feature.md#pbi-002--double-entry-ledger-foundations)
- [Linked reversal implementation](features/2026-12-11_feature.md#linked-reversals)
- [December 14 system design notes](features/2026-12-14_feature.md)

## PBI-003 · PostgreSQL Ledger Persistence and Tenant Isolation

**Status** — Active. Initial migration applied to local PostgreSQL. The Python save/load adapter is implemented. Live save/load, rollback, reversal, and tenant isolation checks are pending.

**User story** — As a finance operator, I want my organization's journal entries and reversals to survive restarts and stay private to my organization.

### Acceptance criteria

- Persist ledger accounts, balanced journal entries, ordered postings, and linked reversals across application restarts.
- Commit an entry and its postings together. A failed write leaves no partial entry.
- Reject cross-tenant references and verify tenant isolation as a restricted application role.
- Verify reversal and append-only guarantees with PostgreSQL integration tests.

- [December 14 schema checkpoint](features/2026-12-14_feature.md#pbi-003--postgresql-ledger-persistence-and-tenant-isolation)
- [December 15 database setup walkthrough](features/2026-12-15_feature.md)
