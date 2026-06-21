#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from sidecar_lib import classify_text, parse_manifest, read_text, score_candidate


def main() -> int:
    parser = argparse.ArgumentParser(description="Classify sidecar work into project/category/topic/ideas.")
    parser.add_argument("--sidecar", required=True)
    parser.add_argument("--hint", default="")
    parser.add_argument("--cwd", default="")
    parser.add_argument("--files", nargs="*", default=[])
    args = parser.parse_args()

    sidecar = parse_manifest(Path(args.sidecar).expanduser())
    file_text = "\n".join(read_text(Path(path).expanduser(), 6000) for path in args.files)
    text = "\n".join([args.hint, file_text])
    project_score = score_candidate(sidecar, args.cwd, args.hint)
    category = classify_text(text)
    output = {
        "project": sidecar.project,
        "project_confidence": project_score["confidence"],
        "project_reasons": project_score["reasons"],
        "category": category["category"],
        "category_confidence": category["confidence"],
        "topic": category["topic"],
        "ideas": category["ideas"],
        "related_categories": category["related_categories"],
        "scores": category["scores"],
        "matched_keywords": category["matched_keywords"],
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
