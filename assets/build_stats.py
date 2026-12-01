# -*- coding: utf-8 -*-
"""Builds assets/stats.svg: stats card in the profile style.

Usage:  GITHUB_TOKEN=... python build_stats.py <user> <output.svg>

Uses only the standard library so the workflow does not need to install
anything. Rows fade in and the bars fill once on load (fill="freeze");
nothing loops. Everything is visible by default, so the card still reads
fine where SMIL does not run. Colors come from theme.py, next to this file.

Streaks are computed from the full contribution calendar, one year at a
time since the account was created.
"""
import datetime
import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

from theme import (ACCENT, ACCENT_SOFT, BG, BORDER, BORDER_SOFT, FONT, MONO, MUTED, SURFACE,
                   TEXT, accent_gradient)

W, H = 900, 350
TOP_LANGS = 5
# languages that inflate the percentage without saying anything about the stack
EXCLUDE = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "Batchfile", "Shell", "PowerShell", "Dockerfile"}
# repos excluded from languages (Examenmodelado has a committed venv)
EXCLUDE_REPOS = {"Examenmodelado", "Angel17jc"}

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalRepositoriesWithContributedCommits
      contributionCalendar { totalContributions }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def graphql(query, variables, token):
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": "bearer " + token, "User-Agent": "build_stats"})
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit("GraphQL: %s" % data["errors"])
    return data["data"]["user"]


def fetch_days(login, token, since_year):
    """Returns {date: count} for every day since since_year.

    contributionsCollection covers at most one year, so each year goes in
    its own aliased field of a single query.
    """
    today = datetime.date.today()
    fields = []
    for year in range(since_year, today.year + 1):
        fields.append(
            'y%d: contributionsCollection(from: "%d-01-01T00:00:00Z", to: "%d-12-31T23:59:59Z") '
            '{ contributionCalendar { weeks { contributionDays { date contributionCount } } } }'
            % (year, year, year))
    query = "query($login: String!) { user(login: $login) { %s } }" % " ".join(fields)
    user = graphql(query, {"login": login}, token)
    days = {}
    for coll in user.values():
        for week in coll["contributionCalendar"]["weeks"]:
            for d in week["contributionDays"]:
                day = datetime.date.fromisoformat(d["date"])
                if day <= today:
                    days[day] = d["contributionCount"]
    return days


def streaks(days):
    """Current streak, longest streak and best single day.

    The current streak may still be alive if today has no contributions
    yet, so it is counted from yesterday in that case.
    """
    if not days:
        return 0, 0, 0
    last = max(days)
    day = last if days[last] else last - datetime.timedelta(days=1)
    current = 0
    while days.get(day, 0) > 0:
        current += 1
        day -= datetime.timedelta(days=1)

    longest = run = 0
    for day in sorted(days):
        run = run + 1 if days[day] else 0
        longest = max(longest, run)
    return current, longest, max(days.values())


def summarize(user, days):
    cc = user["contributionsCollection"]
    repos = user["repositories"]
    sizes = {}
    for repo in repos["nodes"]:
        if repo["name"] in EXCLUDE_REPOS:
            continue
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in EXCLUDE:
                sizes[name] = sizes.get(name, 0) + e["size"]
    total = sum(sizes.values()) or 1
    langs = sorted(sizes.items(), key=lambda kv: -kv[1])[:TOP_LANGS]
    return {
        "stats": [
            ("Contributions (last year)", cc["contributionCalendar"]["totalContributions"]),
            ("Commits", cc["totalCommitContributions"]),
            ("Pull requests", cc["totalPullRequestContributions"]),
            ("Public repos", repos["totalCount"]),
            ("Repos contributed to", cc["totalRepositoriesWithContributedCommits"]),
        ],
        "langs": [(n, s * 100.0 / total) for n, s in langs],
        "streaks": streaks(days),
    }


def stat_rows(stats):
    rows = []
    for i, (label, value) in enumerate(stats):
        y = 92 + i * 30
        start = 0.15 + i * 0.12
        dur = start + 0.5
        rows.append(
            '<g>\n'
            '      <animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1"'
            ' dur="{d:.2f}s" fill="freeze"/>\n'
            '      <animateTransform attributeName="transform" type="translate"'
            ' values="-12 0;-12 0;0 0" keyTimes="0;{k:.3f};1"\n'
            '                        dur="{d:.2f}s" fill="freeze" calcMode="spline"'
            ' keySplines="0 0 1 1;.2 .7 .3 1"/>\n'
            '      <circle cx="46" cy="{cy}" r="3" fill="url(#accent)"/>\n'
            '      <text x="60" y="{y}" class="lbl">{label}</text>\n'
            '      <text x="410" y="{y}" class="num" text-anchor="end">{value}</text>\n'
            '    </g>'.format(k=start / dur, d=dur, cy=y - 4.5, y=y,
                              label=escape(label), value="{:,}".format(value)))
    return "\n    ".join(rows)


def lang_rows(langs):
    bar_w = 370
    rows = []
    top = max((p for _, p in langs), default=1)
    for i, (name, pct) in enumerate(langs):
        y = 92 + i * 30
        w = max(4.0, bar_w * pct / top)      # the largest bar takes the full width
        start = 0.4 + i * 0.15
        dur = start + 1.1
        rows.append(
            '<text x="490" y="{y}" class="lbl">{name}</text>\n'
            '    <text x="860" y="{y}" class="pct" text-anchor="end">{pct:.1f}%</text>\n'
            '    <rect x="490" y="{by}" width="{bw}" height="6" rx="3" fill="{track}"/>\n'
            '    <rect x="490" y="{by}" width="{w:.1f}" height="6" rx="3" fill="url(#bar)">\n'
            '      <animate attributeName="width" values="0;0;{w:.1f}" keyTimes="0;{k:.3f};1"'
            ' dur="{d:.2f}s" fill="freeze"\n'
            '               calcMode="spline" keySplines="0 0 1 1;.2 .7 .3 1"/>\n'
            '    </rect>'.format(y=y, name=escape(name), pct=pct, by=y + 8, bw=bar_w, w=w,
                              k=start / dur, d=dur, track=BORDER_SOFT))
    return "\n    ".join(rows)


def streak_band(current, longest, best):
    """Bottom band: three big numbers, the current streak in the accent color."""
    cols = [
        (150, current, "CURRENT STREAK", "days" if current != 1 else "day"),
        (450, longest, "LONGEST STREAK", "days" if longest != 1 else "day"),
        (750, best, "MOST IN A DAY", "contributions"),
    ]
    out = []
    for i, (cx, value, label, unit) in enumerate(cols):
        cls = "big hl" if i == 0 else "big"
        start = 0.9 + i * 0.15
        dur = start + 0.6
        out.append(
            '<g>\n'
            '      <animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1"'
            ' dur="{d:.2f}s" fill="freeze"/>\n'
            '      <text x="{cx}" y="292" class="{cls}" text-anchor="middle">{v}</text>\n'
            '      <text x="{cx}" y="312" class="unit" text-anchor="middle">{unit}</text>\n'
            '      <text x="{cx}" y="332" class="cap" text-anchor="middle">{label}</text>\n'
            '    </g>'.format(k=start / dur, d=dur, cx=cx, v="{:,}".format(value),
                             unit=unit, label=label, cls=cls))
    return "\n    ".join(out)


TPL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"
     role="img" aria-label="GitHub stats">
  <title>GitHub stats</title>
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
    {BAR_GRAD}
    {DOT_GRAD}
    <linearGradient id="split" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0"  stop-color="{BORDER}" stop-opacity="0"/>
      <stop offset=".5" stop-color="{BORDER}" stop-opacity="1"/>
      <stop offset="1"  stop-color="{BORDER}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <style>
    text  {{ font-family: {FONT}; }}
    .h    {{ font-family: {MONO}; fill: {TEXT}; font-size: 13px; letter-spacing: 2px; }}
    .lbl  {{ fill: {MUTED}; font-size: 13px; }}
    .num  {{ fill: {TEXT}; font-size: 15px; font-weight: 600; }}
    .pct  {{ font-family: {MONO}; fill: {ACCENT_SOFT}; font-size: 12px; }}
    .big  {{ fill: {TEXT}; font-size: 30px; font-weight: 600; }}
    .hl   {{ fill: {ACCENT}; }}
    .unit {{ fill: {MUTED}; font-size: 11.5px; }}
    .cap  {{ font-family: {MONO}; fill: {MUTED}; font-size: 10.5px; letter-spacing: 1.6px; }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <ellipse cx="{W}" cy="0" rx="420" ry="240" fill="url(#corner)"/>

    <text x="40" y="48" class="h">ACTIVITY</text>
    <text x="490" y="48" class="h">TOP LANGUAGES</text>
    <rect x="40" y="60" width="370" height="1" fill="{BORDER_SOFT}"/>
    <rect x="490" y="60" width="370" height="1" fill="{BORDER_SOFT}"/>
    <rect x="40" y="59.5" width="40" height="2" rx="1" fill="url(#bar)"/>
    <rect x="490" y="59.5" width="40" height="2" rx="1" fill="url(#bar)"/>

    <!-- vertical divider -->
    <rect x="449.5" y="40" width="1" height="{SEP}" fill="{BORDER_SOFT}"/>

    {STATS}

    {LANGS}

    <!-- streaks: a faint line splits them from the columns above -->
    <rect x="40" y="244" width="820" height="1" fill="url(#split)"/>
    <rect x="299.5" y="262" width="1" height="72" fill="{BORDER_SOFT}"/>
    <rect x="599.5" y="262" width="1" height="72" fill="{BORDER_SOFT}"/>

    {STREAKS}

    <rect x=".5" y=".5" width="{W1}" height="{H1}" rx="15.5" fill="none" stroke="{BORDER}"/>
  </g>
</svg>
"""

def main():
    login, out = sys.argv[1], sys.argv[2]
    token = os.environ.get("GITHUB_TOKEN") or sys.exit("missing GITHUB_TOKEN")
    user = graphql(QUERY, {"login": login}, token)
    days = fetch_days(login, token, int(user["createdAt"][:4]))
    data = summarize(user, days)
    svg = TPL.format(W=W, H=H, W1=W - 1, H1=H - 1, SEP=170,
                     STATS=stat_rows(data["stats"]), LANGS=lang_rows(data["langs"]),
                     STREAKS=streak_band(*data["streaks"]),
                     ACCENT=ACCENT, ACCENT_SOFT=ACCENT_SOFT, BG=BG, BORDER=BORDER,
                     BORDER_SOFT=BORDER_SOFT, SURFACE=SURFACE, TEXT=TEXT, MUTED=MUTED,
                     FONT=FONT, MONO=MONO,
                     BAR_GRAD=accent_gradient("bar"), DOT_GRAD=accent_gradient("accent"))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("stats:", data["stats"])
    print("langs:", ["%s %.1f%%" % l for l in data["langs"]])
    print("streaks (current, longest, best day):", data["streaks"])


if __name__ == "__main__":
    main()
