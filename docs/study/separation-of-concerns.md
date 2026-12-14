# Separation of concerns

## What it is

Give each part of the system responsibility for a distinct kind of decision.

## FinCore example

The wallet decides whether funds are sufficient. A future HTTP adapter can translate that outcome into a response. PostgreSQL can provide storage and a durable transaction boundary.

In PBI-002, the ledger stores journal entries in a Python list. The list is lost when the process exits. A later persistence PBI can store accounts, journal entries, and postings in PostgreSQL, with one database transaction per journal entry so its header and all postings commit together. The accounting rule that debits must equal credits still applies.

## Trade-offs

A pure Python domain is easy to test locally. Add adapters as real integration needs appear so the initial model stays small.

## Check your understanding

Which rule would still apply if a script and an API both called the wallet?

[Study guide index](README.md)
