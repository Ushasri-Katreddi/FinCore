# Specialized decision models

## What they do

A decision model selects from supplied options or scores a defined question. Jev is a commercial example that returns choices or scores for typed questions. [Jev evaluation](https://arxiv.org/abs/2609.37647)

## FinCore example

Route an analyst's free-text request to `payment_lookup`, `settlement_report`, `investigation`, or `needs_clarification`. Handle explicit commands with rules. Use a classifier for less structured requests. Check tenant access and permissions in the backend before opening a record or invoking a tool.

## Trade-offs

Compare a local text classifier, a small constrained language model, and Jev as an optional benchmark. Use representative synthetic requests and measure classification errors, escalation rate, large-model call rate, end-to-end p95 latency, and cost per request. Confidence thresholds need validation on the task. Include ambiguous examples and an abstention route.

## Check your understanding

When should a request be sent back for clarification even if one label receives the highest score?

[Study guide index](README.md)
