# aisac-validate

Validate [AISAC](https://github.com/brunobracaioli/aisac-standard) **workloop
definitions** (`loop.md`) against the workloop schema. Stdlib-only, zero runtime
dependencies — the same validation code the private AISAC kernel runs as its
test gate, so a public consumer and a paying buyer validate against
byte-identical rules.

## Install

```bash
pip install aisac-validate
```

Requires Python ≥ 3.10.

## Use

```bash
# validate every loops/*/loop.md under the current directory
aisac-validate

# validate specific definition files
aisac-validate path/to/loop.md another/loop.md
```

Exit `0` = all valid. Exit `1` = at least one error, printed one per line as
`file: error` on stderr, naming the offending field or section. Directories
whose name starts with `_` (e.g. a `_template/`) validate **structurally**
(placeholders allowed); real loops validate **strict**.

## What it checks

The full contract is in
[`docs/reference/workloop-schema.md`](https://github.com/brunobracaioli/aisac-standard/blob/main/docs/reference/workloop-schema.md).
In short, a valid `loop.md` is YAML frontmatter (the twelve mandatory fields —
`name`, `owner`, `version`, `status`, `trigger`, `objective`,
`success_condition`, `autonomy`, `budget`, `gates`, `memory`, `escalation`) plus
a body with the seven MAPE-K phase sections (`## Monitor`, `## Analyze`,
`## Plan`, `## Execute`, `## Validate`, `## Learn`, `## Report`), living in a
directory with `memory/` and `runs/` subdirectories. Run-journal entries under
`runs/` are validated too.

## Python API

The package is importable and stable:

```python
from aisac_validate import validate_loop, validate_run_entry, parse_frontmatter

errors = validate_loop("loops/my-loop/loop.md", structural=False)  # -> list[str]
```

## In CI

Prefer the composite GitHub Action (one line, no Python setup):

```yaml
- uses: brunobracaioli/aisac-standard@v1
  with:
    path: loops/
```

## Design note — why stdlib-only

The validator parses a **restricted-YAML** subset by hand and never executes a
definition (definitions are data, not programs). Zero third-party dependencies
is a deliberate contract: the tool runs in your CI and inside the AISAC kernel's
enforcement path, so it carries no transitive supply-chain surface.

## License

MIT © Bruno Bracaioli
