# Agent Workflow Template

A **reusable, domain-agnostic** starting kit for rule-driven agentic work. It packages the
operating protocol, the memory/continuity architecture, the standard project layout, and helper
tooling so that **any** future project — a security audit, a web/mobile app, a data pipeline, a
research build, or anything else — can be bootstrapped from the same foundation.

> **This is a template, not a project.** Nothing in `projects/` here is live work. Copy it,
> rename it, fill in the placeholders, and start.

---

## What's inside

| Path | What it gives you |
|---|---|
| [AGENTS.md](AGENTS.md) | The **binding operating protocol**: folder isolation, GREEN/YELLOW/RED safety tiers + approval block, mandatory first-pass review, report protocol, memory tiers, learnings & diagram-validation rules. Domain-agnostic. |
| [GLOBAL_INSTRUCTIONS.txt](GLOBAL_INSTRUCTIONS.txt) | The **10-rule cross-workspace protocol** to paste into your harness's global instructions. |
| [docs/MEMORY_ARCHITECTURE.md](docs/MEMORY_ARCHITECTURE.md) | The **resident-vs-retrievable** memory design: T0–T3 tiers, R1–R6 self-trigger rules, checkpoint cadence. |
| [docs/WORKFLOWS.md](docs/WORKFLOWS.md) | **Step-by-step recipes** (W0 intake → W1 first-pass review → build → verify) with per-domain lanes and their approval gates. |
| [docs/LESSONS.md](docs/LESSONS.md) | Append-only **cross-project lessons** (start empty). |
| [docs/templates/](docs/templates/) | `REPORT`, `STATE`, `MEMORY`, `MAP` templates — copy these into each new project. |
| [learnings/](learnings/) | Scaffold for the auto-maintained **plain-English concept glossary** (`INDEX.md` + one example + the format). |
| [scripts/svg_validate.py](scripts/svg_validate.py) | **Diagram validator** — run before showing any SVG/line diagram. |
| [tools/](tools/README.md) | **Toolchain convention**: wrappers in `tools/bin`, inventory in `tools/README.md` (binaries stay out of git). |
| [projects/README.md](projects/README.md) | The **one-sandbox-per-project** convention + the standard project layout. |

---

## How to bootstrap a new project from this template

```
1.  Copy the whole template folder to a new name:
        cp -r <this-folder>  my-workspace-<project>          # Linux/macOS
        xcopy /E /I <this-folder> my-workspace-<project>     # Windows (or use your file manager)

2.  Delete this template's .git (so the copy starts fresh) — or keep it if you want the history.

3.  Read AGENTS.md top-to-bottom. Fill in the <placeholders> with your real paths/tools.

4.  Create your first project sandbox:
        projects/<project-slug>/  with  input/ work/ analysis/ output/
        (see projects/README.md for the exact layout)

5.  Copy the templates into it:
        docs/templates/STATE_TEMPLATE.md   -> projects/<project-slug>/STATE.md
        docs/templates/REPORT_TEMPLATE.md  -> projects/<project-slug>/REPORT.md
        docs/templates/MAP_TEMPLATE.md     -> projects/<project-slug>/MAP.md
        (create projects/<project-slug>/memory/ empty)

6.  Initialize git and commit the baseline:
        git init
        git add -A
        git commit -m "<project>: baseline — protocol, templates, project scaffold"

7.  Start work following W0 (intake) then W1 (mandatory first-pass review) in WORKFLOWS.md.
```

**Commit cadence (audit backbone):** commit at **intake**, at **every RED approval** (quote the
approval in the message), and at **close-out**. This makes rollback and audit real.

---

## The safety model in one paragraph

The agent may act freely (🟢 GREEN) on read-only and in-folder work; it announces (🟡 YELLOW)
before large/installs/long jobs; and it **stops and asks** (🔴 RED) before anything destructive or
out-of-scope — deletes, overwrites, system changes, `tools/` changes, running untrusted code on
the host, or touching data outside the workspace. The RED block is shown to you and **you** decide
yes/no. The agent never self-approves. Details and the full RED list are in [AGENTS.md](AGENTS.md) §3.

---

## The memory model in one paragraph

Context is a **working buffer**, not an archive. A small hot `STATE.md` (≤80 lines) is the only
thing a fresh session must read; completed tasks are written as warm `memory/` entries; the full
record lives in cold `REPORT.md` / `MAP.md` / `docs/LESSONS.md` (grep on demand). The agent
auto-checkpoints at task boundaries and under context pressure, and proactively offers a fresh
session around half the context window. Full design: [docs/MEMORY_ARCHITECTURE.md](docs/MEMORY_ARCHITECTURE.md).

---

## Conventions carried forward (from the droid workspace)

- `input/` is **read-only evidence/source** — never modify in place.
- `tools/` is **read-only during tasks**; never copy binaries into a project.
- Local services run on **127.0.0.1 only**.
- Untrusted code runs **only** in an isolated environment, never on the host.
- Nothing is uploaded to a third party.
- Learnings and diagrams are **auto-maintained** (see AGENTS.md §10).
