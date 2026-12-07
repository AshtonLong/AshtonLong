"""Shared drawing code for the night-flight profile graphics.

Every graphic is a window onto one sky, the same one ashtonlong.github.io flies
through: night, high cloud, pre-dawn, first light, morning. This module holds
that sky, its stars and grain, the ground of capture points in perspective,
and type set in Jost as vector outlines.
"""
from __future__ import annotations

import base64
import io
from html import escape
from pathlib import Path

import numpy as np
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image

HERE = Path(__file__).resolve().parent
FONT = HERE / 'fonts' / 'Jost.ttf'

STAR, STAR2, INK, INK2, FIRST = '#F2F5F9', '#B9C3D3', '#0E1726', '#344055', '#EFC9A0'

# The sky's keyframes, copied from the portfolio: z zenith, u upper sky, lo low
# sky, b the colour at the horizon and bw its height (% of the sky), g1/g2 the
# ground at the horizon and at the bottom edge, dot/line the capture points and
# the horizon line, stars how much of the starfield is still visible.
SKY = [
    dict(z='#0A1424', u='#0B172A', lo='#122140', b='#1C2C4C', bw=12, g1='#0B1527', g2='#050B16',
         dot=(242, 245, 249, .5), line=(242, 245, 249, .22), stars=1.0),     # 0 night
    dict(z='#0B1830', u='#0F1F3A', lo='#1B2A4A', b='#2A3A5E', bw=12, g1='#0F1A2F', g2='#060D1A',
         dot=(242, 245, 249, .5), line=(242, 245, 249, .24), stars=1.0),     # 1 high cloud
    dict(z='#13213E', u='#1C2C4C', lo='#33375E', b='#4B4370', bw=14, g1='#181D35', g2='#0A1020',
         dot=(242, 245, 249, .46), line=(242, 245, 249, .26), stars=.85),    # 2 pre-dawn
    dict(z='#1A2847', u='#28335A', lo='#4B4370', b='#EFC9A0', bw=6, g1='#272840', g2='#0F1526',
         dot=(242, 245, 249, .44), line=(239, 201, 160, .5), stars=.6),      # 3 first light
    dict(z='#7A8BAD', u='#A3ADC6', lo='#D9C4BC', b='#EFC9A0', bw=16, g1='#5E5C77', g2='#363E5C',
         dot=(242, 245, 249, .36), line=(239, 201, 160, .45), stars=.1),     # 4 sunrise
    dict(z='#CDD8E5', u='#DCE4EC', lo='#E5E4E3', b='#EED9C3', bw=12, g1='#CAD2DC', g2='#B1BCCA',
         dot=(14, 23, 38, .4), line=(14, 23, 38, .2), stars=0.0),            # 5 morning
]


# ---------------------------------------------------------------- colour

def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def hexs(c):
    return '#' + ''.join(f'{int(round(v)):02X}' for v in np.clip(c, 0, 255))


def mix(a, b, t):
    return hexs(rgb(a) + (rgb(b) - rgb(a)) * t)


def rgba(c):
    r, g, b, a = c
    return f'rgba({r:.0f},{g:.0f},{b:.0f},{num(a)})'


PHASES = ['Night', 'Late night', 'High cloud', 'Moonset', 'Pre-dawn', 'Blue hour', 'First light', 'Daybreak', 'Sunrise']


def phase(stop):
    """The name of the sky at this stop on the route, for the label opposite
    each chapter. Every graphic is one stop, so no two share a name."""
    return PHASES[stop]


def sky_at(hour):
    """The sky at a fractional hour between the keyframes above."""
    i = min(int(hour), len(SKY) - 2)
    t = hour - i
    a, b = SKY[i], SKY[i + 1]
    out = {k: mix(a[k], b[k], t) for k in ('z', 'u', 'lo', 'b', 'g1', 'g2')}
    for k in ('bw', 'stars'):
        out[k] = a[k] + (b[k] - a[k]) * t
    for k in ('dot', 'line'):
        out[k] = tuple(np.array(a[k]) + (np.array(b[k]) - np.array(a[k])) * t)
    return out


# ---------------------------------------------------------------- numbers

def num(v, places=2):
    out = f'{v:.{places}f}'.rstrip('0').rstrip('.')
    if out.startswith('0.'):
        out = out[1:]
    elif out.startswith('-0.'):
        out = '-' + out[2:]
    return out if out not in ('', '-') else '0'


def pct(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.') or '0'


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- type

class Type:
    """Jost set as vector outlines; GitHub will not load fonts inside images."""

    def __init__(self):
        self.face = hb.Face(hb.Blob.from_file_path(str(FONT)))
        self.fonts = {}

    def _shape(self, text, wght):
        if wght not in self.fonts:
            font = hb.Font(self.face)
            font.set_variations({'wght': wght})
            self.fonts[wght] = font
        font = self.fonts[wght]
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf, {'kern': True, 'liga': True})
        return font, buf

    def width(self, text, size, wght=400, track=0.0):
        _, buf = self._shape(text, wght)
        n = len(buf.glyph_positions)
        return sum(p.x_advance for p in buf.glyph_positions) * size / self.face.upem + track * size * max(n - 1, 0)

    def __call__(self, text, x, y, size, wght=400, fill=STAR, anchor='start', track=0.0, attrs=''):
        font, buf = self._shape(text, wght)
        s = size / self.face.upem
        x -= {'start': 0, 'middle': 0.5, 'end': 1}[anchor] * self.width(text, size, wght, track)
        pen = SVGPathPen(None, ntos=lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'))
        cursor = 0.0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            font.draw_glyph_with_pen(info.codepoint, TransformPen(pen, (s, 0, 0, -s, x + cursor + pos.x_offset * s, y - pos.y_offset * s)))
            cursor += pos.x_advance * s + track * size
        return f'<path d="{pen.getCommands()}" fill="{fill}"{attrs}/>'


TYPE = Type()


# ---------------------------------------------------------------- sky

def grain(seed=3, size=88, strength=1.0):
    """A tile of fine film grain: breaks up gradient banding and adds tooth.
    Drawn at twice the tile's size so it stays fine on dense screens."""
    rng = np.random.default_rng(seed)
    v = rng.normal(0, 1, (size * 2, size * 2))
    level = np.clip(np.round(np.abs(v) * 1.6), 0, 3).astype(np.uint8)          # four alpha steps keep the PNG small
    px = np.zeros((size * 2, size * 2, 4), np.uint8)
    px[..., :3] = np.where(v[..., None] > 0, 255, 0)
    px[..., 3] = (level * 7 * strength).clip(0, 255)
    out = io.BytesIO()
    Image.fromarray(px, 'RGBA').save(out, 'PNG', optimize=True)
    uri = 'data:image/png;base64,' + base64.b64encode(out.getvalue()).decode()
    return (f'<pattern id="gr" width="{size}" height="{size}" patternUnits="userSpaceOnUse">'
            f'<image width="{size}" height="{size}" href="{uri}"/></pattern>')


def sky_gradient(gid, sky, horizon=True):
    """Vertical gradient for a sky rectangle. With a horizon the colour band sits
    on it; without one the panel looks up into open sky."""
    if horizon:
        stops = [(0, sky['z']), (50, sky['u']), (100 - sky['bw'], sky['lo']), (100, sky['b'])]
    else:
        stops = [(0, sky['z']), (46, sky['u']), (100, sky['lo'])]
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            + ''.join(f'<stop offset="{o}%" stop-color="{c}"/>' for o, c in stops) + '</linearGradient>')


def sky_slice(gid, h0, h1):
    """A vertical gradient for a panel that is a slice of one long sky, from the
    upper sky at hour h0 to the upper sky at hour h1. Stacked panels meet edge to
    edge in colour."""
    top, bottom = sky_at(h0), sky_at(h1)
    # How far into the dawn each edge is: the panels step warmer, a little more each one.
    w0, w1 = (float(np.clip(h / 2.8, 0, 1)) for h in (h0, h1))
    a = mix(mix(top['z'], top['u'], .6), top['lo'], .4 * w0)
    b = mix(mix(bottom['z'], bottom['u'], .6), bottom['lo'], .4 * w1)
    mid = mix(mix(a, b, .5), top['lo'], .18 + .2 * w0)
    low = mix(b, mix(bottom['lo'], bottom['b'], .4 * w1), .25 + .6 * w1)
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/>'
            f'<stop offset=".5" stop-color="{mid}"/><stop offset=".86" stop-color="{b}"/><stop offset="1" stop-color="{low}"/></linearGradient>')


def starfield(rng, w, h, density, sky, keep_out=(), thin=True, twinkle=10):
    """Static, seeded stars: mostly faint, a few bright. Thickest at the top and
    thinning toward the bottom edge when thin is set. A handful twinkle slowly.

    keep_out is a list of (x0, y0, x1, y1) boxes where stars stay faint, so
    they never sit behind type."""
    vis = sky['stars']
    if vis <= 0.01:
        return '', ''
    n = int(w * h / density)
    x, y, m = rng.uniform(0, w, n), rng.uniform(0, h, n), rng.random(n)
    a = (.12 + .68 * m ** 4) * vis
    if thin:
        a *= 1 - smooth((y / h - .25) / .75) * .9
    r = .42 + .82 * m ** 4
    for x0, y0, x1, y1 in keep_out:
        inside = (x > x0) & (x < x1) & (y > y0) & (y < y1)
        a = np.where(inside, np.minimum(a, .16), a)
        r = np.where(inside, np.minimum(r, .55), r)
    keep = a > .04
    x, y, a, r = x[keep], y[keep], a[keep], r[keep]

    order = np.argsort(-a)
    movers = set(order[:twinkle].tolist())
    buckets = {}
    for i in range(len(x)):
        if i in movers:
            continue
        key = (round(r[i] * 2 / .25) * .25, round(a[i] / .08) * .08)       # stroke width, opacity
        buckets.setdefault(key, []).append(f'M{x[i]:.1f} {y[i]:.1f}h.01')
    out = ''.join(f'<path d="{"".join(d)}" stroke-width="{num(sw)}" opacity="{num(op)}"/>'
                  for (sw, op), d in sorted(buckets.items()))
    out = f'<g fill="none" stroke="{STAR}" stroke-linecap="round">{out}</g>'
    tw = ''
    for i in movers:
        dur = rng.uniform(5.5, 9.5)
        ri, spikes = r[i] * 1.15, ''
        if r[i] > 1.0:
            arm = ri * 5.5
            spikes = (f'<path d="M{x[i] - arm:.1f} {y[i]:.1f}h{arm * 2:.1f}M{x[i]:.1f} {y[i] - arm:.1f}v{arm * 2:.1f}" '
                      f'stroke="{STAR}" stroke-width=".5" stroke-opacity=".34"/>'
                      f'<circle cx="{x[i]:.1f}" cy="{y[i]:.1f}" r="{ri * 4:.1f}" fill="url(#h)" opacity=".7"/>')
        tw += (f'<g opacity="{num(a[i])}" style="animation:tw {dur:.1f}s ease-in-out {-rng.uniform(0, dur):.1f}s infinite">{spikes}'
               f'<circle cx="{x[i]:.1f}" cy="{y[i]:.1f}" r="{num(ri)}" fill="{STAR}"/></g>')
    css = '@keyframes tw{0%,100%{opacity:.3}50%{opacity:1}}'
    return css, out + tw


def ground(w, vy, gh, sky, K=150.0, G=.3, far=9.0, period=8.0, ratio=1.5, size=1.0, vx=None, runway=None):
    """The ground of capture points: a grid of dots on a plane, in perspective,
    drifting toward the viewer one row per period.

    A row at depth dz is the unit row scaled by 1/dz about the vanishing point,
    so each row is one path under one scale animation; the stroke width is
    animated against the scale to keep dots the size the portfolio draws them.
    K is F*H in pixels: a row sits K/dz below the horizon."""
    vx = w / 2 if vx is None else vx
    col = sky['dot']
    stroke = f'rgb({col[0]:.0f},{col[1]:.0f},{col[2]:.0f})'
    step = ratio * K
    alpha = lambda dz: col[3] * (1 - smooth((dz - 1.2) / (far - 1.2)))
    radius = lambda dz: np.clip(2 * size / np.sqrt(dz), .5, 2.4 * size)
    taus = np.array([0, .2, .4, .6, .8, 1.0])
    css, rows, lit = [], [], []
    k0 = int(np.ceil(K / ((gh + 4) * G)))
    for k in range(k0, int(far / G) + 2):
        d0 = k * G
        dz = np.maximum(d0 - G * taus, 1e-3)
        cols = int(np.ceil((w / 2 + 6) * d0 / step + .5))
        centre = (-1, 0) if runway else ()
        d = ''.join(f'M{(c + .5) * step:.1f} {K:.1f}h.01' for c in range(-cols, cols) if c not in centre)
        state = lambda z: f'transform:scale({1 / z:.4f});stroke-width:{2 * radius(z) * z:.3f}px;opacity:{num(alpha(z), 3)}'
        css.append(f'@keyframes g{k}{{' + ''.join(f'{pct(t * 100)}%{{{state(z)}}}' for t, z in zip(taus, dz)) + '}')
        rows.append(f'<path d="{d}" style="{state(dz[0])};animation-name:g{k}"/>')
        if runway:                                      # approach lights: larger and brighter than the ground around them
            bright = lambda z: (f'transform:scale({1 / z:.4f});stroke-width:{3.2 * radius(z) * z:.3f}px;'
                                f'opacity:{num(min(1, alpha(z) * 2.4), 3)}')
            css.append(f'@keyframes r{k}{{' + ''.join(f'{pct(t * 100)}%{{{bright(z)}}}' for t, z in zip(taus, dz)) + '}')
            lit.append(f'<path d="M{-.5 * step:.1f} {K:.1f}h.01M{.5 * step:.1f} {K:.1f}h.01" style="{bright(dz[0])};animation-name:r{k}"/>')
    css.append(f'.gd path{{animation:{num(period)}s linear infinite}}')
    svg = (f'<g class="gd" transform="translate({vx:.1f} {vy:.1f})" fill="none" stroke="{stroke}" '
           f'stroke-linecap="round">{"".join(rows)}</g>')
    if runway:
        svg += (f'<g class="gd rw" transform="translate({vx:.1f} {vy:.1f})" fill="none" stroke="{runway}" '
                f'stroke-linecap="round">{"".join(lit)}</g>')
    return ''.join(css), svg


STOPS = 9          # hero, five projects, toolkit, activity, contact: the dots in the route bar


def route(cx, y, n, at, sky, gap=30, color=None):
    """The flight's route bar, as on the portfolio: one dot per stop, the
    current one lit."""
    r, g, b, _ = sky['dot']
    c = color or f'rgb({r:.0f},{g:.0f},{b:.0f})'
    x0 = cx - gap * (n - 1) / 2
    here = x0 + gap * at
    out = (f'<path d="M{x0 - 16:.1f} {y}H{here:.1f}" stroke="{c}" stroke-opacity=".55"/>'
           f'<path d="M{here:.1f} {y}H{x0 + gap * (n - 1) + 16:.1f}" stroke="{c}" stroke-opacity=".18"/>')
    for i in range(n):
        x = x0 + i * gap
        if i == at:
            out += (f'<circle cx="{x:.1f}" cy="{y}" r="9" fill="{c}" opacity=".12"/><circle cx="{x:.1f}" cy="{y}" r="5.2" fill="none" '
                    f'stroke="{c}" stroke-opacity=".5"/><circle cx="{x:.1f}" cy="{y}" r="2.6" fill="{c}"/>')
        else:
            out += f'<circle cx="{x:.1f}" cy="{y}" r="{1.8 if i < at else 1.5}" fill="{c}" opacity="{".85" if i < at else ".34"}"/>'
    return out


def caps(text, x, y, size, fill=STAR2, anchor='start', opacity=1.0, track=.16):
    """A small tracked uppercase label: the chapter and meta lines on each panel."""
    return TYPE(text.upper(), x, y, size, 400, fill, anchor=anchor, track=track,
                attrs=f' opacity="{num(opacity)}"' if opacity < 1 else '')


def arrow(x, y, size, color, kind='e', width=1.2, opacity=1.0):
    """A thin drawn arrow; Jost has no arrow glyphs. kind e points right, ne up and right."""
    s = size
    if kind == 'e':
        d = f'M{x:.1f} {y:.1f}h{s:.1f}M{x + s * .62:.1f} {y - s * .38:.1f}L{x + s:.1f} {y:.1f}L{x + s * .62:.1f} {y + s * .38:.1f}'
    else:
        d = f'M{x:.1f} {y:.1f}L{x + s * .8:.1f} {y - s * .8:.1f}M{x + s * .3:.1f} {y - s * .8:.1f}H{x + s * .8:.1f}V{y - s * .3:.1f}'
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{num(width)}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{num(opacity)}"/>')


# ---------------------------------------------------------------- figures

HALOS = ('<radialGradient id="h"><stop offset="0" stop-color="#F2F5F9" stop-opacity=".6"/>'
         '<stop offset=".3" stop-color="#F2F5F9" stop-opacity=".16"/><stop offset="1" stop-color="#F2F5F9" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="hw"><stop offset="0" stop-color="#EFC9A0" stop-opacity=".75"/>'
         '<stop offset=".3" stop-color="#EFC9A0" stop-opacity=".2"/><stop offset="1" stop-color="#EFC9A0" stop-opacity="0"/></radialGradient>')


def star(x, y, r, warm=False, halo=5.0, attrs=''):
    """A bright star: a crisp core in a soft halo. warm draws it in first light."""
    fill, grad = (FIRST, 'hw') if warm else (STAR, 'h')
    out = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * halo:.1f}" fill="url(#{grad})"/>' if halo else ''
    out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{num(r)}" fill="{fill}"/>'
    return f'<g{attrs}>{out}</g>' if attrs else out


class Anim:
    """One looping timeline. Keyframes are written as (seconds, declarations)
    stops and identical ones are shared."""

    def __init__(self, period, prefix):
        self.L, self.prefix, self.rules = period, prefix, {}

    def name(self, stops):
        body = ''.join(f'{pct(t / self.L * 100)}%{{{decl}}}' for t, decl in stops)
        return self.rules.setdefault(body, f'{self.prefix}{len(self.rules)}')

    def __call__(self, stops, ease='linear'):
        """A style attribute running these stops once per loop."""
        return f'animation:{self.name(stops)} {num(self.L)}s {ease} infinite'

    def fade(self, points, lo=0.0):
        """Opacity stops from (seconds, value) points, padded to the loop."""
        pts = sorted(points)
        if pts[0][0] > 0:
            pts.insert(0, (0, pts[-1][1] if pts[-1][0] >= self.L else lo))
        if pts[-1][0] < self.L:
            pts.append((self.L, pts[0][1]))
        return [(t, f'opacity:{num(v)}') for t, v in pts]

    def css(self):
        return ''.join(f'@keyframes {n}{{{b}}}' for b, n in self.rules.items())


def pulse(anim, d, length, t0, speed, dash, width=1.6, opacity=1.0, color=FIRST):
    """A short light travelling once per loop along path d, from t0, at speed px/s."""
    a = dash / length
    travel = (length + dash) / speed
    # Parked just clear of either end: a dash that only touches an endpoint
    # still draws its round cap there, a stray dot.
    before, after = a + .03, -1.03
    stops = [(0, f'stroke-dashoffset:{before:.4f}'), (t0, f'stroke-dashoffset:{before:.4f}'),
             (t0 + travel, f'stroke-dashoffset:{after:.4f}'), (anim.L, f'stroke-dashoffset:{after:.4f}')]
    return (f'<path d="{d}" pathLength="1" fill="none" stroke="{color}" stroke-width="{num(width)}" stroke-linecap="round" '
            f'stroke-opacity="{num(opacity)}" stroke-dasharray="{a:.4f} 3" stroke-dashoffset="{after}" style="{anim(stops)}"/>')


def polyline(points, close=False):
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in points) + ('Z' if close else '')


def path_length(points):
    p = np.asarray(points, float)
    return float(np.hypot(*np.diff(p, axis=0).T).sum())


# ---------------------------------------------------------------- svg

def document(w, h, title, desc, css, defs, body, radius=10, edge=None):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d">\n<title id="t">{escape(title)}</title>\n<desc id="d">{escape(desc)}</desc>\n'
            f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.motion{{display:none}}}}</style>\n'
            f'<defs><clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>{defs}</defs>\n'
            f'<g clip-path="url(#frame)">{body}</g>\n'
            + (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{radius - .5}" fill="none" stroke="{edge}"/>\n' if edge else '')
            + '</svg>\n')
