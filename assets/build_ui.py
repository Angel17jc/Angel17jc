# -*- coding: utf-8 -*-
"""Builds the small pieces that sit directly on the README page.

Usage:  python build_ui.py <output_dir>

Writes name.svg, the section titles (title-*.svg), divider.svg and the
contact buttons (btn-*.svg). They sit on GitHub's own background, so each
one switches to a light variant through prefers-color-scheme. Colors come
from theme.py.
"""
import sys
from xml.sax.saxutils import escape

from theme import (BORDER, FONT, L_BORDER, L_MUTED, L_SURFACE, L_TEXT, MUTED, SURFACE, TEXT,
                   accent_gradient, fade_in)

TITLES = [
    ("title-about-me.svg", "About me"),
    ("title-projects.svg", "Featured projects"),
    ("title-tech-stack.svg", "Tech stack"),
    ("title-contact.svg", "Contact"),
]

# Shared color classes: .fg text, .mu muted, .ln lines, .sf surfaces, .rs gradient stops
STYLE = """  <style>
    text {{ font-family: {FONT}; }}
    .fg {{ fill: {TEXT}; }}
    .mu {{ fill: {MUTED}; }}
    .mus {{ stroke: {MUTED}; }}
    .ln {{ stroke: {BORDER}; }}
    .sf {{ fill: {SURFACE}; }}
    .rs {{ stop-color: {BORDER}; }}
    @media (prefers-color-scheme: light) {{
      .fg {{ fill: {L_TEXT}; }}
      .mu {{ fill: {L_MUTED}; }}
      .mus {{ stroke: {L_MUTED}; }}
      .ln {{ stroke: {L_BORDER}; }}
      .sf {{ fill: {L_SURFACE}; }}
      .rs {{ stop-color: {L_BORDER}; }}
    }}
  </style>""".format(FONT=FONT, TEXT=TEXT, MUTED=MUTED, BORDER=BORDER, SURFACE=SURFACE,
                     L_TEXT=L_TEXT, L_MUTED=L_MUTED, L_BORDER=L_BORDER, L_SURFACE=L_SURFACE)


def svg(w, h, label, body, defs=""):
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"
     role="img" aria-label="{label}">
  <title>{label}</title>
  <defs>
    {accent}
    {defs}
  </defs>
{style}

{body}
</svg>
""".format(w=w, h=h, label=escape(label), accent=accent_gradient("accent"), defs=defs,
           style=STYLE, body=body)


def name():
    body = """  <g>
    {anim}
    <text x="310" y="62" text-anchor="middle" class="fg" font-size="46" font-weight="700"
          letter-spacing="-.5">Angel Conforme</text>
    <rect x="278" y="82" width="64" height="3" rx="1.5" fill="url(#accent)"/>
  </g>""".format(anim=fade_in(0.05, 0.6, rise=6))
    return svg(620, 104, "Angel Conforme", body)


def title(text):
    # rule under the title, fading out to the right
    defs = ('<linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" class="rs"/><stop offset="1" class="rs" stop-opacity="0"/>'
            '</linearGradient>')
    body = """  <rect x="2" y="15" width="4" height="30" rx="2" fill="url(#accent)"/>
  <text x="20" y="40" class="fg" font-size="26" font-weight="600">{text}</text>
  <rect x="20" y="54" width="540" height="1" fill="url(#rule)"/>""".format(text=escape(text))
    return svg(560, 60, text, body, defs)


def divider():
    # two lines fading out towards the edges, with a small accent diamond between them
    defs = ('<linearGradient id="fadeL" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" class="rs" stop-opacity="0"/><stop offset="1" class="rs"/>'
            '</linearGradient>\n    '
            '<linearGradient id="fadeR" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" class="rs"/><stop offset="1" class="rs" stop-opacity="0"/>'
            '</linearGradient>')
    body = """  <rect x="0" y="13.5" width="484" height="1" fill="url(#fadeL)"/>
  <rect x="516" y="13.5" width="484" height="1" fill="url(#fadeR)"/>
  <rect x="495.5" y="9.5" width="9" height="9" rx="1.5" fill="url(#accent)"
        transform="rotate(45 500 14)"/>"""
    return svg(1000, 28, "divider", body, defs)


def button(label, icon):
    body = """  <rect x="1" y="1" width="218" height="50" rx="10" class="sf ln" stroke-width="1"/>
  <g transform="translate(22 13)">
    {icon}
  </g>
  <text x="66" y="31.5" class="fg" font-size="15" font-weight="600">{label}</text>
  <path d="M190 20 l6 6 l-6 6" fill="none" class="mus" stroke-width="2"
        stroke-linecap="round" stroke-linejoin="round"/>""".format(label=escape(label), icon=icon)
    return svg(220, 52, label, body)


EMAIL_ICON = """<rect x="0" y="3" width="28" height="20" rx="3.5" fill="none" stroke="url(#accent)" stroke-width="2"/>
    <path d="M2 6 L14 15 L26 6" fill="none" stroke="url(#accent)" stroke-width="2"
          stroke-linecap="round" stroke-linejoin="round"/>"""

LINKEDIN_ICON = """<rect x="1" y="0" width="26" height="26" rx="5" fill="url(#accent)"/>
    <text x="14" y="19" text-anchor="middle" font-size="15" font-weight="700" fill="#ffffff">in</text>"""


def main():
    out = sys.argv[1]
    files = [("name.svg", name()), ("divider.svg", divider()),
             ("btn-email.svg", button("Email", EMAIL_ICON)),
             ("btn-linkedin.svg", button("LinkedIn", LINKEDIN_ICON))]
    files += [(f, title(t)) for f, t in TITLES]
    for fname, content in files:
        with open("%s/%s" % (out, fname), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(fname)


if __name__ == "__main__":
    main()
