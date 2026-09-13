# MEMORY & CONTINUITY ARCHITECTURE

> Canonical design for how agent sessions manage context, memory, and continuity across
> conversations and days. Binding via AGENTS.md §9; global via the harness global instructions.
> Domain-agnostic — applies to any project in this workspace.

---

## 0. The root problem (and why this fixes it)

LLM context is **resident**: every token in the conversation is re-processed on every prompt. Long
sessions → slow prompts, truncation, lost nuance. You *cannot* make a 100k-token conversation
cheap by prompting harder.

The fix: make context **retrievable** instead of **resident**.

- What must be true **right now** → small hot file (cheap to load every session)
- What happened **and why** → structured cold files (grep on demand)
- The conversation becomes a **working buffer**, not an **archive**

The trade is residency for retrievability — and reasoning gets **better** over time, because
decisions *with rationale* accumulate on disk instead of evaporating.

## 1. The four tiers

| Tier | File | Size budget | Content | Updated when |
|---|---|---|---|---|
| **T0 working** | (the live chat) | unbounded — the enemy | current task, in-flight reasoning | every turn |
| **T1 hot** | `<project>/STATE.md` | **≤ 80 lines** | where we are, open gates, next actions, env quirks — the "resume from here" brief | milestones · before long ops · on checkpoint |
| **T2 warm** | `<project>/memory/YYYY-MM-DD-NNN-<slug>.md` | 30–120 lines each | completed-task records: goal, actions, evidence, decisions+why, surprises | **every task/milestone completion** |
| **T3 cold** | `REPORT.md` (formal) · `MAP.md` (journey) · `docs/LESSONS.md` (cross-project) | unbounded | the record: findings, decision log, issue/fix log, guardrails & risk ledger, reusable lessons | milestones |

**Rules:**
1. **Nothing is deleted to save space.** Tiers are *views*, not cuts. T1 points into T2/T3; it
   never replaces them. The ≤80-line cap limits the *brief*, not the *record*.
2. T1 is the **only** file a fresh session must read. T2/T3 are read **on demand** (grep first,
   then read the hit file) — that's how a 3-day-old detail is one search away without carrying
   150k tokens.
3. T2/T3 are **append-only**; superseded entries are struck through with a pointer to the
   replacement (audit trail preserved).
4. Every T2 entry answers five questions: **Goal / Actions / Evidence / Decisions(+why) /
   Surprises & follow-ups.**

## 2. Self-trigger rules (the agent runs these automatically — no user prompt needed)

| # | Trigger (observable condition) | Agent action |
|---|---|---|
| R1 | **Session start** (first action in a project) | Read `STATE.md` → check open gates → act. If `STATE.md` missing: build it from `REPORT.md` + `memory/` |
| R2 | **Milestone complete** (task done · gate passed · finding added · fix applied · feature verified) | Append `memory/` entry (T2) + refresh `STATE.md` (T1) + update `MAP.md` log (T3) + state **TASK COMPLETE** — next task in a **fresh session** (AGENTS.md §9 R2) |
| R3 | **Context pressure** (≥ 20 tool calls since last checkpoint · OR any single output > 100 lines · OR user shifts to a new topic) | Emit the mandatory 🔁 CONTEXT block; if HEAVY, offer a fresh session + resume prompt from `STATE.md`. **Canonical wording: AGENTS.md §9 R3 + global instructions rule 5 — quote, never rephrase.** |
| R4 | **User says**: `checkpoint` / `done` / `new task` / `reset` | Immediate R2 + R3 |
| R5 | **User references the past** ("what did we decide about X?", "where did we leave Y?") | Grep `memory/` + `REPORT.md` work log + `MAP.md` **before answering**; cite the entry ID |

**Escape hatch:** one word — `checkpoint` — always does R2+R3, even mid-task.

## 3. Why this preserves (and improves) high-reasoning work

- **Decision logs store rationale, not just outcomes** → future sessions reason from documented
  thinking instead of amnesia. "Why did we pick X over Y?" stays answerable in week 3.
- **Cold tier is greppable** → multi-day context is *retrievable on demand*; nothing needs to
  survive in the live window.
- **Hot tier stays small** → per-prompt cost stays low → you can afford a **bigger thinking budget
  / stronger model** in the same wall-clock time. Speed savings are reinvested into reasoning.

## 4. Wiring (per workspace)

| Piece | Location |
|---|---|
| Binding rule | `AGENTS.md` §9 |
| Hot brief template | `docs/templates/STATE_TEMPLATE.md` |
| Warm entry template | `docs/templates/MEMORY_TEMPLATE.md` |
| Journey map template | `docs/templates/MAP_TEMPLATE.md` |
| Cross-project lessons | `docs/LESSONS.md` |
| Per-project instances | `projects/<project>/{STATE.md, memory/, MAP.md, REPORT.md}` |

## 5. Where the global instructions live (harness-dependent)

Paste the 12-rule protocol ([GLOBAL_INSTRUCTIONS.txt](GLOBAL_INSTRUCTIONS.txt)) into your
harness's **global instructions** setting (e.g. LM Studio → Settings → Bionic → Global
Instructions, or your harness's equivalent). Keep it short — it is injected into every prompt, so
length has a real cost.

## 6. Harness tuning (speed side, optional)

1. Context window → as large as the model supports (biggest single win).
2. GPU offload → max layers (if you have a GPU).
3. Quantization → a balance of size/speed (e.g. Q4/Q5 for large local models).
4. Prompt caching → on (if offered).
5. Thinking budget → cap for routine steps, raise for analysis.
