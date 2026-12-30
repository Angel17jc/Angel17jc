# -*- coding: utf-8 -*-
"""Builds assets/bugeater.svg: an antivirus shield that eats malware.

Usage:  python build_bugeater.py <output.svg>

Original sprites. A blue/indigo pixel shield with a face floats in from the
left, chomping a row of virus particles, while three pieces of malware (a
spiky virus, a worm and a file with a skull) chase it. At the end of the row
it eats a security patch: the malware turns grey, neutralised, and flees
shaking; the shield turns around, runs it down and eats it piece by piece,
then leaves on the left. The lap starts again. It is the one looping piece of
the profile, by choice.

One clock drives everything: every bite (particle, patch, malware) lands on
a multiple of BITE seconds, and the lap is a whole number of bites, so a
single looping jaw animation stays in step with every meal on every lap.
Without SMIL it shows the shield before the first particle. Standard library
only; colors come from theme.py.
"""
import sys

from theme import ACCENT, ACCENT_2, ACCENT_SOFT, BG, MUTED, SUBTLE, TEXT

W, H = 1000, 64

# ---------------------------------------------------------------- sprites
# Shield, facing right: 14 x 14 cells. R rim, B body, E eye, P pupil, M mouth, T tooth.
SHIELD_TOP = [
    ".RRRRRRRRRRRR.",
    "RBBBBBBBBBBBBR",
    "RBBBBBBBBBBBBR",
    "RBBBBEEBBBEEBR",
    "RBBBBEPBBBEPBR",
    "RBBBBBBBBBBBBR",
]
SHIELD_SHUT = [
    "RBBBBBBBBBBBBR",
    "RBBBBBBMMMMMBR",
    "RBBBBBBBBBTBBR",
]
SHIELD_OPEN = [
    "RBBBBBBTMTMTMM",
    "RBBBBBMMMMMMM.",
    "RBBBBBBMTMTMTM",
]
SHIELD_TIP = [
    ".RBBBBBBBBBBR.",
    "..RBBBBBBBBR..",
    "...RBBBBBBR...",
    "....RBBBBR....",
    ".....RRRR.....",
]
CELL = 4
SPRITE_W = 14 * CELL
SPRITE_Y = 4
MOUTH_R = 11 * CELL            # where a meal is when the jaw shuts, facing right
MOUTH_L = SPRITE_W - MOUTH_R   # the same, facing left
MOUTH_Y = SPRITE_Y + 7.5 * CELL
SHIELD_COLORS = {"R": ACCENT_SOFT, "B": "url(#body)", "E": "#e6f0ff", "P": BG, "M": "#05070b",
                 "T": TEXT}

# Malware, chasing to the right. Each has its colors and a grey "neutralised" set.
VIRUS = [
    ".kk..kkk..kk.",
    ".kk...s...kk.",
    "...sgggggs...",
    "...ggggggg...",
    "..ggggggggg..",
    "k.ggrrgrrgg.k",
    "ksggrdgdrggsk",
    "k.ggggggggg.k",
    "..ggdgdgdgg..",
    "...ggdgdgg...",
    "...sgggggs...",
    ".kk...s...kk.",
    ".kk..kkk..kk.",
]
WORM = [
    "........HHH.",
    ".......HHHHH",
    ".......HYHYH",
    "..ww...HHHHH",
    ".wwww.wHKKKH",
    "wwwwwwwwHHH.",
    "ww.wwwwww...",
    "w...ww......",
]
SKULL_FILE = [
    "FFFFFFFF...",
    "FWWWWWWFF..",
    "FWWWWWWFWF.",
    "FWWWWWWFFFF",
    "FWWKKKKKWWF",
    "FWKKKKKKKWF",
    "FWKddKddKWF",
    "FWKddKddKWF",
    "FWKKKdKKKWF",
    "FWWKKKKKWWF",
    "FWWKWKWKWWF",
    "FWWWWWWWWWF",
    "FFFFFFFFFFF",
]
MALWARE = [
    (VIRUS, {"g": "#3fb950", "s": "#238636", "k": "#1f6f2d", "r": "#ff7b72", "d": BG},
            {"g": MUTED, "s": SUBTLE, "k": SUBTLE, "r": "#c9d1d9", "d": BG}),
    (WORM, {"H": "#ff7b72", "w": "#da3633", "Y": "#ffd33d", "K": BG},
           {"H": MUTED, "w": SUBTLE, "Y": "#c9d1d9", "K": BG}),
    (SKULL_FILE, {"F": MUTED, "W": TEXT, "K": "#da3633", "d": BG},
                 {"F": SUBTLE, "W": "#c9d1d9", "K": MUTED, "d": BG}),
]
MALWARE_CELL = 3.5

# The row it eats on the way: small virus particles.
PARTICLE = ["s.s.s", ".ggg.", "sgggs", ".ggg.", "s.s.s"]
PARTICLE_CELL = 2.6
PARTICLE_COLORS = {"g": "#3fb950", "s": "#238636"}

# The power-up: a security patch, drawn as a pixel check mark.
PATCH = [".......", "......X", ".....XX", "X...XX.", "XX.XX..", ".XXX...", "..X...."]
PATCH_CELL = 3.4
PATCH_COLORS = {"X": ACCENT}

# ---------------------------------------------------------------- timing
SPEED = 120                   # px/s, floating right
CHASER_SPEED = 135            # px/s, the malware gains on it while chasing
CHASE, FLEE = 180, 60         # px/s once patched: the shield, the neutralised malware
GAP = 60                      # px between particles: one bite every BITE s
BITE = GAP / float(SPEED)     # 0.5 s
SHUT = 0.15                   # how long the jaw stays shut after each bite
FIRST_PARTICLE, PARTICLES = 100, 12                  # at 100 ... 760
FIRST_BITE = 3 * BITE         # it floats in from off screen first
START_X = FIRST_PARTICLE - MOUTH_R - SPEED * FIRST_BITE
PATCH_X = FIRST_PARTICLE + PARTICLES * GAP           # the patch ends the row
T_PATCH = FIRST_BITE + PARTICLES * BITE
X_PATCH = START_X + SPEED * T_PATCH                  # the shield's left edge then
# chaser k is caught (k + 1) bites after the patch: the gap closes at CHASE - FLEE
CHASER_AT_PATCH = [X_PATCH + MOUTH_L - (CHASE - FLEE) * BITE * (k + 1) for k in range(len(MALWARE))]
T_EXIT = T_PATCH + (X_PATCH + SPRITE_W) / float(CHASE)   # off screen on the left
LAP = BITE * -(-T_EXIT // BITE)                           # rounded up to whole bites


def cells(rows, x0, y0, cell, colors, gap=0.5):
    """One <path> per color for a block of sprite rows."""
    by_color = {}
    s = cell - gap
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch != ".":
                by_color.setdefault(ch, []).append(
                    "M%.2f %.2fh%.2fv%.2fh-%.2fz" % (x0 + c * cell, y0 + r * cell, s, s, s))
    return "".join('<path fill="%s" d="%s"/>' % (colors[ch], "".join(d))
                   for ch, d in sorted(by_color.items()))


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


def loop_move(values, dur, begin=0.0):
    return ('<animateTransform attributeName="transform" type="translate" values="%s"'
            ' dur="%.2fs" begin="-%.2fs" repeatCount="indefinite"/>' % (values, dur, begin))


def vanish(t, fade_in=True):
    """Opacity over the lap: (fades in at the lap's start,) gone just before the bite at t."""
    if fade_in:
        return lap_anim("opacity", ["0", "1", "1", "0", "0"], [0, 0.3, t - 0.03, t, LAP])
    return lap_anim("opacity", ["1", "1", "0", "0"], [0, t - 0.03, t, LAP])


def before_after(t):
    """A pair of discrete opacity animations: the first shows before t, the second after."""
    return (lap_anim("opacity", ["1", "0"], [0, t], discrete=True),
            lap_anim("opacity", ["0", "1"], [0, t], discrete=True))


# ---------------------------------------------------------------- pieces
def shield_sprite(flip):
    parts = [SHIELD_TOP, SHIELD_SHUT, SHIELD_OPEN, SHIELD_TIP]
    if flip:
        parts = [mirrored(p) for p in parts]
    top, shut, opened, tip = parts
    y_jaw = SPRITE_Y + len(top) * CELL
    y_tip = y_jaw + len(shut) * CELL
    c = SHIELD_COLORS
    return ('%s<g>%s%s</g><g opacity="0">%s%s</g>%s'
            % (cells(top, 0, SPRITE_Y, CELL, c),
               toggle(0, SHUT, BITE), cells(shut, 0, y_jaw, CELL, c),
               toggle(SHUT, BITE, BITE), cells(opened, 0, y_jaw, CELL, c),
               cells(tip, 0, y_tip, CELL, c)))


def shield():
    path = lap_move([START_X, X_PATCH, X_PATCH - CHASE * (LAP - T_PATCH)], [0, T_PATCH, LAP])
    hover = loop_move("0 0;0 -2;0 0", 1.0)
    right, left = before_after(T_PATCH)
    return ('<g transform="translate(20 0)">%s<g>%s\n    <g>%s%s</g>\n'
            '    <g opacity="0">%s%s</g>\n  </g></g>'
            % (path, hover, right, shield_sprite(False), left, shield_sprite(True)))


def particles():
    w, h = len(PARTICLE[0]) * PARTICLE_CELL, len(PARTICLE) * PARTICLE_CELL
    out = []
    for i in range(PARTICLES):
        x, y = FIRST_PARTICLE + i * GAP - w / 2.0, MOUTH_Y - h / 2.0
        out.append('<g>%s%s</g>' % (vanish(FIRST_BITE + i * BITE),
                                    cells(PARTICLE, x, y, PARTICLE_CELL, PARTICLE_COLORS)))
    return "\n  ".join(out)


def patch():
    size = len(PATCH) * PATCH_CELL
    x, y = PATCH_X - size / 2.0, MOUTH_Y - size / 2.0
    pulse = ('<animate attributeName="opacity" values="1;.45;1" dur="0.8s"'
             ' repeatCount="indefinite"/>')
    # a ring bursts out of it when it is eaten
    burst = ('<circle cx="%d" cy="%.1f" r="0" fill="none" stroke="%s" stroke-width="3" opacity="0">'
             '%s%s</circle>'
             % (PATCH_X, MOUTH_Y, ACCENT_SOFT,
                lap_anim("r", ["0", "0", "34", "34"], [0, T_PATCH, T_PATCH + 0.45, LAP]),
                lap_anim("opacity", ["0", "0", ".9", "0", "0"],
                         [0, T_PATCH, T_PATCH + 0.01, T_PATCH + 0.45, LAP])))
    return ('<g>%s<g>%s%s</g></g>%s'
            % (vanish(T_PATCH), pulse, cells(PATCH, x, y, PATCH_CELL, PATCH_COLORS), burst))


def malware():
    out = []
    for k, (rows, colors, grey) in enumerate(MALWARE):
        w, h = len(rows[0]) * MALWARE_CELL, len(rows) * MALWARE_CELL
        x0, y0 = -w / 2.0, MOUTH_Y - h / 2.0     # drawn around its centre
        at_patch = CHASER_AT_PATCH[k]
        caught = T_PATCH + BITE * (k + 1)
        start = at_patch - CHASER_SPEED * T_PATCH
        end = at_patch - FLEE * (caught - T_PATCH)
        path = lap_move([start, at_patch, end, end], [0, T_PATCH, caught, LAP])
        float_ = loop_move("0 0;0 -3;0 0", 1.0, begin=k * 0.33)
        shake = loop_move("0 0;-1.5 0;1.5 0;0 0", 0.2)
        chasing, fleeing = before_after(T_PATCH)
        out.append(
            '<g transform="translate(-200 0)">%s<g>%s<g>%s'
            '<g>%s%s</g><g opacity="0">%s<g>%s%s</g></g></g></g></g>'
            % (path, vanish(caught, fade_in=False), float_,
               chasing, cells(rows, x0, y0, MALWARE_CELL, colors),
               fleeing, shake, cells(mirrored(rows), x0, y0, MALWARE_CELL, grey)))
    return "\n  ".join(out)


TPL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"
     role="img" aria-labelledby="t">
  <title id="t">An antivirus shield eats a row of virus particles and a security patch, then turns around and eats the malware chasing it</title>
  <defs>
    <linearGradient id="body" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{ACCENT}"/>
      <stop offset="1" stop-color="{ACCENT_2}"/>
    </linearGradient>
  </defs>
  {PARTICLES}
  {PATCH}
  {MALWARE}
  {SHIELD}
</svg>
"""


def main():
    svg = TPL.format(W=W, H=H, ACCENT=ACCENT, ACCENT_2=ACCENT_2, PARTICLES=particles(),
                     PATCH=patch(), MALWARE=malware(), SHIELD=shield())
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("written %s  (%.0f KB, lap %.1fs, patch at %.1fs)"
          % (sys.argv[1], len(svg.encode("utf-8")) / 1024.0, LAP, T_PATCH))


if __name__ == "__main__":
    main()
