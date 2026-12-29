# -*- coding: utf-8 -*-
"""Builds assets/bugeater.svg: a pixel monster that eats bugs, then turns on the ghosts.

Usage:  python build_bugeater.py <output.svg>

Original sprites in the profile's colors. A boxy blue/indigo monster walks in
from the left eating a row of pixel ladybugs while three sheet ghosts chase
it. At the end of the row it eats a power-up: the ghosts get scared and flee,
the monster turns around, runs them down and eats them one by one, then runs
off to the left. The lap starts again with fresh bugs. It is the one looping
piece of the profile, by choice.

One clock drives everything: every bite (bug, power-up, ghost) lands on a
multiple of BITE seconds, and the lap is a whole number of bites, so a single
looping jaw animation stays in step with every meal on every lap. Without
SMIL it shows the monster standing before the first bug. Standard library
only; colors come from theme.py.
"""
import sys

from theme import ACCENT, ACCENT_2, ACCENT_SOFT, BG, MUTED, TEXT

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
MOUTH_R = 11 * CELL            # where a meal is when the jaw shuts, facing right
MOUTH_L = SPRITE_W - MOUTH_R   # the same, facing left
MOUTH_Y = SPRITE_Y + 7 * CELL
MONSTER_COLORS = {"B": "url(#body)", "E": "#e6f0ff", "P": BG, "M": "#05070b", "T": TEXT}

# Ladybug seen from above, facing right, 9 x 9 cells, in two steps of its legs.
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
# dark reds, not black, so the shell keeps its shape on the dark page
BUG_COLORS = {"b": "#ff7b72", "s": "#a1262a", "l": "#7d1a1d", "h": MUTED, "a": MUTED}

# Sheet ghost, 12 x 12 cells. W sheet, E eye, O mouth, D sweat drop.
GHOST = [            # chasing, moving right: the tail flicks out to the lower left
    "....WWWW....",
    "..WWWWWWWW..",
    ".WWWWWWWWWW.",
    ".WWEEWWEEWW.",
    "WWWEEWWEEWWW",
    "WWWWWWWWWWWW",
    ".WWWWOOWWWWW",
    ".WWWWOOWWWW.",
    "..WWWWWWWWW.",
    "...WWWWWWW..",
    ".WWWWWWW....",
    "WWWW........",
]
SCARED = [           # fleeing left: small eyes, a scream and a sweat drop
    "....WWWW..D.",
    "..WWWWWWWWDD",
    ".WWWWWWWWWW.",
    ".WEWWEWWWWW.",
    "WWEWWEWWWWWW",
    "WWWWWWWWWWWW",
    "WWOOOWWWWWW.",
    ".WOOOWWWWWW.",
    ".WWWWWWWWW..",
    "..WWWWWWW...",
    "....WWWWWWW.",
    "........WWWW",
]
GHOST_CELL = 3.5
GHOST_W = 12 * GHOST_CELL
GHOST_COLORS = {"W": "#e6edf3", "E": BG, "O": BG, "D": ACCENT_SOFT}

# Power-up: a pixel diamond, like the one on the profile's dividers. X edge, S inner, C core.
POWER = ["...X...", "..XSX..", ".XSCSX.", "XSCCCSX", ".XSCSX.", "..XSX..", "...X..."]
POWER_CELL = 3
POWER_COLORS = {"X": ACCENT, "S": ACCENT_SOFT, "C": "#ffffff"}

# ---------------------------------------------------------------- timing
SPEED = 120                   # px/s, walking right
GHOST_SPEED = 135             # px/s, the ghosts gain on it while chasing
CHASE, FLEE = 180, 60         # px/s once powered up: the monster, the scared ghosts
GAP = 60                      # px between bugs: one bite every BITE s
BITE = GAP / float(SPEED)     # 0.5 s
SHUT = 0.15                   # how long the jaw stays shut after each bite
FIRST_BUG, BUGS = 100, 12     # bugs at 100 ... 760
GHOSTS = 3
FIRST_BITE = 3 * BITE         # it walks in from off screen first
START_X = FIRST_BUG - MOUTH_R - SPEED * FIRST_BITE
POWER_X = FIRST_BUG + BUGS * GAP                     # the power-up ends the row of bugs
T_POWER = FIRST_BITE + BUGS * BITE
X_POWER = START_X + SPEED * T_POWER                  # the monster's left edge then
# ghost k is caught (k + 1) bites after the power-up: the gap closes at CHASE - FLEE
GHOST_AT_POWER = [X_POWER + MOUTH_L - (CHASE - FLEE) * BITE * (k + 1) for k in range(GHOSTS)]
T_EXIT = T_POWER + (X_POWER + SPRITE_W) / float(CHASE)   # off screen on the left
LAP = BITE * -(-T_EXIT // BITE)                           # rounded up to whole bites


def cells(rows, x0, y0, cell, colors, gap=0.5, outline=False):
    """One <path> per color for a block of sprite rows; optionally a ring of outline cells."""
    by_color = {}
    s = cell - gap
    on = {(r, c) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch != "."}
    for r, c in on:
        by_color.setdefault(rows[r][c], []).append((r, c))
    if outline:
        ring = {(r + dr, c + dc) for r, c in on for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        by_color["edge"] = sorted(ring - on)
    out = []
    for ch, rc in sorted(by_color.items()):
        d = "".join("M%.2f %.2fh%.2fv%.2fh-%.2fz" % (x0 + c * cell, y0 + r * cell, s, s, s)
                    for r, c in sorted(rc))
        attr = 'class="ghost-edge"' if ch == "edge" else 'fill="%s"' % colors[ch]
        out.append('<path %s d="%s"/>' % (attr, d))
    return "".join(out)


def mirrored(rows):
    return [line[::-1] for line in rows]


def toggle(on_from, on_to, period):
    """Discrete opacity, visible for [on_from, on_to) of each period, looping."""
    if on_from == 0:
        values, times = "1;0", "0;%.4f" % (on_to / period)
    else:
        values, times = "0;1", "0;%.4f" % (on_from / period)
    return ('<animate attributeName="opacity" calcMode="discrete" values="%s" keyTimes="%s"'
            ' dur="%.2fs" repeatCount="indefinite"/>' % (values, times, period))


def lap_anim(attr, values, times, discrete=False):
    """An animation over the whole lap, looping; times are in seconds."""
    return ('<animate attributeName="%s"%s values="%s" keyTimes="%s" dur="%.2fs"'
            ' repeatCount="indefinite"/>'
            % (attr, ' calcMode="discrete"' if discrete else "", ";".join(values),
               ";".join("%.4f" % (t / LAP) for t in times), LAP))


def lap_move(xs, times):
    return ('<animateTransform attributeName="transform" type="translate" values="%s"'
            ' keyTimes="%s" dur="%.2fs" repeatCount="indefinite"/>'
            % (";".join("%.1f 0" % x for x in xs), ";".join("%.4f" % (t / LAP) for t in times), LAP))


def vanish(t, fade_in=True):
    """Opacity over the lap: (fades in at the lap's start,) gone just before the bite at t."""
    if fade_in:
        return lap_anim("opacity", ["0", "1", "1", "0", "0"], [0, 0.3, t - 0.03, t, LAP])
    return lap_anim("opacity", ["1", "1", "0", "0"], [0, t - 0.03, t, LAP])


# ---------------------------------------------------------------- pieces
def monster_sprite(flip):
    head, shut, opened, legs = HEAD, JAW_SHUT, JAW_OPEN, LEGS
    if flip:
        head, shut, opened = mirrored(head), mirrored(shut), mirrored(opened)
        legs = [mirrored(step) for step in legs]
    y_jaw = SPRITE_Y + len(HEAD) * CELL
    y_legs = y_jaw + len(JAW_OPEN) * CELL
    c = MONSTER_COLORS
    return ('%s<g>%s%s</g><g opacity="0">%s%s</g>'
            '<g>%s%s</g><g opacity="0">%s%s</g>'
            % (cells(head, 0, SPRITE_Y, CELL, c),
               toggle(0, SHUT, BITE), cells(shut, 0, y_jaw, CELL, c),
               toggle(SHUT, BITE, BITE), cells(opened, 0, y_jaw, CELL, c),
               toggle(0, BITE / 2, BITE), cells(legs[0], 0, y_legs, CELL, c),
               toggle(BITE / 2, BITE, BITE), cells(legs[1], 0, y_legs, CELL, c)))


def monster():
    walk = lap_move([START_X, X_POWER, X_POWER - CHASE * (LAP - T_POWER)], [0, T_POWER, LAP])
    face_right = lap_anim("opacity", ["1", "0"], [0, T_POWER], discrete=True)
    face_left = lap_anim("opacity", ["0", "1"], [0, T_POWER], discrete=True)
    return ('<g transform="translate(20 0)">%s\n    <g>%s%s</g>\n    <g opacity="0">%s%s</g>\n  </g>'
            % (walk, face_right, monster_sprite(False), face_left, monster_sprite(True)))


def bugs():
    w, h = len(BUG[0][0]) * BUG_CELL, len(BUG[0]) * BUG_CELL
    frames = ('<g id="bug"><g>%s%s</g><g opacity="0">%s%s</g></g>'
              % (toggle(0, 0.2, 0.4), cells(BUG[0], 0, 0, BUG_CELL, BUG_COLORS),
                 toggle(0.2, 0.4, 0.4), cells(BUG[1], 0, 0, BUG_CELL, BUG_COLORS)))
    out = []
    for i in range(BUGS):
        out.append('<g>%s<use href="#bug" x="%.1f" y="%.1f"/></g>'
                   % (vanish(FIRST_BITE + i * BITE), FIRST_BUG + i * GAP - w / 2.0, MOUTH_Y - h / 2.0))
    return frames, "\n  ".join(out)


def power():
    size = len(POWER) * POWER_CELL
    x, y = POWER_X - size / 2.0, MOUTH_Y - size / 2.0
    pulse = ('<animate attributeName="opacity" values="1;.45;1" dur="0.8s"'
             ' repeatCount="indefinite"/>')
    # a ring bursts out of it when it is eaten
    burst = ('<circle cx="%d" cy="%d" r="0" fill="none" stroke="%s" stroke-width="3" opacity="0">'
             '%s%s</circle>'
             % (POWER_X, MOUTH_Y, ACCENT_SOFT,
                lap_anim("r", ["0", "0", "34", "34"], [0, T_POWER, T_POWER + 0.45, LAP]),
                lap_anim("opacity", ["0", "0", ".9", "0", "0"],
                         [0, T_POWER, T_POWER + 0.01, T_POWER + 0.45, LAP])))
    return ('<g>%s<g>%s%s</g></g>%s'
            % (vanish(T_POWER), pulse, cells(POWER, x, y, POWER_CELL, POWER_COLORS), burst))


def ghosts():
    h = len(GHOST) * GHOST_CELL
    y = MOUTH_Y - h / 2.0
    out = []
    for k in range(GHOSTS):
        at_power = GHOST_AT_POWER[k]
        caught = T_POWER + BITE * (k + 1)
        start = at_power - GHOST_SPEED * T_POWER
        end = at_power - FLEE * (caught - T_POWER)
        # positions are the ghost's centre; the sprites are drawn around 0
        move = lap_move([start, at_power, end, end], [0, T_POWER, caught, LAP])
        bob = ('<animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0"'
               ' dur="1s" begin="-%.2fs" repeatCount="indefinite"/>' % (k * 0.33))
        chase = lap_anim("opacity", ["1", "0"], [0, T_POWER], discrete=True)
        flee = lap_anim("opacity", ["0", "1"], [0, T_POWER], discrete=True)
        x0 = -GHOST_W / 2.0
        out.append(
            '<g transform="translate(-200 0)">%s<g>%s<g>%s'
            '<g>%s%s</g><g opacity="0">%s%s</g></g></g></g>'
            % (move, vanish(caught, fade_in=False), bob,
               chase, cells(GHOST, x0, y, GHOST_CELL, GHOST_COLORS, outline=True),
               flee, cells(SCARED, x0, y, GHOST_CELL, GHOST_COLORS, outline=True)))
    return "\n  ".join(out)


TPL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"
     role="img" aria-labelledby="t">
  <title id="t">A pixel monster eats a row of bugs and a power-up, then turns around and eats the ghosts chasing it</title>
  <defs>
    <linearGradient id="body" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{ACCENT}"/>
      <stop offset="1" stop-color="{ACCENT_2}"/>
    </linearGradient>
    {BUG_DEF}
  </defs>
  <style>
    /* white ghosts get a grey edge only on a light page, where they would vanish */
    .ghost-edge {{ fill: none; }}
    @media (prefers-color-scheme: light) {{ .ghost-edge {{ fill: #8c959f; }} }}
  </style>
  {BUGS}
  {POWER}
  {GHOSTS}
  {MONSTER}
</svg>
"""


def main():
    bug_def, bug_rows = bugs()
    svg = TPL.format(W=W, H=H, ACCENT=ACCENT, ACCENT_2=ACCENT_2, BUG_DEF=bug_def, BUGS=bug_rows,
                     POWER=power(), GHOSTS=ghosts(), MONSTER=monster())
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("written %s  (%.0f KB, lap %.1fs, power-up at %.1fs)"
          % (sys.argv[1], len(svg.encode("utf-8")) / 1024.0, LAP, T_POWER))


if __name__ == "__main__":
    main()
