#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from sidecar_lib import discover_sidecars, next_minimal_files, score_candidate


def main() -> int:
    parser = argparse.ArgumentParser(description="Find likely project sidecars with token-minimal next reads.")
    parser.add_argument("--sidecars-dir", required=True)
    parser.add_argument("--cwd", required=True)
    parser.add_argument("--hint", default="")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    sidecars_dir = Path(args.sidecars_dir).expanduser()
    candidates = discover_sidecars(sidecars_dir)
    scored = [score_candidate(candidate, args.cwd, args.hint) for candidate in candidates]
    scored.sort(key=lambda item: (-item["score"], item["project"]))

    selected = scored[0] if scored and scored[0]["score"] > 0 else None
    selected_candidate = None
    if selected:
        for candidate in candidates:
            if str(candidate.sidecar_path) == selected["sidecar_path"]:
                selected_candidate = candidate
                break

    output = {
        "token_mode": "minimal",
        "selected": selected,
        "next_files": next_minimal_files(selected_candidate, sidecars_dir) if selected_candidate else [],
        "candidates": scored[: args.limit],
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
