# Context refresh in the same chat (Bionic overflow handoff)

Keywords: context refresh, bionic, overflow, handoff document, same chat, gauge, context window, fresh context

**Added:** 2026-09-13 — user noticed the context gauge "reset" without starting a new chat.

## What is it?
When the model's context window fills up mid-task, **Bionic (the app, not the agent)** steps in:
it makes the current agent write a short **handoff document** (task, decisions, state), then
continues the *same chat* with a fresh small context containing that handoff instead of the full
history. Your chat still *looks* continuous on screen, but the prompt actually sent to the model
shrank dramatically.

## Why it matters
- It is a **safety net, not a tool**: it fires only at the overflow edge. No one can trigger it
  on demand — the agent has no "compact context" tool, and LM Studio has no native
  "compact this chat" button (open feature request: lmstudio-bug-tracker #1677).
- It is **lossy**: summaries keep the gist; fine detail from the *middle* of the conversation
  fades first. Anything important must already be on disk (STATE.md, memory/, git).
- That's exactly why the checkpoint discipline exists: **files are the source of truth, the
  chat is disposable.** A checkpointed task survives any compaction.

## Where it shows up
- Bionic agent sessions that run long (many tool calls, big outputs).
- The handoff document appears at the start of the next agent instance's prompt
  ("Another agent has already started work… ran out of context").

## Example
2026-09-13: the strict-context-rule task finished, but the session was long. Instead of the
chat dying, Bionic generated a handoff and continued the same window. The new instance verified
repo state from disk (git status) rather than trusting the chat history — and that worked.

## Analogy
A long phone call where the receptionist, at the moment the line is about to drop, writes a
sticky note with the key points and hands the call to a new operator. The caller (you) hears no
gap — but the new operator only knows what's on the sticky note. The files on disk are the
company's official record; the sticky note is just enough to keep the call going.

## Opt-in alternative (in-chat compression)
LM Studio Hub community plugins do real compression in the same chat, with a manual `/compress`:
`rootmonster/context-compressor`, `alexandreaxell/context-compactor`. Caveat: summarizing is
wrong when the old messages *are the data* (log analysis, hex dumps) — turn auto-compact off
there.

## Related
- [What is a sandbox workspace?](001-what-is-a-sandbox-workspace.md)
- `AGENTS.md §9` — MANDATORY context block (🔁 CONTEXT) and the fresh-session rule
- `docs/templates/STATE_TEMPLATE.md` — the Resume prompt that makes a fresh chat cheap
