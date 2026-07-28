# Why workloops

> An essay on the idea behind [AISAC](../../README.md): recurring work as code.
> If you only take one thing from it, take this — **a workflow ends; a workloop
> turns.**

## The human is the loop

Look at how "automation" usually works. You wire a workflow: it starts, runs a
few steps, and stops. Then a human decides to run it again. And again. The
checking, the remembering, the re-triggering, the "did it actually work this
time?" — all of that stays with the person. The workflow automated the *steps*.
It did not automate the *loop*. The human is still the loop.

That's fine for one-off work. It's a quiet disaster for everything that repeats.
Most valuable work repeats: the weekly report, the dependency triage, the
incident that becomes a fix, the ad campaign that needs re-tuning, the content
that needs shipping. Run each of those as a workflow and you've signed up to be
its heartbeat forever.

## A workloop turns

A **workloop** is the inversion. It is recurring work expressed as a
declarative, versioned artifact that a machine executes one iteration at a time.
It triggers itself, decides whether there's anything worth doing, plans, does
it, validates the result against gates, records what it learned, and comes back
around. Work stops being something you *do* and becomes something that *runs*.

Each turn follows the same fixed shape — the
[MAPE-K](https://en.wikipedia.org/wiki/Autonomic_computing) control loop from
autonomic computing: **Monitor → Analyze → Plan → Execute → Validate → Learn →
Report.** The structure of the turn is fixed. The content of the turn is decided
fresh, every turn, by whatever intelligence is driving it. That combination —
rigid frame, free interior — is the whole trick.

## Why it has to be *code*

Autonomy without auditability is just risk. The moment a machine can act on its
own, three questions get sharp: what is it allowed to do, how do you know what it
did, and how do you stop it. A workloop answers all three by being a file in a
repository.

Every workloop declares, in plain text under version control: its **owner**, its
**trigger**, its **objective**, its **success condition**, its **autonomy
level**, its **budget**, its **gates**, its **memory**, and its **escalation**
rules. If it isn't in the repo, it doesn't exist — no loop is improvised at
runtime. You review a workloop the way you review code, because it *is* code. You
diff it. You gate it in CI. You roll it back.

And "done" is never a vibe. A workloop's success is a **gate**: a command that
exits green. A check made with a tool is evidence; a check made without one is an
opinion. Red stops the loop. That single rule is what makes autonomous work
trustworthy — the machine doesn't get to *believe* it succeeded, it has to
*prove* it.

## Autonomy is a dial, not a switch

You don't hand a new loop the keys. Every workloop is born supervised and earns
its way up a ladder:

- **L0 — Supervised**: a human approves each step.
- **L1 — PR-gated**: the loop runs fully autonomously, but every change lands as
  a pull request a human merges.
- **L2 — Auto-merge on green**: it merges itself when the gates pass; the owner
  audits the journal.
- **L3 — Report-only**: it runs on a schedule and reports; the owner reads and
  intervenes on escalations.

Promotion up the ladder is itself a reviewed change, justified by evidence — a
run journal showing consecutive clean runs, not a good feeling. Demotion is
always allowed: one surprise is reason enough to drop a level. Autonomy you can
turn down is autonomy you can afford to turn up.

## The workflow didn't die — it got a job

None of this kills workflows. Waves, parallel orchestration, agent teams — those
are exactly the right tools for *executing* a batch of work. In a workloop they
live inside the Execute phase. The workflow is the muscle; the workloop is the
heartbeat that decides the muscle should move, checks the result, and comes back
tomorrow.

## Try the format, free

The workloop format is an open standard. The validator that checks a `loop.md`
against the schema is MIT-licensed and installable:

```bash
pip install aisac-validate
aisac-validate loops/
```

or one line in CI:

```yaml
- uses: brunobracaioli/aisac-standard@v1
  with:
    path: loops/
```

Read the [schema](../reference/workloop-schema.md), copy the
[example loop](../../examples/loops/hello-workloop/loop.md), and describe your
first piece of recurring work as something that runs instead of something you
do. That's where a company that operates itself begins — one loop at a time.

---

*Também disponível [em português](why-workloops.pt-BR.md).*
