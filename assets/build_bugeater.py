# -*- coding: utf-8 -*-
"""Builds assets/bugeater.svg: a pixel monster that walks across the page eating bugs.

Usage:  python build_bugeater.py <output.svg>

An original sprite in the profile's blue and indigo: a boxy monster with two
eyes, little legs and a jaw that chomps. It walks left to right along a row of
pixel bugs, swallowing one per chomp, leaves on the right, and the loop starts
again with fresh bugs. It is the one looping piece of the profile, by choice.

Everything is timed on one clock: the monster moves SPEED px/s and the bugs are
GAP px apart, so a bite lands every GAP / SPEED s, and the loop length is a
whole number of bites so the chomps stay in step on every lap. Without SMIL it
shows standing just before the first bug. Standard library only; colors come
from theme.py.
"""
import sys

from theme import ACCENT, ACCENT_2, BG, MUTED

W, H = 1000, 64

# ---------------------------------------------------------------- sprites
# Monster, facing right: 14 x 12 cells. B body, E eye, P pupil, M mouth, T tooth.
HEAD = [
    "....BBBBBB....",
    "..BBBBBBBBBB..",
    ".BBBBEEBBBEEB.",
    ".BBBBEPBBBEPB.",
    "BBBBBBBBBBBBBB",
]
JAW_OPEN = [
    "BBBBBBBTMTMTMM",
    "BBBBBBMMMMMMM.",
    "BBBBBBMMMMMMM.",
    "BBBBBBBMTMTMTM",
    ".BBBBBBBBBBBB.",
]
JAW_SHUT = [
    "BBBBBBBBBBBBBB",
    "BBBBBBBMMMMMMB",
    "BBBBBBBBBBBTBB",
    "BBBBBBBBBBBBBB",
    ".BBBBBBBBBBBB.",
]
LEGS = [            # two steps of the walk
    ["..BB.....BB...", "..BB.........."],
    ["..BB.....BB...", ".........BB..."],
]
CELL = 4
SPRITE_W = 14 * CELL
SPRITE_Y = 6
MOUTH_X = 11 * CELL          # where a bug is when the jaw shuts on it
MOUTH_Y = SPRITE_Y + 7 * CELL

# Bug: a ladybug seen from above, facing right, 9 x 7 cells, in two steps of its legs.
# b shell, s spot, l the line between the wings, h head, a legs.
BUG_SHELL = [
    "..bbbb...",
    ".bsbbsbh.",
    "bbbbbbbhh",
    "lllllllhh",
    "bbbbbbbhh",
    ".bsbbsbh.",
    "..bbbb...",
]
BUG = [["..a...a.."] + BUG_SHELL + ["..a...a.."],
       ["...a.a..."] + BUG_SHELL + ["...a.a..."]]
BUG_CELL = 2.5

COLORS = {
    "B": "url(#body)", "E": "#e6f0ff", "P": BG, "M": "#05070b", "T": "#e6edf3",
    # dark reds, not black, so the shell keeps its shape on the dark page
    "b": "#ff7b72", "s": "#a1262a", "l": "#7d1a1d", "h": MUTED, "a": MUTED,
}

# ---------------------------------------------------------------- timing
SPEED = 120                  # px per second
GAP = 60                     # px between bugs
FIRST_BUG = 100
BUGS = 15                    # 100 ... 940
BITE = GAP / float(SPEED)    # 0.5 s: one chomp per bug
SHUT = 0.15                  # how long the jaw stays shut after a bite
FIRST_BITE = 3 * BITE        # the monster walks in from off screen first
START_X = FIRST_BUG - MOUTH_X - SPEED * FIRST_BITE
LAP = BITE * -(-(W - START_X) // (SPEED * BITE))   # until it is off screen, in whole bites


def cells(rows, x0, y0, cell, gap=0.5):
    """One <path> per color for a block of sprite rows."""
    by_color = {}
    s = cell - gap
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch != ".":
                by_color.setdefault(ch, []).append(
                    "M%.1f %.1fh%.1fv%.1fh-%.1fz" % (x0 + c * cell, y0 + r * cell, s, s, s))
    return "".join('<path fill="%s" d="%s"/>' % (COLORS[ch], "".join(d))
                   for ch, d in sorted(by_color.items()))


def toggle(on_from, on_to, period):
    """Discrete opacity, visible for the part [on_from, on_to) of each period, looping."""
    if on_from == 0:
        values, times = "1;0", "0;%.4f" % (on_to / period)
    else:
        values, times = "0;1", "0;%.4f" % (on_from / period)
    return ('<animate attributeName="opacity" calcMode="discrete" values="%s" keyTimes="%s"'
            ' dur="%.2fs" repeatCount="indefinite"/>' % (values, times, period))


def monster():
    y_jaw = SPRITE_Y + len(HEAD) * CELL
    y_legs = y_jaw + len(JAW_OPEN) * CELL
    walk = ('<animateTransform attributeName="transform" type="translate" from="%d 0" to="%d 0"'
            ' dur="%.2fs" repeatCount="indefinite"/>' % (START_X, START_X + SPEED * LAP, LAP))
    return (
        '<g transform="translate(20 0)">%s\n'
        '    <g>%s\n'
        '      <g>%s%s</g>\n'
        '      <g opacity="0">%s%s</g>\n'
        '    </g>\n'
        '    <g>%s%s</g>\n'
        '    <g opacity="0">%s%s</g>\n'
        '  </g>'
        % (walk,
           cells(HEAD, 0, SPRITE_Y, CELL),
           toggle(0, SHUT, BITE), cells(JAW_SHUT, 0, y_jaw, CELL),
           toggle(SHUT, BITE, BITE), cells(JAW_OPEN, 0, y_jaw, CELL),
           toggle(0, BITE / 2, BITE), cells(LEGS[0], 0, y_legs, CELL),
           toggle(BITE / 2, BITE, BITE), cells(LEGS[1], 0, y_legs, CELL)))


def bugs():
    w, h = len(BUG[0][0]) * BUG_CELL, len(BUG[0]) * BUG_CELL
    defs = ('<g id="bug"><g>%s%s</g><g opacity="0">%s%s</g></g>'
            % (toggle(0, 0.2, 0.4), cells(BUG[0], 0, 0, BUG_CELL),
               toggle(0.2, 0.4, 0.4), cells(BUG[1], 0, 0, BUG_CELL)))
    out = []
    for i in range(BUGS):
        x = FIRST_BUG + i * GAP
        eaten = FIRST_BITE + i * BITE
        # fresh bugs fade in while the monster is still off screen; each one is gone by the
        # time the jaw shuts on it, so it never shows through the closed mouth
        anim = ('<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;%.4f;%.4f;%.4f;1"'
                ' dur="%.2fs" repeatCount="indefinite"/>'
                % (0.3 / LAP, (eaten - 0.03) / LAP, eaten / LAP, LAP))
        out.append('<g>%s<use href="#bug" x="%.1f" y="%.1f"/></g>'
                   % (anim, x - w / 2.0, MOUTH_Y - h / 2.0))
    return defs, "\n  ".join(out)


TPL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"
     role="img" aria-labelledby="t">
  <title id="t">A pixel monster walks across the page eating bugs</title>
  <defs>
    <linearGradient id="body" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{ACCENT}"/>
      <stop offset="1" stop-color="{ACCENT_2}"/>
    </linearGradient>
    {BUG_DEF}
  </defs>
  {BUGS}
  {MONSTER}
</svg>
"""


def main():
    bug_def, bug_rows = bugs()
    svg = TPL.format(W=W, H=H, ACCENT=ACCENT, ACCENT_2=ACCENT_2, BUG_DEF=bug_def, BUGS=bug_rows,
                     MONSTER=monster())
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("written %s  (%.0f KB, lap %.1fs)" % (sys.argv[1], len(svg.encode("utf-8")) / 1024.0, LAP))


if __name__ == "__main__":
    main()
