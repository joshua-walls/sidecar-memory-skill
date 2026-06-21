# Sidecar Memory Skill

Canonical working project for the `sidecar-memory` Codex skill.

Edit the skill in `skill/`. Use `work/` for fixtures and experiments. Use `outputs/` only for deliverables.

Validate with:

```bash
PYTHONPATH=work/validator-shim python3 "$CODEX_HOME/skills/.system/skill-creator/scripts/quick_validate.py" skill
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import ast
from pathlib import Path
for path in sorted(Path('skill/scripts').glob('*.py')):
    ast.parse(path.read_text(), filename=str(path))
print('syntax ok')
PY
```
