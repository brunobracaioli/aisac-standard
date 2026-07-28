"""aisac-validate — validate workloop definitions against the workloop schema.

Public, stdlib-only validator for the AISAC workloop standard (ADR 0004). This
is the source published as the `aisac-validate` pip package and vendored into
the AISAC kernel as its test gate (ADR 0006), so a public consumer and the
private kernel validate against byte-identical rules.

Public API (stable): `parse_frontmatter`, `body_sections`, `validate_loop`,
`validate_run_entry`, `main`, plus the schema constants. Field-by-field
contract: the kernel's `docs/reference/workloop-schema.md`.
"""
from __future__ import annotations

from .cli import main
from .parser import body_sections, parse_frontmatter, unquote
from .schema import (
    AUTONOMY_VALUES,
    BUDGET_FIELDS,
    CUSTOMIZE_MARK,
    ESCALATION_EVENTS,
    KEBAB_RE,
    MANDATORY_KEYS,
    PHASE_SECTIONS,
    RUN_FILENAME_RE,
    RUN_OUTCOME_VALUES,
    RUN_REQUIRED_FIELDS,
    RUN_TRIGGER_VALUES,
    SECRET_PATTERNS,
    SEMVER_RE,
    STATUS_VALUES,
    TRIGGER_TYPES,
)
from .validator import (
    LOOPS_DIR,
    REPO_ROOT,
    positive_int,
    run_field_value,
    validate_loop,
    validate_run_entry,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # entry point
    "main",
    # parsing
    "parse_frontmatter",
    "body_sections",
    "unquote",
    # validation
    "validate_loop",
    "validate_run_entry",
    "positive_int",
    "run_field_value",
    "REPO_ROOT",
    "LOOPS_DIR",
    # schema constants
    "MANDATORY_KEYS",
    "STATUS_VALUES",
    "AUTONOMY_VALUES",
    "TRIGGER_TYPES",
    "ESCALATION_EVENTS",
    "BUDGET_FIELDS",
    "PHASE_SECTIONS",
    "CUSTOMIZE_MARK",
    "SEMVER_RE",
    "KEBAB_RE",
    "RUN_FILENAME_RE",
    "RUN_REQUIRED_FIELDS",
    "RUN_TRIGGER_VALUES",
    "RUN_OUTCOME_VALUES",
    "SECRET_PATTERNS",
]
