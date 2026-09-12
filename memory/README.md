# memory/ — T2 completed-task records (warm tier)

One **append-only** file per completed task, named:

```
YYYY-MM-DD-NNN-<slug>.md
```

- `YYYY-MM-DD` — the date the task completed
- `NNN` — a per-day sequence (001, 002, …)
- `<slug>` — a short kebab-case name (e.g. `first-scan`, `auth-fix`)

Every entry answers the five questions (see `docs/templates/MEMORY_TEMPLATE.md`):
**Goal / Actions / Evidence / Decisions(+why) / Surprises & follow-ups.**

Rules (AGENTS.md §9):
- **Append-only.** Never delete; supersede with a struck-through note + pointer.
- Written on every **milestone** (R2): task done · gate passed · finding added · fix applied ·
  feature verified.
- 30–120 lines each — enough to resume, not a full report.

> This workspace's top-level `memory/` holds records about the *workspace itself* (protocol
> changes, template edits). Per-project task records live under
> `projects/<project-slug>/memory/`.
