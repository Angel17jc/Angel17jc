# -*- coding: utf-8 -*-
"""Shared palette and fonts for every generated profile asset.

Change a color here and rebuild the assets to restyle the whole profile.
The dark surfaces match GitHub's dark theme so the cards blend into the
page. Pieces that sit directly on the page (name, titles, divider,
buttons, typing line) also get a light variant through
prefers-color-scheme.

Standard library only: the stats workflow imports it on a bare runner.
"""

# Surfaces (GitHub dark)
BG = "#0d1117"            # page background
SURFACE = "#161b22"       # cards and rows
SURFACE_2 = "#1c2128"     # slightly raised surface
BORDER = "#30363d"        # card borders
BORDER_SOFT = "#21262d"   # inner separators and bar tracks

# Text on dark surfaces
TEXT = "#e6edf3"
MUTED = "#8b949e"
SUBTLE = "#6e7681"

# Accent: blue fading into indigo
ACCENT = "#4f8ff7"
ACCENT_2 = "#7c6cf2"
ACCENT_SOFT = "#a5c8ff"   # accent text on dark chips

# Light theme (only for the pieces that sit on the page)
L_TEXT = "#1f2328"
L_MUTED = "#59636e"
L_ACCENT = "#2f6fe0"
L_SURFACE = "#f6f8fa"
L_BORDER = "#d1d9e0"

# GitHub's own font stacks
FONT = ("-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', "
        "Helvetica, Arial, sans-serif")
MONO = ("ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, "
        "'Liberation Mono', monospace")


def accent_gradient(gid, x1="0", y1="0", x2="1", y2="0"):
    """<linearGradient> from ACCENT to ACCENT_2, ready to drop into <defs>."""
    return ('<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s">'
            '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/>'
            '</linearGradient>' % (gid, x1, y1, x2, y2, ACCENT, ACCENT_2))


def fade_in(delay, length=0.5, rise=0):
    """One-shot entrance: opacity (and an optional rise in px) after `delay` s.

    The element stays visible by default, so it still shows up where SMIL
    does not run; the animation only adds the entrance.
    """
    dur = delay + length
    k = delay / dur
    out = ('<animate attributeName="opacity" values="0;0;1" keyTimes="0;%.3f;1"'
           ' dur="%.2fs" fill="freeze"/>' % (k, dur))
    if rise:
        out += ('<animateTransform attributeName="transform" type="translate"'
                ' values="0 %d;0 %d;0 0" keyTimes="0;%.3f;1" dur="%.2fs" fill="freeze"'
                ' calcMode="spline" keySplines="0 0 1 1;.2 .7 .3 1"/>' % (rise, rise, k, dur))
    return out
