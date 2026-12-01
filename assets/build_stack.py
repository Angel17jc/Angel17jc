# -*- coding: utf-8 -*-
"""Builds assets/stack.svg: the tech stack as one card.

Usage:  python build_stack.py <output.svg>

Icons come from skillicons.dev and are embedded as data URIs, because
GitHub (camo) blocks external references inside an SVG. Tools without an
icon are drawn as chips. Every item is visible by default; the cascade
only animates its entrance. Colors come from theme.py.
"""
import base64
import sys
import urllib.request
from xml.sax.saxutils import escape

from theme import (ACCENT, ACCENT_SOFT, BG, BORDER, BORDER_SOFT, FONT, MONO, SURFACE, TEXT,
                   accent_gradient)

W = 900
ROW_H, ROW_GAP, TOP = 62, 10, 28
ICON, ICON_STEP = 44, 54
ITEMS_X = 206
CHIP_CHAR_W = 7.4     # average width of a 12.5px sans-serif character

# (label, skillicons ids, chips for tools without an icon)
ROWS = [
    ("FRONTEND", ["ts", "react", "nextjs", "tailwind", "vite"], []),
    ("BACKEND", ["nodejs", "nestjs", "express", "python", "java", "spring"], []),
    ("APIS", ["graphql"], ["REST", "WebSockets"]),
    ("DATA", ["postgres", "supabase", "firebase"], ["TypeORM", "Prisma"]),
    ("DEVOPS", ["docker", "git", "githubactions", "linux"], []),
    ("AUTH", [], ["JWT", "Passport.js"]),
    ("ALSO USED", ["kotlin", "angular", "mongodb", "mysql", "azure"], []),
]


def icon_uri(name):
    req = urllib.request.Request(
        "https://skillicons.dev/icons?i=%s&theme=dark" % name,
        headers={"User-Agent": "build_stack"})
    with urllib.request.urlopen(req) as r:
        svg = r.read()
    return "data:image/svg+xml;base64," + base64.b64encode(svg).decode()


def entrance(j):
    """Opacity + small rise, delayed by the item's position in the cascade."""
    start = 0.2 + j * 0.05
    dur = start + 0.45
    k = start / dur
    return ('<animate attributeName="opacity" values="0;0;1" keyTimes="0;%.3f;1"'
            ' dur="%.2fs" fill="freeze"/>\n'
            '        <animateTransform attributeName="transform" type="translate"'
            ' values="0 8;0 8;0 0" keyTimes="0;%.3f;1" dur="%.2fs" fill="freeze"'
            ' calcMode="spline" keySplines="0 0 1 1;.2 .7 .3 1"/>' % (k, dur, k, dur))


def rows_markup():
    out, j = [], 0
    for i, (label, icons, chips) in enumerate(ROWS):
        y0 = TOP + i * (ROW_H + ROW_GAP)
        cy = y0 + ROW_H / 2.0
        items = []
        x = ITEMS_X
        for name in icons:
            items.append(
                '<g>\n        %s\n'
                '        <image x="%d" y="%.1f" width="%d" height="%d" xlink:href="%s"/>\n'
                '      </g>' % (entrance(j), x, cy - ICON / 2.0, ICON, ICON, icon_uri(name)))
            x += ICON_STEP
            j += 1
        for chip in chips:
            w = round(len(chip) * CHIP_CHAR_W + 28)
            items.append(
                '<g>\n        %s\n'
                '        <rect x="%d" y="%.1f" width="%d" height="30" rx="15" fill="%s"'
                ' fill-opacity=".10" stroke="%s" stroke-opacity=".30"/>\n'
                '        <text x="%.1f" y="%.1f" text-anchor="middle" class="chip">%s</text>\n'
                '      </g>' % (entrance(j), x, cy - 15, w, ACCENT, ACCENT,
                                x + w / 2.0, cy + 4.5, escape(chip)))
            x += w + 10
            j += 1
        out.append(ROW.format(
            y0=y0, ty=cy + 4.5, h=ROW_H, rw=W - 60, by=cy - 9,
            label=escape(label), items="\n      ".join(items)))
    return "\n\n    ".join(out)


ROW = """<g>
      <rect x="30" y="{y0}" width="{rw}" height="{h}" rx="10" fill="%s" fill-opacity=".7"
            stroke="%s"/>
      <rect x="46" y="{by}" width="3" height="18" rx="1.5" fill="url(#accent)"/>
      <text x="62" y="{ty}" class="lbl">{label}</text>
      {items}
    </g>""" % (SURFACE, BORDER_SOFT)

TPL = """<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Tech stack">
  <title>Tech stack</title>
  <defs>
    <clipPath id="frame"><rect x="0" y="0" width="{W}" height="{H}" rx="16"/></clipPath>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{SURFACE}"/>
      <stop offset="1" stop-color="{BG}"/>
    </linearGradient>
    <radialGradient id="corner" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity=".10"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </radialGradient>
    {ACCENT_GRAD}
  </defs>

  <style>
    text  {{ font-family: {FONT}; }}
    .lbl  {{ font-family: {MONO}; fill: {TEXT}; font-size: 12.5px; letter-spacing: 1.5px; }}
    .chip {{ fill: {ACCENT_SOFT}; font-size: 12.5px; font-weight: 500; }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <ellipse cx="{W}" cy="0" rx="420" ry="260" fill="url(#corner)"/>

    {ROWS}

    <rect x=".5" y=".5" width="{W1}" height="{H1}" rx="15.5" fill="none" stroke="{BORDER}"/>
  </g>
</svg>
"""


def main():
    h = TOP * 2 + len(ROWS) * (ROW_H + ROW_GAP) - ROW_GAP
    svg = TPL.format(W=W, H=h, W1=W - 1, H1=h - 1, ROWS=rows_markup(),
                     ACCENT=ACCENT, ACCENT_SOFT=ACCENT_SOFT, BG=BG, BORDER=BORDER,
                     SURFACE=SURFACE, TEXT=TEXT, FONT=FONT, MONO=MONO,
                     ACCENT_GRAD=accent_gradient("accent", x2="0", y2="1"))
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("written %s  (%.0f KB)" % (sys.argv[1], len(svg.encode("utf-8")) / 1024.0))


if __name__ == "__main__":
    main()
