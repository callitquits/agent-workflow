# 001 — What is a sandbox workspace?

Keywords: sandbox, workspace, isolation, green yellow red, rules, surface area, scope, agents.md

**What it is.** A **sandbox** is one self-contained folder (the workspace root) that holds
*everything* for a job — source, tools, outputs, notes — plus a written set of rules
(`AGENTS.md`) that tells the agent what it may and may not do there. Nothing in the work is
scattered around your machine; it all lives in one place.

**Why it matters.** Because the agent can act fast and make mistakes, we give it a *limited
surface area*. If everything is in one folder, a bad command can only affect that folder — it
can't wander off and delete unrelated files or change system settings. The rules (GREEN /
YELLOW / RED in `AGENTS.md §3`) make the boundaries explicit: the agent acts freely inside the
sandbox, announces medium-risk steps, and **stops to ask** before anything destructive or
out-of-scope.

**Where it shows up.**
- Folder isolation: `projects/<project>/`, `tools/`, `docs/`, `learnings/` — each with its own
  write rules (`AGENTS.md §2`).
- The `input/` folder is **read-only evidence**: the original files are never modified in place.
- Anything **outside** the workspace root is RED — the agent must get your explicit approval.

**Example from a template.** When you bootstrap a new project you copy the template to
`projects/<project-slug>/` and all builds, logs, and artifacts land *inside* that folder. The
agent never writes to `C:\Sandbox\droid`-style shared spots or your `Desktop` without a 🔴 gate.

**Analogy.** Think of the sandbox as a **sealed workbench** in a clean room. You hand the agent
the parts, it works on the bench, and nothing it touches can fly out the door. To move anything
outside the room, it has to knock and wait for you to say "okay, take that out."

**Related:** the GREEN/YELLOW/RED safety tiers (`AGENTS.md §3`) · the one-sandbox-per-project
layout (`projects/README.md`).
