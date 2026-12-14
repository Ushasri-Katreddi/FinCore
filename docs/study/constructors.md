# Constructors

## What it is

Python calls `__init__` to initialize an instance. Validate inputs at this boundary so a successfully initialized wallet starts in a usable state.

## FinCore example

An opening balance of zero is valid. An opening balance of −1 should cause creation to fail.

Keeping the opening balance as initial state gives a new wallet an empty movement history. Two new wallets must have independent histories. Opening-balance validation also differs from deposit validation because zero is allowed only for the opening balance.

The wallet constructor raises `TypeError` for an unsupported input type and `ValueError` for a negative integer. The distinction signals whether a caller supplied the wrong kind of value or an integer outside the allowed range.

## Trade-offs

A factory can help if creation needs several steps or dependencies. Direct construction is sufficient for a wallet with local state.

## Check your understanding

Which constructor inputs would you test and why?

[Study guide index](README.md)
