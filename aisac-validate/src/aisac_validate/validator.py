"""Workloop definition + run-journal validation rules.

Two modes (unchanged from the original monolithic validator):
- structural (directories whose name starts with "_", i.e. the template):
  mandatory keys and phase sections must exist; [CUSTOMIZE] placeholders and
  enum values are not enforced.
- strict (real loops): everything is enforced — see the schema reference for
  the field-by-field contract.
"""
from __future__ import annotations

import re
from pathlib import Path

from .parser import body_sections, parse_frontmatter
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

# Anchored to the working directory. As an installable/vendored package the
# validator checks the loops/ tree under wherever it runs — for the kernel that
# is always the repo root, so this matches the historical __file__-anchored
# behaviour exactly, while being correct for an external consumer. See ADR 0006.
REPO_ROOT = Path.cwd()
LOOPS_DIR = REPO_ROOT / "loops"


def positive_int(value: object) -> bool:
    return isinstance(value, str) and value.isdigit() and int(value) >= 1


def run_field_value(text: str, field: str) -> str | None:
    match = re.search(
        rf"^- \*\*{re.escape(field)}\*\*: *(.+)$", text, re.MULTILINE
    )
    return match.group(1).strip() if match else None


def validate_run_entry(path: Path) -> list[str]:
    """Validate one runs/ journal entry — the evidence trail behind every
    autonomy promotion, so its format is contract, not convention."""
    errors: list[str] = []
    if not RUN_FILENAME_RE.match(path.name):
        errors.append("filename must be YYYY-MM-DD-<n>.md (<n> starts at 1)")
    try:
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    except OSError as exc:
        return errors + [f"cannot read file: {exc}"]

    for field in RUN_REQUIRED_FIELDS:
        if run_field_value(text, field) is None:
            errors.append(f"missing journal field: **{field}**")

    trigger = run_field_value(text, "Trigger")
    if trigger is not None:
        # The Trigger is a keyword optionally followed by a free-text qualifier,
        # e.g. `manual (owner: "...")` — the same `keyword (context)` shape the
        # Escalated field already tolerates below. Validate the leading token.
        trigger_type = trigger.split(maxsplit=1)[0] if trigger.split() else trigger
        if trigger_type not in RUN_TRIGGER_VALUES:
            errors.append(f"Trigger {trigger!r} not in {sorted(RUN_TRIGGER_VALUES)}")
    outcome = run_field_value(text, "Outcome")
    if outcome is not None:
        # Like Trigger: a known outcome keyword may carry a qualifier, e.g.
        # `success — <one-line summary>`. Validate the leading token.
        outcome_type = outcome.split(maxsplit=1)[0] if outcome.split() else outcome
        if outcome_type not in RUN_OUTCOME_VALUES:
            errors.append(f"Outcome {outcome!r} not in {sorted(RUN_OUTCOME_VALUES)}")
    escalated = run_field_value(text, "Escalated")
    if escalated is not None and not re.match(r"(no|yes)\b", escalated):
        errors.append(f"Escalated {escalated!r} must start with 'no' or 'yes'")
    return errors


def validate_loop(path: Path, structural: bool) -> list[str]:
    errors: list[str] = []
    try:
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    except OSError as exc:
        return [f"cannot read file: {exc}"]

    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(f"possible secret matching {pattern.pattern!r} — "
                          "definitions are code; use env vars or a secret manager")

    data, body, parse_errors = parse_frontmatter(text)
    errors.extend(parse_errors)
    if data is None:
        return errors

    for key in MANDATORY_KEYS:
        if key not in data:
            errors.append(f"missing mandatory field: {key}")

    sections, duplicates = body_sections(body)
    for section in PHASE_SECTIONS:
        if section not in sections:
            errors.append(f"missing phase section: ## {section}")
        elif not structural and not sections[section].strip():
            errors.append(f"phase section is empty: ## {section}")
    for title in duplicates:
        if title in PHASE_SECTIONS:
            errors.append(f"duplicate phase section: ## {title} (later one silently wins)")

    if structural:
        return errors

    if CUSTOMIZE_MARK in text:
        errors.append(f"{CUSTOMIZE_MARK}] placeholder left in a real definition")

    name = data.get("name")
    if isinstance(name, str):
        if not KEBAB_RE.match(name):
            errors.append(f"name {name!r} must be non-empty kebab-case")
        elif path.parent.name != name:
            errors.append(f"name {name!r} must equal directory name {path.parent.name!r}")

    if not data.get("owner"):
        errors.append("owner must be a named human (non-empty)")
    if not data.get("objective"):
        errors.append("objective must be non-empty")
    if not data.get("success_condition"):
        errors.append("success_condition must be non-empty and verifiable")

    version = data.get("version")
    if isinstance(version, str) and not SEMVER_RE.match(version):
        errors.append(f"version {version!r} is not MAJOR.MINOR.PATCH")

    status = data.get("status")
    if status is not None and status not in STATUS_VALUES:
        errors.append(f"status {status!r} not in {sorted(STATUS_VALUES)}")
    autonomy = data.get("autonomy")
    if autonomy is not None and autonomy not in AUTONOMY_VALUES:
        errors.append(f"autonomy {autonomy!r} not in {sorted(AUTONOMY_VALUES)}")

    trigger = data.get("trigger")
    if isinstance(trigger, dict):
        ttype = trigger.get("type")
        if ttype not in TRIGGER_TYPES:
            errors.append(f"trigger.type {ttype!r} not in {sorted(TRIGGER_TYPES)}")
        elif ttype != "manual" and not trigger.get("spec"):
            errors.append(f"trigger.spec is required when trigger.type is {ttype!r}")
    elif trigger is not None:
        errors.append("trigger must be a mapping with type (and spec)")

    budget = data.get("budget")
    if isinstance(budget, dict):
        for field in BUDGET_FIELDS:
            if not positive_int(budget.get(field)):
                errors.append(f"budget.{field} must be an integer >= 1")
    elif budget is not None:
        errors.append("budget must be a mapping with "
                      + " and ".join(BUDGET_FIELDS))

    gates = data.get("gates")
    if gates is not None and (not isinstance(gates, list)
                              or not gates
                              or not all(isinstance(g, str) and g.strip() for g in gates)):
        errors.append("gates must be a non-empty list of commands")

    memory = data.get("memory", "")
    if isinstance(memory, str):
        if not memory.rstrip("/").endswith("memory"):
            errors.append(f"memory {memory!r} must point at a memory/ directory")
        if LOOPS_DIR in path.resolve().parents or path.resolve().parent.parent == LOOPS_DIR:
            expected = f"loops/{path.parent.name}/memory/"
            if memory not in (expected, expected.rstrip("/")):
                errors.append(f"memory must be {expected!r} (got {memory!r})")

    escalation = data.get("escalation")
    if isinstance(escalation, dict):
        if not escalation.get("notify"):
            errors.append("escalation.notify must be non-empty")
        events = escalation.get("on")
        if not isinstance(events, list) or not events:
            errors.append("escalation.on must be a non-empty list")
        else:
            unknown = [e for e in events if e not in ESCALATION_EVENTS]
            if unknown:
                errors.append(f"escalation.on has unknown events {unknown} "
                              f"(allowed: {sorted(ESCALATION_EVENTS)})")
    elif escalation is not None:
        errors.append("escalation must be a mapping with notify and on")

    for required_dir in ("memory", "runs"):
        if not (path.parent / required_dir).is_dir():
            errors.append(f"missing {required_dir}/ directory next to loop.md "
                          "(memory is infrastructure — manifesto principle 3)")

    runs_dir = path.parent / "runs"
    if runs_dir.is_dir():
        for entry in sorted(runs_dir.iterdir()):
            if entry.is_dir() or not entry.name.endswith(".md"):
                continue
            errors.extend(
                f"runs/{entry.name}: {error}"
                for error in validate_run_entry(entry)
            )

    return errors
