# -*- coding: utf-8 -*-
"""Builds assets/hero.svg: the profile header, a pixel-art portrait and a pixel-art name.

Usage:  python build_hero.py <portrait.png> <clover.png> <output.svg>
        (the current header: python build_hero.py portrait.png CLOVER.png hero.svg)

portrait.png is a close-up photo kept out of git (see .gitignore): only the
pixel version is published. The person is cut out of the background with
GrabCut, seeded by SILHOUETTE, a rough outline of this photo: redraw it if the
photo changes. The black clover, Angel's emblem, is drawn in pixels too.

Motion plays once (SMIL, which GitHub renders): the portrait is revealed by a
scan from top to bottom, the letters fade in, and the clover, arcade style,
opens a mouth on its left side and eats a row of dots; then everything stays
still, the clover closed. Without SMIL the header simply shows, without dots. Needs Pillow, numpy and
opencv-python. Colors come from theme.py.
"""
import random
import sys
from xml.sax.saxutils import escape

import cv2
import numpy as np

from theme import (ACCENT, ACCENT_2, ACCENT_SOFT, BG, BORDER, FONT, MONO, MUTED, SURFACE, TEXT)

W, H = 1000, 340

# Portrait: square crop of the photo (x, y, side), drawn as COLS x COLS cells
CROP = (112, 20, 800)
COLS = 56
PORTRAIT_X, PORTRAIT_Y, PORTRAIT_SIZE = 30, 22, 296
GAMMA = 1.4
# Rough outline of the person in portrait.png (1024 x 1024): head, neck and shoulders
SILHOUETTE = [(330, 180), (360, 90), (450, 55), (560, 58), (650, 95), (692, 190), (698, 300),
              (702, 330), (690, 440), (660, 475), (640, 560), (800, 630), (900, 690), (950, 790),
              (978, 1024), (0, 1024), (15, 900), (70, 760), (180, 650), (380, 540), (355, 475),
              (328, 450), (322, 330)]
# Dark navy to near white through the accent: one tone per brightness step
RAMP = ["#1b2848", "#223b79", "#274aa6", "#3a6fdc", "#5893f7", "#80b2ff", "#b0cfff", "#e6f0ff"]

TEXT_X = 368
KICKER = "SOFTWARE ENGINEERING \u00b7 ULEAM"
ROLE = "Full Stack Developer"
PILLS = ["TypeScript", "React", "NestJS", "PostgreSQL", "Docker"]
PILL_CHAR_W = 6.6    # average width of a 12.5px sans-serif character
PILL_PAD, PILL_GAP = 12, 8

# Clover, on the right, centred on the text column
CLOVER_SIZE, CLOVER_GRID = 150, 30
CLOVER_X, CLOVER_Y = W - 40 - CLOVER_SIZE, (H - CLOVER_SIZE) / 2.0 + 15
# Its mouth: the inner corner, in clover cells, and the tangent of the half-angle
# of each frame (closed, half open, open); kept shallow so it still reads as a clover
MOUTH_APEX = (11.0, 14.0)
MOUTH_SLOPES = (0.0, 0.24, 0.5)
DOTS, DOT_GAP, DOT_SIZE = 4, 18, 6
EAT_AT = 2.6          # the first chomp, once the clover has faded in
CHOMP = 0.4           # seconds per dot

# 5 x 7 pixel font, only the letters the name needs
FONT5 = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
}


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def fade(delay, length=0.5):
    dur = delay + length
    return ('<animate attributeName="opacity" values="0;0;1" keyTimes="0;%.3f;1"'
            ' dur="%.2fs" fill="freeze"/>' % (delay / dur, dur))


# ---------------------------------------------------------------- portrait
def portrait_cells(path):
    bgr = cv2.imread(path)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    mask = np.full(gray.shape, cv2.GC_BGD, np.uint8)
    cv2.fillPoly(mask, [np.array(SILHOUETTE, np.int32)], cv2.GC_PR_FGD)
    inner = cv2.erode((mask == cv2.GC_PR_FGD).astype(np.uint8), np.ones((41, 41), np.uint8))
    mask[inner == 1] = cv2.GC_FGD
    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(bgr, mask, None, bgd, fgd, 5, cv2.GC_INIT_WITH_MASK)
    fg = np.where((mask == 1) | (mask == 3), 255, 0).astype("uint8")
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))

    x0, y0, side = CROP
    g = gray[y0:y0 + side, x0:x0 + side].astype(float)
    m = fg[y0:y0 + side, x0:x0 + side]
    g = np.clip(g + 0.8 * (g - cv2.GaussianBlur(g, (0, 0), 6)), 0, 255)  # keeps eyes and smile
    lo, hi = np.percentile(g[m > 0], [3, 99.5])
    t = np.clip((g - lo) / (hi - lo), 0, 1) ** GAMMA
    tones = cv2.resize(t, (COLS, COLS), interpolation=cv2.INTER_AREA)
    cover = cv2.resize(m, (COLS, COLS), interpolation=cv2.INTER_AREA) / 255.0

    cells = {}   # tone index -> [(col, row)]
    for r in range(COLS):
        for c in range(COLS):
            if cover[r, c] >= 0.5:
                q = min(len(RAMP) - 1, int(tones[r, c] * len(RAMP)))
                cells.setdefault(q, []).append((c, r))
    return cells


def portrait_markup(path):
    pitch = PORTRAIT_SIZE / float(COLS)
    s = pitch - 1.0
    paths = []
    for q, cells in sorted(portrait_cells(path).items()):
        d = "".join("M%.1f %.1fh%.1fv%.1fh-%.1fz" % (PORTRAIT_X + c * pitch, PORTRAIT_Y + r * pitch,
                                                      s, s, s) for c, r in cells)
        paths.append('<path fill="%s" d="%s"/>' % (RAMP[q], d))
    return "\n      ".join(paths)


# ---------------------------------------------------------------- name
def word_markup(word, x0, y0, pitch, delay0, seed):
    rnd = random.Random(seed)
    cols = len(word) * 6 - 1
    s = pitch - max(1.5, pitch * 0.14)
    out = []
    for i, ch in enumerate(word):
        lit, dim = [], []
        for r, line in enumerate(FONT5[ch]):
            for c, on in enumerate(line):
                gx = i * 6 + c
                x, y = x0 + gx * pitch, y0 + r * pitch
                if on == "#":
                    base = mix(ACCENT, ACCENT_2, gx / float(cols))
                    tone = mix(base, ACCENT_SOFT, rnd.uniform(0, 0.45))
                    lit.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1" fill="%s"/>'
                               % (x, y, s, s, tone))
                else:
                    dim.append("M%.1f %.1fh%.1fv%.1fh-%.1fz" % (x, y, s, s, s))
        out.append('<path d="%s" fill="%s" fill-opacity=".07"/>' % ("".join(dim), ACCENT))
        out.append('<g>%s%s</g>' % (fade(delay0 + i * 0.12), "".join(lit)))
    return "\n    ".join(out)


# ---------------------------------------------------------------- clover
def clover_grid(path, grid):
    """The clover of path as a grid x grid array of booleans (True: a clover cell)."""
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    dark = (img < 90).astype(np.uint8)
    ys, xs = np.nonzero(dark)
    # the clover is the big dark blob in the middle; the checkerboard is light
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(dark, np.ones((5, 5), np.uint8)))
    big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    x, y, w, h = st[big, :4]
    side = max(w, h)
    cx, cy = x + w // 2, y + h // 2
    crop = (lab == big).astype(np.uint8)[max(0, cy - side // 2):cy + side // 2,
                                          max(0, cx - side // 2):cx + side // 2]
    cover = cv2.resize(crop.astype(float), (grid, grid), interpolation=cv2.INTER_AREA)
    return cover >= 0.45


def with_mouth(on, slope):
    """A copy of the clover grid with a wedge cut into its left side: an open mouth.

    slope is the tangent of the wedge's half-angle; 0 leaves the clover closed."""
    ax, ay = MOUTH_APEX
    out = on.copy()
    for r in range(on.shape[0]):
        for c in range(on.shape[1]):
            dx = ax - (c + 0.5)
            if dx > 0 and abs((r + 0.5) - ay) <= dx * slope:
                out[r, c] = False
    return out


def cells_markup(on, x0, y0, pitch):
    """Black cells inside, accent cells on the outline (recomputed, so a mouth gets an edge)."""
    rows, cols = on.shape
    s = pitch - 0.8
    body, edge = [], []
    for r in range(rows):
        for c in range(cols):
            if not on[r, c]:
                continue
            border = any(not (0 <= r + dr < rows and 0 <= c + dc < cols and on[r + dr, c + dc])
                         for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            (edge if border else body).append(
                "M%.1f %.1fh%.1fv%.1fh-%.1fz" % (x0 + c * pitch, y0 + r * pitch, s, s, s))
    return ('<path fill="#05070b" d="%s"/><path fill="url(#accent)" d="%s"/>'
            % ("".join(body), "".join(edge)))


def clover_markup(path, x0, y0, size, grid):
    """The clover as three frames (closed, half open, open), swapped while it eats the dots.

    Each dot takes one chomp: half open, open, half open, closed. Before and after the
    chomps, and without SMIL, only the closed frame shows."""
    on = clover_grid(path, grid)
    pitch = size / float(grid)
    states = [1, 2, 1, 0] * DOTS
    key_times = ";".join("%.4f" % (i / float(len(states))) for i in range(len(states)))
    frames = []
    for f, slope in enumerate(MOUTH_SLOPES):
        swap = ('<animate attributeName="opacity" calcMode="discrete" values="%s" keyTimes="%s"'
                ' begin="%.2fs" dur="%.2fs" fill="freeze"/>'
                % (";".join("1" if s == f else "0" for s in states), key_times, EAT_AT,
                   DOTS * CHOMP))
        frames.append('<g opacity="%d">%s%s</g>'
                      % (1 if f == 0 else 0, swap, cells_markup(with_mouth(on, slope), x0, y0, pitch)))
    return "\n    ".join(frames)


def dots_markup(x0, y0, size, grid):
    """The dots the clover eats: they slide right into its mouth, one per chomp.

    A dot is hidden by default and vanishes the moment the mouth shuts on it."""
    pitch = size / float(grid)
    tip = x0 + 1.6 * pitch                 # just inside the clover: the shut mouth covers it
    cy = y0 + MOUTH_APEX[1] * pitch
    appear = EAT_AT - 0.3
    out = []
    for k in range(DOTS):
        eaten = EAT_AT + (k + 0.75) * CHOMP  # each chomp shuts three quarters through
        dur = eaten - appear
        x = tip - DOT_GAP * (k + 0.75)
        out.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" rx="1" fill="%s" opacity="0">'
                   '<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;%.3f;%.3f;1"'
                   ' begin="%.2fs" dur="%.2fs" fill="freeze"/></rect>'
                   % (x - DOT_SIZE / 2.0, cy - DOT_SIZE / 2.0, DOT_SIZE, DOT_SIZE, ACCENT_SOFT,
                      0.2 / dur, (dur - 0.02) / dur, appear, dur))
    slide = ('<animateTransform attributeName="transform" type="translate" from="0 0" to="%d 0"'
             ' begin="%.2fs" dur="%.2fs" fill="freeze"/>' % (DOT_GAP * DOTS, EAT_AT, DOTS * CHOMP))
    return "<g>%s%s</g>" % (slide, "".join(out))


# ---------------------------------------------------------------- page
def pills_markup(y):
    out, x = [], TEXT_X
    for p in PILLS:
        w = round(len(p) * PILL_CHAR_W + 2 * PILL_PAD)
        out.append('<rect x="%d" y="%d" width="%d" height="26" rx="13" fill="%s" fill-opacity=".10"'
                   ' stroke="%s" stroke-opacity=".32"/>'
                   '<text x="%.1f" y="%d" text-anchor="middle" class="pill">%s</text>'
                   % (x, y, w, ACCENT, ACCENT, x + w / 2.0, y + 17, escape(p)))
        x += w + PILL_GAP
    return "".join(out)


TPL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"
     role="img" aria-labelledby="t d">
  <title id="t">Angel Conforme</title>
  <desc id="d">Pixel-art portrait of Angel Conforme. {ROLE}. {KICKER_DESC}.</desc>
  <defs>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="16"/></clipPath>
    <clipPath id="scan">
      <rect x="0" y="0" width="{W}" height="{H}">
        <animate attributeName="height" values="0;0;{H}" keyTimes="0;.15;1" dur="1.6s"
                 fill="freeze"/>
      </rect>
    </clipPath>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{SURFACE}"/>
      <stop offset="1" stop-color="{BG}"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity=".16"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{ACCENT}"/>
      <stop offset="1" stop-color="{ACCENT_2}"/>
    </linearGradient>
  </defs>

  <style>
    text   {{ font-family: {FONT}; }}
    .kick  {{ font-family: {MONO}; fill: {ACCENT}; font-size: 12px; letter-spacing: 2.4px; }}
    .role  {{ fill: {TEXT}; font-size: 22px; font-weight: 600; }}
    .pill  {{ fill: {ACCENT_SOFT}; font-size: 12.5px; font-weight: 600; }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <ellipse cx="{GLOW_X}" cy="{GLOW_Y}" rx="230" ry="210" fill="url(#glow)"/>

    <g clip-path="url(#scan)">
      {PORTRAIT}
    </g>

    <text x="{TEXT_X}" y="56" class="kick">{KICKER}</text>
    {ANGEL}
    {CONFORME}
    <g>{FADE_ROLE}<text x="{TEXT_X}" y="{ROLE_Y}" class="role">{ROLE}</text></g>
    <g>{FADE_PILLS}{PILLS}</g>

    {DOTS}
    <g>{FADE_CLOVER}{CLOVER}</g>

    <rect x=".5" y=".5" width="{W1}" height="{H1}" rx="15.5" fill="none" stroke="{BORDER}"/>
  </g>
</svg>
"""


def main():
    portrait, clover, out_path = sys.argv[1:4]
    angel_pitch, conf_pitch = 13, 6.5
    angel_y, conf_y = 76, 76 + 7 * 13 + 18
    role_y = conf_y + 7 * conf_pitch + 40
    svg = TPL.format(
        W=W, H=H, W1=W - 1, H1=H - 1, TEXT_X=TEXT_X,
        GLOW_X=PORTRAIT_X + PORTRAIT_SIZE / 2, GLOW_Y=PORTRAIT_Y + PORTRAIT_SIZE / 2,
        PORTRAIT=portrait_markup(portrait),
        KICKER=escape(KICKER), KICKER_DESC=escape(KICKER.title()),
        ANGEL=word_markup("ANGEL", TEXT_X, angel_y, angel_pitch, 0.5, seed=17),
        CONFORME=word_markup("CONFORME", TEXT_X, conf_y, conf_pitch, 1.0, seed=29),
        ROLE=escape(ROLE), ROLE_Y=role_y,
        FADE_ROLE=fade(1.5), FADE_PILLS=fade(1.7),
        PILLS=pills_markup(role_y + 18),
        FADE_CLOVER=fade(1.9),
        CLOVER=clover_markup(clover, CLOVER_X, CLOVER_Y, CLOVER_SIZE, CLOVER_GRID),
        DOTS=dots_markup(CLOVER_X, CLOVER_Y, CLOVER_SIZE, CLOVER_GRID),
        ACCENT=ACCENT, ACCENT_2=ACCENT_2, ACCENT_SOFT=ACCENT_SOFT, BG=BG, BORDER=BORDER,
        MUTED=MUTED, SURFACE=SURFACE, TEXT=TEXT, FONT=FONT, MONO=MONO)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("written %s  (%.0f KB)" % (out_path, len(svg.encode("utf-8")) / 1024.0))


if __name__ == "__main__":
    main()
