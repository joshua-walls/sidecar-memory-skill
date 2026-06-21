# Retrieval Rules

Sidecar retrieval should minimize tokens while preserving enough context for correct work.

## Routing Order

1. Use `registry.jsonl` if present.
2. Inspect project `sidecar.yaml` manifests.
3. Fall back to legacy sidecar names, `AGENTS.md`, `context.md`, `decisions.md`, and `tasks.md`.
4. Use current cwd, user hint, aliases, root paths, active thread ids, and file names as routing signals.

## Token Modes

### minimal

Default mode. Read only:

- matching registry entries;
- selected `sidecar.yaml` or legacy `AGENTS.md`;
- active thread frontmatter and `Current State` card when available.

### normal

Use when minimal mode identifies the project but not enough operational context:

- matching category summary;
- relevant decision entries;
- active thread working notes if they are short.

### deep

Use only for correctness:

- conflict resolution;
- recovery from stale or contradictory state;
- explicit user request for history;
- closing or superseding a complicated thread.

## Search Before Load

Use exact search before opening warm/cold files. Search terms should include project aliases, category, topic, ideas, thread id, and key filenames.

Closed and superseded thread files are cold memory. Do not open them unless a search match, conflict, or explicit request requires it.

## Confidence

- `high`: clear project/category match; proceed and record reason.
- `medium`: proceed with the best match and record reason.
- `low`: ask the user if the choice affects shared memory; otherwise use `triage`.

If multiple categories are close, choose one primary category and put the others in `related_categories`.
