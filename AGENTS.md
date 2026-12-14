# Engineering rules

- State material assumptions, trade-offs, and verification steps before significant changes. Ask when an ambiguity changes the scope or acceptance criteria.
- Use the simplest implementation that meets the active PBI. Keep diffs scoped, follow existing conventions, and remove unused code introduced by your change.
- Work within this workspace using original code and synthetic data. Keep secrets, customer records, and local configuration out of Git and logs.
- Use zero-cost local tooling. Treat Azure as a reference architecture. Obtain approval before destructive operations or pushing to a remote.
- Keep business logic independent of deployment providers. Introduce integrations and abstractions when an assigned requirement needs them.
- Follow the [feature documentation standard](docs/standards/feature-documentation.md) for every daily journal at `features/YYYY-MM-DD_feature.md`. Link each journal from the master PBI tracker in `features.md`.
- Save technical learning explanations from chat in Markdown under `docs/`. Update the relevant guide as a topic evolves, and link the saved material in the chat response so it is easy to revisit.
- Update the [repository map](docs/repository-map.md) whenever project files are added, moved, removed, or change responsibility. Record the active PBI checkpoint and distinguish verified work from pending checks.
- Review staged changes, use Conventional Commits, and verify relevant tests, lint, and formatting before handoff.
- Make one local commit per verified feature or coherent checkpoint. Put the PBI ID, what changed, why, and how it was verified in the commit body so the history maps back to the tracker.
- When you change code, show the relevant added or modified code in the handoff, link to its file, and explain what behavior it implements and how it was verified.

The scope and verification rules adapt the Karpathy-inspired guidance maintained by Multica.
