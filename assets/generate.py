"""Generate the night-flight profile graphics: python assets/generate.py

Writes the hero, the four project constellations and the closing morning
panel, each with a phone layout. The activity sky is drawn by activity.py in CI.
"""
from pathlib import Path

import numpy as np

from sky import (FIRST, HALOS, INK, INK2, STAR, STAR2, Anim, Type, document, grain, ground, mix, num, path_length, polyline,
                 pulse, rgba, route, sky_at, sky_gradient, star, starfield)

HERE = Path(__file__).resolve().parent
TYPE = Type()
STOPS = 7          # hero, four projects, activity, contact: the dots in the route bar


def write(name, svg):
    path = HERE / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(svg, encoding='utf-8')
    print(f'{name}: {len(svg.encode()) / 1024:.0f} KB')


def lines(text, x, y, size, lead, **kw):
    return ''.join(TYPE(line, x, y + i * lead, size, **kw) for i, line in enumerate(text))


# ================================================================ hero
# Night, at the start of the flight. The ground of capture points drifts
# toward the viewer, the way the portfolio's does when you scroll.

def hero(mobile=False):
    W, H, vy = (600, 476, 336) if mobile else (960, 420, 292)
    sky = sky_at(0)
    rng = np.random.default_rng(1427)
    cx = W / 2

    if mobile:
        name = TYPE('Ashton Long', cx, 150, 80, 300, anchor='middle', track=-.025)
        role = TYPE('Full-stack developer.', cx, 198, 25, 400, anchor='middle')
        about = lines(['Computer science co-op student at the', 'University of Guelph, currently building',
                       'a drone mission planner at ScanAir.'], cx, 238, 21, 30, fill=STAR2, anchor='middle')
        quiet = [(70, 76, 530, 312)]
    else:
        name = TYPE('Ashton Long', cx, 160, 86, 300, anchor='middle', track=-.025)
        role = TYPE('Full-stack developer.', cx, 204, 21, 400, anchor='middle')
        about = lines(['Computer science co-op student at the University of Guelph,',
                       'currently building a drone mission planner at ScanAir.'], cx, 236, 17, 25, fill=STAR2, anchor='middle')
        quiet = [(230, 84, 730, 268)]

    star_css, stars = starfield(rng, W, vy, 1500, sky, keep_out=quiet)
    g_css, dots = ground(W, vy, H - vy, sky, K=150 if not mobile else 132)

    label, fs = 'Open to co-op', 20 if mobile else 15.5
    lw = TYPE.width(label, fs, 400, .01)
    sx, sy = cx - (lw + fs) / 2, H - (32 if mobile else 26)
    status = (f'<circle class="br" cx="{sx + 4:.1f}" cy="{sy - fs * .335:.1f}" r="{fs * .84:.1f}" fill="url(#hw)"/>'
              f'<circle cx="{sx + 4:.1f}" cy="{sy - fs * .335:.1f}" r="{fs * .21:.1f}" fill="{FIRST}"/>'
              + TYPE(label, sx + fs * 1.03, sy, fs, 400, STAR, track=.01))

    css = (star_css + g_css
           + '@keyframes in{from{opacity:0}to{opacity:1}}'
           + '.i1{animation:in 1.8s ease-out both}.i2{animation:in 1.8s ease-out .5s both}.i3{animation:in 1.8s ease-out 1s both}'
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
            + f'<ellipse cx="{cx}" cy="{vy}" rx="{W * .5:.0f}" ry="120" fill="url(#far)" clip-path="url(#sk)"/>'
            + stars + dots
            + f'<rect y="{vy - .5}" width="{W}" height="1" fill="{rgba(sky["line"])}"/>'
            + f'<ellipse cx="{cx}" cy="{sy - 5}" rx="{lw * .95:.0f}" ry="22" fill="url(#veil)"/>'
            + f'<rect width="{W}" height="{H}" fill="url(#gr)"/>'
            + route(cx, 30, STOPS, 0, sky)
            + f'<g class="i1">{name}</g><g class="i2">{role}{about}</g><g class="i3">{status}</g>')
    desc = ('Ashton Long, full-stack developer. Computer science co-op student at the University of Guelph, currently '
            'building a drone mission planner at ScanAir. Open to co-op. A night sky over a ground of capture points '
            'that drift slowly toward the viewer.')
    return document(W, H, 'Ashton Long', desc, css, defs, body)


# ================================================================ figures
# The same four drawings the portfolio uses, set in the sky as constellations:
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
    L, FLY0, FLY1, CLEAR0, CLEAR1 = 28, 1.5, 17.5, 24.5, 27.0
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
    while count < 300:
        x, y = rng.uniform(44, 356), rng.uniform(34, 252)
        far = np.hypot(x - cx, (y - cy) * 1.25)
        edge = edge_distance(poly, x, y)
        if not inside(poly, x, y) or edge < 10 or rng.random() < (far / 190) ** 1.6:
            continue
        big = count % 30 == 29
        if big and edge < 34:
            continue
        count += 1
        rx = rng.uniform(16, 34) if big else rng.uniform(2.0, 7.6) * (1.25 - far / 260)
        ry = rx * rng.uniform(.34, .7)
        turn = f'rotate({rng.normal(-18, 26):.0f} {x:.1f} {y:.1f})'
        if big:
            glows += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="{turn}" fill="url(#sa)" opacity=".34"/>'
        else:
            tint = ['sa', 'sa', 'sb', 'sb', 'sc', 'sd'][count % 6]
            rings[min(int(far / 150 * 12), 11)].append(
                f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.2f}" ry="{ry:.2f}" transform="{turn}" fill="url(#{tint})" opacity="{rng.uniform(.5, 1):.2f}"/>')
    show = lambda t: A(A.fade([(t, 0), (t + 1.6, 1), (CLEAR0, 1), (CLEAR1, 0)]), 'ease-out')
    cloud = (f'<g style="mix-blend-mode:screen"><g style="{show(FLY1 + .3)}">{glows}</g>'
             + ''.join(f'<g style="{show(FLY1 + .2 + i * .36)}">{"".join(ring)}</g>' for i, ring in enumerate(rings) if ring) + '</g>')

    trail = ''.join(f'<path d="{way_d}" pathLength="1" fill="none" stroke="{FIRST}" stroke-width="{w}" stroke-linecap="round" '
                    f'stroke-opacity="{o}" stroke-dasharray="{d} 3" stroke-dashoffset="-1" '
                    f'style="{A([(0, f"stroke-dashoffset:{d}"), (FLY0, f"stroke-dashoffset:{d}"), (FLY1, f"stroke-dashoffset:{d - 1:.3f}"), (FLY1 + .01, "stroke-dashoffset:-1"), (L, "stroke-dashoffset:-1")])}"/>'
                    for d, w, o in [(.05, 1.5, .3), (.022, 1.7, .6)])
    drone = (f'<g class="motion" opacity="0" style="{A(A.fade([(FLY0 - .4, 0), (FLY0, 1), (FLY1, 1), (FLY1 + .7, 0)]))}">'
             f'<circle r="11" fill="url(#hw)"/><circle r="2.5" fill="#FFF1DF"/>'
             f'<animateMotion dur="{L}s" repeatCount="indefinite" calcMode="linear" path="{way_d}" '
             f'keyTimes="0;{FLY0 / L:.4f};{FLY1 / L:.4f};1" keyPoints="0;0;1;1"/></g>')

    body = (cloud
            + f'<path class="l s" d="{polyline(poly, close=True)}"/><path class="l" stroke-opacity=".62" d="{way_d}"/>'
            + dots([c for c, _ in caps], 2.4, .34) + lit + trail
            + ''.join(star(x, y, 2.1) for x, y in poly) + drone)
    tint = lambda gid, c: (f'<radialGradient id="{gid}"><stop offset="0" stop-color="{c}"/>'
                           f'<stop offset=".5" stop-color="{c}" stop-opacity=".6"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
    return dict(css=A.css(), defs=tint('sa', FIRST) + tint('sb', '#FFE9CF') + tint('sc', '#D9B7C9') + tint('sd', STAR), body=body)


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
           f'<rect x="13" y="{y0 - 21}" width="42" height="42" rx="6" fill="{STAR}" opacity=".13"/>'
           f'<rect x="13" y="{y0 - 21}" width="42" height="42" rx="6" fill="{FIRST}" opacity="0" style="{hold}"/></g>')

    # Three words of speech under an envelope. The recorded shape stays, faint;
    # while the key is held, live bars breathe over it, each at its own pace.
    xs = np.arange(84, 252, 4.8)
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
    T0, STEP, CLEAR = UP + 1.7, .27, 16.8
    rows = [[30, 20, 42], [18, 48, 26], [40, 22, 34], [26, 36, 18], [44, 24, 28], [22, 38]]
    tx, ty, lead, gap = 282, 78, 24.5, 9
    words, ghost, stops = '', '', [(0, f'transform:translate({tx}px,{ty}px)')]
    k = 0
    for r, row in enumerate(rows):
        x = tx
        for wlen in row:
            t = T0 + k * STEP
            y = ty + r * lead
            words += (f'<path class="l" stroke-width="2.4" stroke-opacity=".88" d="M{x:.1f} {y:.1f}h{wlen}" '
                      f'style="{A(A.fade([(t - .02, 0), (t + .06, 1), (CLEAR, 1), (CLEAR + 1.4, 0)]))}"/>')
            ghost += f'M{x:.1f} {y:.1f}h{wlen}'
            x += wlen + gap
            stops += [(t - .02, stops[-1][1]), (t + .06, f'transform:translate({x:.1f}px,{y:.1f}px)')]
            k += 1
    stops += [(CLEAR + 1.4, stops[-1][1]), (CLEAR + 1.5, stops[0][1]), (L, stops[0][1])]
    # At rest (reduced motion) the transcript is complete, so the caret sits after its last word.
    caret = (f'<g style="{A(stops)}" transform="translate({x:.1f} {y:.1f})"><path class="l w bl" stroke-width="1.8" d="M0 -9V9"/></g>')

    land = pulse(A, f'M{xs[-1] + 6:.1f} {y0}H272', 272 - xs[-1] - 6, UP + .6, 44, 14, 1.9)
    body = (f'<path class="l" stroke-opacity=".2" d="M70 {y0}H272"/><path class="l" stroke-width="2.4" stroke-opacity=".13" d="{ghost}"/>'
            + key + wave + land + words + caret)
    css = ''.join(voices) + '.bl{animation:bl 1.1s step-end infinite}@keyframes bl{0%{opacity:1}55%{opacity:.2}}'
    return dict(css=css + A.css(), defs='', body=body)


def fig_ankigpt():
    """A page of notes is read line by line; sparks carry it to a stack of
    cards; a question is written on the front card, then its answer."""
    L, CLEAR0, CLEAR1 = 26, 21.5, 24.0
    A = Anim(L, 'k')
    rows = [(78, 148), (96, 152), (114, 132), (140, 146), (158, 120), (184, 140)]
    page = '<rect class="l s" x="40" y="46" width="128" height="176" rx="4"/>'
    read, sparks, flashes = '', '', ''
    targets = [('M238 106V94H384V186H372', (238, 100)), ('M226 118V106H372V198H360', (226, 112)), (None, (214, 150))]
    for i, (y, x1) in enumerate(rows):
        t = .8 + i * 1.2
        d = f'M60 {y}H{x1}'
        read += (f'<path class="l s" d="{d}"/>'
                 f'<path class="l" d="{d}" pathLength="1" stroke-dasharray="1 1" style="'
                 + A([(0, 'stroke-dashoffset:1;opacity:0'), (t, 'stroke-dashoffset:1;opacity:1'), (t + 1.0, 'stroke-dashoffset:0;opacity:1'),
                      (CLEAR0, 'stroke-dashoffset:0;opacity:1'), (CLEAR1, 'stroke-dashoffset:0;opacity:0'), (L, 'stroke-dashoffset:0;opacity:0')]) + '"/>'
                 + pulse(A, d, x1 - 60, t, (x1 - 60 + 12) / 1.0, 12, 1.9))
        if i % 2:                                        # every second line becomes a card
            outline, (ex, ey) = targets[i // 2]
            arc = [(168 + 2, y), ((170 + ex) / 2, min(y, ey) - 34), (ex - 2, ey)]
            ts = np.linspace(0, 1, 24)[:, None]
            pts = (1 - ts) ** 2 * arc[0] + 2 * (1 - ts) * ts * arc[1] + ts ** 2 * arc[2]
            length = path_length(pts)
            sparks += pulse(A, f'M{arc[0][0]} {arc[0][1]}Q{arc[1][0]:.1f} {arc[1][1]:.1f} {arc[2][0]} {arc[2][1]}', length, t + 1.05, 64, 11, 1.9)
            hit = t + 1.05 + length / 64
            glow = A.fade([(hit - .1, 0), (hit + .25, .95), (hit + 1.8, 0)])
            flashes += (f'<path class="l w" d="{outline}" opacity="0" style="{A(glow)}"/>' if outline else
                        f'<rect class="l w" x="214" y="118" width="146" height="92" rx="5" opacity="0" style="{A(glow)}"/>')
            last = hit
    draw = lambda d, t, dur, cls: (f'<path class="{cls}" d="{d}" pathLength="1" stroke-dasharray="1 1" style="'
                                   + A([(0, 'stroke-dashoffset:1;opacity:0'), (t, 'stroke-dashoffset:1;opacity:1'), (t + dur, 'stroke-dashoffset:0;opacity:1'),
                                        (CLEAR0, 'stroke-dashoffset:0;opacity:1'), (CLEAR1, 'stroke-dashoffset:0;opacity:0'), (L, 'stroke-dashoffset:0;opacity:0')]) + '"/>')
    q0, a0 = last + 1.2, last + 4.0
    cards = ('<path class="l s" d="M238 106V94H384V186H372"/><path class="l s" d="M226 118V106H372V198H360"/>'
             '<rect class="l" x="214" y="118" width="146" height="92" rx="5"/><path class="l s" d="M214 164H360"/>'
             + draw('M232 142H306', q0, 1.1, 'l')
             + draw('M232 187H280', a0, .9, 'l w') + pulse(A, 'M232 187H280', 48, a0, 60 / .9, 12, 2.2, color='#FFF1DF'))
    corners = dots([(40, 46), (168, 46), (168, 222), (40, 222)], 2.6, .9) + dots([(214, 118), (360, 118), (360, 210), (214, 210)], 2.6, .9)
    return dict(css=A.css(), defs='', body=page + read + cards + flashes + sparks + corners)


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
    R = dict(eL=3.0, eR=3.0, br=2.3, aL=1.2, aR=1.2, t1=1.9, t2=2.2, t3=1.9, ab=1.5, tip=1.6)
    legs = [('t1', (263, 104), (292, 88)), ('t2', (238, 96), (254, 62)), ('t3', (196, 100), (168, 78))]     # hub, knee, foot (left)
    wing = [(228, 116), (176, 70), (112, 34)]                                                               # root, mid, tip (left)
    firm = [('eL', 'br'), ('eR', 'br'), ('aL', 'br'), ('aR', 'br'), ('br', 't1'), ('t1', 't2'), ('t2', 't3'), ('t3', 'ab'), ('ab', 'tip')]
    for side, m in (('L', lambda p: p), ('R', flip)):
        for i, (hub, knee, foot) in enumerate(legs):
            N[f'k{i}{side}'], N[f'f{i}{side}'] = m(knee), m(foot)
            R[f'k{i}{side}'], R[f'f{i}{side}'] = 1.1, 1.7
            firm += [(hub, f'k{i}{side}'), (f'k{i}{side}', f'f{i}{side}')]
        for i, pt in enumerate(wing):
            N[f'w{i}{side}'] = m(pt)
            R[f'w{i}{side}'] = [1.2, 1.4, 2.0][i]
        firm += [('t2', f'w0{side}'), (f'w0{side}', f'w1{side}'), (f'w1{side}', f'w2{side}')]
    line = lambda pairs: ''.join(f'M{N[a][0]} {N[a][1]}L{N[b][0]} {N[b][1]}' for a, b in pairs)

    # The atlas drawing: body, eyes, wings with a vein each, in faint line.
    half = ('M232 119C214 76 168 32 120 23C96 19 88 38 100 56C124 90 190 116 232 119Z'      # wing
            'M228 117C190 92 150 60 112 34'                                                  # wing vein
            'M283 131A10 9.5 0 1 1 296 119')                                                 # eye
    mirror = '<g transform="matrix(1 0 0 -1 0 280)">'
    body_d = ('M293 140A16 19 0 1 1 261 140A16 19 0 1 1 293 140Z'                            # head
              'M262 140A34 27 0 1 1 194 140A34 27 0 1 1 262 140Z'                            # thorax
              'M196 140C196 122 176 116 152 117C126 118 104 128 104 140C104 152 126 162 152 163C176 164 196 158 196 140Z'   # abdomen
              'M172 118C176 132 176 148 172 162M148 117C152 132 152 148 148 163M126 122C129 133 129 147 126 158')           # its segments
    atlas = (f'<g class="l" stroke-width="1" stroke-opacity=".26"><path d="{body_d}"/><path d="{half}"/>{mirror}<path d="{half}"/></g></g>')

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
            f'<path class="l" stroke-opacity=".55" d="{line(firm)}"/>{pulses}{stars}</g>')
    return dict(css=A.css(), defs='', body=body)


PROJECTS = [
    dict(key='scanair', fig=fig_scanair, title='ScanAir', line='Drone mission planner', hour=.6,
         desc='A survey area drawn as a constellation. A light flies the serpentine route, capture points come on behind it, '
              'then the site blooms out of Gaussian splats.'),
    dict(key='flow', fig=fig_flow, title='Flow', line='Push-to-talk dictation for Windows', hour=1.2,
         desc='A key is held, speech moves as a waveform, and when the key is released the words land at the cursor.'),
    dict(key='ankigpt', fig=fig_ankigpt, title='AnkiGPT', line='Notes and PDFs into Anki decks', hour=1.8,
         desc='A page of notes is read line by line, sparks carry it to a stack of flashcards, and a question and its answer '
              'are written on the front card.'),
    dict(key='fruitfly', fig=fig_fruitfly, title='Fruit Fly', line='A fly\u2019s neural wiring, in Minecraft', hour=2.4,
         desc='A fruit fly drawn as a constellation of its neurons. Signals start at an eye or the antennae and travel to '
              'the legs and wings.'),
]


def panel(index, mobile=False):
    spec = PROJECTS[index]
    W, H = (600, 446) if mobile else (960, 324)
    sky = sky_at(spec['hour'])
    rng = np.random.default_rng(40 + index + (10 if mobile else 0))
    fig = spec['fig']()
    if mobile:
        scale, fx, fy = .98, 104, 38
        text = (TYPE(spec['title'], 34, 372, 54, 300, track=-.02) + TYPE(spec['line'], 36, 410, 21.5, 400, STAR2))
        quiet = [(fx, fy + 10, fx + 400 * scale, fy + 270 * scale), (20, 318, 470, 428)]
    else:
        scale, fx, fy = 1.0, 66, 24
        tx = 548
        text = (TYPE(spec['title'], tx, 166, 56, 300, track=-.02) + TYPE(spec['line'], tx + 2, 202, 18, 400, STAR2))
        quiet = [(fx, fy + 10, fx + 400 * scale, fy + 270 * scale), (tx - 16, 108, tx + 380, 220)]
    star_css, stars = starfield(rng, W, H, 1250, sky, keep_out=quiet, thin=False, twinkle=8)
    haze = mix(sky['lo'], STAR, .2)
    defs = (sky_gradient('s', sky, horizon=False) + grain() + HALOS + fig['defs']
            + f'<radialGradient id="hz"><stop offset="0" stop-color="{haze}" stop-opacity=".5"/>'
              f'<stop offset="1" stop-color="{haze}" stop-opacity="0"/></radialGradient>')
    body = (f'<rect width="{W}" height="{H}" fill="url(#s)"/>'
            f'<ellipse cx="{fx + 200 * scale:.0f}" cy="{fy + 140 * scale:.0f}" rx="{330 * scale:.0f}" ry="{200 * scale:.0f}" fill="url(#hz)"/>' + stars
            + f'<rect width="{W}" height="{H}" fill="url(#gr)"/>'
            + route(W / 2, 28 if mobile else 30, STOPS, index + 1, sky)
            + f'<g transform="translate({fx} {fy}) scale({scale})">{fig["body"]}</g>' + text)
    return document(W, H, f'{spec["title"]}: {spec["line"]}', spec['desc'], star_css + FIG_CSS + fig['css'], defs, body)


# ================================================================ closing
# Morning, where the flight lands: the contact line from the portfolio.

def closing(mobile=False):
    W, H, vy = (600, 400, 296) if mobile else (960, 320, 232)
    sky = sky_at(5)
    cx = W / 2
    if mobile:
        text = (lines(['Open to co-op terms,', 'contract work and', 'interesting problems.'], cx, 104, 41, 50, wght=300, fill=INK, anchor='middle', track=-.015)
                + TYPE('Email me and I\u2019ll usually reply within a day.', cx, 254, 21, 400, INK2, anchor='middle'))
    else:
        text = (lines(['Open to co-op terms, contract', 'work and interesting problems.'], cx, 104, 40, 49, wght=300, fill=INK, anchor='middle', track=-.015)
                + TYPE('Email me and I\u2019ll usually reply within a day.', cx, 194, 17, 400, INK2, anchor='middle'))
    g_css, dots_ = ground(W, vy, H - vy, sky, K=150 if not mobile else 132, period=8)
    defs = (sky_gradient('s', sky) + grain(strength=.8)
            + f'<linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky["g1"]}"/>'
              f'<stop offset="1" stop-color="{sky["g2"]}"/></linearGradient>'
            + f'<radialGradient id="sun"><stop offset="0" stop-color="{FIRST}" stop-opacity=".8"/>'
              f'<stop offset=".5" stop-color="{FIRST}" stop-opacity=".24"/><stop offset="1" stop-color="{FIRST}" stop-opacity="0"/></radialGradient>'
            + f'<clipPath id="sk"><rect width="{W}" height="{vy}"/></clipPath>')
    body = (f'<rect width="{W}" height="{vy}" fill="url(#s)"/>'
            f'<ellipse class="br" cx="{cx}" cy="{vy}" rx="{W * .56:.0f}" ry="{vy * .52:.0f}" fill="url(#sun)" clip-path="url(#sk)"/>'
            f'<rect y="{vy}" width="{W}" height="{H - vy}" fill="url(#gd)"/>' + dots_
            + f'<rect y="{vy - .5}" width="{W}" height="1" fill="{rgba(sky["line"])}"/>'
            + f'<rect width="{W}" height="{H}" fill="url(#gr)"/>'
            + route(cx, 30, STOPS, STOPS - 1, sky) + text)
    desc = ('Morning, at the end of the flight. Open to co-op terms, contract work and interesting problems. '
            'Email me and I\u2019ll usually reply within a day.')
    css = g_css + '.br{animation:br 9s ease-in-out infinite}@keyframes br{0%,100%{opacity:.72}50%{opacity:1}}'
    return document(W, H, 'Get in touch', desc, css, defs, body)


if __name__ == '__main__':
    write('hero.svg', hero())
    write('hero-mobile.svg', hero(mobile=True))
    for i, spec in enumerate(PROJECTS):
        write(f'projects/{spec["key"]}.svg', panel(i))
        write(f'projects/{spec["key"]}-mobile.svg', panel(i, mobile=True))
    write('contact.svg', closing())
    write('contact-mobile.svg', closing(mobile=True))
