"""Tiny vector toolkit on top of pycairo. All coordinates live in a 100x100 square."""
import cairo, colorsys, math, random

SS = 3
PX = 128


def rgb(h):
    if isinstance(h, tuple):
        return h
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def lighten(c, t):
    return mix(c, (1, 0.98, 0.9), t)


def darken(c, t):
    return mix(c, (0.05, 0.03, 0.10), t)


class Icon:
    def __init__(self, back='3a3448', kind='ability'):
        n = PX * SS
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n)
        self.c = cairo.Context(self.s)
        self.c.scale(n / 100, n / 100)
        self.c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.c.set_line_cap(cairo.LINE_CAP_ROUND)
        self.kind = kind
        if back:
            self.backing(back)

    def backing(self, col):
        """Flat two-tone card with a hard diagonal, brush stripes and a halftone corner."""
        c = self.c
        h, sat, v = colorsys.rgb_to_hsv(*rgb(col))
        v = max(v, .5); sat = min(1, sat * 1.12 + .06)
        hi = colorsys.hsv_to_rgb(h, sat * .86, min(1, v * 1.30)); lo = colorsys.hsv_to_rgb((h + (.035 if h > .4 else -.03)) % 1, min(1, sat * 1.08), v * .74)
        c.rectangle(0, 0, 100, 100); c.set_source_rgb(*hi); c.fill()
        self.poly([(100, 22), (100, 100), (0, 100), (0, 86)]); c.set_source_rgb(*lo); c.fill()
        for x, w, a in ((8, 9, .16), (24, 4, .16)):
            self.poly([(x + 22, 0), (x + 22 + w, 0), (x + w - 34, 100), (x - 34, 100)]); c.set_source_rgba(1, 1, 1, a); c.fill()
        c.set_source_rgba(*lighten(hi, .35), .55)
        for j in range(9):
            for i in range(9):
                x = 100 - i * 6.2 - (3.1 if j % 2 else 0); y = 100 - j * 5.4
                r = 2.5 * max(0, 1 - (i + j) / 9)
                if r > .35:
                    c.arc(x, y, r, 0, math.tau); c.fill()

    def rays(self, col, n=14, cx=50, cy=50, a=0.16, seed=0):
        c = self.c
        for i in range(n):
            t = i / n * math.tau + seed
            w = 0.09
            c.move_to(cx, cy)
            c.line_to(cx + 90 * math.cos(t - w), cy + 90 * math.sin(t - w))
            c.line_to(cx + 90 * math.cos(t + w), cy + 90 * math.sin(t + w))
            c.close_path()
        c.set_source_rgba(*rgb(col), a)
        c.fill()

    def glow(self, x, y, r, col, a=0.8):
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, *rgb(col), a)
        g.add_color_stop_rgba(0.4, *rgb(col), a * 0.45)
        g.add_color_stop_rgba(1, *rgb(col), 0)
        self.c.set_source(g)
        self.c.arc(x, y, r, 0, math.tau)
        self.c.fill()

    # ---- paths -----------------------------------------------------------
    def poly(self, pts, close=True):
        c = self.c
        c.new_path()
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        if close:
            c.close_path()

    def blob(self, pts, close=True, k=0.5):
        """Catmull-Rom through the points."""
        c = self.c
        n = len(pts)
        c.new_path()
        c.move_to(*pts[0])
        for i in range(n if close else n - 1):
            def g(j):
                return pts[j % n] if close else pts[max(0, min(n - 1, j))]
            p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
            c.curve_to(p1[0] + (p2[0] - p0[0]) * k / 3, p1[1] + (p2[1] - p0[1]) * k / 3,
                       p2[0] - (p3[0] - p1[0]) * k / 3, p2[1] - (p3[1] - p1[1]) * k / 3, *p2)
        if close:
            c.close_path()

    def oval(self, x, y, rx, ry=None, rot=0):
        c = self.c
        c.new_path()
        c.save()
        c.translate(x, y)
        c.rotate(math.radians(rot))
        c.scale(rx, ry or rx)
        c.arc(0, 0, 1, 0, math.tau)
        c.restore()
        c.close_path()

    def rrect(self, x, y, w, h, r=3):
        c = self.c
        c.new_path()
        for (cx, cy, a) in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
        c.close_path()

    def crescent(self, cx, cy, r, a0, a1, thick, skew=0.0):
        """Tapered arc from angle a0 to a1 (degrees)."""
        out, inn = [], []
        n = 28
        for i in range(n + 1):
            t = i / n
            a = math.radians(a0 + (a1 - a0) * t)
            w = thick * math.sin(math.pi * min(1, max(0, t ** (1 + skew)))) ** 0.8
            out.append((cx + (r + w * .5) * math.cos(a), cy + (r + w * .5) * math.sin(a)))
            inn.append((cx + (r - w * .5) * math.cos(a), cy + (r - w * .5) * math.sin(a)))
        self.poly(out + inn[::-1])

    # ---- painting --------------------------------------------------------
    def ink(self, col, ol=3.2, lt=0.38, dk=0.42, shadow=True, a=1.0, hi=True):
        """Shaded fill for the current path: shadow, outline, gradient, rim light."""
        c = self.c
        p = c.copy_path()
        x0, y0, x1, y1 = c.path_extents()
        if shadow:
            c.save(); c.translate(1.6, 2.6)
            c.new_path(); c.append_path(p)
            c.set_source_rgba(0.10, 0.03, 0.22, 0.40 * a)
            c.set_line_width(ol * 1.6); c.stroke_preserve(); c.fill(); c.restore()
        c.new_path(); c.append_path(p)
        if ol:
            c.set_source_rgba(.10, .05, .18, a); c.set_line_width(ol * 2.0); c.stroke_preserve()
        # cel shading: light, base, shadow with hard edges; the shadow leans towards violet
        hc, sc, vc = colorsys.rgb_to_hsv(*rgb(col))
        dh = (.70 - hc + .5) % 1 - .5
        shade = colorsys.hsv_to_rgb((hc + dh * .10) % 1, min(1, sc * 1.10 + (.10 if sc > .02 else .13)), vc * (1 - .30 * min(1, dk / .42)))
        base = colorsys.hsv_to_rgb(hc, min(1, sc * 1.06), min(1, vc * 1.06))
        light = lighten(base, lt * .62)
        g = cairo.LinearGradient(x0 + (x1 - x0) * .18, y0, x0 + (x1 - x0) * .78, y1)
        for st, cc in ((0, light), (.30, light), (.315, base), (.66, base), (.675, shade), (1, shade)):
            g.add_color_stop_rgba(st, *cc, a)
        c.set_source(g); c.fill()
        if hi:
            c.save(); c.append_path(p); c.clip()
            c.translate(1.3, 1.7); c.append_path(p); c.translate(-1.3, -1.7)
            c.rectangle(-20, -20, 140, 140); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            c.set_source_rgba(*lighten(col, 0.75), 0.55 * a); c.fill()
            c.set_fill_rule(cairo.FILL_RULE_WINDING); c.restore()
        c.new_path()

    def flat(self, col, a=1.0):
        self.c.set_source_rgba(*rgb(col), a)
        self.c.fill()

    def line(self, pts, w, col, smooth=False, a=1.0):
        (self.blob if smooth else self.poly)(pts, False)
        self.c.set_line_width(w)
        self.c.set_source_rgba(*rgb(col), a)
        self.c.stroke()

    def tube(self, pts, w, col, smooth=False, ol=3.2):
        """Thick shaded stroke with outline."""
        c = self.c
        f = self.blob if smooth else self.poly
        c.save(); c.translate(1.6, 2.6); f(pts, False); c.set_line_width(w + ol * 1.5)
        c.set_source_rgba(0.10, 0.03, 0.22, 0.40); c.stroke(); c.restore()
        for ww, cc, off in ((w + ol * 2.0, (.10, .05, .18), 0), (w, darken(col, 0.24), 0), (w * .66, lighten(col, .04), -w * .15), (w * .18, lighten(col, 0.7), -w * .24)):
            c.save(); c.translate(off, off); f(pts, False); c.set_line_width(ww); c.set_source_rgb(*cc); c.stroke(); c.restore()

    def star(self, x, y, r, n=4, inner=0.28, rot=0):
        pts = []
        for i in range(n * 2):
            a = math.radians(rot - 90 + i * 180 / n)
            k = r if i % 2 == 0 else r * inner
            pts.append((x + k * math.cos(a), y + k * math.sin(a)))
        self.poly(pts)

    def spark(self, x, y, r, col='fff6d8'):
        self.glow(x, y, r * 1.6, col, 0.6)
        self.star(x, y, r, 4, 0.18)
        self.flat(col)

    def xf(self, x=0, y=0, rot=0, s=1.0, sx=None):
        c = self.c
        c.translate(50 + x, 50 + y); c.rotate(math.radians(rot)); c.scale(sx if sx else s, s); c.translate(-50, -50)

    def __enter__(self):
        self.c.save(); return self

    def __exit__(self, *a):
        self.c.restore()

    def save(self, path):
        c = self.c
        if self.kind:  # hairline so icons sit in their frame
            c.rectangle(1, 1, 98, 98); c.set_line_width(2); c.set_source_rgba(1, 0.95, 0.85, 0.14); c.stroke()
        from PIL import Image
        self.s.flush()
        im = Image.frombuffer('RGBa', (self.s.get_width(), self.s.get_height()), bytes(self.s.get_data()), 'raw', 'BGRa', self.s.get_stride(), 1).convert('RGBA')
        im.resize((PX, PX), Image.LANCZOS).save(path, optimize=True)
