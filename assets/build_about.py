# -*- coding: utf-8 -*-
"""Builds assets/about.svg: the About card, a timeline of milestones in a terminal card.

Usage:  python build_about.py <output.svg>

Every row is a real milestone, dated by the first commit of each project (or by
its release tag), newest first. Motion is one entrance only: the timeline line
draws once and the rows fade in, then it all stays still. Colors come from
theme.py.
"""
import sys
from xml.sax.saxutils import escape

from theme import (ACCENT, ACCENT_2, ACCENT_SOFT, BG, BORDER, BORDER_SOFT, FONT, MONO, MUTED,
                   SURFACE, TEXT, accent_gradient)

W = 900
TOP = 82            # baseline of the first row
STEP = 36           # distance between rows
GRAPH_X = 46
TEXT_X = 70
DATE_X = W - 32

# (milestone, date) — newest first
LOG = [
    ("Started GestorPagos, a card and installment tracker", "Dec 2026"),
    ("Built QR Vital at Supabase Builder Day", "Dec 2026"),
    ("Released Simplex Paso a Paso v1.0.0 with a team of 3", "Nov 2026"),
    ("Started AsistControl, attendance from biometric devices", "Sep 2026"),
    ("Started SplitFair on Spring Boot and React", "Aug 2026"),
    ("Started Inventario, a multi-tenant store credit app", "Jan 2026"),
    ("First commit as a Software Engineering student", "Sep 2024"),
]


def entrance(j):
    """One-time fade and small rise, delayed by the row's position."""
    start = 0.35 + j * 0.09
    dur = start + 0.45
    k = start / dur
    return ('<animate attributeName="opacity" values="0;0;1" keyTimes="0;%.3f;1"'
            ' dur="%.2fs" fill="freeze"/>'
            '<animateTransform attributeName="transform" type="translate"'
            ' values="0 6;0 6;0 0" keyTimes="0;%.3f;1" dur="%.2fs" fill="freeze"'
            ' calcMode="spline" keySplines="0 0 1 1;.2 .7 .3 1"/>' % (k, dur, k, dur))


def rows():
    out = []
    for i, (msg, date) in enumerate(LOG):
        y = TOP + i * STEP
        cy = y - 4.5
        if i == 0:   # the latest milestone: a hollow ring
            node = ('<circle cx="%d" cy="%.1f" r="6" fill="%s" stroke="%s" stroke-width="2.2"/>'
                    % (GRAPH_X, cy, SURFACE, ACCENT))
        else:        # every earlier one: a small pixel square
            node = ('<rect x="%.1f" y="%.1f" width="9" height="9" rx="1.5" fill="url(#node)"/>'
                    % (GRAPH_X - 4.5, cy - 4.5))
        out.append(
            '<g>%s\n      %s\n'
            '      <text x="%d" y="%d" class="msg">%s</text>\n'
            '      <text x="%d" y="%d" class="date" text-anchor="end">%s</text>\n    </g>'
            % (entrance(i), node, TEXT_X, y, escape(msg), DATE_X, y, date))
    return "\n    ".join(out)


TPL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"
     role="img" aria-labelledby="t d">
  <title id="t">About: milestones</title>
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
    {LINE_GRAD}
    {NODE_GRAD}
  </defs>

  <style>
    text   {{ font-family: {MONO}; font-size: 13px; }}
    .tag   {{ fill: {TEXT}; font-weight: 700; font-size: 13.5px; }}
    .cmd   {{ fill: {MUTED}; font-size: 13px; }}
    .msg   {{ fill: {TEXT}; }}
    .date  {{ fill: {MUTED}; font-size: 12px; }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <ellipse cx="{W}" cy="0" rx="420" ry="240" fill="url(#corner)"/>

    <rect x="30" y="24" width="10" height="10" rx="1.5" fill="{ACCENT}"/>
    <text x="50" y="34" class="tag">about</text>
    <text x="104" y="34" class="cmd">milestones</text>
    <line x1="30" y1="50" x2="{LX2}" y2="50" stroke="{BORDER_SOFT}"/>

    <line x1="{GRAPH_X}" y1="{GY1}" x2="{GRAPH_X}" y2="{GY2}" stroke="url(#line)" stroke-width="2"
          stroke-dasharray="{GLEN}" stroke-dashoffset="0">
      <animate attributeName="stroke-dashoffset" values="{GLEN};{GLEN};0" keyTimes="0;.25;1"
               dur="1.2s" fill="freeze"/>
    </line>

    {ROWS}

    <rect x=".5" y=".5" width="{W1}" height="{H1}" rx="15.5" fill="none" stroke="{BORDER}"/>
  </g>
</svg>
"""


def main():
    h = TOP + (len(LOG) - 1) * STEP + 32
    gy1 = TOP - 4.5
    gy2 = TOP + (len(LOG) - 1) * STEP - 4.5
    desc = "; ".join("%s (%s)" % (m, d) for m, d in LOG)
    svg = TPL.format(
        W=W, H=h, W1=W - 1, H1=h - 1, LX2=W - 30, GRAPH_X=GRAPH_X,
        GY1=gy1, GY2=gy2, GLEN=round(gy2 - gy1), ROWS=rows(), DESC=escape(desc),
        ACCENT=ACCENT, ACCENT_2=ACCENT_2, ACCENT_SOFT=ACCENT_SOFT, BG=BG, BORDER=BORDER,
        BORDER_SOFT=BORDER_SOFT, MUTED=MUTED, SURFACE=SURFACE, TEXT=TEXT, FONT=FONT, MONO=MONO,
        # userSpaceOnUse: a vertical line has a zero-width box, which would void the gradient
        LINE_GRAD=('<linearGradient id="line" gradientUnits="userSpaceOnUse" x1="0" y1="%.1f"'
                   ' x2="0" y2="%.1f"><stop offset="0" stop-color="%s"/>'
                   '<stop offset="1" stop-color="%s"/></linearGradient>'
                   % (gy1, gy2, ACCENT, ACCENT_2)),
        NODE_GRAD=accent_gradient("node", x2="1", y2="1"))
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("written %s  (%.0f KB)" % (sys.argv[1], len(svg.encode("utf-8")) / 1024.0))


if __name__ == "__main__":
    main()
