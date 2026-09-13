# LEARNINGS — your personal glossary of engineering concepts

> A beginner-friendly reference you can read at your own pace. **One file per concept**, written
> in plain English with an analogy and a real example from our work.
>
> **This folder is maintained automatically.** Whenever a new term or idea comes up while we work
> (or you ask "what is X?"), a file is added here and this index is updated. See the
> auto-trigger rule in `AGENTS.md §10`.

## How to use this
1. Read the **Reading order** below — a gentle path through the concepts.
2. Each file answers: **What is it? → Why it matters → Where it shows up → Example → Analogy →
   Related terms.**
3. When you're stuck on a word we used in chat, check here first — or just ask, and I'll add it.

## Reading order (the gentle path)
1. [What is a sandbox workspace?](001-what-is-a-sandbox-workspace.md) — why work lives in one
   folder, and why the agent can't touch anything outside it
2. [Context refresh in the same chat](002-context-refresh-in-the-same-chat.md) — why your
   context gauge can reset mid-chat (Bionic overflow handoff), and why files beat chat

## Index (all files)

| # | File | One-line summary | Added |
|---|------|------------------|-------|
| 001 | [what-is-a-sandbox-workspace](001-what-is-a-sandbox-workspace.md) | A self-contained folder with its own rules; the agent is walled in, your data stays put | 2026-09-13 |
| 002 | [context-refresh-in-the-same-chat](002-context-refresh-in-the-same-chat.md) | Bionic's overflow handoff resets context mid-chat — a lossy safety net, not a triggerable tool | 2026-09-13 |

## Architecture of this folder
```
learnings/
├── INDEX.md            ← you are here: index + reading order + how it's maintained
└── NNN-slug.md         ← one concept per file, numbered, append-only
```
**Maintenance rule:** new concept → new `NNN-slug.md` (next number) + a row in the Index table.
Never delete a concept file — if one is wrong, correct it in place and note the change.
