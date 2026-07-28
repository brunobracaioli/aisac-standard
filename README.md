# AISAC standard — the workloop format

> **AI Systems as Code.** A *workloop* is recurring work expressed as a
> versioned, declarative artifact that a machine executes one MAPE-K iteration
> at a time — and stops on a gate, not a vibe. This repository is the **public,
> MIT-licensed standard**: the concept, the schema, and a stdlib-only validator
> anyone can run in CI. No purchase required.

[![CI](https://github.com/brunobracaioli/aisac-standard/actions/workflows/ci.yml/badge.svg)](https://github.com/brunobracaioli/aisac-standard/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/aisac-validate.svg)](https://pypi.org/project/aisac-validate/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Why this exists

Workflows are linear: they start, they end, and a human pushes every step. That
shape is right for one-off work and wrong for everything that repeats. A
**workloop** inverts it — it triggers itself, plans, executes, validates against
gates, records what it learned, and turns again. Work stops being something you
*do* and becomes something that *runs*.

For that to be safe, a workloop must be **auditable**: named owner, explicit
trigger, objective, success condition, autonomy level, budget, gates, memory and
escalation — all declared in a file, versioned in a repo, validated before it
ever turns. This repo publishes that contract and the tool that enforces it.

## What's here

| Path | What it is |
|---|---|
| [`docs/explanation/why-workloops.md`](docs/explanation/why-workloops.md) | The essay — why workloops, in one read (EN · [PT](docs/explanation/why-workloops.pt-BR.md)) |
| [`docs/explanation/workloop.md`](docs/explanation/workloop.md) | The workloop concept — why it's shaped this way (EN) |
| [`docs/explanation/workloop.pt-BR.md`](docs/explanation/workloop.pt-BR.md) | O mesmo, em português |
| [`docs/reference/workloop-schema.md`](docs/reference/workloop-schema.md) | The enforceable schema — every field and rule |
| [`manifesto-aisac.md`](manifesto-aisac.md) | The founding thesis (PT) |
| [`aisac-validate/`](aisac-validate/) | The `pip install`-able validator |
| [`examples/loops/hello-workloop/`](examples/loops/hello-workloop/) | A minimal, valid workloop to copy |
| [`action.yml`](action.yml) | A composite GitHub Action for CI |

## Quickstart

Validate your own workloop definitions:

```bash
pip install aisac-validate
aisac-validate loops/            # or: aisac-validate path/to/loop.md
```

Exit `0` means every definition is valid; `1` prints each problem as
`file: error` and names the offending field or section.

In GitHub Actions, one line:

```yaml
- uses: brunobracaioli/aisac-standard@v1
  with:
    path: loops/
```

## Anatomy of a workloop

A `loop.md` is YAML frontmatter + a MAPE-K body, in a directory with `memory/`
and `runs/`:

```
loops/my-loop/
├── loop.md      # the declarative definition (frontmatter + 7 phase sections)
├── memory/      # what the loop must not rediscover — knowledge is infrastructure
└── runs/        # append-only run journal (one entry per iteration)
```

See [`examples/loops/hello-workloop/`](examples/loops/hello-workloop/) for a
complete, valid example, and
[`docs/reference/workloop-schema.md`](docs/reference/workloop-schema.md) for the
full contract.

## The standard vs. the runtime

This repository is the **format** and its **validator** — the part that is open
and free, so the workloop can be a shared category anyone can implement. The
*runtime* that executes workloops (the runner, the autonomy machinery, the
company-as-a-repo tooling) is a separate product. The same validation code that
lives here is what that runtime runs as its own gate — so what you validate in
the open and what a full AISAC system enforces are byte-identical.

## License

MIT © Bruno Bracaioli. See [`LICENSE`](LICENSE).
