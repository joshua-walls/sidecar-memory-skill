#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from sidecar_lib import (
    as_list,
    compact_sidecar_hot_memory,
    ensure_v2_dirs,
    find_existing_thread,
    parse_manifest,
    read_jsonl,
    render_closure_card,
    render_current_state,
    thread_frontmatter,
    today,
    write_jsonl,
)


def append_section(path: Path, title: str, items: list[str]) -> None:
    if not items:
        return
    existing = path.read_text(errors="replace") if path.exists() else f"# {title}\n\n"
    block = [f"\n## {today()} Sidecar Update\n"]
    block.extend(f"- {item}" for item in items)
    block.append("")
    path.write_text(existing.rstrip() + "\n" + "\n".join(block))


def update_registry(sidecar: Path, event: dict[str, Any], thread_id: str) -> None:
    root = sidecar.parent
    registry = root / "registry.jsonl"
    records = read_jsonl(registry)
    project = event.get("project") or sidecar.stem
    found = False
    for record in records:
        if record.get("sidecar_path") == str(sidecar) or record.get("project") == project:
            record["project"] = project
            record["sidecar_path"] = str(sidecar)
            record["updated_at"] = today()
            active = set(as_list(record.get("active_threads")))
            if event.get("status") in {"active", "waiting", "blocked"}:
                active.add(thread_id)
            else:
                active.discard(thread_id)
            record["active_threads"] = sorted(active)
            record.setdefault("aliases", [project])
            record.setdefault("root_paths", [])
            record.setdefault("hot_summary", f"{project} operational memory.")
            found = True
            break
    if not found:
        records.append(
            {
                "project": project,
                "sidecar_path": str(sidecar),
                "aliases": [project],
                "root_paths": [],
                "active_threads": [thread_id] if event.get("status") in {"active", "waiting", "blocked"} else [],
                "hot_summary": f"{project} operational memory.",
                "updated_at": today(),
            }
        )
    write_jsonl(registry, records)


def update_manifest(sidecar: Path, event: dict[str, Any], thread_id: str) -> None:
    candidate = parse_manifest(sidecar)
    active = set(candidate.active_threads)
    if event.get("status") in {"active", "waiting", "blocked"}:
        active.add(thread_id)
    else:
        active.discard(thread_id)
    manifest = sidecar / "sidecar.yaml"
    aliases = candidate.aliases or [candidate.project]
    roots = candidate.root_paths
    body = [
        f"project: {event.get('project') or candidate.project}",
        "aliases:",
        *[f"  - {alias}" for alias in aliases],
        "root_paths:",
        *[f"  - {root}" for root in roots],
        "authority:",
        "  primary: current project content",
        "  sidecar_role: operational memory only",
        f"default_category: {event.get('category', 'triage')}",
        "active_threads:",
        *[f"  - {item}" for item in sorted(active)],
        f"updated_at: {today()}",
        "",
    ]
    manifest.write_text("\n".join(body))


def main() -> int:
    parser = argparse.ArgumentParser(description="Update sidecar thread memory and explicit promotions.")
    parser.add_argument("--sidecar", required=True)
    parser.add_argument("--thread-id", required=True)
    parser.add_argument("--event", required=True, help="JSON event file describing thread state and promotions.")
    parser.add_argument("--no-compact", action="store_true", help="Disable automatic hot/warm rolling compaction.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    sidecar = Path(args.sidecar).expanduser()
    event_path = Path(args.event).expanduser()
    event = json.loads(event_path.read_text())
    status = event.get("status", "active")
    if status not in {"active", "waiting", "blocked", "closed", "superseded"}:
        raise SystemExit(f"Unsupported status: {status}")

    thread_dir = sidecar / "threads" / status
    target_thread = thread_dir / f"{args.thread_id}.md"
    existing_thread = find_existing_thread(sidecar, args.thread_id)
    promotions = event.get("promotions") if isinstance(event.get("promotions"), dict) else {}

    actions = [
        {"action": "ensure_v2_dirs", "path": str(sidecar)},
        {"action": "write_thread", "path": str(target_thread), "status": status},
        {"action": "update_manifest", "path": str(sidecar / "sidecar.yaml")},
        {"action": "update_registry", "path": str(sidecar.parent / "registry.jsonl")},
    ]
    if existing_thread and existing_thread != target_thread:
        actions.append({"action": "move_thread", "from": str(existing_thread), "to": str(target_thread)})
    if promotions.get("context"):
        actions.append({"action": "append_context", "path": str(sidecar / "context.md")})
    if promotions.get("decisions"):
        actions.append({"action": "append_decisions", "path": str(sidecar / "decisions.md")})
    if promotions.get("category_summary"):
        category_path = sidecar / "categories" / f"{event.get('category', 'triage')}.md"
        actions.append({"action": "append_category_summary", "path": str(category_path)})
    if not args.no_compact:
        actions.append({"action": "compact_hot_warm_memory", "path": str(sidecar)})

    if args.apply:
        sidecar.mkdir(parents=True, exist_ok=True)
        for directory in ensure_v2_dirs(sidecar):
            directory.mkdir(parents=True, exist_ok=True)
        thread_dir.mkdir(parents=True, exist_ok=True)
        body = thread_frontmatter(event, args.thread_id)
        body += render_closure_card(event) if status in {"closed", "superseded"} else render_current_state(event)
        if existing_thread and existing_thread != target_thread:
            existing_thread.unlink()
        target_thread.write_text(body)
        update_manifest(sidecar, event, args.thread_id)
        update_registry(sidecar, event, args.thread_id)
        append_section(sidecar / "context.md", "Context", as_list(promotions.get("context")))
        append_section(sidecar / "decisions.md", "Decisions", as_list(promotions.get("decisions")))
        append_section(
            sidecar / "categories" / f"{event.get('category', 'triage')}.md",
            event.get("category", "triage"),
            as_list(promotions.get("category_summary")),
        )
        if not args.no_compact:
            actions.extend(compact_sidecar_hot_memory(sidecar))

    print(json.dumps({"dry_run": args.dry_run, "actions": actions}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
