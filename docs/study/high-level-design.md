# High-level design

High-level design (HLD) describes the major components, their responsibilities, and how data moves between them. It also records decisions about storage, trust boundaries, deployment, and failure handling.

## FinCore system design

FinCore gives a fintech's integration engineers an API for simulated payments and gives finance operations teams a way to compare expected and reported settlement.

```mermaid
flowchart LR
    Client[Integration client] --> API[FastAPI with authentication and tenant checks]
    Ops[Finance operations] --> API
    API --> Payments[Payments module]
    Payments --> Provider[Simulated provider]
    Payments --> Ledger[Ledger module]
    Ledger --> DB[(PostgreSQL)]
    API --> Recon[Reconciliation module]
    Provider --> File[Settlement file]
    File --> Recon
    Recon --> DB
```

The API and the three modules form one proposed deployable, a modular monolith. The simulated provider represents an external boundary. PostgreSQL is the proposed authority for sandbox postings. Reconciliation compares expected settlements with imported provider records and returns matches and exceptions. Provider records retain their source references so an operator can trace a discrepancy back to its evidence.

## Trade-offs

One deployable makes local development and debugging manageable on an 8 GB laptop. Explicit module boundaries keep payment state, accounting, and reconciliation understandable. Separate services would introduce network failure and coordination costs. Add durable background processing when work must survive a request or restart. The proposed MVP uses one currency, one simulated provider, and one settlement file format. A dashboard, ML risk scoring, and evidence-backed Copilot can consume the backend capabilities later.

## Check your understanding

Which module owns journal entries, and which module explains why a provider settlement failed to match?

[Low-level design](low-level-design.md) · [Study guide index](README.md)
