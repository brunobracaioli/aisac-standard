# Workloop definition schema

> Diátaxis: reference. The enforceable contract for `loops/<name>/loop.md`.
> Enforced by `scripts/validate_loops.py` (the repo's test gate — see
> `CLAUDE.md → ## Commands`). Concept and rationale:
> `docs/explanation/workloop.md`; decisions: ADR 0002 / ADR 0003.

## Directory layout

```
loops/<name>/
├── loop.md      # the definition: YAML frontmatter + seven phase sections
├── memory/      # the loop's persistent knowledge (versioned; K of MAPE-K)
└── runs/        # append-only run journal, one file per run
```

All three are mandatory. `loops/_template/` is the canonical starting point
(validated structurally; `_`-prefixed directories are never real loops).

## Frontmatter fields

All fields are mandatory. The parser accepts a restricted YAML subset only:
scalars, one nesting level of mappings, and block lists (`- item`) — no
inline `{}`/`[]`, no anchors. Definitions are data, not a program.

| Field | Type / values | Rule |
|---|---|---|
| `name` | string, kebab-case | non-empty, matching `^[a-z0-9]+(-[a-z0-9]+)*$`; must equal the directory name |
| `owner` | string | a named human — never a team, never "the system" (manifesto principle 6) |
| `version` | string | non-empty `MAJOR.MINOR.PATCH` |
| `status` | `draft` \| `active` \| `paused` \| `retired` | only a human-merged PR flips a loop to `active` |
| `trigger.type` | `manual` \| `interval` \| `schedule` | the loop's **target cadence** — a declaration of intent, not of wiring; whether it is actually wired to a routine is gated by `autonomy` (see Trigger compilation). v1 trigger set (ADR 0003; events are emulated by schedule polling) |
| `trigger.spec` | string | required unless `type: manual` — e.g. `"5m"` (interval) or `"every monday 9am"` (schedule) |
| `objective` | string | one outcome-oriented sentence |
| `success_condition` | string | verifiable: a command that exits green, a count, or a threshold — never "better"/"done" |
| `autonomy` | `L0` \| `L1` \| `L2` \| `L3` | see ladder below; new loops are always born `L0` |
| `budget.max_iterations_per_run` | integer ≥ 1 | MAPE-K turns one `/run-loop` invocation may take |
| `budget.stop_after_tries` | integer ≥ 1 | attempts at the same goal before the loop stops and escalates |
| `gates` | non-empty list of commands | each must exit 0; red stops the iteration (principle 2) |
| `memory` | path | must be `loops/<name>/memory/` |
| `escalation.notify` | string | the channel that reaches the owner |
| `escalation.on` | non-empty list | subset of `gate_failure`, `budget_exceeded`, `anomaly` |

Additional strict-mode rules: no `[CUSTOMIZE` placeholder anywhere; no
strings matching common secret patterns (courtesy check — CI secret scanning
remains the real barrier); `memory/` and `runs/` directories must exist.

## Phase sections (body)

Seven `##` sections, all present, non-empty and **unique** (a duplicated
phase heading is rejected — the later one would silently shadow the first),
in this conventional order:

| Section | Contract |
|---|---|
| `## Monitor` | what the loop observes, with which tools — every signal checkable by a tool call |
| `## Analyze` | the qualification rule + an explicit cheap "nothing to do" fast path |
| `## Plan` | how work is planned; the threshold between inline planning and spec-driven (`/spec` → `/waves`) |
| `## Execute` | which skills/teams/workflows do the work; catalog agents first, dynamic spawn as fallback |
| `## Validate` | the gates, in order, plus behavior-level checks (`/verify`); never success with skipped gates |
| `## Learn` | what to persist to `memory/` (decisions, gotchas, rejected options) |
| `## Report` | journal entry per run + when/how to escalate |

## Autonomy ladder

| Level | Name | Mechanics | Human's role |
|---|---|---|---|
| `L0` | Supervised | manual invocation, plan-mode approval per step | approves each step |
| `L1` | PR-gated | full autonomous iteration; every mutation is a draft PR | merges or rejects |
| `L2` | Auto-merge on green | merges when gates pass; owner notified per run | audits journal + notifications |
| `L3` | Report-only | `/schedule` routine; periodic reports | reads reports, acts on escalations |

Promotion/demotion = a PR changing `autonomy`, justified by the run journal
(promotion: N consecutive clean runs with zero human corrections; demotion:
any gate regression or surprise — always legitimate).

Mechanically enforced in CI by `scripts/check_loop_transitions.py`: a new
loop must be born `draft`+`L0` (checked inside every PR); `status → active`
and any autonomy raise reaching `main` must come from a commit associated
with a merged PR, or CI turns red. Demotions and pauses are exempt — the
emergency brake never waits for a PR.

## Trigger compilation (runtime v1)

| `trigger.type` | Runs as |
|---|---|
| `manual` | `/run-loop <name>` |
| `interval` | `/loop <spec> /run-loop <name>` (dies with the local session — dev/babysitting only) |
| `schedule` | `/schedule <spec>: /run-loop <name>` (cloud routine — required for active L2/L3 loops) |

**Autonomy gates the wiring.** `trigger` declares the target cadence; the
autonomy level decides how it may actually be invoked:

- **L0**: always manual, whatever `trigger` says — a supervised loop needs
  its owner in-session, so a routine would only stall waiting for approval.
  The owner fires `/run-loop <name>` at roughly the declared cadence.
- **L1+**: the declared `interval`/`schedule` may be wired for real — an
  L1 iteration completes unattended (its mutations are draft PRs).
- **L2/L3**: active loops must run as `/schedule` routines (cloud), so they
  survive the local machine.

The promotion PR that raises a loop past L0 is the natural moment to wire
its routine. Declaring `schedule` on an L0 loop is therefore valid and
expected: the definition keeps the intent; the ladder unlocks it.

## Run journal (`runs/`)

One Markdown file per run: `YYYY-MM-DD-<n>.md` (`<n>` = sequence within the
day, starting at 1). Written by the Report phase on **every** run — success,
failure, idle and refusal alike. **Schema-validated**: the journal is the
evidence trail behind every autonomy promotion, so `validate_loops.py`
enforces the filename pattern and the required fields below (with the
`Trigger`/`Outcome`/`Escalated` values) on every `runs/*.md`. Required
content:

```markdown
# Run YYYY-MM-DD-<n> — <loop-name>

- **Trigger**: manual | interval | schedule | dry-run — the leading keyword is
  validated; an optional free-text qualifier may follow, e.g. `manual (owner: "…")`
- **Outcome**: success | failure | idle | refused
- **Iterations used**: <n> / <budget.max_iterations_per_run>
- **Gates**: <gate command> → pass|fail (one line per gate; "skipped: <why>" is a failure)
- **Cost estimate**: <tokens or $ estimate, and how it was estimated>
- **Learnings**: <what went to memory/, or "none">
- **Escalated**: no | yes — <condition> → <channel>
```

`refused` is the outcome when the runner declined to execute (wrong status,
budget cap reached) — distinct from `failure`, which means the work ran and
went red.

## Validation

```
venv/bin/python scripts/validate_loops.py             # whole repo (the test gate)
venv/bin/python scripts/validate_loops.py <file>...   # specific files (e.g. a draft)
venv/bin/python -m unittest discover -s scripts -p "test_*.py"   # the gate's own tests
```

Exit 0 = valid. Errors are printed one per line as `file: error`. The
validator has its own test suite (`scripts/test_validate_loops.py`): every
rejection rule above is pinned by a fixture, so a validator regression fails
CI instead of silently accepting invalid definitions.
