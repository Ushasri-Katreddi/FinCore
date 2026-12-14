# Feature documentation standard

## Master PBI tracker

Use `features.md` as the source for PBI status. Give each PBI an ID, title, user story, scope, dependencies, acceptance criteria, completion evidence, and links to its dated journals.

## Daily journal

Use `features/YYYY-MM-DD_feature.md` with the local session date. Add a PBI heading for each item worked on that day. Link back to the corresponding tracker entry.

- Maintain a work log of each meaningful action taken for the PBI. Capture the objective, files changed, behavior added or reviewed, checks run, and any blockers or retries that affected the outcome.
- For each material decision, capture the alternatives, the chosen approach and why, and its trade-offs. Mark unresolved choices as open.
- Link the study guide for each topic covered.
- Record verification actually performed and its outcome. Keep pending checks and the next checkpoint explicit.

## Study guides

Keep one topic per Markdown file under `docs/study/`. Use a plain-language explanation, a small FinCore example, trade-offs or failure cases, and a question to check understanding. Link each guide from the study index. At the end of a session, compare the topics discussed with the guides linked from the journal or its study index. Add missing guides and extend existing guides as the topic evolves.
