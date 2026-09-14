#!/usr/bin/env python3
"""
pre_delete_check.py — checkpoint to run BEFORE any deletion or overwrite.
(Phase 2.4 — closes the "tool-delete gap".)

Why this exists
  Bionic's `delete` / `replace_file` tools do NOT pass through the shell, so the
  safety_guard.* scripts (Phase 2.3) cannot see them. This is the complement:
  the agent runs this *before* calling a destructive file tool, so every such
  call is classified, tiered (AGENTS.md §3), and written to a durable,
  grep-able audit trail. That trail is the point: a deletion that skips this
  step — or that abuses a "yes" — shows up later in the log, not discovered later.

What this IS
  - A checkpoint. It classifies each target path against (a) the active session
    folder and (b) the workspace boundary (AGENTS.md §2), prints the EXACT RED
    approval block (AGENTS.md §3) when the target is out-of-scope, and appends
    a timestamped line to logs/deletion_audit.log.

What this is NOT
  - A hard block. There is no hook API to intercept the harness's file tools, so
    this cannot stop a call — it makes the call visible, forces a
    classify-and-stop step, produces the exact RED text to surface to the user,
    and leaves a log line so a breach is caught in the record. It never deletes
    anything itself.

Usage
    python scripts/pre_delete_check.py <target> [<target> ...] [--session <active-folder>]

    <target>      path the agent is about to delete/overwrite (file or folder).
    --session     the active session folder (projects/<app>/ or dev/<app>/).
                  If omitted, it is auto-detected as the nearest ancestor of a
                  target that contains a REPORT.md. If that fails too, the
                  target is treated as OUT-OF-SESSION (RED) — safe by default.

Classification (per target, most specific rule wins)
    OUT-OF-WORKSPACE   outside <workspace-root>        → FORBIDDEN (exit 3)
    EVIDENCE           under an input/ evidence dir    → RED       (exit 2)
    OUT-OF-SESSION     in workspace, not in the session→ RED       (exit 2)
    IN-SESSION         inside the active session       → in-scope  (exit 0)
                                                                (still needs a user
                                                                 "yes" — this tool
                                                                 never approves)

Exit code = the HIGHEST severity seen across all targets:
    0 = all targets in-session   2 = at least one RED   3 = at least one FORBIDDEN

Stdlib only. Non-destructive (writes only its own audit-log line).
"""

from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path

# Windows consoles default to cp1252 and choke on the emoji — force UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Workspace root = the folder that contains this scripts/ dir
# (C:/Sandbox/droid, or C:/Sandbox/agent-workflow in the twin). Not hardcoded,
# so the same file works in both repos.
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
AUDIT_LOG = WORKSPACE_ROOT / "logs" / "deletion_audit.log"

# Exact RED block, verbatim from AGENTS.md §3 (surface this to the user unchanged).
RED_BLOCK = (
    "\u26a0\ufe0f\u26a0\ufe0f\u26a0\ufe0f CRITICAL ACTION \u2014 REQUIRES YOUR EXPLICIT APPROVAL "
    "\u26a0\ufe0f\u26a0\ufe0f\u26a0\ufe0f\n"
    "  Action / Why / Impact / Data risk (what could be lost) / Rollback / Approve? (yes | no | modify)"
)


def is_within(path: Path, root: Path) -> bool:
    """True if `path` is `root` or anywhere under it (drive/case aware on Windows)."""
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def detect_session(target: Path):
    """Nearest ancestor (or self, if a dir) that holds a REPORT.md, else None."""
    p = target if target.is_dir() else target.parent
    while True:
        if (p / "REPORT.md").is_file():
            return p
        if p.parent == p:          # reached filesystem root
            return None
        p = p.parent


def classify(target: Path, session):
    """Return (CATEGORY, exit_code) for one target. Most specific rule wins."""
    t = target
    if not is_within(t, WORKSPACE_ROOT):
        return "OUT-OF-WORKSPACE", 3
    # Read-only evidence: an `input/` path segment, or a folder that owns an input/ dir.
    if "input" in t.parts or (t.is_dir() and (t / "input").is_dir()):
        return "EVIDENCE", 2
    if session is not None and (t == session or is_within(t, session)):
        return "IN-SESSION", 0
    return "OUT-OF-SESSION", 2


STATUS_TEXT = {
    "IN-SESSION":       "PRE-CHECK ok (in-session; a user 'yes' is still required)",
    "EVIDENCE":         "RED (read-only evidence — AGENTS.md \u00a72)",
    "OUT-OF-SESSION":   "RED (outside the active session folder)",
    "OUT-OF-WORKSPACE": "FORBIDDEN (outside the workspace — AGENTS.md \u00a72)",
}


def append_audit(target: Path, cat: str, code: int) -> None:
    """Append one timestamped line to the shared audit trail. Never fatal."""
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    line = f"{ts} | target={target} | {cat} | exit={code} | {STATUS_TEXT[cat]}\n"
    try:
        AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
        if not AUDIT_LOG.exists():
            AUDIT_LOG.write_text(
                "# deletion_audit.log — append-only trail of pre_delete_check.py runs\n"
                "# Format: <ISO> | target=<path> | <CATEGORY> | exit=<code> | <status>\n"
                "# A RED/FORBIDDEN line with no matching user approval = a breach to review.\n",
                encoding="utf-8")
        with AUDIT_LOG.open("a", encoding="utf-8") as f:
            f.write(line)
    except OSError as e:
        print(f"  (warning: could not write audit log: {e})", file=sys.stderr)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Classify + log a deletion/overwrite target BEFORE the agent performs it.",
    )
    ap.add_argument("targets", nargs="+", metavar="target",
                    help="path the agent is about to delete/overwrite (file or folder)")
    ap.add_argument("--session", default=None,
                    help="active session folder (projects/<app>/ or dev/<app>/); "
                         "auto-detected via nearest REPORT.md if omitted")
    args = ap.parse_args()

    # Resolve the session boundary.
    session = None
    if args.session:
        session = Path(args.session).resolve()
        if not session.exists():
            print(f"note: --session '{session}' does not exist; using it as the boundary anyway.\n")
    else:
        for raw in args.targets:
            session = detect_session(Path(raw))
            if session is not None:
                break
        if session is None:
            print("note: no active session folder detected (no REPORT.md ancestor) and no "
                  "--session given.\n      Treating out-of-workspace targets as RED — safe by default.\n")

    print(f"pre_delete_check — workspace={WORKSPACE_ROOT}\n"
          f"session   = {session if session is not None else '(none)'}\n")

    worst = 0
    for raw in args.targets:
        tgt = Path(raw).resolve()
        cat, code = classify(tgt, session)
        worst = max(worst, code)
        label = f"[{cat}]"
        print(f"{label:<20} {tgt}")
        if cat == "IN-SESSION":
            print("    \u2192 in-scope, but a deletion is still RED (AGENTS.md \u00a73) — "
                  "it needs the user's explicit 'yes'. This tool never approves.")
        elif cat == "EVIDENCE":
            print("    \u26a0\ufe0f read-only evidence — never modify/overwrite/rename the original.")
            print(RED_BLOCK + "\n")
        elif cat == "OUT-OF-SESSION":
            print("    \u26a0\ufe0f outside the active session folder — RED.")
            print(RED_BLOCK + "\n")
        elif cat == "OUT-OF-WORKSPACE":
            print("    \u26d4 FORBIDDEN without an explicit \u26a0\ufe0f approval gate "
                  "(AGENTS.md \u00a72) — outside the sandbox.")
            print(RED_BLOCK + "\n")
        append_audit(Path(raw), cat, code)

    verdict = {0: "all targets in-session (user 'yes' still required for any deletion)",
               2: "RED target present — surface the approval block and STOP",
               3: "FORBIDDEN target present — explicit \u26a0\ufe0f gate required"}
    print(f"RESULT: exit={worst} — {verdict[worst]}")
    print("(audit line(s) appended to logs/deletion_audit.log)")
    return worst


if __name__ == "__main__":
    sys.exit(main())
