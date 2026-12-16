# Reconciliation

## What it is

Reconciliation compares independent records about the same financial activity and surfaces missing or inconsistent facts.

## FinCore example

### Before reconciliation begins

The reconciliation screen can show internal payments and bank statement rows side by side, with their amounts, difference, match status, and source references. A demo can use synthetic records while the import and matching services are being built.

The existing ledger columns describe accounting entries and postings. Reconciliation needs separate import records with a tenant and bank account, source transaction reference when available, date, amount in minor units, currency, direction, and a link to the original file and row. Those fields support the first matching rules when both sources share a reference. Ambiguous matches need review. A proposed import batch records the file's identity and checksum. Local tests can store the batches and normalized rows in `fincore_test` after an import migration is added. Keep file evidence in private storage and link to it from the batch.

In PBI-004, a CSV import reads a spreadsheet-style file, validates its rows, and converts them into records FinCore can compare later. For example, line 2 in `payments.csv` might report an expected ₹500 payment, while line 2 in `bank-statement.csv` reports a ₹480 deposit. FinCore stores the amounts as 50000 and 48000 paise. Evidence tracking keeps the original files and links each imported record to its file and source row, so an analyst can check where each amount came from. A later reconciliation run will decide whether those records match and flag any unexplained difference. Importing a bank statement creates no ledger postings.

An internal payment shows ₹500 and the settlement file shows ₹480. If the file explicitly records a ₹20 fee, the gross and net amounts can be explained. Without that evidence the difference needs review.

Ledger balancing compares total debits and credits within one journal entry. Reconciliation compares the ledger or another internal record with an independent source, such as a bank statement. A balanced entry can still be missing from the bank statement, duplicated in the ledger, or recorded for the wrong amount.

## Trade-offs

Exact reference matching is easy to explain but depends on reliable identifiers. Amount and time windows can suggest candidates that need stronger evidence or review.

## Check your understanding

Why is matching solely on amount risky when many customers paid ₹500?

[Study guide index](README.md)
