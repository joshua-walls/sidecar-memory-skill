# Taxonomy

Use one controlled primary `category` per thread. Use `topic`, `ideas`, and `related_categories` for specificity and overlap.

## Starter Categories

- `architecture`: system shape, structure, data model, design rules, taxonomy, interfaces.
- `implementation`: building or changing concrete files, code, content, or artifacts.
- `research`: source gathering, comparison, discovery, evidence collection.
- `validation`: tests, proof, QA, verification, conflict resolution, acceptance checks.
- `operations`: setup, automation, deployment, environment, tooling, maintenance.
- `content-promotion`: moving drafts/review artifacts into durable or live knowledge.
- `planning`: roadmap, task breakdown, prioritization, strategy.
- `triage`: temporary bucket when category is unclear.

## Topic And Ideas

`topic` names the subject area, such as `api-refactor`, `docs-refresh`, or `sidecar-memory`.

`ideas` are reusable concepts, such as `token-economy`, `source-authority`, `completion-proof`, `cold-start`, or `thread-isolation`.

## Category Governance

- Auto-classify when confidence is high.
- If confidence is medium, proceed and record the reason.
- If confidence is low, use `triage` or ask when shared memory will be affected.
- If no category fits, add a proposed category review item instead of creating a permanent category.
- Promote a proposed category only after reuse or explicit user approval.

## Overlap Rule

Pick one primary category based on ownership of the next action:

- design the system -> `architecture`
- build or edit the thing -> `implementation`
- gather evidence -> `research`
- prove correctness -> `validation`
- manage tooling/environment -> `operations`
- move knowledge live -> `content-promotion`
- decide sequence/scope -> `planning`

Represent secondary meanings with `related_categories` and `ideas`.
