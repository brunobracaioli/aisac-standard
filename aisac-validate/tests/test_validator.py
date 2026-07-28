#!/usr/bin/env python3
"""Tests for aisac-validate — the workloop schema validator.

Lifted from the AISAC kernel's test suite (behavior-preserving extraction).
CI running the validator against valid definitions only proves acceptance;
it can never catch a regression that makes the validator accept everything.
This suite pins both directions: every rejection rule in
docs/reference/workloop-schema.md has a fixture proving the validator rejects
the violation while naming it, and the acceptance path is covered — including
the repo's own packaged example loop.

Run: python -m unittest discover -s tests
"""
from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import aisac_validate as vl

# The packaged example lives at <repo>/examples/loops/hello-workloop/loop.md.
# tests/ -> aisac-validate/ -> <repo>
EXAMPLE_LOOP = (
    Path(__file__).resolve().parents[2]
    / "examples"
    / "loops"
    / "hello-workloop"
    / "loop.md"
)

DEFAULT_NAME = "sample-loop"
DEFAULT_BODY = "\n".join(
    f"## {section}\n\n{section} phase content.\n" for section in vl.PHASE_SECTIONS
)


def default_frontmatter(name: str = DEFAULT_NAME) -> dict:
    return {
        "name": name,
        "owner": '"Test Owner"',
        "version": "0.1.0",
        "status": "draft",
        "trigger": {"type": "manual"},
        "objective": '"Keep the fixture loop meaningful."',
        "success_condition": '"validator exits 0 on this fixture"',
        "autonomy": "L0",
        "budget": {"max_iterations_per_run": "1", "stop_after_tries": "1"},
        "gates": ["true"],
        "memory": f'"loops/{name}/memory/"',
        "escalation": {"notify": '"session report to owner"', "on": ["gate_failure"]},
    }


def render_frontmatter(front: dict) -> str:
    lines = ["---"]
    for key, value in front.items():
        if isinstance(value, dict):
            lines.append(f"{key}:")
            for subkey, subvalue in value.items():
                if isinstance(subvalue, list):
                    lines.append(f"  {subkey}:")
                    lines.extend(f"    - {item}" for item in subvalue)
                else:
                    lines.append(f"  {subkey}: {subvalue}")
        elif isinstance(value, list):
            lines.append(f"{key}:")
            lines.extend(f"  - {item}" for item in value)
        else:
            lines.append(f"{key}: {value}")
    lines.append("---")
    return "\n".join(lines) + "\n"


class ValidatorTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self._case = 0

    def write_loop(
        self,
        name: str = DEFAULT_NAME,
        front: dict | None = None,
        body: str = DEFAULT_BODY,
        dirs: tuple[str, ...] = ("memory", "runs"),
        dirname: str | None = None,
        raw_text: str | None = None,
    ) -> Path:
        self._case += 1
        loop_dir = self.tmp / f"case-{self._case}" / (dirname or name)
        loop_dir.mkdir(parents=True)
        for sub in dirs:
            (loop_dir / sub).mkdir()
        path = loop_dir / "loop.md"
        if raw_text is None:
            raw_text = render_frontmatter(front or default_frontmatter(name)) + body
        path.write_bytes(raw_text.encode("utf-8"))
        return path

    def errors_for(self, path: Path, structural: bool = False) -> list[str]:
        return vl.validate_loop(path, structural=structural)

    def assertHasError(self, errors: list[str], fragment: str) -> None:
        self.assertTrue(
            any(fragment in error for error in errors),
            f"expected an error containing {fragment!r}, got: {errors}",
        )


class AcceptanceTests(ValidatorTestCase):
    def test_valid_definition_passes_strict(self):
        self.assertEqual(self.errors_for(self.write_loop()), [])

    def test_crlf_definition_passes_strict(self):
        content = render_frontmatter(default_frontmatter()) + DEFAULT_BODY
        path = self.write_loop(raw_text=content.replace("\n", "\r\n"))
        self.assertEqual(self.errors_for(path), [])

    def test_packaged_example_passes_strict(self):
        self.assertTrue(
            EXAMPLE_LOOP.is_file(), f"missing packaged example: {EXAMPLE_LOOP}"
        )
        self.assertEqual(self.errors_for(EXAMPLE_LOOP), [])


class FrontmatterRejectionTests(ValidatorTestCase):
    def test_missing_mandatory_field_is_named(self):
        for key in vl.MANDATORY_KEYS:
            with self.subTest(field=key):
                front = default_frontmatter()
                del front[key]
                errors = self.errors_for(self.write_loop(front=front))
                self.assertHasError(errors, f"missing mandatory field: {key}")

    def test_empty_name_rejected(self):
        front = default_frontmatter()
        front["name"] = '""'
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "must be non-empty kebab-case")

    def test_non_kebab_name_rejected(self):
        front = default_frontmatter()
        front["name"] = "Sample_Loop"
        errors = self.errors_for(self.write_loop(front=front, dirname="Sample_Loop"))
        self.assertHasError(errors, "must be non-empty kebab-case")

    def test_name_directory_mismatch_rejected(self):
        errors = self.errors_for(self.write_loop(dirname="other-dir"))
        self.assertHasError(errors, "must equal directory name")

    def test_empty_version_rejected(self):
        front = default_frontmatter()
        front["version"] = '""'
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "is not MAJOR.MINOR.PATCH")

    def test_bad_semver_rejected(self):
        front = default_frontmatter()
        front["version"] = "1.0"
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "is not MAJOR.MINOR.PATCH")

    def test_unknown_status_rejected(self):
        front = default_frontmatter()
        front["status"] = "enabled"
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "status 'enabled' not in")

    def test_unknown_autonomy_rejected(self):
        front = default_frontmatter()
        front["autonomy"] = "L9"
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "autonomy 'L9' not in")

    def test_unknown_trigger_type_rejected(self):
        front = default_frontmatter()
        front["trigger"] = {"type": "webhook"}
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "trigger.type 'webhook' not in")

    def test_non_manual_trigger_requires_spec(self):
        front = default_frontmatter()
        front["trigger"] = {"type": "schedule"}
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "trigger.spec is required")

    def test_zero_budget_rejected(self):
        front = default_frontmatter()
        front["budget"] = {"max_iterations_per_run": "0", "stop_after_tries": "1"}
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "budget.max_iterations_per_run must be an integer >= 1")

    def test_empty_gates_rejected(self):
        front = default_frontmatter()
        front["gates"] = []
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "gates must be a non-empty list")

    def test_memory_path_must_end_in_memory(self):
        front = default_frontmatter()
        front["memory"] = '"loops/sample-loop/notes/"'
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "must point at a memory/ directory")

    def test_unknown_escalation_event_rejected(self):
        front = default_frontmatter()
        front["escalation"] = {"notify": '"owner"', "on": ["vibes"]}
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "escalation.on has unknown events")

    def test_secret_pattern_flagged(self):
        front = default_frontmatter()
        fake_token = "ghp_" + "a" * 24  # constructed so scanners never match this file
        front["objective"] = f'"use {fake_token} to call the API"'
        errors = self.errors_for(self.write_loop(front=front))
        self.assertHasError(errors, "possible secret")


class BodyRejectionTests(ValidatorTestCase):
    def test_missing_phase_section_is_named(self):
        body = "\n".join(
            f"## {section}\n\ncontent\n"
            for section in vl.PHASE_SECTIONS
            if section != "Learn"
        )
        errors = self.errors_for(self.write_loop(body=body))
        self.assertHasError(errors, "missing phase section: ## Learn")

    def test_empty_phase_section_rejected_in_strict(self):
        body = DEFAULT_BODY.replace("Report phase content.", "")
        errors = self.errors_for(self.write_loop(body=body))
        self.assertHasError(errors, "phase section is empty: ## Report")

    def test_duplicate_phase_section_rejected(self):
        body = DEFAULT_BODY + "\n## Monitor\n\nshadowing duplicate\n"
        errors = self.errors_for(self.write_loop(body=body))
        self.assertHasError(errors, "duplicate phase section: ## Monitor")

    def test_customize_placeholder_rejected_in_strict(self):
        body = DEFAULT_BODY.replace(
            "Plan phase content.", "[CUSTOMIZE] fill this in"
        )
        errors = self.errors_for(self.write_loop(body=body))
        self.assertHasError(errors, "placeholder left in a real definition")

    def test_missing_frontmatter_rejected(self):
        errors = self.errors_for(self.write_loop(raw_text=DEFAULT_BODY))
        self.assertHasError(errors, "missing YAML frontmatter")


class DirectoryRejectionTests(ValidatorTestCase):
    def test_missing_runs_directory_rejected(self):
        errors = self.errors_for(self.write_loop(dirs=("memory",)))
        self.assertHasError(errors, "missing runs/ directory")

    def test_missing_memory_directory_rejected(self):
        errors = self.errors_for(self.write_loop(dirs=("runs",)))
        self.assertHasError(errors, "missing memory/ directory")


VALID_RUN_ENTRY = """# Run 2026-07-17-1 — sample-loop

- **Trigger**: manual
- **Outcome**: success
- **Iterations used**: 1 / 3
- **Gates**: `true` → pass
- **Cost estimate**: one session iteration
- **Learnings**: none
- **Escalated**: no
"""


class RunJournalTests(ValidatorTestCase):
    def write_run(self, content: str, filename: str = "2026-07-17-1.md") -> Path:
        loop_path = self.write_loop()
        run_path = loop_path.parent / "runs" / filename
        run_path.write_text(content, encoding="utf-8")
        return loop_path

    def test_valid_run_entry_passes(self):
        self.assertEqual(self.errors_for(self.write_run(VALID_RUN_ENTRY)), [])

    def test_refused_and_dry_run_are_valid_values(self):
        content = VALID_RUN_ENTRY.replace(
            "**Trigger**: manual", "**Trigger**: dry-run"
        ).replace("**Outcome**: success", "**Outcome**: refused")
        self.assertEqual(self.errors_for(self.write_run(content)), [])

    def test_missing_journal_field_is_named(self):
        content = VALID_RUN_ENTRY.replace("- **Cost estimate**: one session iteration\n", "")
        errors = self.errors_for(self.write_run(content))
        self.assertHasError(errors, "missing journal field: **Cost estimate**")

    def test_unknown_outcome_rejected(self):
        content = VALID_RUN_ENTRY.replace("**Outcome**: success", "**Outcome**: fine")
        errors = self.errors_for(self.write_run(content))
        self.assertHasError(errors, "Outcome 'fine' not in")

    def test_unknown_trigger_rejected(self):
        content = VALID_RUN_ENTRY.replace("**Trigger**: manual", "**Trigger**: cron")
        errors = self.errors_for(self.write_run(content))
        self.assertHasError(errors, "Trigger 'cron' not in")

    def test_trigger_with_qualifier_accepted(self):
        content = VALID_RUN_ENTRY.replace(
            "**Trigger**: manual", '**Trigger**: manual (owner: "manda bala")'
        )
        self.assertEqual(self.errors_for(self.write_run(content)), [])

    def test_unknown_trigger_with_qualifier_still_rejected(self):
        content = VALID_RUN_ENTRY.replace(
            "**Trigger**: manual", "**Trigger**: cron (nightly)"
        )
        errors = self.errors_for(self.write_run(content))
        self.assertHasError(errors, "not in")

    def test_bad_escalated_value_rejected(self):
        content = VALID_RUN_ENTRY.replace("**Escalated**: no", "**Escalated**: maybe")
        errors = self.errors_for(self.write_run(content))
        self.assertHasError(errors, "must start with 'no' or 'yes'")

    def test_escalated_no_with_explanation_accepted(self):
        content = VALID_RUN_ENTRY.replace(
            "**Escalated**: no", "**Escalated**: no. owner touchpoint, not an escalation"
        )
        self.assertEqual(self.errors_for(self.write_run(content)), [])

    def test_bad_filename_rejected(self):
        errors = self.errors_for(
            self.write_run(VALID_RUN_ENTRY, filename="run-notes.md")
        )
        self.assertHasError(errors, "filename must be YYYY-MM-DD-<n>.md")


class MainExitCodeTests(ValidatorTestCase):
    def run_main(self, argv: list[str]) -> int:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(
            io.StringIO()
        ):
            return vl.main(argv)

    def test_valid_file_exits_zero(self):
        self.assertEqual(self.run_main([str(self.write_loop())]), 0)

    def test_invalid_file_exits_one(self):
        front = default_frontmatter()
        del front["owner"]
        self.assertEqual(self.run_main([str(self.write_loop(front=front))]), 1)

    def test_missing_file_exits_one(self):
        self.assertEqual(self.run_main([str(self.tmp / "absent" / "loop.md")]), 1)


if __name__ == "__main__":
    unittest.main()
