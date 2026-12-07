"""Draw the GitHub contribution calendar as a sky at daybreak.

    python assets/activity.py --out dist                 # needs GITHUB_TOKEN
    python assets/activity.py --out dist --data cal.json # from a saved response

Each day of the past year is a star, in the calendar's own grid: a week per
column, Sunday at the top. Busier days are brighter. On the horizon, the
weekly totals stand as a ridge against the first light, one peak per column
above it. CI runs this hourly and publishes the result to the output branch.
"""
import argparse
import datetime as dt
import json
import os
import urllib.request
import zlib
from pathlib import Path

import numpy as np

from sky import (FIRST, HALOS, STAR, STAR2, STOPS, TYPE, caps, document, phase, grain, ground, num, rgba, route, sky_at, sky_gradient, star)

QUERY = ('query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{'
         'weeks{contributionDays{date contributionCount contributionLevel}}}}}}')
LEVELS = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2, 'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
RADIUS = [.85, 1.0, 1.4, 1.85, 2.35]
BRIGHT = [.36, .58, .8, .94, 1.0]
STOP = 7                  # the route bar: activity is the eighth stop of nine


def fetch(login, token):
    body = json.dumps({'query': QUERY, 'variables': {'login': login}}).encode()
    req = urllib.request.Request('https://api.github.com/graphql', body,
                                 {'Authorization': f'bearer {token}', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = json.load(response)
    if 'errors' in data:
        raise SystemExit(f'GitHub API error: {data["errors"]}')
    return data


def weeks_of(data):
    return data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']


def ridge(xs, ys, base, w):
    """A smooth silhouette through the weekly peaks, closed along the horizon."""
    pts = [(0, base), (xs[0] - (xs[1] - xs[0]), base)] + list(zip(xs, ys)) + [(xs[-1] + (xs[1] - xs[0]), base), (w, base)]
    d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    for i in range(1, len(pts)):                       # Catmull-Rom as cubic Beziers, clamped so it never dips below ground
        p0, p1, p2, p3 = pts[max(i - 2, 0)], pts[i - 1], pts[i], pts[min(i + 1, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(base, p1[1] + (p2[1] - p0[1]) / 6))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(base, p2[1] - (p3[1] - p1[1]) / 6))
        d += f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d


def draw(weeks, mobile=False):
    weeks = weeks[-26:] if mobile else weeks
    W, H, vy, mx, top = (600, 440, 312, 34, 64) if mobile else (960, 372, 276, 62, 66)
    HOUR = 3.45
    sky = sky_at(HOUR)
    nw = len(weeks)
    px = (W - 2 * mx) / nw
    py = min(px, 17.5)

    # One star per day. A small fixed scatter, seeded by the date, keeps the grid from looking ruled.
    field, tw = [[] for _ in RADIUS], ''
    last = weeks[-1]['contributionDays'][-1]['date']
    for c, week in enumerate(weeks):
        for day in week['contributionDays']:
            r = dt.date.fromisoformat(day['date']).isoweekday() % 7
            seed = zlib.crc32(day['date'].encode())
            x = mx + (c + .5) * px + ((seed & 255) / 255 - .5) * px * .2
            y = top + r * py + ((seed >> 8 & 255) / 255 - .5) * py * .2
            level = LEVELS[day['contributionLevel']]
            if day['date'] == last and level:
                tw += star(x, y, RADIUS[level] + .3, warm=True, halo=6, attrs=' class="now"')
            elif level >= 3:
                dur = 6 + (seed >> 16 & 255) / 255 * 5
                tw += star(x, y, RADIUS[level], halo=4.6 if level == 4 else 3.6,
                           attrs=f' style="animation:tw {dur:.1f}s ease-in-out {-(seed >> 4 & 255) / 255 * dur:.1f}s infinite"')
            else:
                field[level].append(f'M{x:.1f} {y:.1f}h.01')
    stars = ''.join(f'<path d="{"".join(d)}" stroke-width="{num(RADIUS[lv] * 2)}" opacity="{num(BRIGHT[lv])}"/>'
                    for lv, d in enumerate(field) if d)
    stars = f'<g fill="none" stroke="{STAR}" stroke-linecap="round">{stars}</g>' + tw

    # Weekly totals as the ridge on the horizon, a peak under each column of days.
    totals = np.array([sum(d['contributionCount'] for d in w['contributionDays']) for w in weeks], float)
    xs = mx + (np.arange(nw) + .5) * px
    peak = 46 if not mobile else 42
    ys = vy - 3 - np.sqrt(totals / max(totals.max(), 1)) * peak
    crest = ridge(xs, ys, vy, W)

    months, prev = '', None
    for c, week in enumerate(weeks):
        first = dt.date.fromisoformat(week['contributionDays'][0]['date'])
        if first.month != prev and c < nw - 2:
            if prev is not None or first.day <= 7:
                months += TYPE(f'{first:%b}', mx + c * px + 2, top + 6 * py + (30 if mobile else 25), 16 if mobile else 12.5, 400, STAR2, attrs=' opacity=".8"')
            prev = first.month

    total = int(totals.sum())
    active = sum(1 for w in weeks for d in w['contributionDays'] if d['contributionCount'])
    end = dt.date.fromisoformat(last)
    span = 'past 26 weeks' if mobile else 'past year'
    if mobile:
        text = (TYPE(f'{total:,} contributions in the {span}', mx, H - 58, 21, 400, STAR)
                + TYPE(f'{active} active days, as of {end:%b} {end.day}', mx, H - 28, 19, 400, STAR2))
    else:
        text = (TYPE(f'{total:,} contributions in the {span}', mx, H - 26, 17, 400, STAR)
                + TYPE(f'{active} active days, as of {end:%b} {end.day}', W - mx, H - 26, 15, 400, STAR2, anchor='end'))

    g_css, dots = ground(W, vy, H - vy, sky, K=150 if not mobile else 132)
    css = (g_css + '@keyframes tw{0%,100%{opacity:.68}50%{opacity:1}}'
           + '.now{animation:now 4.2s ease-in-out infinite}@keyframes now{0%,100%{opacity:.45}50%{opacity:1}}')
    defs = (sky_gradient('s', sky) + grain() + HALOS
            + f'<linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky["g1"]}"/>'
              f'<stop offset="1" stop-color="{sky["g2"]}"/></linearGradient>'
            + f'<linearGradient id="rg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#201F38"/>'
              f'<stop offset="1" stop-color="{sky["g1"]}"/></linearGradient>'
            + f'<radialGradient id="sun"><stop offset="0" stop-color="{FIRST}" stop-opacity=".5"/>'
              f'<stop offset="1" stop-color="{FIRST}" stop-opacity="0"/></radialGradient>'
            + f'<clipPath id="sk"><rect width="{W}" height="{vy}"/></clipPath>'
            + f'<linearGradient id="veil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky["g2"]}" stop-opacity="0"/>'
              f'<stop offset="1" stop-color="{sky["g2"]}" stop-opacity=".9"/></linearGradient>')
    body = (f'<rect width="{W}" height="{vy}" fill="url(#s)"/>'
            f'<ellipse cx="{W * .5:.0f}" cy="{vy}" rx="{W * .52:.0f}" ry="64" fill="url(#sun)" clip-path="url(#sk)"/>'
            + stars + months
            + f'<rect y="{vy}" width="{W}" height="{H - vy}" fill="url(#gd)"/>' + dots
            + f'<rect y="{vy - .5}" width="{W}" height="1" fill="{rgba(sky["line"])}"/>'
            + f'<path d="{crest}Z" fill="url(#rg)"/><path d="{crest}" fill="none" stroke="{FIRST}" stroke-opacity=".55" stroke-width="1"/>'
            + f'<rect y="{H - (96 if mobile else 64)}" width="{W}" height="{96 if mobile else 64}" fill="url(#veil)"/>'
            + f'<rect width="{W}" height="{H}" fill="url(#gr)"/>'
            + route(W / 2, 30, STOPS, STOP, sky, gap=24 if mobile else 30)
            + (caps('Activity', 30, 37, 19) + caps(phase(STOP), W - 30, 37, 19, anchor='end') if mobile
               else caps('Activity', 34, 34.5, 12.5) + caps(phase(STOP), W - 34, 34.5, 12.5, anchor='end')) + text)
    desc = (f'{total:,} GitHub contributions over the {span}, on {active} active days. Each day is a star in the '
            'calendar grid, brighter on busier days. Weekly totals stand as a ridge on the horizon, against the first light.')
    return document(W, H, 'Activity', desc, css, defs, body)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--out', default='dist')
    ap.add_argument('--data', help='saved GraphQL response to draw instead of fetching')
    ap.add_argument('--login', default=os.environ.get('GITHUB_USER', 'AshtonLong'))
    args = ap.parse_args()
    if args.data:
        data = json.loads(Path(args.data).read_text(encoding='utf-8'))
    else:
        token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
        if not token:
            raise SystemExit('Set GITHUB_TOKEN, or pass --data with a saved calendar response.')
        data = fetch(args.login, token)
    weeks = weeks_of(data)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, mobile in [('activity.svg', False), ('activity-mobile.svg', True)]:
        svg = draw(weeks, mobile)
        (out / name).write_text(svg, encoding='utf-8')
        print(f'{out / name}: {len(svg.encode()) / 1024:.0f} KB')


if __name__ == '__main__':
    main()
