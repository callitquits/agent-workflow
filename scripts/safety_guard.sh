#!/usr/bin/env bash
# safety_guard.sh — RED-tier shell guard (Phase 2, plan §2.3)
#
# Wraps the destructive shell commands so they require a second "yes":
#     rm · rmdir · git clean · git reset --hard · git checkout -- <paths>
#
# What this is:   a safety NET on top of the GREEN/YELLOW/RED protocol
#                 (AGENTS.md §3) — catches a fat-fingered or context-stressed
#                 shell command. It is NOT the primary control; the protocol
#                 and the user's approval block are.
# Known gap:      Bionic's `delete` / `replace_file` tools do not pass through
#                 the shell, so this guard cannot see them.
# Scope:          this shell session only (macros/functions die with the shell).
#
# Usage (Git-bash):
#     source scripts/safety_guard.sh
# Disable:
#     unset -f __sg_confirm rm rmdir git     (or just open a new shell)

__sg_confirm() {
    # $1 = human-readable command line
    printf '\n\033[33m⚠⚠⚠ DESTRUCTIVE COMMAND INTERCEPTED ⚠⚠⚠\033[0m\n'
    printf '  Command: %s\n' "$1"
    local a=""
    read -r -p "  Approve? (yes/no): " a
    if [ "$a" != "yes" ]; then
        printf '  ABORTED — nothing was done.\n'
        return 1
    fi
    return 0
}

rm() {
    __sg_confirm "rm $*" || return 1
    command rm "$@"
}

rmdir() {
    __sg_confirm "rmdir $*" || return 1
    command rmdir "$@"
}

git() {
    case "${1:-}" in
        clean)
            __sg_confirm "git clean $*" || return 1
            command git "$@"
            ;;
        reset)
            if [ "${2:-}" = "--hard" ]; then
                __sg_confirm "git reset --hard $*" || return 1
            fi
            command git "$@"
            ;;
        checkout)
            # only the path-restoring form is destructive: `git checkout -- <path>`
            if [ "${2:-}" = "--" ]; then
                __sg_confirm "git checkout $*" || return 1
            fi
            command git "$@"
            ;;
        *)
            command git "$@"
            ;;
    esac
}

echo "safety_guard loaded: rm · rmdir · git clean · git reset --hard · git checkout -- now require 'yes'."
