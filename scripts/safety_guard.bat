@echo off
setlocal EnableExtensions
REM ============================================================
REM  safety_guard.bat — RED-tier shell guard for Windows cmd
REM  (Phase 2, plan §2.3)  [loader — run this file]
REM
REM  Intercepts in THIS console session:
REM      del · rmdir · git clean · git reset · git checkout
REM  Each intercepted command needs an exact "yes" before it runs.
REM  (git reset / git checkout are over-intercepted on purpose —
REM   the safe side; harmless commands just get one extra "yes")
REM
REM  What this is:   a safety NET on top of the GREEN/YELLOW/RED
REM                  protocol (AGENTS.md §3). NOT the primary
REM                  control — the protocol and the user's
REM                  approval block are.
REM  Known gap:      Bionic's delete / replace_file tools do not
REM                  pass through cmd, so this guard cannot see
REM                  them.
REM  Scope:          this console window only (doskey macros are
REM                  per-console; a new window is guard-free).
REM
REM  The guard body lives in safety_guard_fn.bat (same folder);
REM  the doskey macros below call it by absolute path so it also
REM  works when the current directory is elsewhere.
REM
REM  Usage:          scripts\safety_guard.bat
REM  Unload:         doskey del= /insert & doskey rmdir= /insert
REM                  doskey "git clean"= /insert & doskey "git reset"= /insert
REM                  doskey "git checkout"= /insert
REM                  (or just close the console)
REM ============================================================

doskey del=@call "%~dp0safety_guard_fn.bat" DEL $*
doskey rmdir=@call "%~dp0safety_guard_fn.bat" RMDIR $*
doskey "git clean"=@call "%~dp0safety_guard_fn.bat" GITCLEAN
doskey "git reset"=@call "%~dp0safety_guard_fn.bat" GITRESET $*
doskey "git checkout"=@call "%~dp0safety_guard_fn.bat" GITCHECKOUT $*

echo safety_guard loaded (cmd): del, rmdir, git clean, git reset, git checkout now require "yes".
endlocal & exit /b 0
