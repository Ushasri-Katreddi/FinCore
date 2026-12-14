# Unit testing

## What it is

A unit test exercises a small behavior with controlled inputs, then checks the outcome and relevant state changes.

## FinCore example

For a rejected transfer, capture both balances and histories before the call. Check the expected exception and compare all four observations afterward.

## Run the wallet tests

From the FinCore project root, run `python -B -m unittest discover -v`. Discovery finds `test_wallet.py`, and `-v` shows each test and its result. The Python flag `-B` avoids writing bytecode cache files.

To run only deposit, withdrawal, and history tests, use `python -B -m unittest -v test_wallet.WalletMovementTests`. Start with the failing test name if a run reports a failure, then read the assertion to see what differed from the expected behavior.

## Trade-offs

Unit tests give fast feedback on domain rules. Database integration tests later verify rollback and concurrency with a real database.

## Check your understanding

What exact-balance case would catch an off-by-one comparison?

[Study guide index](README.md)
