"""Paint-with-light kit. Shapes are cut with cairo, then lit in numpy as if they were small metal, leather, stone or glass
reliefs under one key light from the upper left. Everything the interface shows (frames, emblems, icons) goes through here.
Coordinates: a W x H design space, rendered at `ss` samples per unit."""
import cairo, math
import numpy as np
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur, map_coordinates, zoom
from PIL import Image


def rgb(h):
    if not isinstance(h, str):
        return np.array(h, np.float32)
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def lin(c):
    return np.asarray(rgb(c), np.float32) ** 2.2


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


_noise_cache = {}


def noise(h, w, scale, seed=0, octaves=4, stretch=(1, 1), gain=.55):
    """Fractal value noise 0..1; scale is the size of the largest blob in pixels."""
    key = (h, w, round(scale, 2), seed, octaves, stretch, gain)
    if key in _noise_cache:
        return _noise_cache[key]
    r = np.random.default_rng(seed * 7919 + 13)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        sy = max(1.0, scale * stretch[1] / 2 ** o); sx = max(1.0, scale * stretch[0] / 2 ** o)
        gh, gw = int(h / sy) + 4, int(w / sx) + 4
        g = r.random((gh, gw)).astype(np.float32)
        yy = np.arange(h, dtype=np.float32) / sy + 1; xx = np.arange(w, dtype=np.float32) / sx + 1
        Y, X = np.meshgrid(yy, xx, indexing='ij')
        out += amp * map_coordinates(g, [Y, X], order=1 if min(sx, sy) < 2 else 3, mode='wrap'); tot += amp; amp *= gain
    out = np.clip(out / tot, 0, 1)
    if len(_noise_cache) < 60:
        _noise_cache[key] = out
    return out


# name: base colour is given per call; (metal, roughness, bump texture, bump strength, specular)
MATS = {
    'steel': (1.0, .28, 'brush', .10, 1.0), 'silver': (1.0, .20, 'none', .05, 1.1), 'gold': (1.0, .26, 'hammer', .10, 1.0), 'bronze': (1.0, .36, 'hammer', .16, .9),
    'iron': (1.0, .48, 'pit', .30, .8), 'leather': (0.0, .50, 'grain', .32, .55), 'cloth': (0.0, .90, 'weave', .22, .10), 'velvet': (0.0, .95, 'weave', .10, .05),
    'stone': (0.0, .85, 'pit', .45, .12), 'marble': (0.0, .38, 'vein', .06, .50), 'bone': (0.0, .55, 'pit', .16, .30), 'wood': (0.0, .60, 'wood', .30, .28),
    'glass': (0.0, .06, 'none', 0, 1.5), 'ice': (0.0, .10, 'facet', .55, 1.4), 'gem': (0.0, .05, 'facet', .7, 1.7), 'skin': (0.0, .55, 'none', 0, .25),
    'paper': (0.0, .90, 'pit', .10, .06), 'fur': (0.0, .95, 'fur', .55, .08), 'feather': (0.0, .7, 'fur', .3, .2), 'enamel': (0.0, .12, 'none', 0, 1.0),
    'ember': (0.0, .8, 'pit', .6, .1), 'plain': (0.0, .7, 'none', 0, .2), 'leaf': (0.0, .55, 'vein', .1, .3), 'hair': (0.0, .4, 'fur', .5, .5),
}
LIGHT = np.array([-.50, -.68, .54], np.float32); LIGHT /= np.linalg.norm(LIGHT)
FILL = np.array([.70, .45, .55], np.float32); FILL /= np.linalg.norm(FILL)


def env(nx, ny, rough):
    """Studio reflection: bright sky card above, dark horizon, warm floor bounce. Input: screen space normal."""
    u = -ny * .86 - nx * .42
    s = .06 + rough * .55
    sky = smooth(.10 - s, .42 + s, u) * (1 - .45 * smooth(.62, .98, u))
    floor = smooth(.18 - s, .62 + s, -u) * .42
    strip = np.exp(-((u - .52) / (.10 + rough * .5)) ** 2) * (1.3 - rough)
    c = np.stack([sky * .90 + floor * .92 + strip, sky * .97 + floor * .80 + strip * .99, sky * 1.10 + floor * .66 + strip * .97], -1)
    return c * .95 + .055


class Lit:
    def __init__(self, w=100, h=100, ss=2.56):
        self.w, self.h, self.ss = w, h, ss
        self.pw, self.ph = int(round(w * ss)), int(round(h * ss))
        self.col = np.zeros((self.ph, self.pw, 3), np.float32)      # linear, premultiplied
        self.a = np.zeros((self.ph, self.pw), np.float32)
        self.add = np.zeros((self.ph, self.pw, 3), np.float32)      # light that is added at the end
        self.surf = cairo.ImageSurface(cairo.FORMAT_A8, self.pw, self.ph)
        self.c = cairo.Context(self.surf)
        self.c.scale(ss, ss)
        self.c.set_line_join(cairo.LINE_JOIN_ROUND); self.c.set_line_cap(cairo.LINE_CAP_ROUND)
        self.seed = 1
        self.key = 1.0
        self.rim = None      # (colour, strength) light from the lower right

    # --- masks
    def grab(self):
        self.surf.flush()
        st = self.surf.get_stride()
        m = np.frombuffer(self.surf.get_data(), np.uint8).reshape(self.ph, st)[:, :self.pw].astype(np.float32) / 255
        c = self.c
        c.save(); c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.restore()
        return m

    def fill(self, keep=False):
        p = self.c.copy_path() if keep else None
        self.c.set_source_rgba(1, 1, 1, 1); self.c.fill()
        m = self.grab()
        if keep:
            self.c.append_path(p)
        return m

    def stroke(self, w):
        self.c.set_line_width(w); self.c.set_source_rgba(1, 1, 1, 1); self.c.stroke()
        return self.grab()

    # --- compositing
    def over(self, rgb_lin, m):
        m = np.clip(m, 0, 1)
        self.col = self.col * (1 - m[..., None]) + rgb_lin * m[..., None]
        self.add *= (1 - m[..., None])
        self.a = self.a * (1 - m) + m

    def shade(self, m, k, off=(0, 0), soft=2.0):
        """Darken what is already there (contact shadow of mask m)."""
        s = blur(m, soft * self.ss)
        if off != (0, 0):
            s = np.roll(s, (int(off[1] * self.ss), int(off[0] * self.ss)), (0, 1))
        self.col *= (1 - k * s)[..., None]

    def texture(self, kind, amt):
        h, w, s = self.ph, self.pw, self.ss
        self.seed += 1
        sd = self.seed % 23
        if kind == 'brush':
            return noise(h, w, 22 * s, sd, 5, (1.6, .05)) * s * 1.4
        if kind == 'hammer':
            return noise(h, w, 5 * s, sd, 3) * s * 2.2
        if kind == 'pit':
            n = noise(h, w, 7 * s, sd, 5, gain=.7)
            return -np.maximum(0, .52 - n) * s * 7
        if kind == 'grain':
            n = noise(h, w, 3.0 * s, sd, 3, gain=.7); b = noise(h, w, 16 * s, sd + 3, 3)
            return (np.abs(n - .5) * 5 + b * 3) * s * .55
        if kind == 'weave':
            Y, X = np.mgrid[0:h, 0:w].astype(np.float32) / s
            f = noise(h, w, 14 * s, sd, 3) * 6
            return (np.sin(X * 3.1) * np.sin(Y * 3.1) * .45 + f * .55) * s * .6
        if kind == 'wood':
            Y, X = np.mgrid[0:h, 0:w].astype(np.float32) / s
            n = noise(h, w, 30 * s, sd, 4)
            return (np.sin((X - Y) * .9 + n * 26) * .5 + noise(h, w, 3 * s, sd + 1, 2)) * s * .7
        if kind == 'vein':
            n = noise(h, w, 34 * s, sd, 5)
            return -np.exp(-((n - .5) / .018) ** 2) * s * 1.6
        if kind == 'facet':
            r = np.random.default_rng(sd); pts = r.random((26, 2)) * [h, w]; g = (r.random((26, 2)) - .5) * 1.1
            Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
            d = np.stack([(Y - p[0]) ** 2 + (X - p[1]) ** 2 for p in pts]); k = d.argmin(0)
            return (g[k, 0] * (Y - pts[k, 0]) + g[k, 1] * (X - pts[k, 1])) * .8
        if kind == 'fur':
            return noise(h, w, 16 * s, sd, 5, (.12, 1.3), .7) * s * 4
        return np.zeros((h, w), np.float32)

    def lit(self, m, col, mat='plain', bevel=5.0, depth=1.0, a=1.0, wear=.5, shadow=.55, soft=2.4, profile='round', glow=0.0, gloss=1.0, tex=1.0, sat_dirt=True, core=None):
        """The one call that matters: turn mask m into a relief of that material."""
        if m.max() <= .01:
            return
        ss = self.ss
        metal, rough, tk, tb, spec = MATS[mat]
        spec *= gloss
        if shadow > 0:
            self.shade(m, shadow, (1.2, 2.0), soft)
            self.shade(m, shadow * .6, (0, 0), soft * .45)
        d = edt(m > .5).astype(np.float32) / ss
        t = np.clip(d / max(bevel, .1), 0, 1)
        if profile == 'round':
            hh = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
        elif profile == 'chisel':
            hh = t
        elif profile == 'flat':
            hh = smooth(0, 1, t)
        else:          # 'dish': raised rim, sunken middle
            hh = np.where(t < .35, t / .35, 1 - .8 * smooth(.35, 1, t))
        hh = blur(hh, .35 * ss) * bevel * .62 * depth * ss
        if tb and tex:
            hh = hh + self.texture(tk, 1) * tb * tex
        gy, gx = np.gradient(hh)
        nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
        nx, ny = -gx * nz, -gy * nz
        base = lin(col)
        ndl = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
        ndf = np.clip(nx * FILL[0] + ny * FILL[1] + nz * FILL[2], 0, 1)
        hv = LIGHT + np.array([0, 0, 1], np.float32); hv /= np.linalg.norm(hv)
        ndh = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1)
        p = 2 / max(rough, .05) ** 2.6
        sp = ndh ** p * (p + 8) / 26 * spec
        # broad falloff of the lamp across the whole picture
        Y, X = np.mgrid[0:self.ph, 0:self.pw].astype(np.float32)
        lamp = 1.12 - .46 * smooth(.15, 1.25, np.hypot(X / self.pw - .28, Y / self.ph - .2))
        n1 = noise(self.ph, self.pw, 26 * ss, self.seed % 7 + 31, 4)
        tone = (.86 + .28 * n1)[..., None]
        if metal:
            e = env(nx, ny, rough)
            c = base * e * 1.75 * tone + np.minimum(sp, 3)[..., None] * (.35 + .65 * base) * .75
        else:
            amb = .16 + .10 * np.clip(-ny, 0, 1)
            c = base * (ndl * 1.10 + amb)[..., None] * tone + base * (ndf * .12)[..., None] * np.array([1.05, .9, .8], np.float32)
            c += (np.minimum(sp, 4) * .30)[..., None] + base * 0
            if mat in ('velvet', 'cloth', 'fur'):
                c += (base * .5 + .02) * ((1 - nz) ** 1.5)[..., None] * .5
            if mat in ('glass', 'gem', 'ice', 'enamel'):
                e = env(nx, ny, .05)
                f = (.06 + .5 * (1 - nz) ** 2)[..., None]
                c = c * (.55 if mat != 'enamel' else .9) + e * f * 1.2
                if mat != 'enamel':       # light collects at the far side
                    q = np.clip(-(nx * LIGHT[0] + ny * LIGHT[1]) * 1.4 + (Y / self.ph - .4) * .5, 0, 1)
                    c += base * (q ** 1.3)[..., None] * 1.0
        c *= (lamp * self.key)[..., None]
        if wear and mat in ('steel', 'iron', 'bronze', 'gold', 'leather', 'wood', 'stone', 'marble', 'bone'):
            edge = (1 - smooth(.0, 1.5, d)) * smooth(.40, .62, noise(self.ph, self.pw, 9 * ss, self.seed % 5 + 3, 4))
            c += (np.sqrt(base) * .5 + .06) * (edge * wear * (.35 + .65 * ndl))[..., None] * (.8 if metal else .35)
        if sat_dirt and mat not in ('glass', 'gem', 'enamel', 'ice'):
            dirt = smooth(.52, .8, noise(self.ph, self.pw, 30 * ss, self.seed % 9 + 60, 5))
            c *= (1 - .38 * dirt)[..., None]
        if self.rim is not None:
            r = np.clip(nx * .72 + ny * .55, 0, 1) ** 1.6 * self.rim[1]
            c += lin(self.rim[0]) * r[..., None]
        if core is not None:           # inner light, e.g. molten metal or magic glass
            c += lin(core[0]) * (smooth(0, core[2] if len(core) > 2 else 9, d) * core[1])[..., None]
        if glow:
            self.bloom(m, col, glow)
        self.over(c, m * a)

    def flat(self, m, col, a=1.0):
        self.over(lin(col), m * a)

    def bloom(self, m, col, k=1.0, r=(1.5, 5, 13), w=(.7, .5, .45)):
        c = lin(col); inside = 1 - .72 * m
        for rr, ww in zip(r, w):
            self.add += c * (blur(m, rr * self.ss) * ww * k * inside)[..., None]

    def light(self, m, col, k=1.0):
        self.add += lin(col) * (m * k)[..., None]

    def radial(self, x, y, r, col, k=1.0, p=2.0):
        Y, X = np.mgrid[0:self.ph, 0:self.pw].astype(np.float32) / self.ss
        self.add += lin(col) * (np.clip(1 - np.hypot(X - x, Y - y) / r, 0, 1) ** p * k)[..., None]

    # --- end
    def image(self, exposure=1.0, contrast=1.06, grain=.012, px=None, premul_add=True):
        c = self.col * exposure
        L = self.add * exposure
        a = np.clip(self.a, 0, 1)
        lum = L.max(-1)
        a2 = np.clip(a + (1 - a) * (1 - np.exp(-lum * 1.4)), 0, 1)
        c = c + L
        # filmic shoulder that keeps hue in the highlights a little warm-white
        c = c / np.maximum(a2, 1e-4)[..., None]
        m = c.max(-1, keepdims=True)
        over = np.clip((m - .85) / 2.4, 0, 1)
        c = c * (1 - over) + m * over
        c = (c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14)
        c = np.clip(c, 0, 1) ** (1 / 2.2)
        c = np.clip((c - .5) * contrast + .5, 0, 1)
        if grain:
            c = np.clip(c + (np.random.default_rng(5).random(c.shape[:2])[..., None] - .5) * grain * 2, 0, 1)
        im = np.dstack([c, a2])
        if px:
            pw, ph = px
            pm = im.copy(); pm[..., :3] *= pm[..., 3:]
            ch = [np.asarray(Image.fromarray(pm[..., k].astype(np.float32), 'F').resize((pw, ph), Image.LANCZOS)) for k in range(4)]
            A = np.clip(ch[3], 0, 1)
            im = np.dstack([np.clip(ch[k] / np.maximum(A, 1e-3), 0, 1) for k in range(3)] + [A])
        return Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')


# --- path helpers -------------------------------------------------------------
def poly(c, pts, close=True):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()


def curve(c, pts, close=True, k=.5):
    """Catmull-Rom through the points."""
    n = len(pts); c.new_path(); c.move_to(*pts[0])
    g = (lambda j: pts[j % n]) if close else (lambda j: pts[max(0, min(n - 1, j))])
    for i in range(n if close else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        c.curve_to(p1[0] + (p2[0] - p0[0]) * k / 3, p1[1] + (p2[1] - p0[1]) * k / 3, p2[0] - (p3[0] - p1[0]) * k / 3, p2[1] - (p3[1] - p1[1]) * k / 3, *p2)
    if close:
        c.close_path()


def rrect(c, x, y, w, h, r):
    c.new_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()


def notch(c, x, y, w, h, r):
    """Rectangle with small concave corners, the house shape."""
    c.new_path(); c.move_to(x + r, y); c.line_to(x + w - r, y)
    c.arc_negative(x + w, y, r, math.pi, math.pi / 2); c.line_to(x + w, y + h - r)
    c.arc_negative(x + w, y + h, r, -math.pi / 2, -math.pi); c.line_to(x + r, y + h)
    c.arc_negative(x, y + h, r, 0, -math.pi / 2); c.line_to(x, y + r)
    c.arc_negative(x, y, r, math.pi / 2, 0); c.close_path()


def key_path(c, x, y, u, fx=1, fy=1):
    """One turn of the meander, starting on the edge line and curling inwards. u = grid unit."""
    p = [(0, 7), (0, 0), (7, 0), (7, 5), (3, 5), (3, 3), (5, 3)]
    p = [(0, 9), (0, 0), (9, 0)]
    c.move_to(x + p[0][0] * u * fx, y + p[0][1] * u * fy)
    for q in p[1:]:
        c.line_to(x + q[0] * u * fx, y + q[1] * u * fy)
