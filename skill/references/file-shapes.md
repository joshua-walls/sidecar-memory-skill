# Sidecar File Shapes

Use these shapes for v2 sidecars. Existing legacy sidecars with only `AGENTS.md`, `context.md`, `decisions.md`, and `tasks.md` remain valid read targets.

## Root Directory

```text
sidecars/
├── registry.jsonl
├── taxonomy.yaml
├── aliases.yaml
└── <project>.codex/
```

## Project Directory

```text
<project>.codex/
├── sidecar.yaml
├── AGENTS.md
├── context.md
├── decisions.md
├── tasks.md
├── categories/
│   └── <category>.md
└── threads/
    ├── active/
    ├── waiting/
    ├── blocked/
    ├── closed/
    └── superseded/
```

## sidecar.yaml

```yaml
project: example-project
aliases:
  - example app
  - example workspace
root_paths:
  - /path/to/example-project
authority:
  primary: current project content
  sidecar_role: operational memory only
default_category: triage
active_threads:
  - t-20260617-sidecar-memory-v2
updated_at: 2026-06-17
```

## registry.jsonl

Each line is one JSON object. Keep it short so routing is cheap.

```json
{"project":"example-project","sidecar_path":"/path/to/sidecars/example-project.codex","aliases":["example app","example workspace"],"root_paths":["/path/to/example-project"],"active_threads":["t-20260617-sidecar-memory-v2"],"hot_summary":"Example project operational memory.","updated_at":"2026-06-17"}
```

## Thread File

```markdown
---
thread_id: t-20260617-sidecar-memory-v2
project: sidecar-memory
category: architecture
topic: sidecar-memory-v2
ideas:
  - token-economy
  - thread-isolation
related_categories:
  - operations
status: active
confidence: high
created_at: 2026-06-17
updated_at: 2026-06-17
---

## Current State

- Status: active
- Next action: implement v2 skill artifact.
- Blockers: none.
- Relevant files: `SKILL.md`, `references/`, `scripts/`.

## Working Notes

Keep only current, useful work notes here. Promote durable outcomes upward.
```

## Closure Card

Closed thread files should start with this compact card after frontmatter.

```markdown
## Closure Card

- Final status: closed
- Outcome: <one-line outcome>
- Promoted facts: <context.md entries or none>
- Promoted decisions: <decisions.md entries or none>
- Updated categories: <category files or none>
- Unresolved links: <follow-up threads/blockers or none>
- Closed at: YYYY-MM-DD
```

## Category Summary

```markdown
# <Category>

## LLM Card

- Purpose: compact warm memory for `<category>`.
- Read when: a thread routes to this category or searches match it.
- Token tier: warm.
- Updated: YYYY-MM-DD.

## Current Summary

- <durable category-level summary>

## Active Threads

- t-YYYYMMDD-slug: <one-line state>
```

## Legacy Shape

When only legacy files exist:

```text
<project>.codex/
├── AGENTS.md
├── context.md
├── decisions.md
└── tasks.md
```

Read legacy sidecars conservatively: `AGENTS.md` first, then targeted search in `tasks.md`, `context.md`, and `decisions.md`.
