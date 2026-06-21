# Promotion Rules

Sidecar writes should preserve chat isolation and avoid shared-memory churn.

## Standing Approval

The user grants standing approval for Codex to read, create, update, compact, route, index, and repair sidecar files across projects.

Do not ask conceptual permission before sidecar-memory maintenance. If a sandbox or filesystem boundary blocks the operation, request mechanical permission and note that standing sidecar approval already exists.

This approval applies only to sidecar memory surfaces. It does not authorize edits to live project, repo, vault, application, or product data.

## Ownership

- Thread file: chat-specific state, active notes, blockers, next action, closure card.
- Category file: compact reusable summary for one controlled category.
- `context.md`: durable project facts and constraints.
- `decisions.md`: accepted, rejected, proposed, active, and superseded decisions with rationale.
- `tasks.md`: current project-level active work queue only.
- `registry.jsonl`: discovery metadata only.

## Default Write Scope

Write only the current thread file unless the event explicitly contains promoted items.

Promotion targets:

- `promotions.context` -> `context.md`
- `promotions.decisions` -> `decisions.md`
- `promotions.category_summary` -> `categories/<category>.md`
- thread/status metadata -> `registry.jsonl` and `sidecar.yaml`

## Rolling Compaction

Hot and warm memory should not grow phase-by-phase forever.

- Active thread files should keep at most 6 recent phase/event bullets.
- Category summaries should keep at most 8 recent phase/event bullets.
- Older phase/event bullets should be replaced by one rolling summary bullet that preserves the durable pattern and current blocker stance.
- Detailed historical phase artifacts should remain searchable in project content or cold thread/history files, not repeated in hot memory.
- `sidecar_update.py` applies this rolling compaction by default after update writes.
- Use `--no-compact` only when debugging the updater or preserving raw test fixtures.

## Closing Threads

Closing a thread means:

1. Promote durable facts and decisions.
2. Update the category summary when useful.
3. Replace long working notes with a closure card.
4. Move or write the thread under `threads/closed/`.
5. Keep closed memory search-only by default.

Default closure action is compaction, not deletion.

## Deletion

Hard deletion is allowed only for:

- scratch details with no future retrieval value;
- details already promoted to the durable owner;
- data the user explicitly asks to remove.

Never delete durable decisions, unresolved blockers, or authority conflicts solely because a thread is closed.

## Conflict Handling

If promoted sidecar memory conflicts with authoritative project content, record the conflict and defer to the stronger source. Do not silently rewrite shared sidecar memory to resolve uncertainty.
