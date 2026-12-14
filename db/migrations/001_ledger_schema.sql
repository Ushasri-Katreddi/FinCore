BEGIN;

CREATE TABLE tenants (
    tenant_id uuid PRIMARY KEY
);

CREATE TABLE ledger_accounts (
    tenant_id uuid NOT NULL REFERENCES tenants (tenant_id),
    account_id uuid NOT NULL,
    account_code text NOT NULL CHECK (btrim(account_code) <> ''),
    name text NOT NULL CHECK (btrim(name) <> ''),
    PRIMARY KEY (tenant_id, account_id),
    UNIQUE (tenant_id, account_code)
);

CREATE TABLE journal_entries (
    tenant_id uuid NOT NULL REFERENCES tenants (tenant_id),
    entry_id uuid NOT NULL,
    reverses_entry_id uuid,
    PRIMARY KEY (tenant_id, entry_id),
    UNIQUE (tenant_id, reverses_entry_id),
    CHECK (reverses_entry_id <> entry_id),
    FOREIGN KEY (tenant_id, reverses_entry_id)
        REFERENCES journal_entries (tenant_id, entry_id)
);

CREATE TABLE postings (
    tenant_id uuid NOT NULL,
    entry_id uuid NOT NULL,
    position integer NOT NULL CHECK (position >= 0),
    account_id uuid NOT NULL,
    side text NOT NULL CHECK (side IN ('debit', 'credit')),
    amount bigint NOT NULL CHECK (amount > 0),
    PRIMARY KEY (tenant_id, entry_id, position),
    FOREIGN KEY (tenant_id, entry_id)
        REFERENCES journal_entries (tenant_id, entry_id),
    FOREIGN KEY (tenant_id, account_id)
        REFERENCES ledger_accounts (tenant_id, account_id)
);

-- The application must set this value from authenticated tenant context
-- for each transaction and connect as a restricted role.
ALTER TABLE tenants ENABLE ROW LEVEL SECURITY;
ALTER TABLE tenants FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON tenants
    USING (tenant_id = NULLIF(current_setting('fincore.tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('fincore.tenant_id', true), '')::uuid);

ALTER TABLE ledger_accounts ENABLE ROW LEVEL SECURITY;
ALTER TABLE ledger_accounts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON ledger_accounts
    USING (tenant_id = NULLIF(current_setting('fincore.tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('fincore.tenant_id', true), '')::uuid);

ALTER TABLE journal_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE journal_entries FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON journal_entries
    USING (tenant_id = NULLIF(current_setting('fincore.tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('fincore.tenant_id', true), '')::uuid);

ALTER TABLE postings ENABLE ROW LEVEL SECURITY;
ALTER TABLE postings FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON postings
    USING (tenant_id = NULLIF(current_setting('fincore.tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('fincore.tenant_id', true), '')::uuid);

COMMIT;
