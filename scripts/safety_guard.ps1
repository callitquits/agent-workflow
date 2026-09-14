# safety_guard.ps1 — RED-tier shell guard for PowerShell (Phase 2, plan §2.3)
#
# Usage (in the PowerShell session you want protected):
#     . C:\Sandbox\droid\scripts\safety_guard.ps1
#   (if your execution policy blocks it: powershell -ExecutionPolicy Bypass,
#    or `Set-ExecutionPolicy -Scope Process Bypass` first — the guard MUST
#    load loudly; a silent failure means NO guard)
# Unload (or start a new session):
#     Remove-Item function:sg-Remove, function:sg-git -ErrorAction SilentlyContinue
#     Remove-Item alias:del, alias:erase, alias:rmdir -ErrorAction SilentlyContinue
#
# Wraps: Remove-Item/del/erase/rmdir · git (clean / reset --hard / checkout --)
# Every wrapped call prints a warning and requires a typed "yes" before the
# real command runs. Anything else (including "y") aborts.
#
# What this is:   a safety NET on top of the GREEN/YELLOW/RED protocol
#                 (AGENTS.md §3). NOT the primary control — the protocol
#                 and the user's approval block are.
# Known gap:      Bionic's delete / replace_file tools do not pass through
#                 PowerShell, so this guard cannot see them.
# Scope:          this PowerShell session only (functions die with it).
#
# How it works: `del`/`erase`/`rmdir` are aliases of Remove-Item in
# PowerShell; a same-named FUNCTION outranks the cmdlet, and the aliases
# keep pointing at that name — so one function covers all four. The real
# cmdlet is captured as a CommandInfo object before the shadowing function
# exists, so it cannot recurse.

function sg-confirm {
    param([string]$What)
    Write-Host ""
    Write-Host "  !!! DESTRUCTIVE COMMAND INTERCEPTED !!!" -ForegroundColor Yellow
    Write-Host "    Command: $What"
    $a = Read-Host "    Approve? (yes/no)"
    if ($a -cne 'yes') { Write-Host "    ABORTED - nothing was done." -ForegroundColor Red; return $false }
    return $true
}

$realRemove = Get-Command Remove-Item -CommandType Cmdlet

function sg-Remove {
    if (-not (sg-confirm "Remove-Item $args")) { return }
    & $realRemove @args
}
Set-Alias -Name del   -Value sg-Remove
Set-Alias -Name erase -Value sg-Remove
Set-Alias -Name rmdir -Value sg-Remove
# Also catch direct `Remove-Item` calls: a function named Remove-Item
# outranks the cmdlet of the same name.
function Remove-Item { if (-not (sg-confirm "Remove-Item $args")) { return }; & $realRemove @args }

function sg-git {
    $cmd = @($args)
    if ($cmd.Count -ge 1 -and $cmd[0] -eq 'clean') {
        if (-not (sg-confirm "git $args")) { return }
    }
    if ($cmd.Count -ge 2 -and $cmd[0] -eq 'reset' -and $cmd[1] -eq '--hard') {
        if (-not (sg-confirm "git $args")) { return }
    }
    if ($cmd.Count -ge 2 -and $cmd[0] -eq 'checkout' -and $cmd[1] -eq '--') {
        if (-not (sg-confirm "git $args")) { return }
    }
    & git.exe @cmd
}
Set-Alias -Name git -Value sg-git

Write-Host "safety_guard loaded (PowerShell): Remove-Item/del/erase/rmdir + git clean/reset --hard/checkout -- now require 'yes'."
Write-Host "  Scope: THIS session only."
