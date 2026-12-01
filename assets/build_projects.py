# -*- coding: utf-8 -*-
"""Builds the featured project cards (assets/project-*.svg).

Usage:  python build_projects.py <output_dir>

Each card is a standalone SVG that the README wraps in a link to the repo
or the live demo. Edit PROJECTS to change the text; descriptions are split
into lines by hand because SVG text does not wrap. Colors come from theme.py.
"""
import sys
from xml.sax.saxutils import escape

from theme import (ACCENT, ACCENT_2, ACCENT_SOFT, BG, BORDER, BORDER_SOFT, FONT, MONO,
                   MUTED, SUBTLE, SURFACE, TEXT, fade_in)

W, H = 440, 230

PROJECTS = [
    {
        "file": "project-asistcontrol.svg",
        "name": "AsistControl",
        "tag": "FULL STACK",
        "lines": [
            "Attendance and workday platform that syncs",
            "with biometric devices over LAN. Vendor-agnostic",
            "adapters, configurable rules, payroll reports.",
        ],
        "stack": ["NestJS", "React", "PostgreSQL", "Prisma", "Docker"],
        "url": "github.com/Angel17jc/AsistControl",
        "cta": "View repo",
    },
    {
        "file": "project-inventario.svg",
        "name": "Inventario",
        "tag": "LIVE DEMO",
        "lines": [
            "Multi-tenant inventory and store credit app for",
            "liquor stores: purchases, multi-product sales",
            "and credit accounts, each store fully isolated.",
        ],
        "stack": ["React", "Express", "Drizzle", "PostgreSQL", "Vercel"],
        "url": "github.com/Angel17jc/Inventario",
        "cta": "View repo",
    },
    {
        "file": "project-enertech.svg",
        "name": "Enertech",
        "tag": "WCAG 2.2 AA",
        "lines": [
            "Energy consumption tracker with savings goals,",
            "cost calculation and personalized tips. Bilingual,",
            "keyboard and screen reader friendly.",
        ],
        "stack": ["React", "TypeScript", "Supabase", "Recharts", "Tailwind"],
        "url": "github.com/Angel17jc/Enertech",
        "cta": "View repo",
    },
    {
        "file": "project-splitfair.svg",
        "name": "SplitFair",
        "tag": "FULL STACK",
        "lines": [
            "Shared expenses for roommates and trips:",
            "automatic balances, debts simplified to the",
            "fewest payments and analytics computed in SQL.",
        ],
        "stack": ["Java 21", "Spring Boot", "React", "PostgreSQL", "Docker"],
        "url": "github.com/Angel17jc/splitfair",
        "cta": "View repo",
    },
    {
        "file": "project-simplex.svg",
        "name": "Simplex Paso a Paso",
        "tag": "LIVE DEMO",
        "lines": [
            "Simplex and Two-Phase solver with exact fractions,",
            "step-by-step tableaus and pivot operations.",
            "Maximize or minimize, export PDF and share links.",
        ],
        "stack": ["React", "TypeScript", "Python", "FastAPI", "PostgreSQL"],
        "url": "metodo-simplex-calculadora.vercel.app",
        "cta": "Try demo",
    },
]

CHIP_CHAR_W = 6.3     # average width of an 11px sans-serif character
CHIP_PAD = 10
CHIP_GAP = 6
TAG_CHAR_W = 7.0      # 10px monospace plus 1px letter spacing


def chips(stack):
    out, x = [], 26
    for i, name in enumerate(stack):
        w = round(len(name) * CHIP_CHAR_W + CHIP_PAD * 2)
        out.append(
            '<g>{anim}\n'
            '      <rect x="{x}" y="150" width="{w}" height="22" rx="11" fill="{a}" fill-opacity=".10"'
            ' stroke="{a}" stroke-opacity=".30"/>\n'
            '      <text x="{tx}" y="165" text-anchor="middle" class="chip">{n}</text>\n'
            '    </g>'.format(anim=fade_in(0.25 + i * 0.08, 0.4), x=x, w=w, a=ACCENT,
                              tx=x + w / 2.0, n=escape(name)))
        x += w + CHIP_GAP
    return "\n    ".join(out)


def build(p):
    desc = "\n    ".join(
        '<text x="26" y="%d" class="desc">%s</text>' % (88 + i * 20, escape(line))
        for i, line in enumerate(p["lines"]))
    tag_w = round(len(p["tag"]) * TAG_CHAR_W + 16)
    return TPL.format(
        W=W, H=H, W1=W - 1, H1=H - 1, CTA_X=W - 42, ARROW_X=W - 34, SEP_W=W - 52,
        NAME=escape(p["name"]), TAG=escape(p["tag"]), URL=escape(p["url"]),
        CTA=escape(p["cta"]),
        TAG_X=W - 24 - tag_w, TAG_W=tag_w, TAG_TX=W - 24 - tag_w / 2.0,
        DESC=desc, CHIPS=chips(p["stack"]),
        ACCENT=ACCENT, ACCENT_2=ACCENT_2, ACCENT_SOFT=ACCENT_SOFT, BG=BG, BORDER=BORDER,
        BORDER_SOFT=BORDER_SOFT, SURFACE=SURFACE, TEXT=TEXT, MUTED=MUTED, SUBTLE=SUBTLE,
        FONT=FONT, MONO=MONO,
        LABEL=escape("%s - %s" % (p["name"], " ".join(p["lines"]))))


TPL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"
     role="img" aria-label="{LABEL}">
  <title>{NAME}</title>
  <defs>
    <clipPath id="frame"><rect x="0" y="0" width="{W}" height="{H}" rx="12"/></clipPath>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{SURFACE}"/>
      <stop offset="1" stop-color="{BG}"/>
    </linearGradient>
    <radialGradient id="corner" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity=".14"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </radialGradient>
    <!-- accent hairline along the top edge, fading out to the right -->
    <linearGradient id="top" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0"   stop-color="{ACCENT}"/>
      <stop offset=".45" stop-color="{ACCENT_2}"/>
      <stop offset="1"   stop-color="{ACCENT_2}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <style>
    text  {{ font-family: {FONT}; }}
    .name {{ fill: {TEXT}; font-size: 19px; font-weight: 600; }}
    .desc {{ fill: {MUTED}; font-size: 12.5px; }}
    .chip {{ fill: {ACCENT_SOFT}; font-size: 11px; font-weight: 500; }}
    .tag  {{ font-family: {MONO}; fill: {ACCENT_SOFT}; font-size: 10px; letter-spacing: 1px; }}
    .url  {{ font-family: {MONO}; fill: {SUBTLE}; font-size: 10.5px; }}
    .cta  {{ fill: {ACCENT}; font-size: 12px; font-weight: 600; }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <ellipse cx="{W}" cy="0" rx="260" ry="170" fill="url(#corner)"/>
    <rect x="0" y="0" width="{W}" height="2" fill="url(#top)"/>

    <text x="26" y="52" class="name">{NAME}</text>

    <!-- tag in the top right corner -->
    <rect x="{TAG_X}" y="35" width="{TAG_W}" height="20" rx="10" fill="{ACCENT}" fill-opacity=".12"
          stroke="{ACCENT}" stroke-opacity=".35"/>
    <text x="{TAG_TX}" y="48.5" text-anchor="middle" class="tag">{TAG}</text>

    {DESC}

    <!-- tech chips fade in one by one -->
    {CHIPS}

    <!-- footer: where the card leads, and the call to action -->
    <rect x="26" y="190" width="{SEP_W}" height="1" fill="{BORDER_SOFT}"/>
    <text x="26" y="212" class="url">{URL}</text>
    <text x="{CTA_X}" y="212" text-anchor="end" class="cta">{CTA}</text>
    <path d="M{ARROW_X} 203.5 l4.5 4.5 l-4.5 4.5" fill="none" stroke="{ACCENT}" stroke-width="1.8"
          stroke-linecap="round" stroke-linejoin="round"/>

    <rect x=".5" y=".5" width="{W1}" height="{H1}" rx="11.5" fill="none" stroke="{BORDER}"/>
  </g>
</svg>
"""


def main():
    out_dir = sys.argv[1]
    for p in PROJECTS:
        svg = build(p)
        with open("%s/%s" % (out_dir, p["file"]), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print(p["file"])


if __name__ == "__main__":
    main()
