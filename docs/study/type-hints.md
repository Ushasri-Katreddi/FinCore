# Type hints

## What it is

Type hints communicate expected inputs and outputs to readers and static tooling. Python does not enforce annotations when a function is called.

## FinCore example

Annotating an amount as `int` still allows an unchecked caller to pass a string. Booleans also require care because `bool` is a subclass of `int`.

## Trade-offs

Runtime validation enforces the domain contract. Static tools catch mistakes earlier in code they can analyze.

## Check your understanding

Why should a test pass `True` as a deposit amount?

[Study guide index](README.md)
