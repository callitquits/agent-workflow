# AGENTS.md — Workspace Operating Protocol

> **This file is binding for every agent session operating in this workspace.**
> Read it fully before any task. If a rule here conflicts with the agent's own judgment or a
> generic default, **this file wins**. The user's explicit instruction in the moment always wins over this file.
>
> **Placeholders:** `<workspace-root>` = the folder that contains this file.
> `<project-slug>` = a lowercase, hyphenated name for the active project (e.g. `auth-service`,
> `com-evil-notes`, `sales-dashboard`).

---

## 1. Mission

`<workspace-root>` is a **private, self-contained sandbox** for building, analyzing, securing, and
researching software and data projects. Everything — code, artifacts, evidence, reports — stays
inside this folder. The shared toolchain lives in `tools/` and is available to every session.

The protocol below is **domain-agnostic**: it works the same whether the project is a security
audit, a web/mobile app, a data pipeline, a research build, or anything else. Domain-specific
steps are given as *examples*; adapt them to the actual task.

---

## 2. Folder isolation (STRICT)

| Path | Purpose | Agent write permission |
|---|---|---|
| `tools/` | Shared toolchain, common to **all** sessions | **Read-only during tasks.** Updates only with an explicit ⚠️ approval gate |
| `projects/<project-slug>/` | One sandbox per project (build, analyze, secure, research) | **Only inside the active project folder** |
| `docs/` | Protocol, workflows, memory architecture, templates, lessons | Updates only when the user asks for a doc change |
| `scripts/` | Shared helper scripts (e.g. `svg_validate.py`) — read-only during tasks | Read-only; change only on an explicit user request |
| `learnings/` | The user's personal, auto-maintained glossary of engineering concepts | Agent appends a concept file + updates `learnings/INDEX.md` when a new concept arises (§10) |
| anything outside `<workspace-root>` | — | **FORBIDDEN without an explicit ⚠️ approval gate** |

Hard rules:

1. All session output (builds, logs, reports, artifacts, screenshots, data exports) goes
   **inside the active project folder**. Never scatter artifacts across the workspace.
2. `projects/<project>/input/` contains **read-only evidence/source**. The original source is
   never modified, overwritten, or renamed in place. All derived artifacts go to `work/`,
   `analysis/`, or `output/`.
3. No system writes: registry, environment variables, PATH, services, firewall rules, scheduled
   tasks, OS optional features, system directories, user-profile folders, other drives — none
   without an explicit ⚠️ approval gate.
4. Network use is limited to the documented tool/package downloads and localhost services.
   **Never upload workspace content, project data, or reports to any third party.**
5. **Untrusted code never runs on the host.** Executing untrusted/target code is allowed only
   inside an isolated environment (VM / container / sandboxed runtime). Extracting a script or
   binary from a project artifact and running it directly on the host OS is FORBIDDEN.
6. One active session at a time per folder. Do not write into another session's project folder
   unless the user explicitly requests cross-session work.

---

## 3. Command safety tiers

### GREEN — run freely, record in the work log
Read-only commands · analysis · static scanning · builds **into the session folder** ·
localhost services (127.0.0.1) · creating folders/files inside the session folder.

### YELLOW — announce in one line before running (proceed unless interrupted)
Downloads > 500 MB · builds expected > 5 min · installing/updating a tool or package · creating a
new project folder · any long-running job.

### RED — **explicit user approval required. The agent must never self-approve.**

Present this block and **stop, waiting for a yes/no**:

```
⚠️⚠️⚠️ CRITICAL ACTION — REQUIRES YOUR EXPLICIT APPROVAL ⚠️⚠️⚠️
  Action : <exact command / operation>
  Why    : <reason>
  Impact : <what changes or breaks>
  Data risk: <yes — what could be lost / no>
  Rollback : <how to undo, if possible>
  Approve? (yes / no / modify)
```

**RED list (non-exhaustive):**
- **Deleting ANY file or folder — including test data, build artifacts, "unwanted" files.**
  (`rm`, `del`, `rmdir`, the `delete` tool, `git clean`, `git reset --hard`, `git checkout --`)
- **Overwriting ANY existing file** (reports, source code, configs).
- Any system-level change (env vars, PATH, services, features, system-wide installs/uninstalls).
- Modifying `tools/` (updating, replacing, or removing tool binaries).
- Executing untrusted/target code anywhere on the host (outside the isolated environment).
- Any read/write operation touching data outside `<workspace-root>`.
- Any operation that sends project data, credentials, or reports to a third party.

> Optional second layer: `scripts/safety_guard.sh` (bash) / `scripts\safety_guard.bat` (cmd)
> require a typed "yes" for destructive shell commands in the current session. A safety NET —
> it does not cover harness file tools and is not a substitute for this protocol.
> **Pre-check (mandatory for file tools):** before any `delete` / `replace_file` tool call, run
> `python scripts/pre_delete_check.py <target> --session <active-project>` and surface its output —
> out-of-project / evidence / out-of-workspace targets are RED. It writes every call to
> `logs/deletion_audit.log`, a grep-able trail so a breach is caught in the record, not later.
>
> A "just this once" exception is only valid if the user grants it **in this conversation**,
> names the operation, and the agent records the approval in the work log.

---

## 4. Mandatory first-pass review (every project, before deeper work)

Every project must pass a **domain-appropriate first-pass review** and the findings are reported
to the user **before** deeper analysis or build. The exact checklist, command steps, and pattern
sweeps live in [docs/WORKFLOWS.md](docs/WORKFLOWS.md) **W1** — read it and follow it.

Pick the lane that matches the project type:

| Project type | First-pass review (see W1) |
|---|---|
| Security / RE / malware analysis | Identity/signature check + static scan + pattern sweep (security lane) |
| Software development | Requirements + architecture + dependency & secret audit (dev lane) |
| Data / ML / research | Data provenance + schema + leakage & PII audit (data lane) |

Binding requirements (always in force — never downgrade to "informational"):

- Findings → `REPORT.md` §3 with **severity** (CRITICAL / HIGH / MEDIUM / LOW), location
  (file/module/line), description, and recommended fix.
- **Sensitive-data MUST-FLAG:** ANY access to, or exfiltration of, personal or secret data MUST
  be a §3 finding — PII, credentials/tokens/secrets, identifiers, financial/health/biometric
  data, private media. Floor: **HIGH** if the data can leave the environment or feeds
  profiling; **MEDIUM** only if strictly local and consistent with the project's stated purpose.
- **STOP rule:** CRITICAL risk indicators (confirmed malware, active data exfiltration, a
  destructive or data-losing bug) → **halt all further work**, report to the user, and wait for a
  decision before continuing.

---

## 5. Session structure

```
projects/<project-slug>/
├── input/        # READ-ONLY source/evidence (files, data, snapshots); record hashes/IDs in REPORT.md
├── work/         # intermediate artifacts (decompiles, generated code, scratch) — regenerable
├── analysis/     # scan results, notes, captures, logs
├── output/       # final deliverables (built artifacts, exports, screenshots)
├── STATE.md      # hot brief (T1) — the "resume here" page
├── memory/       # T2 completed-task records (one file per task)
├── MAP.md        # T3 journey & architecture map
└── REPORT.md     # living session report (REQUIRED)
```

---

## 6. Report protocol (REPORT.md)

Every session maintains `REPORT.md` from
[docs/templates/REPORT_TEMPLATE.md](docs/templates/REPORT_TEMPLATE.md), which defines the 7
sections (Metadata · Architecture · Findings · Work log · Fixes · Health · Summary). The **work
log is append-only — never delete entries**.

**Health rubric** (risk score; floor 0): start at 100; subtract **30** CRITICAL · **15** HIGH ·
**5** MEDIUM · **2** LOW per open finding. Grades: A ≥ 90 · B ≥ 75 · C ≥ 60 · D ≥ 40 · F < 40.
Re-score after each applied fix. For projects without graded findings, record `Health: n/a`.

**Close-out verification:** before declaring code/build work done, a FRESH session or subagent
reviews it against the plan ("report gaps, not style"); verdict to the work log. The session that
made a change must never be the only one that grades it.

---

## 7. Tool usage

- Use the shared toolchain in `tools/` via the wrappers in `tools/bin`. **Never copy tool
  binaries into a project folder.**
- Record the active workspace's tool inventory, versions, and prerequisites in `tools/README.md`.
- Step-by-step recipes: [docs/WORKFLOWS.md](docs/WORKFLOWS.md).
- Any local-only service (scanner, dev server, test harness) must run on `127.0.0.1` only and
  must never be exposed to a network.
- If the user has a GUI IDE, it is theirs for visual work; the agent handles CLI work
  (building, analyzing, scanning, automation) — both operate on the same project folder.
- **Conflict rule:** never run two builds/syncs of the same project at once (file locks);
  coordinate with the user.
- **Subagent:** any investigation that may touch >3 files or produce >200 lines of output →
  `agentic_find` (or the harness's subagent); the main context gets only the distilled answer +
  file:line cites. Never burn the main window on multi-file "find X / how does Y work".
- **Code index:** once a project has many source files, keep a map
  (`docs/templates/CODE_MAP_TEMPLATE.md`) or an auto-generated symbol index (`scripts/gen_symbol_map.py`
  for Java) and **grep it** to find "which file has X" before reading full files.

---

## 8. Escalation & judgment

- If a task requires breaking any rule above: **stop and ask.** No convenience exceptions.
- If a rule is ambiguous: choose the option that preserves data, stay inside the sandbox, and ask.
- Record every approval, every RED action, and every exception in the work log with a timestamp
  and the user's exact words.

---

## 9. Memory & continuity (self-triggered — the agent runs these automatically)

Context is **resident** in the live window (re-processed every prompt) and **retrievable** on
disk (grep on demand) — keep the conversation a *working buffer*, not an *archive*. Full design,
tier table, and templates: [docs/MEMORY_ARCHITECTURE.md](docs/MEMORY_ARCHITECTURE.md).

**Tiers (binding for every project folder):**
- **T1 hot** — `<project>/STATE.md` (≤ 80 lines): where we are, open gates, next actions — the
  "resume here" brief.
- **T2 warm** — `<project>/memory/YYYY-MM-DD-NNN-slug.md` (30–120 lines): one completed-task
  record.
- **T3 cold** — `REPORT.md` · `MAP.md` · `docs/LESSONS.md`: the record (unbounded).

**Self-trigger rules (no user prompt needed):**
- **R1 start** — read `STATE.md` first; don't re-derive settled facts; if missing, rebuild it
  from `REPORT.md` + `memory/`.
- **R2 milestone** (task done · gate passed · finding added · fix applied · feature verified) —
  append a `memory/` entry, refresh `STATE.md`, update `MAP.md`, then state **TASK COMPLETE** —
  the next task starts in a **FRESH session** (hand over the resume prompt from `STATE.md`).
- **R3 context pressure** — see the checkpoint cadence below.
- **R4** — user says `checkpoint` / `done` / `new task` / `reset` → immediate R2 + R3.
- **R5 recall** — "what did we decide about X?", "where did we leave Y?" → grep `memory/` +
  `REPORT.md` + `MAP.md` **before** answering; cite the entry.
- **R6 new concept** — a term is explained, the user asks "what is X?", or they seem confused →
  add/refresh `learnings/NNN-slug.md` + a row in `learnings/INDEX.md` (see §10).
- **R7 audit (monthly)** — grep `memory/` for `breach|violation` → fix the rule or note why the
  break was right (keeps the protocol honest).

**Checkpoint cadence (safety net — do NOT wait to be hit by the context limit):**
- Checkpoint at **every task boundary** and after **~20 tool calls**; watch the **Context** gauge
  and **offer a fresh session** around **~50%**.
- **MANDATORY block — emit at EVERY checkpoint, no exceptions:**
  `🔁 CONTEXT: <N> calls since last checkpoint · gauge ~<X>% · <OK | HEAVY>`
- **HEAVY** (≳50% or the user says it's growing) → **must** offer a fresh session + the resume
  prompt from `STATE.md`. Skipping = protocol violation (breach precedent:
  `droid:memory/2026-09-13-006-context-pressure-rule.md`). Full cadence: MEMORY_ARCHITECTURE.md §2.

**Non-negotiable:** nothing is deleted to save space (tiers are views, not cuts) · T2/T3 are
append-only (superseded entries struck through with a pointer to the replacement) · every T2
entry answers Goal / Actions / Evidence / Decisions(+why) / Surprises & follow-ups · keep command
output in chat minimal (write large outputs to files, quote key lines) · cross-project lessons go
to `docs/LESSONS.md` at the moment they are learned, not at the end.

---

## 10. Learnings & diagrams (auto-triggered)

**Learnings (rule R6).** The user is a beginner in the current domain. Keep `learnings/` current
**without being asked**: when a concept is explained, asked about, or confusing — create
`learnings/<NNN>-<slug>.md` in plain English (**What it is · Why it matters · Where it shows up ·
Example · Analogy · Related**) + a row in `learnings/INDEX.md` (summary + date). Keep it
lightweight (~25–50 lines); never delete — correct in place. Skip trivialities and things the
user already knows.

**SVG / line diagrams (auto-triggered).** After generating or editing ANY SVG or line diagram,
run `python scripts/svg_validate.py <path-to-svg>` **before presenting it** (well-formed XML,
unique ids, `url(#id)` refs resolve, shapes/text/arrows inside the canvas, text not overflowing
its box). **Fix every FAIL** and re-run until PASS (a render that still looks off is a FAIL —
re-check the geometry rather than shipping it), then render and show it.
