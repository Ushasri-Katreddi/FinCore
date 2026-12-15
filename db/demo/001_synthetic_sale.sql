-- Run the entire script in pgAdmin while connected to fincore_test.
BEGIN;
SET LOCAL ROLE fincore_app;
SET LOCAL fincore.tenant_id = 'a1500300-0000-4000-8000-000000000001';

DO $demo$
DECLARE
    demo_tenant constant uuid := 'a1500300-0000-4000-8000-000000000001';
    demo_entry constant uuid := 'a1500300-0000-4000-8000-000000000003';
    cash_account constant uuid := 'a1500300-0000-4000-8000-000000000004';
    revenue_account constant uuid := 'a1500300-0000-4000-8000-000000000005';
BEGIN
    IF current_database() <> 'fincore_test' OR current_user <> 'fincore_app' THEN
        RAISE EXCEPTION 'Connect to fincore_test and run as fincore_app';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM public.journal_entries
        WHERE tenant_id = demo_tenant AND entry_id = demo_entry
    ) THEN
        INSERT INTO public.ledger_accounts (tenant_id, account_id, account_code, name)
        VALUES
            (demo_tenant, cash_account, 'cash_sql_demo', 'Cash'),
            (demo_tenant, revenue_account, 'revenue_sql_demo', 'Sales Revenue');

        INSERT INTO public.journal_entries (tenant_id, entry_id)
        VALUES (demo_tenant, demo_entry);

        INSERT INTO public.postings (tenant_id, entry_id, position, account_id, side, amount)
        VALUES
            (demo_tenant, demo_entry, 0, cash_account, 'debit', 30000),
            (demo_tenant, demo_entry, 1, revenue_account, 'credit', 30000);
    END IF;
END;
$demo$;

SELECT current_user AS effective_role,
       p.entry_id, a.name AS account, p.side, p.amount AS paise,
       ROUND(p.amount / 100.0, 2) AS rupees
FROM public.postings AS p
JOIN public.ledger_accounts AS a
  ON a.tenant_id = p.tenant_id AND a.account_id = p.account_id
WHERE p.tenant_id = 'a1500300-0000-4000-8000-000000000001'
  AND p.entry_id = 'a1500300-0000-4000-8000-000000000003'
ORDER BY p.position;

COMMIT;
