# Constrained decoding

## What it is

Constrained decoding limits which tokens a model can emit so its response follows allowed choices or a supported schema. It controls response shape. Choosing the correct label still depends on the model and evidence. [vLLM structured outputs](https://github.com/vllm-project/vllm/blob/main/docs/features/structured_outputs.md)

## FinCore example

A small model can route an ambiguous analyst request by emitting one allowed label. For a fixed object, a schema can require a label and an optional evidence reference. The application still verifies that the record exists and that the caller can access it. Ledger posting, reconciliation rules, and permissions stay deterministic.

## Trade-offs

A short label can reduce generated tokens and schema constraints can reduce format retries. The model still processes the prompt and runs inference. Routing easy requests through rules or a smaller model can reduce calls to a general-purpose model. Benchmark the whole path, including escalation, before assuming a latency or cost gain.

## Check your understanding

What could make a schema-valid response wrong, and which checks belong in the backend?

[Study guide index](README.md)
