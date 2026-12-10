"""Tiny SVG engine for *schematic* (drawn) ultrasound-style teaching panels.

Every panel produced here is a hand-built schematic, never a real scan; the
builder always captions them "Schematic illustration (drawn) – not a real scan".
"""
import math
import itertools

_uid = itertools.count(1)

TONES = {
    "anechoic": "#0b0b0b",
    "hypo": "#4a4a4a",
    "lowiso": "#5e5e5e",
    "iso": "#727272",
    "hiiso": "#8a8a8a",
    "hyper": "#aaaaaa",
    "bright": "#e6e6e6",
    "fat": "#9a9a9a",
}


def tone(t):
    return TONES.get(t, t)


class Panel:
    W, H = 320, 250

    def __init__(self, probe="curvi", title="", plane="", marker="", label=None, depth_cm=None):
        self.probe = probe
        self.title = title
        self.plane = plane
        self.marker = marker
        self.label = label  # NORMAL / ABNORMAL
        self.tissue = []   # elements under speckle filter
        self.overlay = []  # crisp elements (unclipped: arrows, text)
        self.cover = []    # crisp, clipped to field (colour Doppler)
        self.id = f"p{next(_uid)}"
        self.depth_cm = depth_cm
        if probe == "curvi":
            self.apex, self.r_in, self.r_out, self.ang = (160, -110), 118, 360, 29
        elif probe == "phased":
            self.apex, self.r_in, self.r_out, self.ang = (160, 6), 4, 244, 38
        else:  # linear
            self.apex = None

    # ---------- geometry helpers ----------
    def field_path(self):
        if self.apex is None:
            return "M18,8 H302 V246 H18 Z"
        ax, ay = self.apex
        a = math.radians(self.ang)
        p = lambda r, s: (ax + s * r * math.sin(a), ay + r * math.cos(a))
        x1, y1 = p(self.r_in, -1)
        x2, y2 = p(self.r_in, 1)
        x3, y3 = p(self.r_out, 1)
        x4, y4 = p(self.r_out, -1)
        return (f"M{x1:.1f},{y1:.1f} A{self.r_in},{self.r_in} 0 0 0 {x2:.1f},{y2:.1f} "
                f"L{x3:.1f},{y3:.1f} A{self.r_out},{self.r_out} 0 0 1 {x4:.1f},{y4:.1f} Z")

    def _beam(self, x, y, far=True):
        """Polygon edge point continuing the beam through (x,y) to far field."""
        if self.apex is None:
            return (x, 260)
        ax, ay = self.apex
        dx, dy = x - ax, y - ay
        L = math.hypot(dx, dy)
        return (ax + dx / L * (self.r_out + 30), ay + dy / L * (self.r_out + 30))

    def _band(self, x, y, w):
        a = (x - w / 2, y)
        b = (x + w / 2, y)
        c = self._beam(*b)
        d = self._beam(*a)
        return f"M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f} L{c[0]:.1f},{c[1]:.1f} L{d[0]:.1f},{d[1]:.1f} Z"

    # ---------- tissue primitives ----------
    def wall(self, y0=6, skin=5, fat=10, muscle=12):
        """Anterior body wall: bright skin, hypoechoic fat, striated muscle."""
        W = self.W + 40
        self.tissue.append(f'<rect x="-20" y="{y0 - 20}" width="{W}" height="{20 + skin}" fill="{tone('hyper')}"/>')
        self.tissue.append(f'<rect x="-20" y="{y0 + skin}" width="{W}" height="{fat}" fill="{tone('hypo')}"/>')
        y = y0 + skin + fat
        self.tissue.append(f'<rect x="-20" y="{y}" width="{W}" height="{muscle}" fill="{tone('lowiso')}"/>')
        for k in range(3):
            yy = y + 2 + k * muscle / 3
            self.tissue.append(f'<line x1="-20" y1="{yy:.1f}" x2="{W}" y2="{yy + 2:.1f}" stroke="{tone('hyper')}" stroke-width="1"/>')
        self.tissue.append(f'<rect x="-20" y="{y + muscle}" width="{W}" height="2" fill="{tone('bright')}"/>')
        return y + muscle + 2

    def bg(self, t="hypo"):
        self.tissue.append(f'<path d="{self.field_path()}" fill="{tone(t)}"/>')
        return self

    def ellipse(self, cx, cy, rx, ry, t="iso", stroke=None, sw=2, rot=0):
        s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        tr = f' transform="rotate({rot} {cx} {cy})"' if rot else ""
        self.tissue.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{tone(t)}"{s}{tr}/>')
        return self

    def path(self, d, t="iso", stroke=None, sw=2, fill_opacity=1):
        s = f' stroke="{tone(stroke)}" stroke-width="{sw}"' if stroke else ""
        self.tissue.append(f'<path d="{d}" fill="{tone(t) if t != "none" else "none"}" fill-opacity="{fill_opacity}"{s} stroke-linejoin="round"/>')
        return self

    def line(self, pts, t="bright", w=2, dash=None):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.tissue.append(f'<path d="{d}" fill="none" stroke="{tone(t)}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{da}/>')
        return self

    def tube(self, pts, w=8, t="anechoic", wall="hyper", wall_w=1.6):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        if wall:
            self.tissue.append(f'<path d="{d}" fill="none" stroke="{tone(wall)}" stroke-width="{w + 2 * wall_w}" stroke-linecap="round" stroke-linejoin="round"/>')
        self.tissue.append(f'<path d="{d}" fill="none" stroke="{tone(t)}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
        return self

    def shadow(self, x, y, w, strength=0.85):
        self.tissue.append(f'<path d="{self._band(x, y, w)}" fill="#000" fill-opacity="{strength}"/>')
        return self

    def enhance(self, x, y, w, strength=0.35):
        self.tissue.append(f'<path d="{self._band(x, y, w)}" fill="#fff" fill-opacity="{strength}"/>')
        return self

    def cyst(self, cx, cy, rx, ry, enhance=True, wall="hyper", inner="anechoic", rot=0):
        if enhance:
            self.enhance(cx, cy + ry * 0.6, rx * 1.7, 0.28)
        self.ellipse(cx, cy, rx, ry, inner, stroke=tone(wall), sw=1.5, rot=rot)
        return self

    def stone(self, cx, cy, r=7, shadow=True, sw=None):
        if shadow:
            self.shadow(cx, cy, 2 * r * 0.95)
        self.tissue.append(
            f'<path d="M{cx - r},{cy} A{r},{r * 0.8} 0 0 1 {cx + r},{cy}" fill="none" stroke="#f4f4f4" stroke-width="{sw or max(2.5, r * 0.55)}" stroke-linecap="round"/>')
        return self

    def dots(self, pts, r=1.6, t="bright"):
        for x, y in pts:
            self.tissue.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{tone(t)}"/>')
        return self

    def comet(self, x, y, length=18, w=3):
        self.tissue.append(
            f'<path d="M{x - w / 2},{y} L{x + w / 2},{y} L{x},{y + length} Z" fill="#f0f0f0" fill-opacity="0.9"/>')
        return self

    def bline(self, x, y):
        p2 = self._beam(x, y)
        self.tissue.append(
            f'<path d="M{x - 2.5},{y} L{x + 2.5},{y} L{p2[0] + 2.5},{p2[1]} L{p2[0] - 2.5},{p2[1]} Z" fill="#f2f2f2" fill-opacity="0.85"/>')
        return self

    def mass(self, cx, cy, rx, ry, t="hypo", halo=False, irregular=False, seed=1):
        if halo:
            self.ellipse(cx, cy, rx + 5, ry + 5, "hypo")
        if irregular:
            pts = []
            n = 18
            for i in range(n):
                a = 2 * math.pi * i / n
                k = 1 + 0.22 * math.sin(i * 2.7 + seed) * (1 if i % 2 else -0.6)
                pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
            self.path(d, t)
        else:
            self.ellipse(cx, cy, rx, ry, t)
        return self

    def raw(self, svg, crisp=False):
        (self.overlay if crisp else self.tissue).append(svg)
        return self

    # ---------- crisp overlays ----------
    def color(self, d, c="red", op=0.85):
        col = {"red": "#e0302a", "blue": "#2b6de0", "yellow": "#f2d22e"}.get(c, c)
        self.cover.append(f'<path d="{d}" fill="{col}" fill-opacity="{op}"/>')
        return self

    def color_tube(self, pts, w=6, c="red", op=0.9):
        col = {"red": "#e0302a", "blue": "#2b6de0", "orange": "#f08a24"}.get(c, c)
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        self.cover.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round" stroke-linejoin="round"/>')
        return self

    def arrow(self, x1, y1, x2, y2, text="", color="#ffd400", anchor=None):
        ang = math.atan2(y2 - y1, x2 - x1)
        h = 7
        p1 = (x2 - h * math.cos(ang - 0.45), y2 - h * math.sin(ang - 0.45))
        p2 = (x2 - h * math.cos(ang + 0.45), y2 - h * math.sin(ang + 0.45))
        self.overlay.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2"/>'
            f'<path d="M{x2},{y2} L{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} Z" fill="{color}"/>')
        if text:
            if anchor:
                anc = anchor
            else:
                est = 5.6 * len(text)
                anc = "middle"
                if x1 - est / 2 < 4:
                    anc = "start"
                elif x1 + est / 2 > self.W - 4:
                    anc = "end"
            tx = x1 - 2 if anc == "start" and x1 < 8 else x1
            tx = max(tx, 3) if anc == "start" else tx
            dy = -4 if y1 <= y2 else 12
            ty = y1 + dy
            if ty > 234:
                ty = y1 - 4
            ty = max(ty, 30)
            self.text(tx, ty, text, color=color, anchor=anc)
        return self

    def text(self, x, y, s, color="#ffffff", size=10.5, anchor="middle", weight="600"):
        s = s.replace("&", "&amp;").replace("<", "&lt;")
        self.overlay.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
            f'font-family="Noto Sans, sans-serif" paint-order="stroke" stroke="#000" stroke-width="2.6" stroke-opacity="0.85">{s}</text>')
        return self

    def caliper(self, x1, y1, x2, y2, text=""):
        for (x, y) in ((x1, y1), (x2, y2)):
            self.overlay.append(f'<path d="M{x - 4},{y} L{x + 4},{y} M{x},{y - 4} L{x},{y + 4}" stroke="#7CFC00" stroke-width="1.8"/>')
        self.overlay.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#7CFC00" stroke-width="1" stroke-dasharray="3 3"/>')
        if text:
            self.text((x1 + x2) / 2 + 4, (y1 + y2) / 2 - 4, text, color="#7CFC00", anchor="start", size=9.5)
        return self

    # ---------- render ----------
    def svg(self):
        pid = self.id
        filt = (
            f'<filter id="{pid}f" x="0" y="0" width="100%" height="100%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="{len(pid) * 7}" result="n"/>'
            f'<feColorMatrix in="n" type="matrix" values="0.33 0.33 0.33 0 0  0.33 0.33 0.33 0 0  0.33 0.33 0.33 0 0  0 0 0 0 1" result="g0"/>'
            f'<feComponentTransfer in="g0" result="g"><feFuncR type="linear" slope="3.2" intercept="-1.1"/><feFuncG type="linear" slope="3.2" intercept="-1.1"/><feFuncB type="linear" slope="3.2" intercept="-1.1"/></feComponentTransfer>'
            f'<feComposite in="SourceGraphic" in2="g" operator="arithmetic" k1="1.25" k2="0.42" k3="0" k4="0" result="m"/>'
            f'<feComposite in="m" in2="SourceGraphic" operator="in"/>'
            f'</filter>'
            f'<clipPath id="{pid}c"><path d="{self.field_path()}"/></clipPath>'
        )
        head = []
        if self.label:
            col = "#2e9d5b" if self.label.upper().startswith("NORMAL") else "#d9534f"
            head.append(f'<rect x="4" y="4" width="{8 + 6.6 * len(self.label)}" height="17" rx="3" fill="{col}"/>'
                        f'<text x="{8 + 3.3 * len(self.label)}" y="16.5" fill="#fff" font-size="10.5" font-weight="700" text-anchor="middle" font-family="Noto Sans, sans-serif">{self.label}</text>')
        if self.marker:
            head.append(f'<circle cx="{306}" cy="12" r="4" fill="#4fc3f7"/>'
                        f'<text x="298" y="16" fill="#4fc3f7" font-size="9" text-anchor="end" font-family="Noto Sans, sans-serif">{self.marker}</text>')
        foot = []
        if self.plane:
            foot.append(f'<text x="160" y="{self.H - 4}" fill="#cfd8dc" font-size="9.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-style="italic">{self.plane}</text>')
        if self.depth_cm:
            for i in range(self.depth_cm + 1):
                y = 10 + i * (232 / self.depth_cm)
                foot.append(f'<line x1="313" y1="{y:.1f}" x2="318" y2="{y:.1f}" stroke="#90a4ae" stroke-width="1"/>')
        return (
            f'<svg viewBox="0 0 {self.W} {self.H}" xmlns="http://www.w3.org/2000/svg" class="sono">'
            f'<defs>{filt}</defs><rect width="{self.W}" height="{self.H}" fill="#000"/>'
            f'<g clip-path="url(#{pid}c)"><g filter="url(#{pid}f)">{"".join(self.tissue)}</g>'
            f'{"".join(self.cover)}</g>{"".join(self.overlay)}{"".join(head)}{"".join(foot)}</svg>'
        )
