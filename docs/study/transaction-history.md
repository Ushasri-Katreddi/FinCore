# Transaction history

## What it is

Transaction history records successful movements in order so a caller can trace changes to a wallet.

## FinCore example

The source records an outgoing movement of 300 and the destination an incoming movement of 300. A shared reference ties the two records to one transfer.

## Trade-offs

Per-wallet history is convenient for this exercise. A future double-entry ledger records balanced postings as the authoritative accounting record.

The wallet appends a frozen record to a private list and returns a tuple snapshot when history is read. The tuple protects the sequence, and frozen records protect the operation and amount fields from ordinary assignment. Taking a snapshot copies the sequence, so the cost grows with the number of entries. A snapshot also stays unchanged after later movements.

## Check your understanding

How could a transfer look correct in both balances while still leaving incorrect history?

[Study guide index](README.md)
