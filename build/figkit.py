"""Reusable organ shapes for schematic panels (all drawn, not real scans)."""
import math
from sono import Panel, tone


def fig(key, attach, chapter, title, panels, caption, cols=None):
    return {"key": key, "attach": attach, "chapter": chapter, "title": title,
            "panels": [p.svg() if isinstance(p, Panel) else p for p in panels],
            "caption": caption, "cols": cols or len(panels)}


def g(p, inner, tx=0, ty=0, rot=0, cx=0, cy=0):
    p.tissue.append(f'<g transform="translate({tx},{ty}) rotate({rot} {cx} {cy})">{inner}</g>')


def E(cx, cy, rx, ry, t, stroke=None, sw=1.5):
    s = f' stroke="{tone(stroke)}" stroke-width="{sw}"' if stroke else ""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{tone(t)}"{s}/>'


def kidney(p, cx, cy, rx=72, ry=33, rot=0, cortex="lowiso", sinus="hyper", hydro=0,
           thin=False, small=1.0, pyramids=True, capsule="bright"):
    rx, ry = rx * small, ry * small
    parts = [E(cx, cy, rx, ry, cortex, stroke=capsule, sw=2)]
    if thin:
        parts = [E(cx, cy, rx, ry, cortex, stroke=capsule, sw=2)]
    # medullary pyramids
    if pyramids and hydro < 3:
        for k in range(7):
            a = math.pi * (0.12 + 0.76 * k / 6)
            for sgn in (1, -1):
                px = cx - rx * 0.62 * math.cos(a)
                py = cy + sgn * ry * 0.58 * math.sin(a)
                parts.append(E(px, py, rx * 0.085, ry * 0.15, "hypo"))
    sx, sy = rx * (0.5 if not thin else 0.62), ry * (0.42 if not thin else 0.55)
    parts.append(E(cx, cy, sx, sy, sinus))
    if hydro == 1:
        parts.append(E(cx, cy, sx * 0.75, ry * 0.08, "anechoic"))
    elif hydro == 2:
        parts.append(E(cx + rx * 0.08, cy, sx * 0.55, ry * 0.2, "anechoic"))
        for k in (-1, 0, 1):
            parts.append(E(cx - rx * 0.3 + k * 4, cy + k * ry * 0.22, rx * 0.08, ry * 0.07, "anechoic"))
    elif hydro == 3:
        parts.append(E(cx + rx * 0.1, cy, sx * 0.6, ry * 0.3, "anechoic"))
        for k, (dx, dy) in enumerate([(-0.45, -0.4), (-0.5, 0.0), (-0.45, 0.4), (0.0, -0.5), (0.05, 0.5)]):
            parts.append(E(cx + dx * rx, cy + dy * ry, rx * 0.14, ry * 0.2, "anechoic"))
    elif hydro == 4:
        parts = [E(cx, cy, rx, ry, cortex, stroke=capsule, sw=2), E(cx, cy, rx * 0.9, ry * 0.8, "anechoic")]
        for dx in (-0.45, 0.0, 0.45):
            parts.append(f'<line x1="{cx + dx * rx}" y1="{cy - ry * 0.75}" x2="{cx + dx * rx * 0.6}" y2="{cy - ry * 0.25}" stroke="{tone("iso")}" stroke-width="2"/>')
    g(p, "".join(parts), rot=rot, cx=cx, cy=cy)


def liver_field(p, t="iso", wall=True, y_top=None):
    y = p.wall() if wall else 6
    p.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", t)
    return y


def diaphragm(p, y=225, curve=18):
    p.line([(-20, y + 10), (80, y - curve / 2), (160, y - curve), (240, y - curve / 2), (340, y + 10)], "bright", 4)


def gb(p, cx=165, cy=120, rx=62, ry=26, rot=-12, wall=1.6, wall_t="hyper", inner="anechoic"):
    p.ellipse(cx, cy, rx + wall, ry + wall, wall_t, rot=rot)
    p.ellipse(cx, cy, rx, ry, inner, rot=rot)


def bladder(p, cx=160, cy=110, w=180, h=110, r=40, wall=3, wall_t="hyper", inner="anechoic"):
    x, y = cx - w / 2, cy - h / 2
    p.raw(f'<rect x="{x - wall}" y="{y - wall}" width="{w + 2 * wall}" height="{h + 2 * wall}" rx="{r + wall}" fill="{tone(wall_t)}"/>')
    p.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{tone(inner)}"/>')


def testis(p, cx=160, cy=125, rx=85, ry=50, t="hiiso", mediastinum=True):
    p.ellipse(cx, cy, rx + 2, ry + 2, "bright")
    p.ellipse(cx, cy, rx, ry, t)
    if mediastinum:
        p.line([(cx - rx * 0.6, cy + ry * 0.55), (cx + rx * 0.2, cy + ry * 0.75)], "bright", 3)


def uterus_sag(p, cx=170, cy=120, scale=1.0, endo=6, endo_t="hyper", t="lowiso", flexion=-8):
    s = scale
    d = (f"M{cx - 95 * s},{cy + 18 * s} C{cx - 70 * s},{cy + 30 * s} {cx - 30 * s},{cy + 48 * s} {cx + 25 * s},{cy + 48 * s} "
         f"C{cx + 80 * s},{cy + 48 * s} {cx + 100 * s},{cy + 25 * s} {cx + 100 * s},{cy} "
         f"C{cx + 100 * s},{cy - 30 * s} {cx + 70 * s},{cy - 48 * s} {cx + 25 * s},{cy - 48 * s} "
         f"C{cx - 25 * s},{cy - 48 * s} {cx - 70 * s},{cy - 22 * s} {cx - 95 * s},{cy - 12 * s} Z")
    inner = f'<path d="{d}" fill="{tone(t)}" stroke="{tone("hyper")}" stroke-width="1.5"/>'
    if endo:
        inner += (f'<path d="M{cx - 90 * s},{cy + 3 * s} C{cx - 40 * s},{cy + 4 * s} {cx + 20 * s},{cy} {cx + 72 * s},{cy - 4 * s}" '
                  f'fill="none" stroke="{tone(endo_t)}" stroke-width="{endo}" stroke-linecap="round"/>')
    g(p, inner, rot=flexion, cx=cx, cy=cy)


def ovary(p, cx, cy, rx=40, ry=28, follicles=None, t="lowiso"):
    p.ellipse(cx, cy, rx, ry, t, stroke=tone("hiiso"), sw=1.2)
    for (fx, fy, fr) in (follicles or []):
        p.ellipse(cx + fx, cy + fy, fr, fr * 0.9, "anechoic")


def ribs(p, xs, y=22, r=14):
    for x in xs:
        p.shadow(x, y + r * 0.6, r * 1.8, 0.92)
        p.raw(f'<path d="M{x - r},{y + 4} A{r},{r * 0.7} 0 0 1 {x + r},{y + 4}" fill="none" stroke="{tone("bright")}" stroke-width="3.5"/>')


def doppler_box(p, x, y, w, h):
    p.raw(f'<path d="M{x},{y} h{w} v{h} h{-w} Z" fill="none" stroke="#e8e8e8" stroke-width="1" stroke-dasharray="4 3"/>', crisp=True)
