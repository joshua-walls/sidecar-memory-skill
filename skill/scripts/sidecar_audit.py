#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from sidecar_lib import discover_sidecars, parse_manifest, read_jsonl, read_text


def issue(severity: str, path: Path | str, message: str) -> dict[str, str]:
    return {"severity": severity, "path": str(path), "message": message}


def line_count(path: Path) -> int:
    text = read_text(path)
    return len(text.splitlines()) if text else 0


def extract_phase(text: str) -> int | None:
    patterns = [
        r"completed_through_phase:\s*(\d+)",
        r"Completed through Phase\s+(\d+)",
        r"complete through Phase\s+(\d+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


def phase_bullet_count(text: str) -> int:
    return sum(1 for line in text.splitlines() if line.strip().startswith("- Phase "))


def audit_project(sidecar: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    candidate = parse_manifest(sidecar)
    manifest = sidecar / "sidecar.yaml"
    if not manifest.exists():
        findings.append(issue("warn", sidecar, "legacy sidecar has no sidecar.yaml manifest"))
        return findings

    for active_id in candidate.active_threads:
        thread_path = sidecar / "threads" / "active" / f"{active_id}.md"
        if not thread_path.exists():
            findings.append(issue("error", sidecar, f"active thread {active_id} is listed but missing"))
            continue
        thread_text = read_text(thread_path)
        if "## Current State" not in thread_text:
            findings.append(issue("warn", thread_path, "active thread missing Current State card"))
        if line_count(thread_path) > 80:
            findings.append(issue("warn", thread_path, "active thread is hot memory but exceeds 80 lines"))
        if phase_bullet_count(thread_text) > 6:
            findings.append(issue("warn", thread_path, "active thread has more than 6 phase bullets; compact older items into a rolling summary"))

    tasks = sidecar / "tasks.md"
    tasks_text = read_text(tasks)
    if tasks.exists() and line_count(tasks) > 80:
        findings.append(issue("warn", tasks, "tasks.md exceeds 80 lines; keep project queue compact"))
    active_threads = list((sidecar / "threads" / "active").glob("*.md"))
    if tasks_text and active_threads:
        task_phase = extract_phase(tasks_text)
        active_phase = max((extract_phase(read_text(path)) or 0 for path in active_threads), default=0)
        if task_phase and active_phase and task_phase < active_phase:
            findings.append(
                issue(
                    "error",
                    tasks,
                    f"tasks.md phase {task_phase} is stale versus active thread phase {active_phase}",
                )
            )

    for category in (sidecar / "categories").glob("*.md"):
        text = read_text(category, 2000)
        if "## LLM Card" not in text:
            findings.append(issue("warn", category, "category summary missing LLM Card"))
        if phase_bullet_count(read_text(category)) > 8:
            findings.append(issue("warn", category, "category summary has more than 8 phase bullets; compact older items into a rolling summary"))

    for closed in (sidecar / "threads" / "closed").glob("*.md"):
        text = read_text(closed, 2000)
        if "## Closure Card" not in text:
            findings.append(issue("warn", closed, "closed thread missing Closure Card"))
        if line_count(closed) > 80:
            findings.append(issue("warn", closed, "closed thread should stay compact/search-only"))

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only audit for sidecar token and stability risks.")
    parser.add_argument("--sidecars-dir", required=True)
    parser.add_argument("--project", default="")
    args = parser.parse_args()

    sidecars_dir = Path(args.sidecars_dir).expanduser()
    findings: list[dict[str, str]] = []
    if not (sidecars_dir / "registry.jsonl").exists():
        findings.append(issue("warn", sidecars_dir / "registry.jsonl", "missing root registry.jsonl"))
    else:
        for record in read_jsonl(sidecars_dir / "registry.jsonl"):
            if not record.get("hot_summary"):
                findings.append(issue("warn", sidecars_dir / "registry.jsonl", "registry entry missing hot_summary"))

    for candidate in discover_sidecars(sidecars_dir):
        if args.project and candidate.project != args.project:
            continue
        if candidate.sidecar_path.is_dir():
            findings.extend(audit_project(candidate.sidecar_path))

    print(json.dumps({"findings": findings, "ok": not any(f["severity"] == "error" for f in findings)}, indent=2))
    return 1 if any(f["severity"] == "error" for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
