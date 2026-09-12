#!/usr/bin/env python3
"""
svg_validate.py — lightweight validator for hand-generated SVG diagrams.

WHY THIS EXISTS
----------------
When the agent draws SVG/line diagrams, small mistakes (a stray attribute, a text
label wider than its box, an arrow pointing off-canvas, a `url(#id)` that points
at nothing, or an arrow *floating in empty space*) show up as "broken lines /
misalignments". Run this after every SVG is generated and fix all FAILs before
showing the diagram to the user.

HOW TO RUN
----------
    python svg_validate.py path/to/diagram.svg

It prints PASS, or a list of problems (FAIL = must fix, WARN = review), and
exits with code 1 if there is any FAIL.

CHECKS
------
1. The file is well-formed XML (catches stray tags / attributes).
2. Every id="..." is unique (no duplicates).
3. Every url(#id) reference resolves to a defined id (markers, gradients...).
4. Every shape/line/text stays inside the canvas (viewBox) — including the
   geometry of <path> d="..." data (absolute points after resolving relative
   commands). Private coordinate spaces (defs/marker/symbol contents) are
   excluded.
5. Text labels fit inside their box (or the canvas) — catches clipped/overflowing
   words like "MA P".
6. Arrows (lines/polygons with an arrowhead) have endpoints inside the canvas.
7. Arrow endpoints are anchored to a shape: every endpoint of a
   line/polyline/polygon/path that has marker-start/marker-end must sit inside a
   <rect> or within ANCHOR_TOL px of its border. Catches "floating arrows" that
   point at nothing (see L-008 in docs/LESSONS.md). Heuristic: anchors are
   <rect> elements, excluding a full-canvas background rect. Arrows that
   legitimately end on circles/ellipses/text will FAIL here — review manually
   and adjust the arrow or the shape.

This is a *heuristic* checker (it estimates text width); it is not a pixel-perfect
render. But it catches the classes of mistakes that actually cause the visible
breakage.
"""

import re
import sys
import xml.etree.ElementTree as ET

NS = "{http://www.w3.org/2000/svg}"

# Max distance (px) an arrow endpoint may be from a rect's border and still
# count as "anchored" (2px gaps from marker tip offset are common and fine).
ANCHOR_TOL = 4.0
# Elements whose contents live in their own coordinate space — never check their
# geometry against the canvas (marker tips, defs, symbols).
SKIP_SUBTREES = ("defs", "marker", "symbol")


def local(tag):
    """Strip the SVG namespace so we can match by plain tag name."""
    return tag.replace(NS, "") if tag.startswith(NS) else tag


def num(el, attr, default=0.0):
    try:
        return float(el.get(attr, default))
    except (TypeError, ValueError):
        return default


def canvas_size(root):
    """Return (width, height) from viewBox (preferred) or width/height attrs."""
    vb = root.get("viewBox")
    if vb:
        parts = vb.replace(",", " ").split()
        if len(parts) == 4:
            return float(parts[2]), float(parts[3])
    w = num(root, "width")
    h = num(root, "height")
    return (w or 1000.0), (h or 1000.0)


def est_text_width(text, font_size):
    """Rough pixel width of a run of text (proportional font).

    ~0.5 * font-size per character is a decent average for mixed-case labels.
    A little slack is added so we only flag real overflow, not tight fits.
    """
    if not text:
        return 0.0
    base = font_size or 12.0
    return len(text) * base * 0.5


def containing_rect(x, y, rects):
    """Smallest-area rect that contains point (x,y). rects = [(x,y,w,h,area)]."""
    best = None
    for (rx, ry, rw, rh, area) in rects:
        if rx <= x <= rx + rw and ry <= y <= ry + rh:
            if best is None or area < best[4]:
                best = (rx, ry, rw, rh, area)
    return best


def path_points(d):
    """Walk a path's d attribute; return the list of absolute (x, y) points it
    passes through, or None if it cannot be parsed.

    Handles M/L/H/V/C/S/Q/T/A and Z; relative (lowercase) commands are resolved
    against the running current point. Sufficient for bounds + endpoint checks;
    not a full SVG path evaluator.
    """
    if not d:
        return None
    toks = re.findall(r"[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)", d)
    pts = []
    cur = [0.0, 0.0]
    start = None
    seg_count = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}
    i, n = 0, len(toks)
    while i < n:
        if not toks[i].isalpha():
            i += 1          # stray token — skip, don't hard-fail
            continue
        c = toks[i].upper()
        rel = toks[i].islower()
        i += 1
        if c == "Z":
            if start is not None:
                pts.append(start)
                cur[:] = start
            continue
        cnt = seg_count.get(c)
        if cnt is None:
            return None

        def seg():
            nonlocal i
            if i + cnt > n:
                return None
            v = [float(t) for t in toks[i:i + cnt]]
            i += cnt
            if c == "H":
                return (v[0] if not rel else cur[0] + v[0], cur[1])
            if c == "V":
                return (cur[0], v[0] if not rel else cur[1] + v[0])
            return (v[-2] if not rel else cur[0] + v[-2],
                    v[-1] if not rel else cur[1] + v[-1])

        p = seg()
        if p is None:
            return None
        cur[:] = p
        if c == "M":  # every moveto (M or m) starts a new subpath; Z closes to it
            start = p
        pts.append(p)
        if c == "M":  # extra coordinate pairs after an M are implicit L segments
            while i < n and not toks[i].isalpha():
                p = seg()
                if p is None:
                    return None
                cur[:] = p
                pts.append(p)
    return pts or None


def _check_canvas(px, py, tag, cw, ch, issues):
    if px < -1 or py < -1 or px > cw + 1 or py > ch + 1:
        issues.append(f"{tag} point ({px},{py}) is outside canvas {cw}x{ch}")


def walk(el, cw, ch, state, issues, warnings):
    """Collect rects/texts/arrow-geometry, doing canvas-bounds checks along the way.

    Skips defs/marker/symbol subtrees (private coordinate spaces).
    """
    tag = local(el.tag)
    if tag == "rect":
        x, y = num(el, "x"), num(el, "y")
        w, h = num(el, "width"), num(el, "height")
        if w <= 0 or h <= 0:
            warnings.append(f"rect has non-positive size at ({x},{y})")
        state["rects"].append((x, y, w, h, w * h))
        if x < 0 or y < 0 or x + w > cw + 1 or y + h > ch + 1:
            issues.append(f"rect ({x},{y} {w}x{h}) extends outside canvas {cw}x{ch}")
    elif tag == "text":
        t = "".join(el.itertext()).strip()
        fs = num(el, "font-size") or 12.0
        anchor = el.get("text-anchor", "start")
        x, y = num(el, "x"), num(el, "y")
        state["texts"].append((x, y, anchor, fs, t))
    elif tag in ("line", "polyline", "polygon", "path"):
        endpoints = []  # [(px, py), ...] in drawing order
        if tag == "line":
            if el.get("x1") is not None and el.get("y1") is not None:
                px, py = num(el, "x1"), num(el, "y1")
                _check_canvas(px, py, "line", cw, ch, issues)
                endpoints.append((px, py))
            if el.get("x2") is not None and el.get("y2") is not None:
                px, py = num(el, "x2"), num(el, "y2")
                _check_canvas(px, py, "line", cw, ch, issues)
                endpoints.append((px, py))
        elif tag in ("polyline", "polygon"):
            pts = [(float(a), float(b))
                   for a, b in re.findall(r"([-+]?\d*\.?\d+)[,\s]+([-+]?\d*\.?\d+)",
                                          el.get("points", ""))]
            for (px, py) in pts:
                _check_canvas(px, py, tag, cw, ch, issues)
            if pts:
                endpoints = [pts[0], pts[-1]]
        else:  # path
            pts = path_points(el.get("d", ""))
            if pts is None:
                warnings.append(f"could not parse path d=\"{el.get('d', '')[:48]}...\"")
            else:
                for (px, py) in pts:
                    _check_canvas(px, py, "path", cw, ch, issues)
                endpoints = [pts[0], pts[-1]]
        if (el.get("marker-start") or el.get("marker-end")) and endpoints:
            state["arrows"].append((endpoints[0], endpoints[-1]))
    for child in el:
        if local(child.tag) in SKIP_SUBTREES:
            continue
        walk(child, cw, ch, state, issues, warnings)


def validate(svg_text):
    issues = []     # FAIL — must fix
    warnings = []   # WARN — review

    # 1. well-formed XML
    try:
        root = ET.fromstring(svg_text)
    except ET.ParseError as e:
        issues.append(f"XML parse error: {e}")
        return issues, warnings

    cw, ch = canvas_size(root)
    canvas_area = cw * ch

    # 2. ids + 3. url(#id) references (whole document, incl. defs)
    ids = []
    refs = set()
    for el in root.iter():
        i = el.get("id")
        if i is not None:
            ids.append(i)
        for val in el.attrib.values():
            for m in re.findall(r"url\(\s*#([^)\s]+)\s*\)", val or ""):
                refs.add(m)

    # 4/6/7. geometry: rects, texts, arrows, canvas bounds
    state = {"rects": [], "texts": [], "arrows": []}
    walk(root, cw, ch, state, issues, warnings)

    # 2. duplicate ids
    seen = {}
    for i in ids:
        seen[i] = seen.get(i, 0) + 1
    for i, c in seen.items():
        if c > 1:
            issues.append(f"duplicate id '{i}' used {c} times")

    # 3. dangling references
    defined = set(ids)
    for r in sorted(refs - defined):
        issues.append(f"url(#{r}) references an id that is not defined (marker/gradient missing)")

    # 5. text overflow — estimate width vs containing box (or canvas)
    for (x, y, anchor, fs, t) in state["texts"]:
        if not t:
            continue
        width = est_text_width(t, fs)
        if anchor == "middle":
            left, right = x - width / 2, x + width / 2
        elif anchor == "end":
            left, right = x - width, x
        else:  # start
            left, right = x, x + width
        box = containing_rect(x, y, state["rects"])
        if box is not None:
            bx, by, bw, bh = box[0], box[1], box[2], box[3]
            pad = fs * 0.4
            if right > bx + bw + pad:
                issues.append(
                    f"text '{t[:34]}' overflows its box by ~{int(right - (bx + bw))}px "
                    f"(box right edge {int(bx + bw)}, text reaches {int(right)})"
                )
            if left < bx - pad:
                issues.append(
                    f"text '{t[:34]}' starts left of its box by ~{int(bx - left)}px"
                )
        else:
            if right > cw + 1:
                issues.append(f"free text '{t[:34]}' extends past canvas right edge")
            if left < -1:
                issues.append(f"free text '{t[:34]}' extends past canvas left edge")

    # 7. arrow endpoints anchored to a shape (no floating arrows)
    # Exclude a full-canvas background rect, otherwise it would anchor anything.
    anchor_rects = [r for r in state["rects"] if r[4] < 0.9 * canvas_area]
    for (sx, sy), (ex, ey) in state["arrows"]:
        for (px, py, which) in ((sx, sy, "start"), (ex, ey, "end")):
            anchored = any(
                rx - ANCHOR_TOL <= px <= rx + rw + ANCHOR_TOL and
                ry - ANCHOR_TOL <= py <= ry + rh + ANCHOR_TOL
                for (rx, ry, rw, rh, _area) in anchor_rects
            )
            if not anchored:
                issues.append(
                    f"arrow endpoint ({px},{py}) [{which}] is not anchored to any shape "
                    f"(no rect within {int(ANCHOR_TOL)}px) — floating arrow; "
                    f"re-route it to a shape edge (single-bend elbow path if the "
                    f"boxes don't share an overlapping edge band)"
                )

    return issues, warnings


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    path = argv[1]
    with open(path, "r", encoding="utf-8") as f:
        svg_text = f.read()
    issues, warnings = validate(svg_text)
    if issues:
        print(f"FAIL — {len(issues)} problem(s) in {path}")
        for i in issues:
            print("  ✗", i)
    if warnings:
        print(f"WARN — {len(warnings)} to review")
        for w in warnings:
            print("  ~", w)
    if not issues and not warnings:
        print(f"PASS — {path} looks structurally sound")
    elif not issues:
        print(f"PASS (with warnings) — {path}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
