# Contributing to Linux From AI

Help improve the skill, hardware evidence workflow, reproducibility, compatibility rules, example profiles, documentation or recovery instructions.

1. Open a focused issue or fork the project and create a branch.
2. Keep LFA prompt-first, user-selectable and independent of mandatory components. Keep the direct-installation policy: no pre-deployment assembled OS boot testing.
3. Prefer upstream documentation and pinned evidence over generic compatibility claims. State unknowns and avoid fabricated benchmark results.
4. Update related modules, schema/examples and documentation together when changing the workflow.
5. Do not submit private hardware identifiers, disk IDs, keys, tokens, personal paths or raw unredacted logs.
6. Check Markdown links and JSON schemas on your development host. Review changes for unsafe instructions, contradictory state transitions and unintended host modification.
7. Submit a pull request describing the change, limitations, affected profiles and checks actually performed.

## Repository-only validation

With a Python environment containing jsonschema (including its format-checking dependencies), use:

```sh
python - <<'PY'
from pathlib import Path
import json
from jsonschema import Draft202012Validator

def read(path):
    return json.loads(path.read_text())

schemas = {}
for path in Path("schemas").glob("*.schema.json"):
    schema = read(path)
    Draft202012Validator.check_schema(schema)
    schemas[path.name.removesuffix(".schema.json")] = schema

def validate(path, kind):
    v = Draft202012Validator(schemas[kind],
                             format_checker=Draft202012Validator.FORMAT_CHECKER)
    v.validate(read(path))
    print("OK:", path)

for path in sorted(Path("profiles").glob("*.json")):
    validate(path, "profile")
for path in sorted(Path("examples").glob("*.draft.json")):
    validate(path, path.name.removesuffix(".draft.json"))
PY
```

This checks documentation data only, not the resulting Linux system. Never present schema validity as boot or compatibility evidence. LFA is MIT-licensed; retain upstream licenses and attribution for third-party contributions.
