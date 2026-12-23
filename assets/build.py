"""Builds the profile artwork: the twisting Sierpinski pentagon banner and the link plates.
Usage: python build.py <folder with Cinzel[wght].ttf and CormorantGaramond[wght].ttf>"""
import cmath, math, sys, pathlib
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONTS, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parent
BG, INK, BRASS, LINE = '#0e0f11', '#ece6da', '#c9ab6a', '#6f5d38'
PALETTE = ['#d6b779', '#8fc3a4', '#86b3d1', '#a5add9', '#b59ad0', '#d69ab3']  # passion-card colours
cinzel = instantiateVariableFont(TTFont(FONTS / 'Cinzel[wght].ttf'), {'wght': 500})
cinzel_b = instantiateVariableFont(TTFont(FONTS / 'Cinzel[wght].ttf'), {'wght': 600})
cormorant = instantiateVariableFont(TTFont(FONTS / 'CormorantGaramond[wght].ttf'), {'wght': 500})

def text(font, s, size, x, y, track=0.0, smallcaps=None):
    """Outlined text (images on GitHub cannot load web fonts). Returns (path data, width)."""
    glyphs, cmap, upm = font.getGlyphSet(), font.getBestCmap(), font['head'].unitsPerEm
    pen, x0, k = SVGPathPen(glyphs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')), x, size / upm
    for ch in s:
        g = glyphs[cmap[ord(ch)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k + track
    return pen.getCommands(), x - x0 - track

r = 1 / (1 + (1 + 5 ** .5) / 2)
V = [cmath.exp(1j * (math.pi / 2 + 2 * math.pi * j / 5)) for j in range(5)]

def colour(z):
    t = ((math.pi / 2 - cmath.phase(z)) / (2 * math.pi)) % 1 * 6
    i, f = int(t) % 6, t - int(t)
    a, b = ([int(PALETTE[n % 6][k:k + 2], 16) for k in (1, 3, 5)] for n in (i, i + 1))
    return '#' + ''.join(f'{round(p * (1 - f) + q * f):02x}' for p, q in zip(a, b))

def fractal(cx, cy, R, depth, move):
    """Five maps z -> r e^{i theta} z + (1 - r) v_j; theta swings slowly between -30 and 30 degrees."""
    spin = ('<animateTransform attributeName="transform" type="rotate" values="-30;30;-30" keyTimes="0;.5;1" '
            'calcMode="spline" keySplines=".42 0 .58 1;.42 0 .58 1" dur="110s" repeatCount="indefinite"/>') if move else ''
    rot = '<g transform="rotate(-10.3)">' + spin
    at = lambda v: f'translate({(1 - r) * v.real:.4f} {-(1 - r) * v.imag:.4f}) scale({r:.5f})'
    d = 'M' + 'L'.join(f'{v.real:.3f} {-v.imag:.3f}' for v in V) + 'Z'
    defs = f'<g id="k0">{rot}<path d="{d}"/></g></g>'
    for n in range(1, depth - 1):
        defs += f'<g id="k{n}">{rot}' + ''.join(f'<use href="#k{n - 1}" transform="{at(v)}"/>' for v in V) + '</g></g>'
    body = ''
    for v in V:
        body += f'<g transform="{at(v)}">{rot}' + ''.join(
            f'<use href="#k{depth - 2}" transform="{at(u)}" stroke="{colour((1 - r) * v + r * (1 - r) * u)}"/>' for u in V) + '</g></g>'
    return defs, (f'<g transform="translate({cx} {cy}) scale({R})" fill="none" stroke-linejoin="round" '
                  f'stroke-width="{1.15 / (R * r ** depth):.4f}" opacity=".9">{body}</g>')

def banner(move):
    W, H = 1280, 400
    defs, frac = fractal(1000, 217, 184, 5 if not move else 4, move)
    name1, _ = text(cinzel, 'Jakub', 84, 72, 160)
    name2, _ = text(cinzel, 'Mikołajczak', 84, 72, 246)
    tag, tw = text(cormorant, 'An aspiring actuary and mathematical economist', 31, 75, 322)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Jakub Mikołajczak. An aspiring actuary and mathematical economist.">
<defs>{defs}<clipPath id="c"><rect x="14" y="14" width="{W-28}" height="{H-28}" rx="3"/></clipPath>
<linearGradient id="f" x1="640" x2="860" gradientUnits="userSpaceOnUse" y1="0" y2="0"><stop stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient></defs>
<rect width="{W}" height="{H}" rx="8" fill="{BG}"/><g clip-path="url(#c)">{frac}<rect x="0" y="0" width="960" height="{H}" fill="url(#f)"/></g>
<rect x="8.5" y="8.5" width="{W-17}" height="{H-17}" rx="5" fill="none" stroke="{LINE}"/><rect x="14.5" y="14.5" width="{W-29}" height="{H-29}" rx="3" fill="none" stroke="{LINE}" stroke-opacity=".55"/>
<path fill="{INK}" d="{name1}{name2}"/><path fill="none" stroke="{BRASS}" stroke-opacity=".6" d="M75 274.5h{tw:.0f}M75 278.5h{tw:.0f}"/><path fill="{BRASS}" d="{tag}"/></svg>'''

def plate(label):
    H, size = 44, 16
    d, w = text(cinzel_b, label, size, 42, 27.6, .25)
    W = round(w + 62)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}"><rect width="{W}" height="{H}" rx="4" fill="{BG}"/><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="3.5" fill="none" stroke="{LINE}"/><rect x="4.5" y="4.5" width="{W-9}" height="{H-9}" rx="1.5" fill="none" stroke="{LINE}" stroke-opacity=".55"/><path fill="{BRASS}" d="M24 17.5l5 8.7h-10z"/><path fill="{INK}" d="{d}"/></svg>'''

(OUT / 'banner.svg').write_text(banner(True), encoding='utf8')
(OUT / 'banner-still.svg').write_text(banner(False), encoding='utf8')
for f, l in {'website': 'Website', 'research': 'Research', 'lecture-notes': 'Lecture notes', 'cv': 'CV', 'linkedin': 'LinkedIn'}.items():
    (OUT / f'plate-{f}.svg').write_text(plate(l), encoding='utf8')
