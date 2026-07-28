---
name: hello-workloop
owner: "Bruno Bracaioli"
version: 0.1.0
status: draft
trigger:
  type: manual
objective: "Serve as the canonical, minimal example of a well-formed workloop definition so newcomers to the AISAC standard have a working reference to copy."
success_condition: "aisac-validate exits 0 on this definition and a reader can map every field and phase back to docs/reference/workloop-schema.md"
autonomy: L0
budget:
  max_iterations_per_run: 1
  stop_after_tries: 1
gates:
  - "aisac-validate examples/loops/hello-workloop/loop.md"
memory: "examples/loops/hello-workloop/memory/"
escalation:
  notify: "session report to owner"
  on:
    - gate_failure
---

## Monitor

Observe the single signal this example cares about: does this very file still
validate? A real loop watches files, CI runs, an issue tracker or a metrics
feed — always evidence gathered with a tool, never an opinion.

## Analyze

Decide whether anything warrants action this turn. For a reference example the
healthy answer is almost always "nothing to do" — and that idle outcome must be
cheap. Real loops exit here early when no signal crossed a threshold.

## Plan

Decide what to do when action is warranted. Non-trivial work goes
spec-driven — write or update a spec, derive waves — before any change. Here the
plan is trivial: keep the seven phases present and the frontmatter valid.

## Execute

Do the work: run skills, spawn agent teams, open worktrees, drive a workflow.
This is where linear orchestration (waves, parallel workflows) belongs — as the
muscle a workloop's heartbeat drives. This example changes nothing.

## Validate

Run the gates — commands that exit green, never prompts. The gate for this loop
is `aisac-validate` on this file: a check made with a tool is evidence; a check
without a tool is an opinion. Red stops the loop; green may proceed.

## Learn

Persist to `memory/` what the next iteration must not rediscover: decisions,
gotchas, rejected options. Knowledge is infrastructure — the K in MAPE-K is not
optional. This example keeps its memory empty on purpose.

## Report

Append a run-journal entry under `runs/` — outcome, iterations used, gate
results, cost estimate, learnings — and escalate to the owner when an
`escalation.on` condition fires. The journal is the loop's append-only evidence
trail and the basis for any future autonomy promotion.
