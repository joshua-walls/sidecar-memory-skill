#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from sidecar_lib import slugify, title_from_slug, today


STARTER_TAXONOMY = """categories:
  - architecture
  - implementation
  - research
  - validation
  - operations
  - content-promotion
  - planning
  - triage
proposed_categories: []
"""

ALIASES_TEMPLATE = """aliases: []
"""


def planned_files(sidecars_dir: Path, project: str) -> dict[Path, str]:
    project_slug = slugify(project)
    project_title = title_from_slug(project)
    project_dir = sidecars_dir / f"{project_slug}.codex"
    return {
        sidecars_dir / "taxonomy.yaml": STARTER_TAXONOMY,
        sidecars_dir / "aliases.yaml": ALIASES_TEMPLATE,
        sidecars_dir / "registry.jsonl": "",
        project_dir / "sidecar.yaml": f"""project: {project_slug}
aliases:
  - {project}
root_paths: []
authority:
  primary: current project content
  sidecar_role: operational memory only
default_category: triage
active_threads: []
updated_at: {today()}
""",
        project_dir / "AGENTS.md": f"""# {project_title} Sidecar Memory

This directory contains Codex operational memory for {project_title}.

Use sidecar memory for continuity only. Authoritative project content wins over sidecar memory.
""",
        project_dir / "context.md": "# Context\n\n",
        project_dir / "decisions.md": "# Decisions\n\n",
        project_dir / "tasks.md": f"# {project_title} Sidecar Task Log\n\n",
        project_dir / "categories" / "triage.md": f"""# Triage

## LLM Card

- Purpose: compact warm memory for uncategorized {project_title} work.
- Read when: classification is uncertain.
- Token tier: warm.
- Updated: {today()}.

## Current Summary

- No durable triage summary yet.
""",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create or dry-run a v2 sidecar skeleton.")
    parser.add_argument("--sidecars-dir", required=True)
    parser.add_argument("--project", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    sidecars_dir = Path(args.sidecars_dir).expanduser()
    project_dir = sidecars_dir / f"{slugify(args.project)}.codex"
    dirs = [
        sidecars_dir,
        project_dir,
        project_dir / "categories",
        project_dir / "threads" / "active",
        project_dir / "threads" / "waiting",
        project_dir / "threads" / "blocked",
        project_dir / "threads" / "closed",
        project_dir / "threads" / "superseded",
    ]
    files = planned_files(sidecars_dir, args.project)
    actions = []

    for directory in dirs:
        actions.append({"action": "mkdir", "path": str(directory), "exists": directory.exists()})
        if args.apply:
            directory.mkdir(parents=True, exist_ok=True)

    registry_entry = {
        "project": slugify(args.project),
        "sidecar_path": str(project_dir),
        "aliases": [args.project, slugify(args.project)],
        "root_paths": [],
        "active_threads": [],
        "hot_summary": f"{title_from_slug(args.project)} operational memory.",
        "updated_at": today(),
    }

    for path, body in files.items():
        exists = path.exists()
        actions.append({"action": "write_if_missing", "path": str(path), "exists": exists})
        if args.apply and not exists:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.name == "registry.jsonl":
                path.write_text(json.dumps(registry_entry, sort_keys=True) + "\n")
            else:
                path.write_text(body)

    print(json.dumps({"dry_run": args.dry_run, "project_dir": str(project_dir), "actions": actions}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
