# The workloop — AISAC's unit of work

> Diátaxis: explanation. Why the workloop is shaped the way it is, and how
> the pieces (definitions, runner, autonomy, teams, memory) fit together.
> The thesis lives in `manifesto-aisac.md`; the enforceable contract lives in
> `docs/reference/workloop-schema.md`; this document is the bridge.

## The problem with workflows

A workflow is linear: it starts, it ends, and a human pushes every step.
That shape is right for one-off work — and wrong for everything that
repeats. Recurring work run as workflows means a human re-triggering,
re-checking and re-remembering forever: the human is the loop.

The workloop inverts this. It triggers itself, plans, executes, validates
against gates, records what it learned, and turns again. Work stops being
something you *do* and becomes something that *runs* (manifesto §III).

## Taxonomy

| Concept | Nature | Terminates? | Lives in |
|---|---|---|---|
| **Task** | ad-hoc, one session | yes | the session |
| **Workflow** | linear orchestration (waves, agent teams) | yes | inside a loop's Execute phase |
| **Workloop** | declarative definition + MAPE-K execution | no — it turns | `loops/<name>/` |
| **Meta-loop** | a workloop whose product is other workloops | no | `loops/loop-forge/` |

The workflow does not die — it is demoted. Waves, parallel workflows and
agent teams remain the right tools for *executing* a batch of work; the
workloop is what decides that the batch exists, validates its outcome, and
comes back tomorrow. A workflow is the muscle; the workloop is the heartbeat.

## Static definition, dynamic execution

This is the kernel's founding decision (ADR 0002), and it resolves the
apparent tension between "loops must be auditable" and "real work can't be
scripted in advance":

- **The definition is static.** Every workloop exists as a declarative,
  versioned artifact — `loops/<name>/loop.md` — naming its owner, trigger,
  objective, success condition, autonomy level, budget, gates, memory and
  escalation. Manifesto principle 8: if it is not in the repository, it does
  not exist. An ephemeral loop invented mid-session would be exactly the
  uncontrolled autonomy principle 2 forbids.
- **The execution is dynamic.** Each iteration follows MAPE-K — Monitor →
  Analyze → Plan → Execute → validate → Learn — and *inside* those phases
  the intelligence is free: the Plan phase may write a spec and derive waves
  (`/spec`, `/waves`); the Execute phase may spawn an agent team or a
  parallel workflow. The structure of the turn is fixed; the content of the
  turn is decided by the loop, every turn.

The definition compiles down to native runtime invocations (ADR 0003):

```
trigger: manual    →  /run-loop <name>
trigger: interval  →  /loop <interval> /run-loop <name>
trigger: schedule  →  /schedule <cron>: /run-loop <name>
```

The trigger declares the loop's **target cadence**; the autonomy ladder
gates when that cadence gets wired for real. An L0 loop always runs as
manual regardless of its declared trigger (supervision requires the owner
in-session); L1 and above may wire the declared routine; active L2/L3 loops
must. The promotion PR is the natural moment to flip the switch.

One generic runner (`/run-loop`) interprets every definition. That is
deliberate: enforcement of the contract — gates, budget, journaling,
memory — lives in one place, and definitions stay pure data. The meta-loop
authors data, never executable prompts.

## The seven phases

Every `loop.md` body defines seven sections; the runner executes them in
order, once per iteration:

1. **Monitor** — observe, with tools. What signals does this loop watch
   (files, CI, issues, metrics, an inbox of intentions)? Evidence, not
   opinion.
2. **Analyze** — decide whether anything warrants action this turn. The
   cheapest healthy outcome of a loop is "nothing to do" — idle turns must
   cost close to nothing.
3. **Plan** — decide what to do. Non-trivial work goes spec-driven: write or
   update the spec, derive waves. Trivial work plans inline.
4. **Execute** — do it: skills, agent teams, workflows, worktrees. This is
   where workflows live now.
5. **Validate** — run the gates: commands that exit green (never prompts —
   a check made with a tool is evidence; a check without a tool is an
   opinion). Red stops the loop; green may proceed.
6. **Learn** — persist to `memory/` what the next iteration must not
   rediscover: decisions, gotchas, rejected options. The K of MAPE-K is not
   optional (principle 3).
7. **Report** — append the run journal entry (`runs/`): outcome, iterations
   used, gate results, cost estimate, learnings. Escalate to the owner when
   `escalation.on` conditions fire.

## The autonomy ladder (L0–L3)

Autonomy is a gradient, not a switch (principle 4). Every loop declares its
level in the definition, and every level maps to concrete Claude Code
mechanics:

| Level | Name | Mechanics | Human's role |
|---|---|---|---|
| **L0** | Supervised | manual invocation, plan-mode approval per step | approves each step |
| **L1** | PR-gated | full autonomous iteration; every mutation lands as a draft PR | merges (or rejects) |
| **L2** | Auto-merge on green | merges automatically when gates pass; owner notified per run | reads notifications, audits journal |
| **L3** | Report-only | runs as a `/schedule` routine; owner reads periodic reports | reads reports; acts on escalations |

Rules that make the ladder safe:

- **Every new loop is born `draft` + L0.** No exceptions — including loops
  drafted by the meta-loop.
- **Promotion is a PR** changing the `autonomy` field, justified by recorded
  evidence: N consecutive successful runs at the current level with zero
  human corrections, visible in `runs/`. Vibes don't promote loops;
  journals do.
- **Demotion is always legitimate.** Any gate regression or surprise is
  sufficient cause to drop a level or set `status: paused`.

## Creation by promotion — how a loop is born

Loops are not improvised; they are earned (principle 1: if it happened twice
and will happen again, it belongs to a loop):

1. **Ad-hoc task** — work happens in a normal session. Nothing special.
2. **Repetition detected or intention declared** — either the owner says
   "this should be a loop", or the meta-loop (`loops/loop-forge/`) notices
   the pattern in NOTES.md, git history, or its inbox of intentions.
3. **Drafting** — `/loop-new` interviews (or reads the intention), drafts
   `loops/<name>/loop.md` from the template, validates it against the
   schema, and opens a PR. The draft is always `status: draft`, `autonomy:
   L0`.
4. **Human approval** — the owner reviews and merges. Only a human ever
   flips `status` to `active`.
5. **The ladder** — the loop earns autonomy through its journal, level by
   level.

Dynamic in authorship, static in artifact. The system creates systems — and
every one of them is signed, gated and versioned before it turns once.

## Teams inside the Execute phase

Complex Execute phases are staffed, not monolithic: a **manager agent**
(most capable model available — decides, arbitrates, allocates) plus
**specialist subagents** (fast/cheap models — execute focused briefs).
Model names change; the capability split doesn't.

The pattern is catalog-first:

1. **Catalog** — reusable team roles live in `.claude/agents/` (the kernel
   ships `code-reviewer`, `test-runner`, `threat-modeler`,
   `web-researcher`).
2. **Dynamic spawn** — when a loop needs a role the catalog lacks, the
   Execute phase spawns it ad hoc with a focused brief.
3. **Promotion** — a dynamically spawned role that proves itself repeatedly
   is promoted into the catalog (same promotion philosophy as loops:
   recurrence earns permanence).

## Cost, by design

Autonomous systems spend alone (principle 7), so cost is part of the
contract, not an afterthought: every definition declares `budget` caps
(`max_iterations_per_run`, `stop_after_tries`); every run journals its cost
estimate; idle turns are engineered to be cheap (Analyze exits early);
`/usage`, `/goal` (no args) and `/workflows` are the live dashboards. A loop
that cannot say what it costs is a liability, not an asset.

## What the kernel deliberately does not do yet

Roadmap, in rough order — each item waits for the kernel to prove itself:

- **Multi-company instantiation**: `company = repo instantiated from the
  kernel` (kernel as template; child repos carry their own loops, specs and
  ADRs; kernel updates flow by merge). The economics of manifesto §VI live
  here.
- **Business loops over MCPs**: traffic-optimizer (ads platforms), content
  pipelines, incident-to-PR software loops — each a `loops/<name>/`
  definition in the company repo that owns it.
- **Team catalog tooling**: automated promotion of spawned roles, sectoral
  team presets per wave type.
- **Event triggers and a consolidated cost ledger**: see the known-limits
  table in ADR 0003.

## See also

- `manifesto-aisac.md` — the thesis and the eight principles
- `docs/adr/0002-workloop-definitions-are-static-execution-is-dynamic.md`
- `docs/adr/0003-claude-code-native-runtime-v1.md`
- `docs/reference/workloop-schema.md` — the enforceable contract
- `docs/how-to/loops.md` — the four loop types (turn/goal/time/proactive)
  that workloops compose
- `docs/specs/workloop-kernel.md` — the kernel's founding spec
