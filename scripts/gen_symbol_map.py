#!/usr/bin/env python3
"""
gen_symbol_map.py — build a greppable class/method index from decompiled Java.

Why this exists (see docs/CODE_MAP_TEMPLATE.md + AGENTS.md §7):
  A 5000-line decompiled file costs ~5K tokens to read in full. This map lets a
  fresh session (or a subagent) find "which file + class has symbol X" with a
  cheap grep, and only open the file it actually needs.

Usage:
    python scripts/gen_symbol_map.py <java-root> [output]

    <java-root>  folder to scan (e.g. decompiled/jadx/sources)
    [output]     optional output file; if omitted, writes to stdout
                 (so you can also do:  ... > analysis/symbols.txt)

Output — one line per file (representing its top-level type):
    com/example/Foo.java :: pkg com.example :: class Foo :: Foo(Context) bar(int, String)

Stdlib only. Reads are error-tolerant (a bad file is skipped + warned, never fatal).

Tuning knobs (edit these if you want the map tighter or looser):
    MAX_METHODS_PER_LINE  cap on method signatures shown per line (rest counted)
    EXCLUDE_KEYWORDS      tokens that are never a method name
"""

import os
import re
import sys
import datetime

# --- Tunables -----------------------------------------------------------------
MAX_METHODS_PER_LINE = 120          # keep lines greppable, not endless
EXCLUDE_KEYWORDS = {
    "if", "for", "while", "switch", "catch", "new", "return", "throw",
    "else", "do", "case", "assert", "instanceof", "super", "this",
    "try", "finally", "synchronized",
}
PARAM_MODIFIERS = {"final", "transient"}   # may prefix a param; not part of the type

# A type declaration:  class|interface|enum  +  name
_TYPE_RE = re.compile(r"\b(class|interface|enum)\s+([A-Za-z_$][\w$]*)")
# A candidate "name(" — but not a call (not preceded by '.' or a word char)
_NAME_CALL_RE = re.compile(r"(?<![.\w$])([A-Za-z_$][\w$]*)\s*\(")
# A bare identifier at the end of a window (to test the token before a name)
_WORD_RE = re.compile(r"([A-Za-z_$][\w$]*)\s*$")

# Comment / literal stripping (C-speed regex; order matters — see function)
_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
_STRING_RE = re.compile(r'"(?:\\.|[^"\\\n])*"')
_CHAR_RE = re.compile(r"'(?:\\.|[^'\\\n])'")
_LINE_COMMENT_RE = re.compile(r"//[^\n]*")


def strip_comments_and_literals(text):
    """Remove comments and string/char literals so their contents can't create
    false declarations. Replaces each with a space. Order matters: block comments,
    then string/char literals, then line comments last (so a // inside a string is
    already gone). Java text blocks are rare in decompiled output, not special-cased.
    """
    text = _BLOCK_COMMENT_RE.sub(" ", text)
    text = _STRING_RE.sub(" ", text)
    text = _CHAR_RE.sub(" ", text)
    text = _LINE_COMMENT_RE.sub(" ", text)
    return text


def top_level_type(clean, base_name):
    """Pick the file's primary type: the one matching the file name, else first."""
    types = list(_TYPE_RE.finditer(clean))
    if not types:
        return "class (unknown)"
    for t in types:
        if t.group(2) == base_name:
            return "%s %s" % (t.group(1), t.group(2))
    first = types[0]
    return "%s %s" % (first.group(1), first.group(2))


def split_top_level_commas(s):
    """Split a param list on commas that are not inside < > ( [ ]."""
    parts, depth, cur = [], 0, []
    for ch in s:
        if ch in "<([":
            depth += 1
        elif ch in ">)]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(cur)); cur = []
        else:
            cur.append(ch)
    tail = "".join(cur)
    if tail.strip():
        parts.append(tail)
    return [p.strip() for p in parts if p.strip()]


def clean_param(p):
    """'final java.lang.String name' -> 'java.lang.String' (keep type, drop name)."""
    toks = p.split()
    while toks and toks[0] in PARAM_MODIFIERS:
        toks = toks[1:]
    if len(toks) >= 2 and re.fullmatch(r"[A-Za-z_$][\w$]*", toks[-1]):
        toks = toks[:-1]          # last bare token is the param name
    return " ".join(toks)


def extract_methods(clean):
    """Return a de-duplicated list of 'name(Type, Type)' signatures for declarations.

    Every context window is bounded (a small slice before the name, a short slice
    after the close paren) so a single large file can never degrade this to O(N^2).
    """
    seen, sigs = set(), []
    n = len(clean)
    for m in _NAME_CALL_RE.finditer(clean):
        name = m.group(1)
        if name in EXCLUDE_KEYWORDS:
            continue
        start = m.start()
        # token immediately before the name must not be an excluded keyword
        # (catches 'return foo(', 'throw new X(', 'else {', etc.) — bounded window
        pre = _WORD_RE.search(clean[max(0, start - 40):start])
        if pre and pre.group(1) in EXCLUDE_KEYWORDS:
            continue
        open_p = m.end() - 1          # the '(' is the last char of the match
        # find the matching close paren (params are short; cap the scan)
        depth, j = 0, open_p
        limit = min(n, open_p + 4000)
        while j < limit:
            if clean[j] == "(":
                depth += 1
            elif clean[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if j >= limit:
            continue
        close_p = j
        # a declaration is followed by '{', ';', or 'throws ... {/;' (bounded slice)
        after = clean[close_p + 1:close_p + 1 + 300]
        k = 0
        while k < len(after) and after[k].isspace():
            k += 1
        is_decl = False
        if k < len(after) and after[k] in "{;":
            is_decl = True
        elif after[k:k + 6] == "throws":
            is_decl = bool(re.search(r"[{;]", after[k:]))
        if not is_decl:
            continue
        params = clean[open_p + 1:close_p].strip()
        type_list = [clean_param(p) for p in split_top_level_commas(params)]
        sig = "%s(%s)" % (name, ", ".join(t for t in type_list if t))
        if sig not in seen:
            seen.add(sig)
            sigs.append(sig)
    return sigs


def build_line(relpath, text, base_name):
    pkg_m = re.search(r"^\s*package\s+([\w.]+)\s*;", text, re.MULTILINE)
    pkg = pkg_m.group(1) if pkg_m else "(default)"
    clean = strip_comments_and_literals(text)
    label = top_level_type(clean, base_name)
    sigs = extract_methods(clean)
    shown = sigs[:MAX_METHODS_PER_LINE]
    more = len(sigs) - len(shown)
    line = "%s :: pkg %s :: %s" % (relpath, pkg, label)
    if shown:
        line += " :: " + " ".join(shown)
        if more > 0:
            line += " (+%d more)" % more
    return line


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.stderr.write(__doc__)
        return 0 if len(argv) >= 2 else 2

    root = argv[1]
    out_path = argv[2] if len(argv) > 2 else None
    if not os.path.isdir(root):
        sys.stderr.write("error: not a directory: %s\n" % root)
        return 1

    lines = []
    scanned = skipped = 0
    for dirpath, _dirs, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".java"):
                continue
            full = os.path.join(dirpath, fn)
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except OSError:
                skipped += 1
                continue
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            try:
                lines.append(build_line(rel, text, fn[:-5]))
            except Exception as exc:  # one bad file must never sink the whole run
                sys.stderr.write("warn: skip %s (%s)\n" % (rel, exc.__class__.__name__))
                skipped += 1
                continue
            scanned += 1

    lines.sort()
    header = "# symbol map :: %d files :: generated %s :: root=%s" % (
        scanned, datetime.date.today().isoformat(), root)
    body = [header] + lines

    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(body) + "\n")
        sys.stderr.write("wrote %s (%d file lines, %d skipped)\n" % (out_path, scanned, skipped))
    else:
        sys.stdout.write("\n".join(body) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
