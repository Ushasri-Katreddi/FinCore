# Classes and objects

## What it is

A class defines behavior and the shape of state. An object is one instance with its own state.

## FinCore example

Wallet A and wallet B use the same operations, but a deposit into A must leave B unchanged.

## Trade-offs

A class keeps related state and behavior together. Functions that return new state are also viable if callers manage that state explicitly.

## Check your understanding

How would you detect history accidentally shared between two wallet objects?

[Study guide index](README.md)
