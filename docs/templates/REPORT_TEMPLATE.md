# REPORT TEMPLATE — copy this to `projects/<project-slug>/REPORT.md`

> Keep this file **current at all times** (AGENTS.md §6). Never delete work-log entries.
> Health rubric: 100 − (30×CRIT + 15×HIGH + 5×MED + 2×LOW) open findings. Floor 0.
> Grades: A ≥ 90 · B ≥ 75 · C ≥ 60 · D ≥ 40 · F < 40. Record `n/a` if there are no graded findings.

---

# REPORT — <Project Name>

## 1. Metadata

| Field | Value |
|---|---|
| Project folder | `projects/<project-slug>/` |
| Project type | security · dev · data · research · other |
| Source / artifact ID | <package name, repo URL, dataset name, …> |
| Version / commit / hash | <version, git SHA, or data hash> |
| Evidence hash (input/) | <sha256 of the read-only source> |
| Size | |
| Session opened | YYYY-MM-DD |
| Status | intake · reviewing · analyzed · building · verifying · done |
| **Health score** | **__ / 100 (grade __)** or n/a |

## 2. Architecture

- **Purpose (what the target does):**
- **Structure (top levels):** <package/module/schema layout>
- **Key entry points** (main / routes / models / jobs — note the important ones):
- **Data flow** (inputs → processing → storage/network outputs):
- **Dependencies + versions + licenses:**
- **Complexity / obfuscation level:** none / partial / heavy — *analysis feasibility:*
- **External behavior:** endpoints, ports, third-party services, cleartext?

## 3. Findings (first-pass review, W1)

| ID | Severity | Finding | Location (file/module:line) | Recommendation | Status |
|----|----------|---------|------------------------------|----------------|--------|
| S-01 | CRITICAL/HIGH/MED/LOW | | | | open · verified · fixed · false-positive |

> **Sensitive-data MUST-FLAG** (AGENTS.md §4): any access to / exfiltration of personal or
> secret data is a §3 finding — never "informational".
>
> **STOP-RULE note:** if CRITICAL risk indicators were found, state here what halted work and
> what the user decided.

## 4. Work log (append-only)

| # | Time (local) | Action / command | Result | Note |
|---|--------------|------------------|--------|------|
| 1 | YYYY-MM-DD HH:MM | intake: copied source, hash recorded | ok | |
| 2 | | first-pass review (W1) | N findings | see §3 |
| | | | | |

> Record approvals here too: "2026-09-12 21:40 — user approved 🔴 deletion of X (exact words: '…')".

## 5. Fixes

### 5.1 Recommended (not applied)

| ID | Fix | Effort | Why |
|----|-----|--------|-----|
| F-01 | | low/med/high | |

### 5.2 Applied

| ID | Fix | Where | Evidence (file/output) | Re-verified |
|----|-----|-------|-------------------------|-------------|
| F-02 | | | | yes/no |

## 6. Health

| Date | Score | Grade | Delta reason |
|------|-------|-------|--------------|
| | | | initial review |
| | | | after fixes F-xx |

## 7. Summary & next steps

- **Key findings (plain language):**
- **What we changed (if any):**
- **Risks remaining:**
- **Next steps:**
