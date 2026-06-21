#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any


CATEGORIES: dict[str, list[str]] = {
    "architecture": [
        "architecture",
        "design",
        "model",
        "structure",
        "schema",
        "taxonomy",
        "ontology",
        "interface",
        "contract",
        "pattern",
    ],
    "implementation": [
        "implement",
        "build",
        "edit",
        "code",
        "fix",
        "bug",
        "viewer",
        "render",
        "component",
        "patch",
        "create",
    ],
    "research": [
        "research",
        "source",
        "gather",
        "compare",
        "discover",
        "investigate",
        "reference",
        "look up",
    ],
    "validation": [
        "validate",
        "verify",
        "proof",
        "test",
        "qa",
        "conflict",
        "reconcile",
        "check",
        "coordinate",
        "map proof",
    ],
    "operations": [
        "setup",
        "deploy",
        "automation",
        "environment",
        "tooling",
        "install",
        "server",
        "config",
        "maintenance",
    ],
    "content-promotion": [
        "promote",
        "promotion",
        "inbox",
        "live",
        "review",
        "draft",
        "publish",
        "move live",
    ],
    "planning": [
        "plan",
        "roadmap",
        "scope",
        "strategy",
        "breakdown",
        "sequence",
        "prioritize",
    ],
    "triage": [
        "triage",
        "unclear",
        "classify",
        "route",
        "sort",
    ],
}

STATUSES = ["active", "waiting", "blocked", "closed", "superseded"]

STOPWORDS = {
    "about",
    "after",
    "again",
    "also",
    "and",
    "are",
    "can",
    "for",
    "from",
    "has",
    "have",
    "how",
    "into",
    "its",
    "lets",
    "make",
    "more",
    "need",
    "now",
    "our",
    "should",
    "that",
    "the",
    "this",
    "use",
    "using",
    "what",
    "when",
    "with",
    "work",
}


@dataclass
class SidecarCandidate:
    project: str
    sidecar_path: Path
    source: str
    aliases: list[str] = field(default_factory=list)
    root_paths: list[str] = field(default_factory=list)
    active_threads: list[str] = field(default_factory=list)
    hot_summary: str = ""
    legacy: bool = False


def today() -> str:
    return date.today().isoformat()


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "triage"


def title_from_slug(value: str) -> str:
    return " ".join(part.capitalize() for part in slugify(value).split("-"))


def read_text(path: Path, limit: int | None = None) -> str:
    try:
        text = path.read_text(errors="replace")
    except OSError:
        return ""
    return text if limit is None else text[:limit]


def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", value.lower())).strip()


def terms(value: str) -> list[str]:
    return [
        part
        for part in re.findall(r"[a-z0-9][a-z0-9-]{2,}", value.lower())
        if part not in STOPWORDS
    ]


def as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return []
        return [stripped]
    return [str(value)]


def parse_inline_list(value: str) -> list[str] | None:
    stripped = value.strip()
    if not (stripped.startswith("[") and stripped.endswith("]")):
        return None
    inner = stripped[1:-1].strip()
    if not inner:
        return []
    return [clean_scalar(part) for part in inner.split(",")]


def clean_scalar(value: str) -> str:
    stripped = value.strip()
    if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in {"'", '"'}:
        return stripped[1:-1]
    return stripped


def parse_yamlish(text: str) -> dict[str, Any]:
    data: dict[str, Any] = {}
    current_key: str | None = None
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if not raw.startswith(" ") and ":" in raw:
            key, value = raw.split(":", 1)
            key = key.strip()
            value = value.strip()
            current_key = key
            inline = parse_inline_list(value)
            if inline is not None:
                data[key] = inline
            elif value:
                data[key] = clean_scalar(value)
            else:
                data[key] = []
            continue
        if current_key and raw.startswith(" ") and raw.strip().startswith("- "):
            item = clean_scalar(raw.strip()[2:])
            existing = data.setdefault(current_key, [])
            if isinstance(existing, list):
                existing.append(item)
    return data


def parse_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    text = read_text(path)
    if not text.startswith("---\n"):
        return {}, text
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return {}, text
    return parse_yamlish(parts[1]), parts[2]


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records = []
    if not path.exists():
        return records
    for line in read_text(path).splitlines():
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    body = "".join(json.dumps(record, sort_keys=True) + "\n" for record in records)
    path.write_text(body)


def sidecar_name_to_project(path: Path) -> str:
    name = path.stem
    name = re.sub(r"\s+cold\s+start$", "", name, flags=re.IGNORECASE)
    return slugify(name)


def parse_manifest(path: Path) -> SidecarCandidate:
    if path.is_file():
        project = sidecar_name_to_project(path)
        return SidecarCandidate(
            project=project,
            sidecar_path=path,
            source="legacy-file",
            aliases=[project, path.stem],
            legacy=True,
            hot_summary=read_text(path, 400).replace("\n", " "),
        )

    manifest = path / "sidecar.yaml"
    data = parse_yamlish(read_text(manifest)) if manifest.exists() else {}
    project = slugify(str(data.get("project") or sidecar_name_to_project(path)))
    aliases = as_list(data.get("aliases")) + [project, path.stem]
    roots = as_list(data.get("root_paths"))
    active_threads = as_list(data.get("active_threads"))
    legacy = not manifest.exists()
    hot_summary = ""
    if legacy:
        agents = read_text(path / "AGENTS.md", 1200)
        context = read_text(path / "context.md", 1200)
        hot_summary = (agents + "\n" + context).replace("\n", " ")[:600]
    return SidecarCandidate(
        project=project,
        sidecar_path=path,
        source="manifest" if manifest.exists() else "legacy-dir",
        aliases=dedupe(aliases),
        root_paths=roots,
        active_threads=active_threads,
        hot_summary=hot_summary,
        legacy=legacy,
    )


def discover_sidecars(sidecars_dir: Path) -> list[SidecarCandidate]:
    candidates: list[SidecarCandidate] = []
    registry = sidecars_dir / "registry.jsonl"
    for record in read_jsonl(registry):
        raw_path = record.get("sidecar_path")
        if not raw_path:
            continue
        path = Path(str(raw_path)).expanduser()
        candidates.append(
            SidecarCandidate(
                project=slugify(str(record.get("project") or sidecar_name_to_project(path))),
                sidecar_path=path,
                source="registry",
                aliases=as_list(record.get("aliases")),
                root_paths=as_list(record.get("root_paths")),
                active_threads=as_list(record.get("active_threads")),
                hot_summary=str(record.get("hot_summary") or ""),
                legacy=not (path / "sidecar.yaml").exists() if path.is_dir() else True,
            )
        )

    if sidecars_dir.exists():
        for child in sidecars_dir.iterdir():
            if child.is_dir() and child.name.endswith(".codex"):
                candidates.append(parse_manifest(child))
            elif child.is_file() and child.name.lower().endswith("cold start.md"):
                candidates.append(parse_manifest(child))

    by_path: dict[str, SidecarCandidate] = {}
    for candidate in candidates:
        key = str(candidate.sidecar_path)
        if key not in by_path or by_path[key].source != "registry":
            by_path[key] = candidate
    return list(by_path.values())


def dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        cleaned = str(value).strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


def candidate_search_text(candidate: SidecarCandidate) -> str:
    pieces = [
        candidate.project,
        " ".join(candidate.aliases),
        " ".join(candidate.root_paths),
        " ".join(candidate.active_threads),
        candidate.hot_summary,
    ]
    if candidate.sidecar_path.is_file():
        pieces.append(read_text(candidate.sidecar_path, 12000))
    elif candidate.sidecar_path.is_dir():
        for name in ["sidecar.yaml", "AGENTS.md", "tasks.md", "context.md", "decisions.md", "SKILL.md"]:
            pieces.append(read_text(candidate.sidecar_path / name, 12000))
    return normalize("\n".join(pieces))


def score_candidate(candidate: SidecarCandidate, cwd: str, hint: str) -> dict[str, Any]:
    haystack = normalize(f"{cwd}\n{hint}")
    search_text = candidate_search_text(candidate)
    score = 0
    reasons: list[str] = []

    for root in candidate.root_paths:
        if root and cwd.startswith(root):
            score += 80
            reasons.append(f"cwd under root path {root}")

    for alias in candidate.aliases:
        alias_norm = normalize(alias)
        if alias_norm and alias_norm in haystack:
            score += 45
            reasons.append(f"hint/cwd matched alias '{alias}'")

    project_words = candidate.project.replace("-", " ")
    if project_words and project_words in haystack:
        score += 35
        reasons.append(f"hint/cwd matched project '{candidate.project}'")
    else:
        project_terms = [term for term in candidate.project.split("-") if term not in STOPWORDS]
        partial = [term for term in project_terms if term in haystack]
        if partial:
            score += min(25, len(partial) * 15)
            reasons.append("hint/cwd partially matched project: " + ", ".join(partial))

    hint_terms = terms(hint)
    matched_terms = [term for term in hint_terms if term in search_text]
    if matched_terms:
        boost = min(30, len(set(matched_terms)) * 5)
        score += boost
        reasons.append("sidecar content matched: " + ", ".join(dedupe(matched_terms)[:8]))

    if candidate.active_threads and any(term in " ".join(candidate.active_threads) for term in hint_terms):
        score += 15
        reasons.append("active thread ids matched hint terms")

    if score >= 50:
        confidence = "high"
    elif score >= 25:
        confidence = "medium"
    elif score > 0:
        confidence = "low"
    else:
        confidence = "none"

    return {
        "project": candidate.project,
        "sidecar_path": str(candidate.sidecar_path),
        "source": candidate.source,
        "legacy": candidate.legacy,
        "score": score,
        "confidence": confidence,
        "reasons": reasons,
        "aliases": candidate.aliases,
        "root_paths": candidate.root_paths,
        "active_threads": candidate.active_threads,
    }


def next_minimal_files(candidate: SidecarCandidate, sidecars_dir: Path) -> list[str]:
    files: list[Path] = []
    registry = sidecars_dir / "registry.jsonl"
    if registry.exists():
        files.append(registry)
    if candidate.sidecar_path.is_file():
        files.append(candidate.sidecar_path)
    else:
        manifest = candidate.sidecar_path / "sidecar.yaml"
        agents = candidate.sidecar_path / "AGENTS.md"
        tasks = candidate.sidecar_path / "tasks.md"
        if manifest.exists():
            files.append(manifest)
            for thread_id in candidate.active_threads:
                for status in ["active", "waiting", "blocked"]:
                    thread_path = candidate.sidecar_path / "threads" / status / f"{thread_id}.md"
                    if thread_path.exists():
                        files.append(thread_path)
                        break
        elif agents.exists():
            files.append(agents)
        if not manifest.exists() and tasks.exists():
            files.append(tasks)
    return [str(path) for path in files]


def classify_text(text: str) -> dict[str, Any]:
    normalized = normalize(text)
    scores: dict[str, int] = {}
    reasons: dict[str, list[str]] = {}
    for category, keywords in CATEGORIES.items():
        score = 0
        matched: list[str] = []
        for keyword in keywords:
            if normalize(keyword) in normalized:
                score += 2 if " " in keyword else 1
                matched.append(keyword)
        scores[category] = score
        reasons[category] = matched

    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    top_category, top_score = ranked[0]
    second_score = ranked[1][1] if len(ranked) > 1 else 0
    if top_score == 0:
        top_category = "triage"
        confidence = "low"
    elif top_score >= 2 and top_score - second_score >= 2:
        confidence = "high"
    elif top_score >= 2:
        confidence = "medium"
    else:
        confidence = "low"

    related = [
        category
        for category, score in ranked[1:4]
        if score > 0 and score >= max(1, top_score - 1) and category != top_category
    ]

    return {
        "category": top_category,
        "confidence": confidence,
        "scores": scores,
        "matched_keywords": reasons.get(top_category, []),
        "related_categories": related,
        "topic": infer_topic(text),
        "ideas": infer_ideas(text),
    }


def infer_topic(text: str) -> str:
    lower = normalize(text)
    known = [
        ("sidecar memory", "sidecar-memory"),
        ("mcp", "mcp"),
        ("chatgpt export", "chatgpt-export"),
    ]
    for phrase, topic in known:
        if phrase in lower:
            return topic

    filtered = [term for term in terms(text) if term not in {"implement", "plan", "proof", "validate"}]
    return slugify("-".join(filtered[:4])) if filtered else "triage"


def infer_ideas(text: str) -> list[str]:
    lower = normalize(text)
    concepts = {
        "token-economy": ["token", "least tokens", "minimal"],
        "thread-isolation": ["thread", "chat", "isolation", "unique"],
        "cold-start": ["cold start", "startup"],
        "memory-routing": ["route", "routing", "find sidecar"],
        "source-authority": ["authority", "source"],
        "completion-proof": ["completion proof", "proof", "cannot skip"],
        "coordinate-validation": ["map", "coordinate"],
        "ontology-lite": ["ontology", "taxonomy", "category"],
        "closure-compaction": ["close", "closed", "compact", "compaction"],
    }
    ideas = []
    for idea, keywords in concepts.items():
        if any(keyword in lower for keyword in keywords):
            ideas.append(idea)
    return ideas


def yaml_list(items: list[str], indent: str = "  ") -> str:
    if not items:
        return " []"
    return "\n" + "\n".join(f"{indent}- {item}" for item in items)


def thread_frontmatter(event: dict[str, Any], thread_id: str) -> str:
    lines = [
        "---",
        f"thread_id: {thread_id}",
        f"project: {event.get('project', 'triage')}",
        f"category: {event.get('category', 'triage')}",
        f"topic: {event.get('topic', 'triage')}",
        "ideas:" + yaml_list(as_list(event.get("ideas"))),
        "related_categories:" + yaml_list(as_list(event.get("related_categories"))),
        f"status: {event.get('status', 'active')}",
        f"confidence: {event.get('confidence', 'medium')}",
        f"created_at: {event.get('created_at', today())}",
        f"updated_at: {event.get('updated_at', today())}",
        "---",
        "",
    ]
    return "\n".join(lines)


def render_current_state(event: dict[str, Any]) -> str:
    state = event.get("current_state") if isinstance(event.get("current_state"), dict) else {}
    status = state.get("status") or event.get("status", "active")
    next_action = state.get("next_action") or event.get("next_action", "none")
    blockers = as_list(state.get("blockers") or event.get("blockers"))
    relevant_files = as_list(state.get("relevant_files") or event.get("relevant_files"))
    lines = [
        "## Current State",
        "",
        f"- Status: {status}",
        f"- Next action: {next_action}",
        "- Blockers: " + ("; ".join(blockers) if blockers else "none"),
        "- Relevant files: " + ("; ".join(relevant_files) if relevant_files else "none"),
        "",
    ]
    notes = as_list(event.get("notes"))
    if notes:
        lines.extend(["## Working Notes", ""])
        lines.extend(f"- {note}" for note in notes)
        lines.append("")
    return "\n".join(lines)


def render_closure_card(event: dict[str, Any]) -> str:
    closure = event.get("closure") if isinstance(event.get("closure"), dict) else {}
    lines = [
        "## Closure Card",
        "",
        f"- Final status: {event.get('status', 'closed')}",
        f"- Outcome: {closure.get('outcome', event.get('outcome', 'closed'))}",
        "- Promoted facts: " + "; ".join(as_list(closure.get("promoted_facts")) or ["none"]),
        "- Promoted decisions: " + "; ".join(as_list(closure.get("promoted_decisions")) or ["none"]),
        "- Updated categories: " + "; ".join(as_list(closure.get("updated_categories")) or ["none"]),
        "- Unresolved links: " + "; ".join(as_list(closure.get("unresolved_links")) or ["none"]),
        f"- Closed at: {event.get('closed_at', today())}",
        "",
    ]
    return "\n".join(lines)


def is_phase_or_event_bullet(line: str) -> bool:
    stripped = line.strip()
    return bool(
        re.match(r"^- Phase \d+\b", stripped)
        or re.match(r"^- Event \d+\b", stripped)
        or re.match(r"^- \d{4}-\d{2}-\d{2}\b", stripped)
    )


def compact_phase_event_bullets(text: str, keep: int, label: str) -> tuple[str, int]:
    lines = text.splitlines()
    bullet_indexes = [index for index, line in enumerate(lines) if is_phase_or_event_bullet(line)]
    excess = len(bullet_indexes) - keep
    if excess <= 0:
        return text, 0

    remove_indexes = set(bullet_indexes[:excess])
    removed = [lines[index].strip()[2:] for index in bullet_indexes[:excess]]
    first_insert_at = bullet_indexes[0]
    compacted: list[str] = []
    inserted = False
    first = removed[0].split(":", 1)[0].strip()
    last = removed[-1].split(":", 1)[0].strip()
    summary = (
        f"- Rolling summary for {label}: compacted {len(removed)} older entries "
        f"({first} through {last}); consult durable artifacts or cold history for detail."
    )

    for index, line in enumerate(lines):
        if index == first_insert_at and not inserted:
            compacted.append(summary)
            inserted = True
        if index in remove_indexes:
            continue
        compacted.append(line)

    return "\n".join(compacted).rstrip() + "\n", len(removed)


def compact_file_phase_events(path: Path, keep: int, label: str) -> int:
    if not path.exists():
        return 0
    original = read_text(path)
    compacted, removed = compact_phase_event_bullets(original, keep, label)
    if removed:
        path.write_text(compacted)
    return removed


def compact_sidecar_hot_memory(sidecar: Path) -> list[dict[str, Any]]:
    actions: list[dict[str, Any]] = []
    for status in ["active", "waiting", "blocked"]:
        thread_dir = sidecar / "threads" / status
        if not thread_dir.exists():
            continue
        for thread_path in sorted(thread_dir.glob("*.md")):
            removed = compact_file_phase_events(thread_path, 6, "hot thread memory")
            if removed:
                actions.append({"action": "compact_thread", "path": str(thread_path), "removed": removed})

    categories = sidecar / "categories"
    if categories.exists():
        for category_path in sorted(categories.glob("*.md")):
            removed = compact_file_phase_events(category_path, 8, "warm category memory")
            if removed:
                actions.append({"action": "compact_category", "path": str(category_path), "removed": removed})
    return actions


def ensure_v2_dirs(project_dir: Path) -> list[Path]:
    dirs = [project_dir / "categories"]
    dirs.extend(project_dir / "threads" / status for status in STATUSES)
    return dirs


def find_existing_thread(project_dir: Path, thread_id: str) -> Path | None:
    for status in STATUSES:
        path = project_dir / "threads" / status / f"{thread_id}.md"
        if path.exists():
            return path
    return None
