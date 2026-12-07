"""Generate the night-flight profile graphics: python assets/generate.py

Writes the hero, the five project constellations, the toolkit star chart and
the closing morning panel, each with a phone layout. The activity sky is drawn
by activity.py in CI.
"""
from pathlib import Path

import numpy as np

from sky import (FIRST, HALOS, INK, INK2, STAR, STAR2, STOPS, TYPE, Anim, arrow, caps, document, grain, ground, mix, num,
                 path_length, phase, polyline, pulse, rgba, route, sky_at, sky_gradient, sky_slice, star, starfield)

HERE = Path(__file__).resolve().parent


def write(name, svg):
    path = HERE / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(svg, encoding='utf-8')
    print(f'{name}: {len(svg.encode()) / 1024:.0f} KB')


def lines(text, x, y, size, lead, **kw):
    return ''.join(TYPE(line, x, y + i * lead, size, **kw) for i, line in enumerate(text))


def chapter(W, left, right='', mobile=False, fill=STAR2):
    """The labels either side of the route bar: the chapter, and where it sits."""
    size, y, pad = (19, 37, 30) if mobile else (12.5, 34.5, 34)
    out = caps(left, pad, y, size, fill) if left else ''
    return out + (caps(right, W - pad, y, size, fill, anchor='end') if right else '')


def link(text, x, y, size, color, anchor='start', kind='e', opacity=1.0, rule=.35):
    """Link text with a hairline under it and a drawn arrow: tells the reader the panel is a door."""
    w = TYPE.width(text, size, 400, .01)
    gap, a = size * .5, size * .72
    x0 = x - {'start': 0, 'middle': .5, 'end': 1}[anchor] * (w + gap + a)
    lift = size * .33 if kind == 'e' else 0
    return (f'<g opacity="{num(opacity)}">' + TYPE(text, x0, y, size, 400, color, track=.01)
            + f'<path d="M{x0:.1f} {y + size * .42:.1f}h{w:.1f}" stroke="{color}" stroke-opacity="{num(rule)}" stroke-width="1"/>'
            + arrow(x0 + w + gap, y - lift, a, color, kind, width=1.15) + '</g>')


# ================================================================ hero
# Night, at the start of the flight. The ground of capture points drifts
# toward the viewer, the way the portfolio's does when you scroll.

def hero(mobile=False):
    W, H, vy = (600, 560, 346) if mobile else (960, 500, 284)
    sky = sky_at(0)
    rng = np.random.default_rng(1427)
    cx = W / 2

    if mobile:
        name = TYPE('Ashton Long', cx, 166, 84, 300, anchor='middle', track=-.025)
        about = lines(['Full-stack developer.', 'Computer science, University of Guelph.'], cx, 220, 23, 33, fill=STAR2, anchor='middle')
        quiet = [(60, 90, 540, 320)]
        top = link('Portfolio', W - 30, 37, 19, STAR2, anchor='end', kind='ne')
    else:
        name = TYPE('Ashton Long', cx, 158, 94, 300, anchor='middle', track=-.025)
        about = TYPE('Full-stack developer. Computer science at the University of Guelph.', cx, 212, 19, 400, STAR2, anchor='middle')
        quiet = [(220, 80, 740, 262)]
        top = link('Portfolio', W - 34, 34.5, 13, STAR2, anchor='end', kind='ne')

    star_css, stars = starfield(rng, W, vy, 1500, sky, keep_out=quiet)
    g_css, dots = ground(W, vy, H - vy, sky, K=150 if not mobile else 132)

    label, fs = 'Open to co-op', 20 if mobile else 15.5
    lw = TYPE.width(label, fs, 400, .01)
    sy = H - (36 if mobile else 32)
    py = sy - fs * 2.6                                 # the lit point sits on the ground's centre line, the label under it
    status = (f'<circle class="br" cx="{cx}" cy="{py:.1f}" r="{fs * 1.3:.1f}" fill="url(#hw)"/>'
              f'<circle cx="{cx}" cy="{py:.1f}" r="{fs * .24:.1f}" fill="{FIRST}"/>'
              + TYPE(label, cx, sy, fs, 400, STAR, anchor='middle', track=.01))

    # Takeoff: approach lights run down the centre line from the horizon to the
    # lit point, timed to land as it brightens. At rest they hold, dim.
    K = 132 if mobile else 150
    A = Anim(8.4, 'h')
    rabbit = ''
    for i, z in enumerate([9, 6.2, 4.4, 3.2, 2.4, 1.85, 1.45]):
        y, t = vy + K / z, 5.25 + i * .13
        r = 3.2 / np.sqrt(z)
        rabbit += (f'<g opacity=".3" style="{A(A.fade([(t - .05, .3), (t + .06, 1), (t + .55, .3)], .3), "ease-out")}">'
                   f'<circle cx="{cx}" cy="{y:.1f}" r="{r * 4.5:.1f}" fill="url(#hw)"/><circle cx="{cx}" cy="{y:.1f}" r="{r:.2f}" fill="{FIRST}"/></g>')

    # A satellite: one steady light crossing the sky, slowly, now and then.
    sat = (f'<g class="motion sat" opacity="0"><circle r="5" fill="url(#h)" opacity=".7"/><circle r="1.25" fill="{STAR}"/></g>')
    sat_css = (f'.sat{{animation:sat 48s linear 3s infinite}}'
               f'@keyframes sat{{0%{{transform:translate(-12px,{vy * .40:.0f}px);opacity:0}}4%{{opacity:.95}}'
               f'72%{{opacity:.95}}76%{{transform:translate({W + 12}px,{vy * .12:.0f}px);opacity:0}}100%{{transform:translate({W + 12}px,{vy * .12:.0f}px);opacity:0}}}}')

    css = (star_css + g_css + sat_css + A.css()
           + '@keyframes in{from{opacity:0}to{opacity:1}}@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}'
           + '.i1{animation:rise 2.4s cubic-bezier(.2,.7,.2,1) both}.i2{animation:in 1.8s ease-out .7s both}.i3{animation:in 1.8s ease-out 1.3s both}'
           + '.br{animation:br 4.2s ease-in-out infinite}@keyframes br{0%,100%{opacity:.25}50%{opacity:1}}')
    defs = (sky_gradient('s', sky) + grain() + HALOS
            + f'<radialGradient id="far"><stop offset="0" stop-color="{sky["b"]}" stop-opacity=".8"/>'
              f'<stop offset="1" stop-color="{sky["b"]}" stop-opacity="0"/></radialGradient>'
            + f'<linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky["g1"]}"/>'
              f'<stop offset="1" stop-color="{sky["g2"]}"/></linearGradient>'
            + f'<radialGradient id="veil" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{sky["g2"]}" stop-opacity=".85"/>'
              f'<stop offset="1" stop-color="{sky["g2"]}" stop-opacity="0"/></radialGradient>')
    defs += f'<clipPath id="sk"><rect width="{W}" height="{vy}"/></clipPath>'
    body = (f'<rect width="{W}" height="{vy}" fill="url(#s)"/>'
            f'<rect y="{vy}" width="{W}" height="{H - vy}" fill="url(#gd)"/>'
            + f'<ellipse cx="{cx}" cy="{vy}" rx="{W * .5:.0f}" ry="130" fill="url(#far)" clip-path="url(#sk)"/>'
            + stars + sat + dots + rabbit
            + f'<rect y="{vy - .5}" width="{W}" height="1" fill="{rgba(sky["line"])}"/>'
            + f'<ellipse cx="{cx}" cy="{sy - 14}" rx="{lw * 1.1:.0f}" ry="{fs * 2.6:.0f}" fill="url(#veil)"/>'
            + f'<rect width="{W}" height="{H}" fill="url(#gr)"/>'
            + route(cx, 30, STOPS, 0, sky, gap=24 if mobile else 30) + top + chapter(W, phase(0), '', mobile)
            + f'<g class="i1">{name}</g><g class="i2">{about}</g><g class="i3">{status}</g>')
    desc = ('Ashton Long, full-stack developer. Computer science at the University of Guelph. Open to co-op. A night sky over a ground of capture points '
            'that drift slowly toward the viewer.')
    return document(W, H, 'Ashton Long', desc, css, defs, body)


# ================================================================ figures
# The portfolio's project drawings, plus Drawfish, set in the sky as constellations:
# fine star-white lines, stars at the points that matter. Each is drawn in a
# 400 x 280 box and stays put; one small thing moves through it, and whatever
# is live is drawn in first light.

FIG_CSS = (f'.l{{fill:none;stroke:{STAR};stroke-width:1.15;stroke-linecap:round;stroke-linejoin:round}}'
           f'.s{{stroke-opacity:.4}}.w{{stroke:{FIRST}}}')


def dots(points, width, opacity=1.0, color=STAR):
    d = ''.join(f'M{x:.1f} {y:.1f}h.01' for x, y in points)
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{num(width)}" stroke-linecap="round" opacity="{num(opacity)}"/>'


def inside(poly, x, y):
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) / (y1 - y0) * (x1 - x0):
            hit = not hit
    return hit


def edge_distance(poly, x, y):
    best = 1e9
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        u = np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        best = min(best, np.hypot(x - x0 - u * (x1 - x0), y - y0 - u * (y1 - y0)))
    return best


def fig_scanair():
    """A survey area with its serpentine route. A light flies the route and
    the capture points come on behind it; then the site blooms out of
    Gaussian splats, and the sky clears for the next flight."""
    L, FLY0, FLY1, CLEAR0, CLEAR1 = 30, 1.5, 17.5, 26.6, 29.0
    A = Anim(L, 'a')
    poly = [(70, 64), (262, 34), (356, 118), (318, 236), (118, 252), (44, 168)]
    way = np.array([(73.8, 104.8), (254.7, 46), (275.4, 64.5), (66.9, 132.3), (60, 159.8), (296.1, 83.1), (316.9, 101.6),
                    (74.4, 180.3), (91.7, 199.9), (337.6, 120.1), (333.1, 146.7), (109, 219.6), (126.3, 239.2), (324, 174.9)])
    seg = np.hypot(*np.diff(way, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    when = lambda dist: FLY0 + dist / cum[-1] * (FLY1 - FLY0)
    way_d = polyline(way)

    # Capture points sit at even spacing along each pass, never on the turns.
    caps = []
    for k in range(0, len(way) - 1, 2):
        n = max(1, round(seg[k] / 37))
        for j in range(n + 1):
            caps.append((way[k] + (way[k + 1] - way[k]) * j / n, when(cum[k] + seg[k] * j / n)))
    lit = ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.75" fill="{STAR}" opacity=".85" '
                  f'style="{A(A.fade([(t - .1, 0), (t + .2, 1), (t + 1.6, .78), (CLEAR0, .78), (CLEAR1, 0)]))}"/>' for (x, y), t in caps)

    # The reconstruction: a cloud of small anisotropic splats over a few soft
    # glows, densest in the middle of the site, blooming outward from its centre.
    rng = np.random.default_rng(21)
    cx, cy = np.mean(poly, axis=0)
    rings = [[] for _ in range(12)]
    glows, count = '', 0
    # The site plan the splats settle into: a house and a garage square to the
    # flight lines, and a few trees.
    ang = np.radians(-18)
    def block(bx, by, w, h):
        return [(bx + u * np.cos(ang) - v * np.sin(ang), by + u * np.sin(ang) + v * np.cos(ang))
                for u, v in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]]
    house, garage = block(198, 152, 118, 58), block(286, 118, 36, 30)
    trees = [(104, 172, 14), (126, 202, 11), (292, 206, 14), (320, 174, 10), (150, 88, 11)]
    def where(x, y):
        if inside(house, x, y) or inside(garage, x, y):
            return 'roof'
        if any(np.hypot(x - tx, y - ty) < tr for tx, ty, tr in trees):
            return 'tree'
        return 'ground'
    while count < 290:
        x, y = rng.uniform(44, 356), rng.uniform(34, 252)
        far = np.hypot(x - cx, (y - cy) * 1.25)
        edge = edge_distance(poly, x, y)
        kind = where(x, y)
        if not inside(poly, x, y) or edge < 10 or rng.random() > {'roof': 1, 'tree': 1, 'ground': .015}[kind]:
            continue
        big = count % 24 == 23
        if big and kind != 'roof':
            continue
        count += 1
        if big:
            rx = rng.uniform(16, 26)
        elif kind == 'roof':
            rx = 2.6 * 2.6 ** rng.random() ** 1.4                # sizes over about 2.6:1, mostly small
        else:
            rx = rng.uniform(1.8, 5.2)
        ry = rx * (rng.uniform(.34, .62) if kind == 'roof' else rng.uniform(.35, .8))
        turn = f'rotate({(rng.normal(-18, 9) if kind == "roof" else rng.uniform(0, 180)):.0f} {x:.1f} {y:.1f})'
        if big:
            glows += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="{turn}" fill="url(#sd)" opacity=".3"/>'
        else:
            tint = {'roof': ['sd', 'sd', 'sd', 'sc'], 'tree': ['sc'] * 4, 'ground': ['sc'] * 4}[kind][count % 4]
            rings[min(int(far / 150 * 12), 11)].append(
                f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.2f}" ry="{ry:.2f}" transform="{turn}" fill="url(#{tint})" opacity="{rng.uniform(.25, .9) * (.45 if kind == "ground" else 1):.2f}"/>')
    SETTLED = FLY1 + 4.6
    show = lambda t: A(A.fade([(t, 0), (t + 1.6, 1), (SETTLED + .4, 1), (SETTLED + 1.8, .5), (CLEAR0, .5), (CLEAR1, 0)]), 'ease-out')
    cloud = (f'<g style="mix-blend-mode:screen"><g style="{show(FLY1 + .3)}">{glows}</g>'
             + ''.join(f'<g style="{show(FLY1 + .2 + i * .36)}">{"".join(ring)}</g>' for i, ring in enumerate(rings) if ring) + '</g>')

    # Once the splats settle, the roofs resolve as solid planes over the route:
    # eaves a little past the walls, a bright ridge, the lee plane in shade.
    def roofline(bx, by, w, h, eave=4):
        at = lambda u, v: (bx + u * np.cos(ang) - v * np.sin(ang), by + u * np.sin(ang) + v * np.cos(ang))
        W2, H2 = w / 2 + eave, h / 2 + eave
        r0, r1 = at(-W2, 0), at(W2, 0)
        sun = polyline([at(-W2, -H2), at(W2, -H2), r1, r0], close=True)
        lee = polyline([r0, r1, at(W2, H2), at(-W2, H2)], close=True)
        return sun, lee, f'M{r0[0]:.1f} {r0[1]:.1f}L{r1[0]:.1f} {r1[1]:.1f}'
    plans = [roofline(198, 152, 118, 58), roofline(286, 118, 36, 30, 3)]
    resolve = A(A.fade([(SETTLED, 0), (SETTLED + 1.2, 1), (CLEAR0, 1), (CLEAR1 - .6, 0)]))
    roof = (f'<g style="{resolve}" opacity="1">'
            + ''.join(f'<path d="{sun}" fill="#8E9CB9" fill-opacity=".62"/><path d="{lee}" fill="#1A2440" fill-opacity=".8"/>' for sun, lee, _ in plans)
            + f'<path d="{"".join(sun + lee for sun, lee, _ in plans)}" fill="none" stroke="{STAR}" stroke-width="1" stroke-linejoin="round" stroke-opacity=".35"/>'
            + f'<path d="{"".join(r for _, _, r in plans)}" fill="none" stroke="{STAR}" stroke-width="1.4" stroke-linecap="round" stroke-opacity=".9"/></g>')
    shade = (f'<g style="{resolve}" opacity="1">'
             + ''.join(f'<circle cx="{tx + 3.5}" cy="{ty + 4.5}" r="{tr * .75:.1f}" fill="#060D1A" fill-opacity=".14"/>'
                       f'<circle cx="{tx}" cy="{ty}" r="{tr * 1.05:.1f}" fill="url(#sd)" fill-opacity=".26"/>' for tx, ty, tr in trees) + '</g>')
    dim = A(A.fade([(FLY1, 1), (FLY1 + 1.8, .26), (CLEAR0, .26), (CLEAR1, 1)], 1))

    trail = ''.join(f'<path d="{way_d}" pathLength="1" fill="none" stroke="{FIRST}" stroke-width="{w}" stroke-linecap="round" '
                    f'stroke-opacity="{o}" stroke-dasharray="{d} 3" stroke-dashoffset="-1.03" '
                    f'style="{A([(0, f"stroke-dashoffset:{d + .03}"), (FLY0, f"stroke-dashoffset:{d + .03}"), (FLY1, f"stroke-dashoffset:{d - 1:.3f}"), (FLY1 + .01, "stroke-dashoffset:-1.03"), (L, "stroke-dashoffset:-1.03")])}"/>'
                    for d, w, o in [(.05, 1.5, .3), (.022, 1.7, .6)])
    drone = (f'<g class="motion" opacity="0" style="{A(A.fade([(FLY0 - .4, 0), (FLY0, 1), (FLY1, 1), (FLY1 + .7, 0)]))}">'
             f'<circle r="11" fill="url(#hw)"/><circle r="2.5" fill="#FFF1DF"/>'
             f'<animateMotion dur="{L}s" repeatCount="indefinite" calcMode="linear" path="{way_d}" '
             f'keyTimes="0;{FLY0 / L:.4f};{FLY1 / L:.4f};1" keyPoints="0;0;1;1"/></g>')

    body = (f'<g opacity=".26" style="{dim}"><path class="l s" d="{polyline(poly, close=True)}"/><path class="l" stroke-opacity=".62" d="{way_d}"/>'
            + dots([c for c, _ in caps], 2.4, .34) + lit + trail
            + ''.join(star(x, y, 2.1) for x, y in poly) + '</g>' + shade + cloud + roof + drone)
    tint = lambda gid, c: (f'<radialGradient id="{gid}"><stop offset="0" stop-color="{c}"/>'
                           f'<stop offset=".5" stop-color="{c}" stop-opacity=".6"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
    return dict(css=A.css(), defs=tint('sc', STAR2) + tint('sd', STAR), body=body)


def fig_flow():
    """A held key, speech as a waveform, and the words landing at the cursor."""
    L, DOWN, UP = 20, 1.2, 8.4
    A = Anim(L, 'f')
    rng = np.random.default_rng(5)
    y0 = 140

    hold = A(A.fade([(DOWN - .02, 0), (DOWN + .12, 1), (UP, 1), (UP + .25, 0)]))
    press = A([(0, 'transform:translateY(0)'), (DOWN - .02, 'transform:translateY(0)'), (DOWN + .1, 'transform:translateY(2px)'),
               (UP, 'transform:translateY(2px)'), (UP + .2, 'transform:translateY(0)'), (L, 'transform:translateY(0)')])
    key = (f'<circle cx="34" cy="{y0}" r="46" fill="url(#hw)" opacity="0" style="{hold}"/>'
           f'<g style="{press}"><rect class="l s" x="6" y="{y0 - 28}" width="56" height="56" rx="9"/>'
           f'<rect class="l" x="13" y="{y0 - 21}" width="42" height="42" rx="6" stroke-opacity=".5"/>'
           f'<path class="l" stroke-opacity=".6" d="M26 {y0 + 9}h16"/>'
           + dots([(6, y0 - 28), (62, y0 - 28), (62, y0 + 28), (6, y0 + 28)], 2.4, .9)
           + f'<rect x="13" y="{y0 - 21}" width="42" height="42" rx="6" fill="{FIRST}" fill-opacity=".16" stroke="{FIRST}" '
           f'stroke-width="1.6" opacity="0" style="{hold}"/></g>')

    # Three words of speech under an envelope. The recorded shape stays, faint;
    # while the key is held, live bars breathe over it, each at its own pace.
    xs = np.arange(84, 228, 4.8)
    u = (xs - xs[0]) / (xs[-1] - xs[0])
    env = sum(h * np.exp(-((u - c) / w) ** 2) for c, w, h in [(.17, .1, 1.0), (.52, .13, .84), (.85, .075, .64)])
    amp = 4 + 84 * env * rng.uniform(.68, 1, len(xs))
    voices = ['@keyframes v0{0%,100%{transform:scaleY(.4)}28%{transform:scaleY(1)}55%{transform:scaleY(.28)}78%{transform:scaleY(.82)}}',
              '@keyframes v1{0%,100%{transform:scaleY(.85)}22%{transform:scaleY(.3)}50%{transform:scaleY(1)}74%{transform:scaleY(.45)}}',
              '@keyframes v2{0%,100%{transform:scaleY(.55)}35%{transform:scaleY(.95)}62%{transform:scaleY(.25)}85%{transform:scaleY(.7)}}']
    rest = ''.join(f'M{x:.1f} {y0 - a * .62:.1f}V{y0 + a * .62:.1f}' for x, a in zip(xs, amp))
    live = ''
    for i, (x, a) in enumerate(zip(xs, amp)):
        dur = rng.uniform(1.5, 2.5)
        live += (f'<path d="M{x:.1f} {y0 - a:.1f}V{y0 + a:.1f}" style="transform-origin:{x:.1f}px {y0}px;'
                 f'animation:v{i % 3} {dur:.2f}s ease-in-out {-rng.uniform(0, dur):.2f}s infinite"/>')
    speak = A(A.fade([(DOWN, 0), (DOWN + .6, 1), (UP - .1, 1), (UP + .7, 0)]))
    quiet = A(A.fade([(0, .42), (DOWN, .42), (DOWN + .6, .12), (UP - .1, .12), (UP + .7, .42), (L, .42)]))
    wave = (f'<path class="l" stroke-width="1.3" d="{rest}" opacity=".42" style="{quiet}"/>'
            f'<g class="l" stroke-width="1.4" opacity="0" style="{speak}">{live}</g>')

    # The transcript: words appear at the caret once the key is released.
    T0, STEP, CLEAR = UP + 1.7, .3, 16.8
    rows = ['Hold a key, speak,', 'let go, and the words', 'land where you type.']
    tx, ty, lead, fs = 248, 116, 28, 17
    words, stops = '', [(0, f'transform:translate({tx}px,{ty - 5}px)')]
    k = 0
    space = TYPE.width(' ', fs, 300)
    for r, row in enumerate(rows):
        x, y = tx, ty + r * lead
        for word in row.split():
            t = T0 + k * STEP
            words += TYPE(word, x, y, fs, 300, STAR, attrs=f' style="{A(A.fade([(t - .02, .22), (t + .08, 1), (CLEAR, 1), (CLEAR + 1.4, .22)], .22))}"')
            x += TYPE.width(word, fs, 300)
            stops += [(t - .02, stops[-1][1]), (t + .08, f'transform:translate({x + 3:.1f}px,{y - 5:.1f}px)')]
            x += space
            k += 1
    x, y = x - space + 3, y - 5
    stops += [(CLEAR + 1.4, stops[-1][1]), (CLEAR + 1.5, stops[0][1]), (L, stops[0][1])]
    # At rest (reduced motion) the transcript is complete, so the caret sits after its last word.
    caret = (f'<g style="{A(stops)}" transform="translate({x:.1f} {y:.1f})"><path class="l w bl" stroke-width="1.6" d="M0 -9V8"/></g>')

    land = pulse(A, f'M{xs[-1] + 6:.1f} {y0}H238', 238 - xs[-1] - 6, UP + .6, 44, 14, 1.9)
    body = (f'<path class="l" stroke-opacity=".2" d="M70 {y0}H238"/>'
            + key + wave + land + words + caret)
    css = ''.join(voices) + '.bl{animation:bl 1.1s step-end infinite}@keyframes bl{0%{opacity:1}55%{opacity:.2}}'
    return dict(css=css + A.css(), defs='', body=body)


def fig_ankigpt():
    """A page of notes whose words are rows of faint stars. A light reads each
    line and the line brightens behind it; every second line sends a spark
    across to a fanned deck of cards, and the front card writes out a question
    and then its answer."""
    L, CLEAR0, CLEAR1 = 26, 21.5, 24.0
    A = Anim(L, 'k')
    rng = np.random.default_rng(12)
    rows = [(90, 148), (106, 152), (122, 132), (146, 146), (162, 120), (188, 140)]

    def words(x0, x1, y):
        """A line of text as words of different lengths, the way notes look
        from across a room."""
        d, x = '', x0
        while x < x1 - 4:
            end = min(x + float(rng.choice([6, 9, 12, 16, 21, 27])), x1)
            d += f'M{x:.1f} {y}H{end:.1f}'
            x = end + 6.5
        return d

    dotted = lambda width, op, extra='': (f'fill="none" stroke="{STAR}" stroke-width="{width}" stroke-linecap="round" '
                                          f'stroke-opacity="{op}"{extra}')
    page = ('<rect class="l s" x="40" y="46" width="128" height="176" rx="4" stroke-opacity=".3"/>'
            + TYPE('DNA replication', 60, 72, 12.5, 400, STAR, attrs=' opacity=".85"'))
    read, sparks, flashes = '', '', ''
    # The deck: three cards, stacked.
    card = (214, 118, 146, 92)
    shift = [(-14, 10), (-7, 5), (0, 0)]                       # the cards behind sit down and to the left
    targets = [f'translate({shift[0][0]} {shift[0][1]})', f'translate({shift[1][0]} {shift[1][1]})', '']
    hit_at = [(214 + shift[0][0], 140 + shift[0][1]), (214 + shift[1][0], 146 + shift[1][1]), (214, 152)]
    k = 0
    for i, (y, x1) in enumerate(rows):
        t = .8 + i * 1.2
        d = words(60, x1, y)
        source_d = d
        lit = A([(0, 'opacity:0'), (t + .1, 'opacity:0'), (t + 1.0, 'opacity:1'), (CLEAR0, 'opacity:1'), (CLEAR1, 'opacity:0'), (L, 'opacity:0')])
        read += (f'<path d="{d}" {dotted(1.4, .26)}/>'
                 f'<path d="{d}" {dotted(1.8, .9, f" style=\"{lit}\"")}/>'
                 + pulse(A, f'M60 {y}H{x1}', x1 - 60, t, (x1 - 60 + 12) / 1.0, 12, 1.9))
        if i % 2:                                        # every second line becomes a card
            ex, ey = hit_at[k]
            arc = [(170, y), ((170 + ex) / 2, min(y, ey) - 34), (round(ex - 2, 1), round(ey, 1))]
            ts = np.linspace(0, 1, 24)[:, None]
            pts = (1 - ts) ** 2 * arc[0] + 2 * (1 - ts) * ts * arc[1] + ts ** 2 * arc[2]
            length = path_length(pts)
            sparks += pulse(A, f'M{arc[0][0]} {arc[0][1]}Q{arc[1][0]:.1f} {arc[1][1]:.1f} {arc[2][0]} {arc[2][1]}', length, t + 1.05, 64, 11, 1.9)
            hit = t + 1.05 + length / 64
            glow = A.fade([(hit - .1, 0), (hit + .25, .95), (hit + 1.8, 0)])
            flashes += (f'<rect class="l w" x="{card[0]}" y="{card[1]}" width="{card[2]}" height="{card[3]}" rx="5" '
                        f'transform="{targets[k]}" opacity="0" style="{A(glow)}"/>')
            last = hit
            k += 1

    # The cards: corners as stars, the front one ruled into question and answer.
    deck = ''
    x, y, w, h = card
    hide = lambda turn: f'<rect x="{x - 3}" y="{y - 3}" width="{w + 6}" height="{h + 6}" rx="7" transform="{turn}" fill="#000"/>'
    masks = (f'<mask id="m0" maskUnits="userSpaceOnUse" x="0" y="0" width="400" height="280"><rect width="400" height="280" fill="#fff"/>'
             f'{hide(targets[1])}{hide("")}</mask>'
             f'<mask id="m1" maskUnits="userSpaceOnUse" x="0" y="0" width="400" height="280"><rect width="400" height="280" fill="#fff"/>{hide("")}</mask>')
    for j, turn in enumerate(targets):
        op = ['.34', '.55', '1'][j]
        rect = f'<rect class="l" x="{x}" y="{y}" width="{w}" height="{h}" rx="5" stroke-opacity="{op}"/>'
        corners = dots([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], 2.6 if j == 2 else 2.0, .9 if j == 2 else .5)
        if j < 2:
            deck += f'<g mask="url(#m{j})"><g transform="{turn}">{rect}{corners}</g></g>'
        else:
            deck += rect + corners
    x, y, w, h = card
    q0, a0 = last + 1.2, last + 4.0

    def say(line, x0, y0, size, color, t0, step):
        out, xx = '', x0
        for j, word in enumerate(line.split()):
            tj = t0 + j * step
            out += TYPE(word, xx, y0, size, 300, color, attrs=f' style="{A(A.fade([(tj, .42), (tj + .3, 1), (CLEAR0, 1), (CLEAR1, .42)], .42))}"')
            xx += TYPE.width(word + ' ', size, 300)
        return out
    text = (f'<path class="l s" d="M{x} 164H{x + w}"/>'
            + say('Which enzyme unwinds', 228, 140, 12.5, STAR, q0, .22) + say('the double helix?', 228, 155, 12.5, STAR, q0 + .66, .22)
            + say('Helicase', 228, 193, 17, FIRST, a0, .2))
    c0 = a0 + 1.3
    src_y, src_x1 = rows[5]
    ends = [(212, 188), (191, src_y + 26), (src_x1 + 4, src_y + 2)]
    ts = np.linspace(0, 1, 24)[:, None]
    blen = path_length((1 - ts) ** 2 * ends[0] + 2 * (1 - ts) * ts * ends[1] + ts ** 2 * ends[2])
    back = f'M212 188Q191 {src_y + 26} {src_x1 + 4} {src_y + 2}'
    check = pulse(A, back, blen, c0, 40, 12, 1.8)
    hit = c0 + blen / 40
    held = A(A.fade([(hit - .1, 0), (hit + .3, 1), (CLEAR0, 1), (CLEAR1, 0)]))
    source = (f'<path d="{source_d}" fill="none" stroke="{FIRST}" stroke-width="2" stroke-linecap="round" style="{held}"/>'
              f'<path d="{back}" fill="none" stroke="{FIRST}" stroke-width="1" stroke-opacity=".7" style="{held}"/>')
    corners = dots([(40, 46), (168, 46), (168, 222), (40, 222)], 2.6, .9)
    return dict(css=A.css(), defs=masks, body=page + corners + read + deck + text + flashes + sparks + check + source)


def fig_fruitfly():
    """A fruit fly the way a star atlas draws its figures: a faint outline of
    the animal, and over it a constellation of its own nervous system. Signals
    start at an eye or the antennae and run down the nerve cord to the legs
    and wings."""
    L, SPEED = 20, 50
    A = Anim(L, 'n')
    flip = lambda p: (p[0], 280 - p[1])
    N = dict(eL=(289, 122), eR=(289, 158), br=(276, 140), aL=(307, 131), aR=(307, 149),
             t1=(244, 140), t2=(226, 140), t3=(208, 140), ab=(160, 140), tip=(110, 140))
    R = dict(eL=2.6, eR=2.6, br=1.5, aL=1.2, aR=1.2, t1=1.9, t2=2.2, t3=1.9, ab=1.5, tip=1.6)
    legs = [('t1', (263, 104), (292, 88)), ('t2', (238, 96), (254, 62)), ('t3', (198, 104), (176, 88))]     # hub, knee, foot (left)
    wing = [(228, 116), (176, 70), (112, 34)]                                                               # root, mid, tip (left)
    soft = []
    firm = [('eL', 'br'), ('eR', 'br'), ('aL', 'br'), ('aR', 'br'), ('br', 't1'), ('t1', 't2'), ('t2', 't3'), ('t3', 'ab'), ('ab', 'tip')]
    for side, m in (('L', lambda p: p), ('R', flip)):
        for i, (hub, knee, foot) in enumerate(legs):
            N[f'k{i}{side}'], N[f'f{i}{side}'] = m(knee), m(foot)
            R[f'k{i}{side}'], R[f'f{i}{side}'] = 1.1, 1.7
            firm += [(hub, f'k{i}{side}'), (f'k{i}{side}', f'f{i}{side}')]
        for i, pt in enumerate(wing):
            N[f'w{i}{side}'] = m(pt)
            R[f'w{i}{side}'] = [1.2, 1.4, 2.0][i]
        soft += [('t2', f'w0{side}'), (f'w0{side}', f'w1{side}'), (f'w1{side}', f'w2{side}')]
    line = lambda pairs: ''.join(f'M{N[a][0]} {N[a][1]}L{N[b][0]} {N[b][1]}' for a, b in pairs)

    # The atlas drawing: the body in faint line, the wings fainter still,
    # each with the long veins of a fly's wing fanning from the root.
    wing_d = ('M232 119C214 76 168 32 120 23C96 19 88 38 100 56C124 90 190 116 232 119Z'     # wing
              'M228 117C190 92 150 60 112 34M226 118C184 96 140 72 104 50M224 119C192 108 160 96 134 84'   # veins
              'M160 76L170 60')                                                              # a cross-vein
    mirror = '<g transform="matrix(1 0 0 -1 0 280)">'
    body_d = ('M293 140A16 19 0 1 1 261 140A16 19 0 1 1 293 140Z'                            # head
              'M262 140A34 27 0 1 1 194 140A34 27 0 1 1 262 140Z'                            # thorax
              'M196 140C196 122 176 116 152 117C126 118 104 128 104 140C104 152 126 162 152 163C176 164 196 158 196 140Z')  # abdomen
    segments = 'M172 118C176 132 176 148 172 162M148 117C152 132 152 148 148 163M126 122C129 133 129 147 126 158'
    atlas = (f'<g class="l" stroke-width="1" stroke-opacity=".32"><path d="{body_d}" fill="{STAR}" fill-opacity=".035"/></g>'
             f'<path class="l" stroke-width=".9" stroke-opacity=".07" d="{segments}"/>'
             f'<g class="l" stroke-width=".9" stroke-opacity=".1"><path d="{wing_d}"/>{mirror}<path d="{wing_d}"/></g></g>')

    # Each event sends a signal along some routes; every star on the way flashes as it passes.
    leg_route = lambda i, s: [legs[i][0], f'k{i}{s}', f'f{i}{s}']
    cord = ['br', 't1', 't2', 't3']
    reach = lambda i: cord[:cord.index(legs[i][0]) + 1]
    events = [(1.2, [['eL'] + reach(i) + leg_route(i, 'L')[1:] for i in range(3)]),
              (7.6, [['eR'] + reach(i) + leg_route(i, 'R')[1:] for i in range(3)]),
              (13.8, [[a, 'br', 't1', 't2', f'w0{s}', f'w1{s}', f'w2{s}'] for a, s in (('aL', 'L'), ('aR', 'R'))]
               + [['br', 't1', 't2', 't3', 'ab', 'tip']])]
    hits, pulses, seen = {}, '', set()
    for t0, routes in events:
        for names in routes:
            pts = np.array([N[n] for n in names], float)
            cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
            for n, dist in zip(names, cum):
                hits.setdefault(n, set()).add(round(t0 + dist / SPEED, 1))
            for a, b, d0 in zip(names, names[1:], cum):   # one light per edge, so shared stretches are not drawn twice
                if (t0, a, b) in seen:
                    continue
                seen.add((t0, a, b))
                length = float(np.hypot(N[b][0] - N[a][0], N[b][1] - N[a][1]))
                pulses += pulse(A, f'M{N[a][0]} {N[a][1]}L{N[b][0]} {N[b][1]}', length, t0 + (d0 - 8) / SPEED, SPEED, 16, 1.8)
    stars = ''
    for n, (x, y) in N.items():
        stars += star(x, y, R[n], halo=5 if R[n] > 1.5 else 0)
        if n in hits:
            pts = []
            for t in sorted(hits[n]):
                pts += [(t - .12, 0), (t + .16, 1), (t + 1.6, 0)]
            stars += star(x, y, R[n] + .5, warm=True, halo=6, attrs=f' opacity="0" style="{A(A.fade(pts))}"')
    body = (f'<g transform="rotate(-14 200 140) translate(-8 0)">{atlas}'
            f'<path class="l" stroke-opacity=".3" d="{line(soft)}"/><path class="l" stroke-width="1.3" stroke-opacity=".7" d="{line(firm)}"/>'
            f'{pulses}{stars}</g>')
    return dict(css=A.css(), defs='', body=body)


def fig_drawfish():
    """A chess engine that plays for a draw. Drawfish is a queen up and could
    press on; instead its bishop checks from h7, steps back to d3 and checks
    again. The same position comes round a third time, and the game is drawn."""
    L = 20
    A = Anim(L, 'd')
    s, bx, by = 27, 14, 30                                    # square size, board origin
    sq = lambda f, r: (bx + (f + .5) * s, by + (7.5 - r) * s)
    at = lambda name: sq('abcdefgh'.index(name[0]), int(name[1]) - 1)

    # The board as a field of faint stars, light squares brighter than dark.
    light = [sq(f, r) for f in range(8) for r in range(8) if (f + r) % 2]
    dark = [sq(f, r) for f in range(8) for r in range(8) if not (f + r) % 2]
    board = (f'<rect class="l s" x="{bx}" y="{by}" width="{8 * s}" height="{8 * s}" rx="2" stroke-opacity=".22"/>'
             + dots(light, 2.2, .34) + dots(dark, 1.4, .16))
    files = ''.join(TYPE('abcdefgh'[f], bx + (f + .5) * s, by + 8 * s + 18, 11.5, 400, STAR2, anchor='middle', attrs=' opacity=".55"')
                    for f in range(8))
    files += ''.join(TYPE(str(r + 1), bx - 9, by + (7.5 - r) * s + 4, 11.5, 400, STAR2, anchor='middle', attrs=' opacity=".55"')
                     for r in range(8))

    # The pieces as letters: Drawfish's bare, its opponent's inside a ring,
    # the same rule as the pawns, which are single stars and open rings.
    def piece(p, x, y, white):
        if p == 'P':
            return (star(x, y, 1.5) if white else
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.1" fill="none" stroke="{STAR}" stroke-width="1" opacity=".8"/>')
        size = 17 if p in 'KQ' else 15.5
        if white:
            return TYPE(p, x, y + size * .36, size, 400, STAR, anchor='middle')
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="none" stroke="{STAR}" stroke-width=".9" stroke-opacity=".7"/>'
                + TYPE(p, x, y + 4.3, 12, 400, STAR2, anchor='middle'))
    white = ['Kg1', 'Qd1', 'Ng5', 'Pf2', 'Pg2', 'Ph2']
    black = ['Pf7', 'Pg7', 'Ph6', 'Ra8']
    pieces = ''.join(piece(p[0], *at(p[1:]), True) for p in white) + ''.join(piece(p[0], *at(p[1:]), False) for p in black)

    # Bh7+ Kh8 Bd3 Kg8, twice: the start position comes round a third time.
    B0, B1, K0, K1 = at('d3'), at('h7'), at('g8'), at('h8')
    T = [2.0, 3.8, 5.6, 7.4, 9.2, 11.0, 12.8, 14.6]           # when each move is played
    slide = .7
    def walk(p0, p1, times):
        stops, here = [(0, f'transform:translate({p0[0]:.1f}px,{p0[1]:.1f}px)')], p0
        for i, t in enumerate(times):
            nxt = p1 if i % 2 == 0 else p0
            stops += [(t, f'transform:translate({here[0]:.1f}px,{here[1]:.1f}px)'), (t + slide, f'transform:translate({nxt[0]:.1f}px,{nxt[1]:.1f}px)')]
            here = nxt
        return stops + [(L, stops[-1][1])]
    diag = f'M{B0[0]:.1f} {B0[1]:.1f}L{B1[0]:.1f} {B1[1]:.1f}'
    bishop = f'<g transform="translate({B0[0]:.1f} {B0[1]:.1f})" style="{A(walk(B0, B1, T[0::2]), "ease-in-out")}"><circle r="13" fill="url(#h)" opacity=".5"/>{piece("B", 0, 0, True)}</g>'
    king = (f'<g transform="translate({K0[0]:.1f} {K0[1]:.1f})" style="{A(walk(K0, K1, T[1::2]), "ease-in-out")}">{piece("K", 0, 0, False)}</g>')
    trails = ''.join(pulse(A, diag if i % 2 == 0 else f'M{B1[0]:.1f} {B1[1]:.1f}L{B0[0]:.1f} {B0[1]:.1f}',
                           float(np.hypot(B1[0] - B0[0], B1[1] - B0[1])), t, 140 / slide * 1.0, 18, 1.7, .9)
                     for i, t in enumerate(T[0::2]))
    # The check: a faint ray from h7 to the king whenever the bishop gives it.
    check = A(A.fade([(T[0] + slide, 0), (T[0] + slide + .2, .7), (T[1], .7), (T[1] + .1, 0), (T[4] + slide, 0),
                      (T[4] + slide + .2, .7), (T[5], .7), (T[5] + .1, 0)]))
    ray = f'<path d="M{B1[0]:.1f} {B1[1]:.1f}L{K0[0]:.1f} {K0[1]:.1f}" stroke="{FIRST}" stroke-width="1.3" stroke-linecap="round" opacity="0" style="{check}"/>'

    # The tally of repetitions, then the result.
    DRAW = T[-1] + slide
    rx, ry = 322, 176
    tally = ''
    for i, t in enumerate([0, T[3] + slide, DRAW]):
        x = rx - 24 + i * 24
        tally += f'<circle cx="{x}" cy="{ry}" r="4" fill="none" stroke="{STAR}" stroke-opacity=".45" stroke-width="1"/>'
        lit = [(0, 1), (17.6, 1), (18.6, 0)] if i == 0 else [(t, 0), (t + .3, 1), (17.6, 1), (18.6, 0)]
        tally += star(x, ry, 2.2, warm=t >= DRAW, halo=5 if t >= DRAW else 0, attrs=f' style="{A(A.fade(lit))}"')
    result = A(A.fade([(DRAW, 0), (DRAW + .8, 1), (17.6, 1), (18.8, 0)]))
    score = (TYPE('\u00bd\u2013\u00bd', rx, 140, 50, 300, STAR, anchor='middle', attrs=' opacity=".42"')
             + TYPE('\u00bd\u2013\u00bd', rx, 140, 50, 300, FIRST, anchor='middle', attrs=f' style="{result}"'))
    # The repeated line brightens each time the position comes round.
    again = T[3] + slide
    seen = A(A.fade([(again, .22), (again + .3, .45), (DRAW, .45), (DRAW + .3, .85), (17.6, .85), (18.6, .22)], .22))
    body = (board + files + f'<path d="{diag}" fill="none" stroke="{STAR}" stroke-width="1.2" stroke-linecap="round" stroke-dasharray="2 4" '
                            f'opacity=".85" style="{seen}"/>'
            + pieces + ray + trails + bishop + king + tally + score)
    return dict(css=A.css(), defs='', body=body)


PROJECTS = [
    dict(key='scanair', fig=fig_scanair, title='ScanAir', line='Drone mission planner', meta='Current work \u00b7 2026', live=True,
         stack='FastAPI \u00b7 React \u00b7 TypeScript \u00b7 Mapbox GL', link='Visit scanair.ca', hour=.3, featured=True,
         desc='A survey area drawn as a constellation. A light flies the serpentine route, capture points come on behind it, '
              'then the site blooms out of Gaussian splats.'),
    dict(key='flow', fig=fig_flow, title='Flow', line='Push-to-talk dictation for Windows', meta='Windows app \u00b7 2026',
         stack='Rust \u00b7 Win32 \u00b7 tokio \u00b7 transcribe.cpp \u00b7 SQLite', link='View on GitHub', hour=.9, phone=(1.26, 44, 10, 56), desk=(1.1, 440, 26),
         desc='A key is held, speech moves as a waveform, and when the key is released the words land at the cursor.'),
    dict(key='ankigpt', fig=fig_ankigpt, title='AnkiGPT', line='Notes and PDFs into Anki decks', meta='Web app \u00b7 2025',
         stack='Python \u00b7 Flask \u00b7 OpenRouter \u00b7 NumPy \u00b7 SQLite', link='View on GitHub', hour=1.5, phone=(1.24, 32, 10, 20), desk=(1.18, 40, 18),
         desc='A page of notes is read line by line, sparks carry it to a stack of flashcards, and a question and its answer '
              'are written on the front card.'),
    dict(key='fruitfly', fig=fig_fruitfly, title='Fruit Fly', line='A fly\u2019s neural wiring, in Minecraft', meta='Minecraft mod \u00b7 2026',
         stack='Java \u00b7 Fabric \u00b7 Python \u00b7 FlyWire', link='View on GitHub', hour=2.1, desk=(1.15, 432, -6),
         desc='A fruit fly drawn as a constellation of its neurons. Signals start at an eye or the antennae and travel to '
              'the legs and wings.'),
    dict(key='drawfish', fig=fig_drawfish, title='Drawfish', line='A chess engine that plays for a draw', meta='UCI engine \u00b7 2026',
         stack='Python \u00b7 PyTorch \u00b7 Rust \u00b7 UCI', link='View on GitHub', hour=2.6,
         desc='A chessboard drawn in stars. Drawfish is a queen up, but its bishop checks from h7, steps back, and checks '
              'again until the position repeats a third time and the game is drawn, half a point each.'),
]


def omen(stop, W, H, sky):
    """The one thing in each early sky that earns its name: the horizon just
    starting to lift at late night, high cloud, the moon going down."""
    if stop == 1:                                       # Late night: a faint lift along the horizon
        band = mix(sky['lo'], STAR2, .25)
        return (f'<linearGradient id="om" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{band}" stop-opacity="0"/>'
                f'<stop offset="1" stop-color="{band}" stop-opacity=".32"/></linearGradient>',
                f'<rect y="{H * .62:.0f}" width="{W}" height="{H * .38:.0f}" fill="url(#om)"/>')
    if stop == 2:                                       # High cloud: cirrus, combed thin, drifting
        streaks = [(W * .08, 74, W * .46, 58, 16, .05), (W * .3, 98, W * .74, 84, 10, .045), (W * .56, 66, W * .96, 76, 13, .04),
                   (W * .14, 88, W * .4, 80, 3, .07), (W * .62, 90, W * .9, 96, 2.5, .07)]
        paths = ''.join(f'<path d="M{x0:.0f} {y0}Q{(x0 + x1) / 2:.0f} {min(y0, y1) - 10} {x1:.0f} {y1}" stroke="url(#om)" stroke-width="{w}" '
                        f'stroke-opacity="{o}" fill="none" stroke-linecap="round"/>' for x0, y0, x1, y1, w, o in streaks)
        return (f'<linearGradient id="om"><stop offset="0" stop-color="{STAR}" stop-opacity="0"/><stop offset=".5" stop-color="{STAR}"/>'
                f'<stop offset="1" stop-color="{STAR}" stop-opacity="0"/></linearGradient>'
                '<style>.ci{animation:ci 60s ease-in-out infinite alternate}@keyframes ci{to{transform:translateX(36px)}}</style>',
                f'<g class="ci">{paths}</g>')
    if stop == 3:                                       # Moonset: a crescent going down behind the bottom edge
        (mx, my), r = ((W - 96, H - 34) if W < 700 else (W - 176, H - 22)), 24
        return (f'<linearGradient id="omg" x1="0" y1="0" x2="0" y2="1"><stop offset=".25" stop-color="#fff"/>'
                f'<stop offset="1" stop-color="#000"/></linearGradient>'
                f'<mask id="om" maskUnits="userSpaceOnUse" x="{mx - r - 2}" y="{my - r - 2}" width="{2 * r + 4}" height="{2 * r + 4}">'
                f'<circle cx="{mx}" cy="{my}" r="{r}" fill="url(#omg)"/><circle cx="{mx + 9}" cy="{my - 7}" r="{r - 1}" fill="#000"/></mask>',
                f'<circle cx="{mx}" cy="{my}" r="{r * 3.4:.0f}" fill="url(#h)" opacity=".16"/>'
                f'<circle cx="{mx}" cy="{my}" r="{r}" fill="{STAR}" opacity=".9" mask="url(#om)"/>')
    return '', ''


def panel(index, mobile=False):
    spec = PROJECTS[index]
    big = spec.get('featured') and not mobile
    W, H = (600, 600) if mobile else (960, 500 if big else 340)
    sky = sky_at(spec['hour'])
    after = PROJECTS[index + 1]['hour'] if index + 1 < len(PROJECTS) else TOOLKIT_HOUR
    rng = np.random.default_rng(40 + index + (10 if mobile else 0))
    fig = spec['fig']()
    meta_fill = FIRST if spec.get('live') else STAR2
    if mobile:
        scale, fx, fy, lift = spec.get('phone', (.98, 104, 58, 0))
        x = 36
        H -= lift
        text = (caps(spec['meta'], x + 2, 376 - lift, 19, meta_fill)
                + TYPE(spec['title'], x, 440 - lift, 58, 300, track=-.02)
                + TYPE(spec['line'], x + 2, 480 - lift, 23, 400, STAR)
                + TYPE(spec['stack'], x + 2, 516 - lift, 21, 400, STAR2, attrs=' opacity=".92"')
                + link(spec['link'], x + 2, 562 - lift, 21, STAR))
        quiet = [(fx, fy + 10, fx + 400 * scale, fy + 270 * scale), (20, 340 - lift, 580, 580), (0, 0, W, 56)]
    elif big:                                                  # current work leads, a size up from the rest
        scale, fx, fy, x = 1.52, 2, 50, 636
        text = (caps(spec['meta'], x + 2, 286, 13, meta_fill)
                + TYPE(spec['title'], x, 362, 84, 300, track=-.02)
                + TYPE(spec['line'], x + 3, 402, 20, 400, STAR)
                + TYPE(spec['stack'], x + 3, 432, 15, 400, STAR2, attrs=' opacity=".8"')
                + link(spec['link'], x + 3, 470, 15.5, STAR))
        quiet = [(fx + 40, fy + 10, fx + 370 * scale, fy + 270 * scale), (x - 16, 250, W - 20, 486), (0, 0, W, 52)]
    else:
        right = index % 2 == 0                                 # the text sits opposite the figure, alternating down the page
        fx, x = (60, 552) if right else (500, 74)
        scale, fx, fy = spec.get('desk', (1.0, fx, 34))
        text = (caps(spec['meta'], x + 2, 116, 12.5, meta_fill)
                + TYPE(spec['title'], x, 174, 58, 300, track=-.02)
                + TYPE(spec['line'], x + 2, 208, 18, 400, STAR)
                + TYPE(spec['stack'], x + 2, 236, 14, 400, STAR2, attrs=' opacity=".8"')
                + link(spec['link'], x + 2, 282, 14.5, STAR))
        quiet = [(fx, fy + 10, fx + 400 * scale, fy + 270 * scale), (x - 16, 96, x + 380, 296), (0, 0, W, 52)]
    star_css, stars = starfield(rng, W, H, 1250, sky, keep_out=quiet, thin=False, twinkle=8)
    haze = mix(sky['lo'], STAR, .2)
    omen_defs, omen_svg = omen(index + 1, W, H, sky)
    defs = (sky_slice('s', spec['hour'], after) + grain() + HALOS + fig['defs'] + omen_defs
            + f'<radialGradient id="hz"><stop offset="0" stop-color="{haze}" stop-opacity=".5"/>'
              f'<stop offset="1" stop-color="{haze}" stop-opacity="0"/></radialGradient>')
    body = (f'<rect width="{W}" height="{H}" fill="url(#s)"/>'
            f'<ellipse cx="{fx + 200 * scale:.0f}" cy="{fy + 140 * scale:.0f}" rx="{330 * scale:.0f}" ry="{200 * scale:.0f}" fill="url(#hz)"/>' + stars + omen_svg
            + f'<rect width="{W}" height="{H}" fill="url(#gr)"/>'
            + route(W / 2, 30, STOPS, index + 1, sky, gap=24 if mobile else 30) + chapter(W, 'Projects' if mobile else f'Projects \u00b7 {index + 1:02d}/{len(PROJECTS):02d}', phase(index + 1), mobile)
            + f'<g transform="translate({fx} {fy}) scale({scale})">{fig["body"]}</g>' + text)
    desc = f'{spec["meta"]}. {spec["stack"]}. {spec["desc"]}'
    return document(W, H, f'{spec["title"]}: {spec["line"]}', desc, star_css + FIG_CSS + fig['css'], defs, body)


# ================================================================ toolkit
# The tools as a star chart: a column per kind of tool, each tool a star in
# one of three magnitudes, with the key beside the headline.

TOOLKIT_HOUR = 2.9
TOOLS = [
    ('Languages', ['Python', 'TypeScript', 'JavaScript', 'Rust', 'Java', 'C', 'C++', 'HTML', 'CSS', 'R']),
    ('Frameworks', ['React', 'FastAPI', 'Flask', 'Vite', 'PyTorch']),
    ('Tools & data', ['Git', 'Docker', 'GitHub Actions', 'SQLite', 'Redis']),
    ('Editors & agents', ['Claude Code', 'Codex', 'VS Code', 'PyCharm', 'IntelliJ']),
]
# Three magnitudes, as on a star chart: what I reach for first, often, and also.
MAGNITUDE = {'Python': 3, 'TypeScript': 3, 'React': 2, 'FastAPI': 2, 'Git': 2, 'Claude Code': 2, 'Codex': 2, 'VS Code': 2}
RADIUS, HALO, LABEL = {1: 1.1, 2: 2.2, 3: 3.3}, {1: 0, 2: 3.6, 3: 5}, {1: .9, 2: 1, 3: 1}


def toolkit(mobile=False):
    """A star chart of the tools: one constellation per kind, five stars each
    (Languages takes two columns), in three magnitudes with a key."""
    sky = sky_at(TOOLKIT_HOUR)
    rng = np.random.default_rng(77 + mobile)
    cols = [('Languages', TOOLS[0][1][:5]), ('', TOOLS[0][1][5:])] + [(n, items) for n, items in TOOLS[1:]]

    def key(x, y, size, gap):
        out = ''
        for lv, word in [(3, 'First'), (2, 'Often'), (1, 'Also')]:
            out += star(x + 3, y - size * .33, RADIUS[lv], halo=HALO[lv]) + TYPE(word, x + 14, y, size, 400, STAR2)
            x += 14 + TYPE.width(word, size) + gap
        return out

    if mobile:
        W, size, lead, head = 600, 21, 33, 19
        intro = (lines(['Python and TypeScript first.'], 34, 128, 40, 50, wght=300, track=-.015)
                 + key(37, 180, 20, 30))
        place = [(52, 262), (322, 262), (52, 482), (322, 482), (52, 702)]
        H = int(702 + lead * 1.45 + 5 * lead + 10)
        quiet = [(20, 70, 580, 200)]
    else:
        W, H, size, lead, head = 960, 316, 15, 23, 12
        intro = (lines(['Python and', 'TypeScript first.'], 64, 152, 34, 41, wght=300, track=-.015)
                 + key(67, 222, 13.5, 22))
        widths = [max(TYPE.width(n.upper(), head, 400, .12) - 4 if n else 0, 18 + max(TYPE.width(t, size) for t in items))
                  for n, items in cols]
        widths[0] = 18 + max(TYPE.width(t, size) for t in cols[0][1])          # its header spans two columns
        gap = (W - 64 - 300 - sum(widths)) / (len(cols) - 1)
        place = [(300 + sum(widths[:i]) + gap * i, 108) for i in range(len(cols))]
        quiet = [(56, 100, 345, 250)]
    body = ''
    for c, ((name, items), (cx, y)) in enumerate(zip(cols, place)):
        if name:                                        # each heading is ruled across its whole group
            body += caps(name, cx - 4, y, head, STAR2, opacity=.75, track=.12)
            span = [cols[c + 1][1], place[c + 1][0]] if name == 'Languages' else [items, cx]
            x1 = max(span[1] + 18 + max(TYPE.width(t, size) for t in span[0]), cx - 4 + TYPE.width(name.upper(), head, 400, .12))
            body += f'<path d="M{cx - 4:.1f} {y + head * .75:.1f}H{x1:.1f}" stroke="{STAR2}" stroke-opacity=".22"/>'
        y += lead * 1.45
        for i, item in enumerate(items):
            x = cx
            lv = MAGNITUDE.get(item, 1)
            body += TYPE(item, cx + 18, y, size, 400, STAR if lv > 1 else STAR2, attrs='' if lv > 1 else f' opacity="{LABEL[1]}"')
            body += star(x, y - size * .33, RADIUS[lv], halo=HALO[lv], attrs=' class="tw"' if lv == 3 else '')
            y += lead
    star_css, stars = starfield(rng, W, H, 1300, sky, keep_out=quiet + [(place[0][0] - 14, 70, W - 20, H - 10), (0, 0, W, 52)],
                                thin=False, twinkle=6)
    defs = sky_slice('s', TOOLKIT_HOUR, 3.45) + grain() + HALOS
    art = (f'<rect width="{W}" height="{H}" fill="url(#s)"/>' + stars + f'<rect width="{W}" height="{H}" fill="url(#gr)"/>'
           + route(W / 2, 30, STOPS, 6, sky, gap=24 if mobile else 30) + chapter(W, 'Toolkit', phase(6), mobile) + intro
           + body)
    css = star_css + FIG_CSS + '.tw{animation:tw2 7s ease-in-out infinite}@keyframes tw2{0%,100%{opacity:.75}50%{opacity:1}}'
    desc = ('My toolkit as a star chart, in three magnitudes: Python and TypeScript first, then the tools I use often, then the rest. '
            + ' '.join(f'{name}: {", ".join(items)}.' for name, items in TOOLS))
    return document(W, H, 'Toolkit', desc, css, defs, art)


# ================================================================ closing
# Morning, where the flight lands: the contact line from the portfolio.

EMAIL = 'ashtonlonger07@gmail.com'


def closing(mobile=False):
    """Morning, where the flight lands: the sun is up on the horizon and the
    runway's lights run out to meet it."""
    W, H, vy = (600, 600, 392) if mobile else (960, 500, 330)
    HOUR = 4.1
    sky = sky_at(HOUR)
    cx = W / 2
    if mobile:
        text = (lines(['Open to co-op terms,', 'contract work and', 'interesting problems.'], cx, 124, 44, 54, wght=300, fill=INK, anchor='middle', track=-.015)
                + TYPE('Email me and I’ll usually reply within a day.', cx, 278, 21, 400, INK, anchor='middle', attrs=' opacity=".78"')
                + link(EMAIL, cx, 324, 24, INK, anchor='middle', rule=.6))
        sun_r = 56
    else:
        text = (lines(['Open to co-op terms, contract', 'work and interesting problems.'], cx, 126, 46, 56, wght=300, fill=INK, anchor='middle', track=-.015)
                + TYPE('Email me and I’ll usually reply within a day.', cx, 226, 17.5, 400, INK, anchor='middle', attrs=' opacity=".78"')
                + link(EMAIL, cx, 266, 21, INK, anchor='middle', rule=.6))
        sun_r = 74
    g_css, dots_ = ground(W, vy, H - vy, sky, K=150 if not mobile else 132, period=8, runway='#E9B27E')
    dawn = [(0, '#6B7CA3'), (38, '#9AA2BF'), (66, '#D8BFB4'), (86, '#EFC29A'), (100, '#F4B987')]
    defs = ('<linearGradient id="s" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{o}%" stop-color="{c}"/>' for o, c in dawn)
            + '</linearGradient>' + grain(strength=.8)
            + f'<linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky["g1"]}"/>'
              f'<stop offset=".45" stop-color="{mix(sky["g2"], "#1B2140", .5)}"/><stop offset="1" stop-color="#151A33"/></linearGradient>'
            + f'<radialGradient id="sun"><stop offset="0" stop-color="{FIRST}" stop-opacity=".8"/>'
              f'<stop offset=".5" stop-color="{FIRST}" stop-opacity=".24"/><stop offset="1" stop-color="{FIRST}" stop-opacity="0"/></radialGradient>'
            + f'<radialGradient id="disc" cy=".4"><stop offset="0" stop-color="#FFF8EE"/><stop offset=".75" stop-color="#F8DDBA"/>'
              f'<stop offset="1" stop-color="{FIRST}"/></radialGradient>'
            + '<radialGradient id="bloom"><stop offset="0" stop-color="#FFF1DF" stop-opacity=".9"/>'
              '<stop offset="1" stop-color="#FFF1DF" stop-opacity="0"/></radialGradient>'
            + f'<radialGradient id="glare" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{vy}" r="{H - vy}" gradientTransform="translate({cx} {vy}) scale(.32 1) translate({-cx} {-vy})">'
              f'<stop offset="0" stop-color="#FFF1DF" stop-opacity=".75"/><stop offset=".45" stop-color="{FIRST}" stop-opacity=".22"/>'
              f'<stop offset="1" stop-color="{FIRST}" stop-opacity="0"/></radialGradient>'
            + f'<clipPath id="gnd"><rect y="{vy}" width="{W}" height="{H - vy}"/></clipPath>'
            + f'<radialGradient id="lit" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{vy}" r="{W * .62:.0f}" gradientTransform="translate({cx} {vy}) scale(1 .42) translate({-cx} {-vy})">'
              f'<stop offset="0" stop-color="{FIRST}" stop-opacity=".55"/><stop offset="1" stop-color="{FIRST}" stop-opacity="0"/></radialGradient>'
            + f'<linearGradient id="near" gradientUnits="userSpaceOnUse" x1="0" y1="{vy}" x2="0" y2="{vy + 90}">'
              f'<stop offset="0" stop-color="{FIRST}" stop-opacity=".3"/><stop offset="1" stop-color="{FIRST}" stop-opacity="0"/></linearGradient>'
            + f'<clipPath id="sk"><rect width="{W}" height="{vy}"/></clipPath>')
    sun = (f'<g clip-path="url(#sk)"><g class="rise">'
           f'<circle cx="{cx}" cy="{vy + sun_r * .5:.1f}" r="{sun_r * 1.8:.0f}" fill="url(#bloom)" opacity=".34"/>'
           f'<circle cx="{cx}" cy="{vy + sun_r * .5:.1f}" r="{sun_r}" fill="url(#disc)"/></g></g>')
    glare = f'<rect y="{vy}" width="{W}" height="{H - vy}" fill="url(#glare)"/>'
    body = (f'<rect width="{W}" height="{vy}" fill="url(#s)"/>'
            f'<ellipse class="br" cx="{cx}" cy="{vy}" rx="{W * .56:.0f}" ry="{vy * .52:.0f}" fill="url(#sun)" clip-path="url(#sk)"/>'
            + sun
            + f'<rect y="{vy}" width="{W}" height="{H - vy}" fill="url(#gd)"/>'
            + f'<rect y="{vy}" width="{W}" height="{H - vy}" fill="url(#lit)"/>'
            + f'<rect y="{vy}" width="{W}" height="90" fill="url(#near)"/>' + glare + dots_
            + f'<rect y="{vy - .5}" width="{W}" height="1" fill="{rgba(sky["line"])}"/>'
            + f'<rect width="{W}" height="{H}" fill="url(#gr)"/>'
            + route(cx, 30, STOPS, STOPS - 1, sky, gap=24 if mobile else 30, color=INK2) + chapter(W, 'Contact', phase(STOPS - 1), mobile, fill=INK2) + text)
    desc = ('Sunrise, at the end of the flight: the sun is on the horizon and the runway lights run out to meet it. Open to co-op terms, '
            f'contract work and interesting problems. Email me at {EMAIL} and I’ll usually reply within a day.')
    css = (g_css + '.br{animation:br 9s ease-in-out infinite}@keyframes br{0%,100%{opacity:.72}50%{opacity:1}}'
           + '.rise{animation:rise 9s cubic-bezier(.2,.6,.2,1) both}@keyframes rise{from{transform:translateY(22px)}to{transform:none}}')
    return document(W, H, 'Get in touch', desc, css, defs, body, edge='rgba(14,23,38,.12)')


if __name__ == '__main__':
    write('hero.svg', hero())
    write('hero-mobile.svg', hero(mobile=True))
    for i, spec in enumerate(PROJECTS):
        write(f'projects/{spec["key"]}.svg', panel(i))
        write(f'projects/{spec["key"]}-mobile.svg', panel(i, mobile=True))
    write('toolkit.svg', toolkit())
    write('toolkit-mobile.svg', toolkit(mobile=True))
    write('contact.svg', closing())
    write('contact-mobile.svg', closing(mobile=True))
