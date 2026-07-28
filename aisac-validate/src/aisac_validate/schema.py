"""The workloop schema as data: the keys, enums and patterns the validator enforces.

A single home for the contract constants so the schema reference
(`docs/reference/workloop-schema.md` in the kernel) has one place to point at.
See ADR 0004 — definitions are a restricted-YAML data format, not a program.
"""
from __future__ import annotations

import re

MANDATORY_KEYS = (
    "name", "owner", "version", "status", "trigger", "objective",
    "success_condition", "autonomy", "budget", "gates", "memory", "escalation",
)
STATUS_VALUES = {"draft", "active", "paused", "retired"}
AUTONOMY_VALUES = {"L0", "L1", "L2", "L3"}
TRIGGER_TYPES = {"manual", "interval", "schedule"}
ESCALATION_EVENTS = {"gate_failure", "budget_exceeded", "anomaly"}
BUDGET_FIELDS = ("max_iterations_per_run", "stop_after_tries")
PHASE_SECTIONS = ("Monitor", "Analyze", "Plan", "Execute", "Validate", "Learn", "Report")
CUSTOMIZE_MARK = "[CUSTOMIZE"
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
RUN_FILENAME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[1-9]\d*\.md$")
RUN_REQUIRED_FIELDS = (
    "Trigger", "Outcome", "Iterations used", "Gates",
    "Cost estimate", "Learnings", "Escalated",
)
RUN_TRIGGER_VALUES = {"manual", "interval", "schedule", "dry-run"}
RUN_OUTCOME_VALUES = {"success", "failure", "idle", "refused"}
# Courtesy check only — never a substitute for real secret scanning in CI.
SECRET_PATTERNS = (
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"sk-[A-Za-z0-9]{24,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)
