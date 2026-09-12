# Toolchain — shared tools for this workspace

> `tools/` is the **shared, read-during-tasks** toolchain. Binaries live here (and are
> git-ignored); only `tools/README.md` and the `tools/bin/` wrappers are tracked.
> **Never copy tool binaries into a project folder** — call them through `tools/bin`.
> Updating/replacing binaries is a 🔴 RED action (AGENTS.md §3) — needs explicit approval.

## How it works
- Real binaries/installations live under `tools/<tool>/`.
- Thin **wrappers** in `tools/bin/` put them on a stable, predictable name (see
  `tools/bin/README.md` for how to add one).
- Persisted environment (PATH, `*_HOME`) is set via `tools/setenv.bat` (cmd) or
  `tools/setenv.sh` (bash), or your harness's equivalent.

## Installed & verified (fill in for this workspace)

| Tool | Version | Purpose | Verified |
|---|---|---|---|
| <e.g. Python> | 3.11.x | scripting, scanners, automation | ✓ |
| <e.g. Node> | 20.x | JS/TS builds | ✓ |
| <your tool> | | | |

## Environment

- `<TOOL>_HOME` = `tools/<tool>` (example)
- `PATH` includes `tools/bin`

## Commands (examples)

```bat
:: --- your toolchain goes here ---
python --version
node --version
```

## Layout

```
tools/
├── README.md      ← you are here (tracked)
├── setenv.bat     ← (tracked) cmd environment
├── setenv.sh      ← (tracked) bash environment
├── bin/           ← (tracked) thin wrappers
│   ├── README.md
│   └── <tool> / <tool>.bat
└── <tool>/        ← (git-ignored) the actual binaries/installs
```
