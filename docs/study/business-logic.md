# Business logic

## What it is

Business logic defines which operations are allowed and how valid operations change state.

## FinCore example

A zero opening balance is allowed, but a zero deposit is rejected. A transfer checks the source, destination, and amount before either wallet changes.

## Trade-offs

A source-wallet method is easy to discover. A standalone operation makes both wallets explicit. Either design needs a single owner for the transfer rules.

## Check your understanding

Who should coordinate a transfer in your design, and why?

[Study guide index](README.md)
