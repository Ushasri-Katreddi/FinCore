# Low-level design

Low-level design (LLD) turns a component into implementation details. It covers models, method contracts, validation, error cases, storage schema, and tests.

## FinCore example

The current ledger includes `Account`, `Posting`, `JournalEntry`, and `Ledger`. A posting contains an account ID, a debit or credit side, and an amount in integer minor units. A journal entry holds immutable postings and has its own UUID.

1. `Ledger.post()` requires at least two postings and checks that each account is registered.
2. It sums debits and credits independently. If the totals differ, it raises an error and leaves the journal unchanged.
3. If validation passes, it appends an immutable entry. A reversal swaps posting sides and creates a new entry whose `reverses_entry_id` points to the original.

## Proposed PostgreSQL design

### Connect to the local PostgreSQL service

On this Windows setup, PostgreSQL 18 is installed under `C:/Program Files/PostgreSQL/18/bin/`. Use the full path to `pg_isready.exe` to verify that `127.0.0.1:5432` is accepting connections, then use the full path to `psql.exe` to test login interactively. Readiness confirms the server responds. Signing in confirms the role and password work.

### How ledger data enters the database

A Python caller supplies the data today. It registers account UUIDs, creates `Posting` objects with an account UUID, side, and amount in minor units, and groups the postings into a `JournalEntry`. The journal entry checks the balance before the repository receives it. Inside a tenant-scoped transaction, `LedgerRepository.save()` inserts a journal header and then the ordered posting rows. The migration's foreign keys require those rows to refer to accounts and a journal entry in that tenant. A CSV importer or API can later construct the same domain objects from validated input.

Think of the current ledger as a whiteboard and PostgreSQL as a filing cabinet. Closing Python clears the whiteboard. PBI-003 adds a way to put a complete journal entry in the cabinet and read it back later. Each company gets its own section. An entry and all its postings go into the cabinet together, and a reversal is filed as a separate record linked to the original.

Store account definitions, journal entry headers, and postings separately. Give each posting references to its journal entry and account. Scope those references by tenant when introducing multi-tenancy. Write the entry header and all its postings in one database transaction so a failed write leaves no partial entry. Preserve posting order and enforce one reversal per original at the database boundary. The application must also ensure every posted entry balances across all its postings. Test persistence across restarts and rollback with real database integration tests.

### Current ledger schema and relationship keys

```mermaid
erDiagram
    tenants ||--o{ ledger_accounts : owns
    tenants ||--o{ journal_entries : owns
    journal_entries ||--o{ postings : contains
    ledger_accounts ||--o{ postings : receives
    journal_entries o|--o| journal_entries : reverses

    tenants {
        uuid tenant_id PK
    }
    ledger_accounts {
        uuid tenant_id PK, FK
        uuid account_id PK
        text account_code
        text name
    }
    journal_entries {
        uuid tenant_id PK, FK
        uuid entry_id PK
        uuid reverses_entry_id FK "Nullable"
    }
    postings {
        uuid tenant_id PK, FK
        uuid entry_id PK, FK
        integer position PK
        uuid account_id FK
        text side
        bigint amount "Minor units"
    }
```

Fields marked PK together form one composite primary key. The foreign key mappings are:

- `ledger_accounts.tenant_id → tenants.tenant_id`
- `journal_entries.tenant_id → tenants.tenant_id`
- `postings.(tenant_id, entry_id) → journal_entries.(tenant_id, entry_id)`
- `postings.(tenant_id, account_id) → ledger_accounts.(tenant_id, account_id)`
- `journal_entries.(tenant_id, reverses_entry_id) → journal_entries.(tenant_id, entry_id)`

Join on every column in the foreign key. The tenant field in each composite reference keeps the related records in the same tenant. A reversal can point to one original, and the unique constraint allows at most one reversal for each original within a tenant. Account codes are unique per tenant. Posting amounts are positive integer minor units, sides are debit or credit, and positions are nonnegative. The SQL relationships allow an entry to have zero postings. The Python journal model requires at least two and equal debit and credit totals.

See the [initial ledger migration](../../db/migrations/001_ledger_schema.sql) for the definitions and row-level security policies.

## Trade-offs

### Migration, models, and connection setup

The SQL migration defines the tables, constraints, and row-level security policies PostgreSQL must enforce. `ledger.py` contains Python domain models that express accounting rules. A later persistence adapter will map those models to database rows and use a connection configured at runtime. SQLAlchemy models can provide that mapping and Alembic can run versioned migrations when we introduce those tools.

For local development, the adapter can read a connection string such as `FINCORE_DATABASE_URL` from the environment. The runtime role should have only the permissions needed for ledger operations and should be subject to row-level security. Schema migrations can run under a separate role with schema-changing permissions.

### Database file layout

Keep one migration history under `db/migrations/`. As the adapter is built, place shared engine and session setup in `db/session.py`, ledger table mappings in `db/models/ledger.py`, and ledger read and write operations in `db/ledger_repository.py`. Keep accounting rules in `ledger.py` and real PostgreSQL tests under `tests/integration/`. Add each file when its responsibility first appears. The application operation owns the transaction boundary so the repository can save a journal header and its postings together.

The first adapter uses SQLAlchemy Core table mappings. Apply the SQL migration separately because it owns the constraints and row-level security policies. Inside `tenant_transaction(engine, tenant_id)`, create `LedgerRepository(session, tenant_id)` using the same trusted tenant ID. Provision the tenant first. When registering an account, pass the account UUID and its human-readable code, for example `repo.add_account(cash_id, Account("cash", "Cash"))`. Use `str(cash_id)` in postings that will be persisted. A later `repo.get(entry_id)` restores the original entry UUID and posting order.

The [initial PostgreSQL migration](../../db/migrations/001_ledger_schema.sql) uses composite foreign keys. A posting references its account by both tenant ID and account UUID, so knowing another tenant's account UUID is insufficient to create a valid reference. Row-level security restricts visible and writable rows by transaction tenant context. That context must come from trusted application code on a restricted database connection.

The current in-memory model keeps the accounting rules easy to exercise with unit tests. Database persistence adds migrations, transaction boundaries, constraints, and integration checks. Schema and transaction details are proposals for the persistence phase.

## Check your understanding

If writing the second posting fails, what state should a subsequent ledger read return?

[High-level design](high-level-design.md) · [Study guide index](README.md)
