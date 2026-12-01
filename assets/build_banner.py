# -*- coding: utf-8 -*-
"""Builds assets/banner.svg: the profile banner with the black clover emblem.

Usage:  python build_banner.py <clover.png> <output.svg>
        (the current banner: python build_banner.py CLOVER.png banner.svg)

The clover is embedded as a data URI because GitHub (camo) blocks external
references inside an SVG. It is cut out of CLOVER.png keeping its rough
edges and scratches. Motion is deliberately quiet: the emblem and its ring
turn slowly and the text fades in once (SMIL, which GitHub renders).
"""
import base64
import io
import sys
from xml.sax.saxutils import escape

from PIL import Image, ImageChops, ImageDraw

from theme import (ACCENT, ACCENT_2, ACCENT_SOFT, BG, BORDER, FONT, MONO, MUTED,
                   TEXT, accent_gradient, fade_in)

W, H = 1000, 320          # banner canvas
FACE_R = 104              # radius of the emblem disc
FACE_CX, FACE_CY = 208, 160
CLOVER_SIZE = 186         # side of the clover image, so its leaves reach the ring

TEXT_X = 452
KICKER = "SOFTWARE ENGINEERING · ULEAM"
TITLE = "Software Developer"
SUBTITLE = "Frontend · Backend · Full Stack · Cloud · DevOps"
PILLS = ["TypeScript", "React", "NestJS", "PostgreSQL", "Docker"]
PILL_CHAR_W = 6.6         # average width of a 12.5px sans-serif character
PILL_PAD = 12
PILL_GAP = 8


def _b64(img, fmt="PNG", **kw):
    buf = io.BytesIO()
    img.save(buf, fmt, **kw)
    return "data:image/%s;base64,%s" % (fmt.lower(), base64.b64encode(buf.getvalue()).decode())


def build_clover(path):
    """Cuts the black clover out of its light background.

    Dark pixels are the ink. Light pixels enclosed by ink are the scratches,
    so they stay; light pixels reachable from the border are background and
    become transparent. Grey anti-aliased pixels on the edge get partial alpha.
    """
    src = Image.open(path).convert("L")
    l, t, r, b = src.point(lambda v: 255 if v < 128 else 0).getbbox()
    pad = 6
    g = src.crop((max(0, l - pad), max(0, t - pad),
                  min(src.width, r + pad), min(src.height, b + pad)))

    ink = g.point(lambda v: 255 if v < 128 else 0)
    ImageDraw.floodfill(ink, (0, 0), 128)                 # background seen from outside
    silhouette = ink.point(lambda v: 0 if v == 128 else 255)
    edge = g.point(lambda v: max(0, min(255, int((215 - v) * 255 / 150))))
    alpha = ImageChops.lighter(silhouette, edge)

    im = Image.merge("RGBA", (g, g, g, alpha))
    side = max(im.size)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    return _b64(square, "PNG", optimize=True)


def pills():
    """Tech pills under the subtitle, fading in one after another."""
    out, x = [], TEXT_X
    for i, name in enumerate(PILLS):
        w = round(len(name) * PILL_CHAR_W + PILL_PAD * 2)
        out.append(
            '<g opacity="1">%s\n'
            '      <rect x="%d" y="222" width="%d" height="28" rx="14" fill="%s" fill-opacity=".10"'
            ' stroke="%s" stroke-opacity=".35"/>\n'
            '      <text x="%.1f" y="240.5" text-anchor="middle" class="pill">%s</text>\n'
            '    </g>' % (fade_in(0.7 + i * 0.08), x, w, ACCENT, ACCENT, x + w / 2.0, escape(name)))
        x += w + PILL_GAP
    return "\n    ".join(out)


SVG = u"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"
     aria-label="Angel Conforme - {TITLE}. {SUBTITLE}">
  <title>Angel Conforme - {TITLE}</title>
  <defs>
    <clipPath id="frame"><rect x="0" y="0" width="{W}" height="{H}" rx="16"/></clipPath>

    <!-- dot grid, strongest around the emblem and fading towards the text -->
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1.1" fill="#ffffff" fill-opacity=".09"/>
    </pattern>
    <radialGradient id="dotsFade" cx="{FCX}" cy="{FCY}" r="560" gradientUnits="userSpaceOnUse">
      <stop offset="0"  stop-color="#fff" stop-opacity="1"/>
      <stop offset="1"  stop-color="#fff" stop-opacity="0"/>
    </radialGradient>
    <mask id="dotsMask"><rect width="{W}" height="{H}" fill="url(#dotsFade)"/></mask>

    <radialGradient id="glowA" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity=".28"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowB" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{ACCENT_2}" stop-opacity=".16"/>
      <stop offset="1" stop-color="{ACCENT_2}" stop-opacity="0"/>
    </radialGradient>

    <!-- disc behind the clover -->
    <radialGradient id="disc">
      <stop offset="0" stop-color="#1b2740"/>
      <stop offset="1" stop-color="{BG}"/>
    </radialGradient>

    {ACCENT_GRAD}

    <!-- the clover image -->
    <image id="clover" xlink:href="{CLOVER}" x="{CO}" y="{CO}" width="{CS}" height="{CS}"/>

    <!-- pale sticker-like outline plus a soft blue glow around the clover -->
    <filter id="rim" x="-20%" y="-20%" width="140%" height="140%">
      <feMorphology in="SourceAlpha" operator="dilate" radius="2" result="d1"/>
      <feFlood flood-color="{TEXT}"/><feComposite in2="d1" operator="in" result="edge"/>
      <feMorphology in="SourceAlpha" operator="dilate" radius="3" result="d2"/>
      <feFlood flood-color="{ACCENT}" flood-opacity=".7"/><feComposite in2="d2" operator="in" result="tint"/>
      <feGaussianBlur in="tint" stdDeviation="6" result="glow"/>
      <feMerge><feMergeNode in="glow"/><feMergeNode in="edge"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="soft" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="14"/>
    </filter>
  </defs>

  <style>
    text    {{ font-family: {FONT}; }}
    .kicker {{ font-family: {MONO}; fill: {ACCENT}; font-size: 13px; letter-spacing: 2.5px; }}
    .title  {{ fill: {TEXT}; font-size: 40px; font-weight: 600; letter-spacing: -.3px; }}
    .sub    {{ fill: {MUTED}; font-size: 15.5px; }}
    .pill   {{ fill: {ACCENT_SOFT}; font-size: 12.5px; font-weight: 500; }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#dotsMask)"/>

    <!-- soft color behind the emblem and in the top right corner -->
    <ellipse cx="{FCX}" cy="{FCY}" rx="300" ry="240" fill="url(#glowA)"/>
    <ellipse cx="{W}" cy="0" rx="420" ry="260" fill="url(#glowB)"/>

    <!-- emblem: disc, black clover turning slowly, thin rings -->
    <circle cx="{FCX}" cy="{FCY}" r="{FRG}" fill="{ACCENT}" opacity=".16" filter="url(#soft)"/>
    <circle cx="{FCX}" cy="{FCY}" r="{FR}" fill="url(#disc)"/>
    <g transform="translate({FCX} {FCY})" filter="url(#rim)">
      <g>
        <animateTransform attributeName="transform" type="rotate"
                          from="0" to="360" dur="90s" repeatCount="indefinite"/>
        <use xlink:href="#clover"/>
      </g>
    </g>
    <circle cx="{FCX}" cy="{FCY}" r="{FR}" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
    <circle cx="{FCX}" cy="{FCY}" r="{FRR}" fill="none" stroke="url(#accent)"
            stroke-width="1.5" stroke-dasharray="3 9" stroke-linecap="round" opacity=".75">
      <animateTransform attributeName="transform" type="rotate"
                        from="0 {FCX} {FCY}" to="360 {FCX} {FCY}"
                        dur="120s" repeatCount="indefinite"/>
    </circle>

    <!-- text block fades in once -->
    <g>
      {TEXT_IN}
      <text x="{TX}" y="96" class="kicker">{KICKER}</text>
      <text x="{TX}" y="146" class="title">{TITLE}</text>
      <rect x="{TX}" y="163" width="56" height="3" rx="1.5" fill="url(#accent)"/>
      <text x="{TX}" y="196" class="sub">{SUBTITLE}</text>
    </g>

    {PILLS}

    <rect x=".5" y=".5" width="{W1}" height="{H1}" rx="15.5" fill="none" stroke="{BORDER}"/>
  </g>
</svg>
"""


def main():
    clover_path, out_path = sys.argv[1], sys.argv[2]
    svg = SVG.format(
        W=W, H=H, W1=W - 1, H1=H - 1,
        CLOVER=build_clover(clover_path),
        CS=CLOVER_SIZE, CO=-CLOVER_SIZE / 2.0,
        FCX=FACE_CX, FCY=FACE_CY, FR=FACE_R, FRG=FACE_R + 24, FRR=FACE_R + 12,
        TX=TEXT_X, KICKER=escape(KICKER), TITLE=escape(TITLE), SUBTITLE=escape(SUBTITLE),
        TEXT_IN=fade_in(0.15, 0.6, rise=6), PILLS=pills(),
        ACCENT=ACCENT, ACCENT_2=ACCENT_2, ACCENT_SOFT=ACCENT_SOFT, BG=BG, BORDER=BORDER,
        TEXT=TEXT, MUTED=MUTED, FONT=FONT, MONO=MONO,
        ACCENT_GRAD=accent_gradient("accent", x1="0", y1="0", x2="1", y2="1"),
    )
    with io.open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(svg)
    print("written %s  (%.0f KB)" % (out_path, len(svg.encode("utf-8")) / 1024.0))


if __name__ == "__main__":
    main()
