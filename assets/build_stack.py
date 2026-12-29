# -*- coding: utf-8 -*-
"""Builds assets/stack.svg: the tech stack as a terminal card, `ls ~/stack | wc -l`.

Usage:  python build_stack.py <output.svg>

Each tool is a tile: its icon and its name under it, so it reads even for
someone who does not know the logos. Icons come from skillicons.dev and are
embedded as data URIs, because GitHub (camo) blocks external references inside
an SVG. Tools without an icon get a tile drawn here in the same style. Every
tile is visible by default; the cascade only animates its entrance once.
Colors come from theme.py.
"""
import base64
import sys
import urllib.request
from xml.sax.saxutils import escape

from theme import (ACCENT, ACCENT_SOFT, BG, BORDER, BORDER_SOFT, FONT, MONO, MUTED, SURFACE,
                   TEXT)

W = 900
COLS = 8
ICON = 46
PAD_X = 30
TOP = 74             # top of the first row of icons
ROW_H = 88           # icon + label + gap
TILE_BG = "#242938"  # skillicons' own dark tile color, for the tiles drawn here

# (label under the tile, skillicons id, or None and the text drawn inside the tile)
ITEMS = [
    ("TypeScript", "ts"), ("JavaScript", "js"), ("Python", "python"), ("Java", "java"),
    ("Kotlin", "kotlin"), ("React", "react"), ("Next.js", "nextjs"), ("Angular", "angular"),
    ("Tailwind", "tailwind"), ("Vite", "vite"), ("Node.js", "nodejs"), ("NestJS", "nestjs"),
    ("Express", "express"), ("FastAPI", "fastapi"), ("Django", "django"), ("Spring", "spring"),
    ("GraphQL", "graphql"), ("REST", None), ("WebSockets", None), ("JWT", None),
    ("PostgreSQL", "postgres"), ("MySQL", "mysql"), ("MongoDB", "mongodb"), ("Redis", "redis"),
    ("Supabase", "supabase"), ("Firebase", "firebase"), ("Prisma", "prisma"),
    ("Docker", "docker"), ("Git", "git"), ("Actions", "githubactions"), ("Linux", "linux"),
    ("Azure", "azure"),
]
DRAWN = {"REST": "REST", "WebSockets": "WS", "JWT": "JWT"}


def icon_uri(name):
    req = urllib.request.Request(
        "https://skillicons.dev/icons?i=%s&theme=dark" % name,
        headers={"User-Agent": "build_stack"})
    with urllib.request.urlopen(req) as r:
        svg = r.read()
    return "data:image/svg+xml;base64," + base64.b64encode(svg).decode()


def entrance(j):
    """One-time fade and small rise, delayed by the tile's position in the cascade."""
    start = 0.25 + j * 0.035
    dur = start + 0.45
    k = start / dur
    return ('<animate attributeName="opacity" values="0;0;1" keyTimes="0;%.3f;1"'
            ' dur="%.2fs" fill="freeze"/>'
            '<animateTransform attributeName="transform" type="translate"'
            ' values="0 8;0 8;0 0" keyTimes="0;%.3f;1" dur="%.2fs" fill="freeze"'
            ' calcMode="spline" keySplines="0 0 1 1;.2 .7 .3 1"/>' % (k, dur, k, dur))


def tiles():
    col_w = (W - 2 * PAD_X) / float(COLS)
    out = []
    for j, (label, icon) in enumerate(ITEMS):
        cx = PAD_X + col_w * (j % COLS) + col_w / 2.0
        y = TOP + ROW_H * (j // COLS)
        x = cx - ICON / 2.0
        if icon:
            tile = ('<image x="%.1f" y="%d" width="%d" height="%d" xlink:href="%s"/>'
                    % (x, y, ICON, ICON, icon_uri(icon)))
        else:
            tile = ('<rect x="%.1f" y="%d" width="%d" height="%d" rx="11" fill="%s"/>'
                    '<text x="%.1f" y="%.1f" text-anchor="middle" class="glyph">%s</text>'
                    % (x, y, ICON, ICON, TILE_BG, cx, y + ICON / 2.0 + 4.5, DRAWN[label]))
        out.append('<g>%s\n      %s\n      <text x="%.1f" y="%d" text-anchor="middle"'
                   ' class="lbl">%s</text>\n    </g>'
                   % (entrance(j), tile, cx, y + ICON + 20, escape(label)))
    return "\n    ".join(out)


TPL = """<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
  <title id="t">Tech stack: ls ~/stack | wc -l</title>
  <desc id="d">{DESC}</desc>
  <defs>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="16"/></clipPath>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{SURFACE}"/>
      <stop offset="1" stop-color="{BG}"/>
    </linearGradient>
    <radialGradient id="corner" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity=".10"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <style>
    text   {{ font-family: {MONO}; }}
    .tag   {{ fill: {TEXT}; font-weight: 700; font-size: 13.5px; }}
    .cmd   {{ fill: {MUTED}; font-size: 13px; }}
    .count {{ fill: {ACCENT_SOFT}; font-weight: 700; font-size: 13px; }}
    .lbl   {{ fill: {MUTED}; font-size: 11.5px; }}
    .glyph {{ fill: {ACCENT_SOFT}; font-weight: 700; font-size: 12.5px; }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <ellipse cx="{W}" cy="0" rx="420" ry="240" fill="url(#corner)"/>

    <rect x="30" y="24" width="10" height="10" rx="1.5" fill="{ACCENT}"/>
    <text x="50" y="34" class="tag">stack</text>
    <text x="104" y="34" class="cmd">ls ~/stack | wc -l</text>
    <text x="262" y="34" class="count">{COUNT}</text>
    <line x1="30" y1="50" x2="{LX2}" y2="50" stroke="{BORDER_SOFT}"/>

    {TILES}

    <rect x=".5" y=".5" width="{W1}" height="{H1}" rx="15.5" fill="none" stroke="{BORDER}"/>
  </g>
</svg>
"""


def main():
    rows = (len(ITEMS) + COLS - 1) // COLS
    h = TOP + rows * ROW_H - 4
    svg = TPL.format(W=W, H=h, W1=W - 1, H1=h - 1, LX2=W - 30, COUNT=len(ITEMS),
                     TILES=tiles(), DESC=escape(", ".join(label for label, _ in ITEMS)),
                     ACCENT=ACCENT, ACCENT_SOFT=ACCENT_SOFT, BG=BG, BORDER=BORDER,
                     BORDER_SOFT=BORDER_SOFT, MUTED=MUTED, SURFACE=SURFACE, TEXT=TEXT,
                     FONT=FONT, MONO=MONO)
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("written %s  (%.0f KB)" % (sys.argv[1], len(svg.encode("utf-8")) / 1024.0))


if __name__ == "__main__":
    main()
