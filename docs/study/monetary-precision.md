# Monetary precision

## What it is

Store amounts in units that can represent the required values exactly. Define the currency scale before converting a displayed amount.

## FinCore example

At a scale of 100, ₹12.34 is 1234 paise. Adding 1 paisa gives 1235 paise.

## Trade-offs

Integer minor units keep arithmetic simple at a fixed scale. `Decimal` supports decimal arithmetic and needs explicit scale, rounding, conversion, and finite-value rules. Binary floating point approximates many decimal fractions.

## Check your understanding

Where should conversion from a displayed amount to minor units happen?

[Study guide index](README.md)
