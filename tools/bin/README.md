# tools/bin — wrapper convention

Thin wrappers give every tool a **stable, predictable name** so workflows (and the agent) don't
hard-code install paths. Each tool gets a POSIX shell wrapper (`<tool>`) and a Windows batch
wrapper (`<tool>.bat`).

## Add a wrapper

`<tool>` (sh):
```sh
#!/usr/bin/env sh
# thin wrapper: resolve the real binary, exec it with all args
DIR="$(cd "$(dirname "$0")/.." && pwd)"
exec "$DIR/<tool>/bin/<real-binary>" "$@"
```

`<tool>.bat` (cmd):
```bat
@echo off
setlocal
set DIR=%~dp0\..
"%DIR%\<tool>\bin\<real-binary>.exe" %*
```

## Rules
- Wrappers only **forward** to the real binary — no logic, no `exit`, no side effects
  (a wrapper that calls another `.bat` ending in `exit` can kill the caller — see
  `docs/LESSONS.md`).
- Wrappers are tracked in git; the binaries they point to are **not**.
- Changing which binary a wrapper points to is a 🔴 RED action (it touches `tools/`).
