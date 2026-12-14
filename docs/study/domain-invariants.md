# Domain invariants

## What it is

An invariant is a condition that holds across valid state changes.

## FinCore example

From balances 1000 and 250, a transfer of 300 results in 700 and 550. Both totals equal 1250. A rejected transfer preserves both balances and histories.

## Trade-offs

Check expected rejection conditions before changing state in the single-threaded exercise. Durable atomicity and concurrent writers require a persistence transaction and concurrency controls later.

## Check your understanding

The transfer prepares both balances and history entries before applying changes. If appending the destination's history entry fails, it removes the source entry before propagating the error. Both balance updates happen after both entries are recorded. This ordering is designed for the single-threaded exercise. Concurrent access will need an explicit synchronization or database transaction boundary.

For an in-memory transfer, check each wallet's balance and history. After moving 300 from a wallet with 1000 to one with 250, the expected balances are 700 and 550. The outgoing and incoming records should share a reference. From the original state, attempting to transfer 1001 should leave both wallets exactly as they were. These checks express business rules that also apply when balances come from a database-backed ledger. Database tests will need to exercise rollback and concurrent requests as well.

Why does checking only the combined balance miss some transfer bugs?

[Study guide index](README.md)
