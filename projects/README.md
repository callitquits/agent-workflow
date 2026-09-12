# projects/ — one sandbox per project

Each project gets **its own folder** here. The agent works only inside the active project
folder (AGENTS.md §2). One active session at a time per folder.

## Standard layout (create at intake, W0)

```
projects/<project-slug>/
├── input/        # READ-ONLY source/evidence (files, data, snapshots) — never modify in place
├── work/         # intermediate artifacts (decompiles, generated code, scratch) — regenerable
├── analysis/     # scan results, notes, captures, logs
├── output/       # final deliverables (built artifacts, exports, screenshots)
├── STATE.md      # hot brief (T1) — the "resume here" page
├── memory/       # T2 completed-task records (one file per task)
├── MAP.md        # T3 journey & architecture map
└── REPORT.md     # living session report (REQUIRED)
```

## Naming
`<project-slug>` = lowercase, hyphenated, no spaces. Use the package/app name, repo name, or a
short descriptive slug: `auth-service`, `com-evil-notes`, `sales-dashboard`, `etl-pipeline`.

## Starting a new project (W0 → W1)
1. Create the folder + the `input/ work/ analysis/ output/` subfolders.
2. Copy `docs/templates/{STATE,REPORT,MAP}_TEMPLATE.md` into it (as `STATE.md`, `REPORT.md`,
   `MAP.md`); create an empty `memory/`.
3. Drop the source/evidence into `input/`; record hashes in `REPORT.md §1`.
4. Run the **mandatory first-pass review** (W1) before any deeper work.

> This `README.md` is a convention file — it is **not** a project itself.
