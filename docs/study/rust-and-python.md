# Rust and Python for FinCore

FinCore plans to use React with TypeScript for the reconciliation UI and Python for the backend. The existing Python ledger and PostgreSQL persistence give us a working base for CSV import.

OpenAI announced the Rust rewrite of its TypeScript Codex CLI in May 2025. Its stated goals included standalone distribution, native sandbox integration, lower memory overhead, and an extensible protocol. Those goals concern the software that runs on the developer's machine and coordinates model calls. [Codex CLI announcement](https://github.com/openai/codex/discussions/1174)

Rust can offer efficient native execution, compile-time memory safety in safe Rust, and useful concurrency guarantees. Python lets us reuse existing domain code and work directly with libraries for analysis and model experimentation. Adding Rust introduces a second build and deployment toolchain. For FinCore, measure CSV parsing, normalization, and PostgreSQL writes separately. If parsing becomes the dominant CPU cost, compare a small Rust implementation against the same Python workload using throughput and peak memory.
