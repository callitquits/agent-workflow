# CODE_MAP — <project-slug>

> **What this is:** a hand-maintained repo map for a *development* project (new code you write).
> Keep it ≤60 lines. For large *generated/decompiled* source trees, prefer an auto-generated
> symbol index (e.g. `scripts/gen_symbol_map.py` for Java → `analysis/symbols.txt`) instead.
>
> **When to keep one:** the project has grown past ~10 source files. Below that, just read the
> files — a map is overhead, not a help (AGENTS.md §7).
>
> **How to use it:** in a fresh session, read THIS before exploring the tree. Grep it to find
> "which file has X", then open only that file.
>
> **Refresh:** every R2 milestone (after a completed task) — and the moment you add, rename, or
> restructure a file.

**Last updated:** YYYY-MM-DD — <one-line note, e.g. "added payment module">
**Branch / project:** `projects/<project-slug>/` · <build/run command>

---

## Entry points

| What | Where |
|---|---|
| App / program entry | `src/.../main.*` |
| Root screen / CLI entry | `src/.../entry.*` |
| DI / service wiring | `src/.../container.*` |
| Networking | `src/.../net/*` |
| Persistence | `src/.../data/*` |

## File → purpose → key symbols

| File | Purpose | Key symbols (classes / functions) |
|---|---|---|
| `src/.../ui/Home.kt` | Home screen | `Home`, `onItemTap` |
| `src/.../data/Repository.ts` | Data access | `Repository`, `load`, `save` |
| `src/.../net/api.go` | HTTP client | `Client`, `Get`, `Post` |

> One row per source file that matters. Add/remove rows as the code changes.
> "Key symbols" = the things you'd `grep` for — names, not descriptions.

## Where things live (cheat sheet)

- **Models/DTOs:** `src/.../models/`
- **UI / views:** `src/.../ui/`
- **Business logic:** `src/.../core/` or `src/.../domain/`
- **Config/flags:** `src/.../config/`
- **Tests:** `<test-root>/` (unit) · `<e2e-root>/` (integration/e2e)

## Notes for the next session

- <anything non-obvious: build quirks, gotchas, "this file is generated, don't edit">
