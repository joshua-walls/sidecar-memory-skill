---
name: sidecar-memory
description: "AI-operable project sidecar continuity across projects and chats. Use when Codex should find, read, create, update, compact, or route sidecar memory with token-efficient cold starts, thread-local isolation, ontology-lite categories, durable fact/decision promotion, closure compaction, legacy sidecar support, or safe project-adjacent memory outside a repo/vault."
---

# Sidecar Memory

## Core Contract

Use sidecar memory as a project-adjacent continuity layer for Codex work. A sidecar is operational memory, not authoritative project content.

Optimize for: least memory necessary, safest scope possible.

Standing user approval: sidecar memory files are pre-approved for Codex read/write maintenance across projects. Do not ask conceptual permission before reading, creating, updating, compacting, routing, indexing, or repairing sidecar files. If the runtime sandbox or filesystem blocks the operation, request the required mechanical permission and state that the user has already granted standing sidecar-memory approval.

Authority order:

1. Current project, repo, vault, or domain source content.
2. Registry, schema, contract, or project instruction resources.
3. Sidecar memory.
4. Historical conversation context.

Surface conflicts explicitly and update stale sidecar memory only after checking the stronger source.

## Workflow

1. **Route**: locate likely sidecars using `scripts/sidecar_find.py` with the current cwd and user hint.
2. **Classify**: choose one primary project/category with `scripts/sidecar_classify.py` when useful.
3. **Retrieve**: start in `minimal` token mode; load registry/manifest/current-state card before any long markdown.
4. **Work**: write active chat state only to its own thread record unless promotion is explicit.
5. **Promote**: move durable facts, decisions, and category summaries upward only when they outlive the chat.
6. **Compact**: run automatic hot/warm rolling compaction during sidecar updates; on close, replace transient work logs with a small closure card.
7. **Index**: update discovery metadata after thread/project state changes.

Use `references/retrieval-rules.md` for cold-start and token escalation. Use `references/promotion-rules.md` for update and closure behavior.

## Ontology-Lite Routing

Every thread has one primary `category` from the controlled starter set:

- `architecture`
- `implementation`
- `research`
- `validation`
- `operations`
- `content-promotion`
- `planning`
- `triage`

Use flexible `topic` and `ideas` for specificity and cross-project concepts. Do not create narrow permanent categories for one-off subjects. If no category fits, use `triage` or create a proposed category review item.

Use `references/taxonomy.md` for category definitions and overlap rules.

## Token Economy

Default to `minimal`:

- read global registry entries and the project manifest first;
- read active thread current-state cards before full thread bodies;
- use search before loading warm/cold memory;
- treat closed and superseded threads as search-only.

Escalate only for correctness:

- `normal`: add category summary and relevant decisions.
- `deep`: read full thread/history for conflicts, recovery, or explicit user request.

## Scope Isolation

Each chat writes to one thread file by default. Shared files are updated only through promotion:

- durable facts -> `context.md`
- decisions -> `decisions.md`
- category state -> `categories/<category>.md`
- discovery metadata -> `registry.jsonl`

Closing a chat/topic compacts; it does not blindly delete. Hard deletion is appropriate only for scratch/transient detail already promoted or explicitly no longer useful.

Keep hot memory rolling: active thread files should retain only the current state plus a small recent-event window. `sidecar_update.py` compacts older phase/event bullets into one summary by default and relies on searchable artifacts for detail.

Standing approval does not authorize live project/repo/vault edits. It applies to sidecar memory surfaces only.

## V2 And Legacy Shapes

Prefer the v2 structure: root `registry.jsonl`, `taxonomy.yaml`, `aliases.yaml`; project `sidecar.yaml`, markdown memory files, category summaries, and status-partitioned thread files.

Legacy sidecars containing only `AGENTS.md`, `context.md`, `decisions.md`, and `tasks.md` remain valid read targets. Do not migrate or rewrite live sidecars unless the user asks.

Use `references/file-shapes.md` when creating or normalizing sidecars.

## Scripts

- `scripts/sidecar_find.py`: find candidate sidecars and next minimal files to read.
- `scripts/sidecar_classify.py`: score project/category/topic/ideas for a hint and file set.
- `scripts/sidecar_init.py`: create or dry-run v2 skeletons.
- `scripts/sidecar_update.py`: dry-run or apply thread updates, promotions, automatic rolling compaction, and registry updates.
- `scripts/sidecar_audit.py`: read-only health check for token risks, stale hot state, missing cards, and closure hygiene.

Run scripts in dry-run mode before mutating sidecar data when the target is live or ambiguous.
