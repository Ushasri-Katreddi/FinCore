# Encapsulation

## What it is

Expose operations that preserve the rules of an object and control how callers observe its state.

## FinCore example

Returning the internal history list would let a caller erase entries. A snapshot with immutable records protects both the collection and the entries.

## Trade-offs

Copying a list protects the container but can still expose mutable records. An immutable snapshot costs a copy when read.

## Check your understanding

What could a caller still change if a tuple contains dictionaries?

[Study guide index](README.md)
