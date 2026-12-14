# Custom exceptions

## What it is

An exception type lets callers act on the reason for a rejection without parsing a message.

## FinCore example

A withdrawal of 0 is invalid. A withdrawal of 101 from a wallet holding 100 has insufficient funds.

## Trade-offs

`ValueError` can handle simple invalid input. A custom exception is useful when the caller must distinguish insufficient funds as a business outcome.

## Check your understanding

Which errors should a caller be able to handle separately?

[Study guide index](README.md)
