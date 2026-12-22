"""Effects and props for the action icons, on top of lit.py: grounds, blades, fire, lightning, ice, smoke, back-lit figures."""
from lit import *

T = math.tau
YX = {}


def grid(L):
    k = (L.ph, L.pw)
    if k not in YX:
        YX[k] = np.mgrid[0:L.ph, 0:L.pw].astype(np.float32)
    Y, X = YX[k]
    return Y / L.ss, X / L.ss


def rng(s):
    return np.random.default_rng(s)


def canvas(dark, light, cx=50, cy=46, r=78, seed=1, k=1.0, cloud=.8):
    """Full square ground: deep colour, a pool of light, drifting painterly cloud, closed corners."""
    L = Lit(100, 100, 2.56); L.seed = seed
    Y, X = grid(L)
    d = np.clip(1 - np.hypot(X - cx, (Y - cy)) / r, 0, 1)
    n = noise(L.ph, L.pw, 60, seed + 40, 5); n2 = noise(L.ph, L.pw, 22, seed + 77, 4)
    m = d ** 1.5 * (1 - cloud * .55 + cloud * 1.1 * n) * k + (n2 - .5) * .10 * cloud
    m = np.clip(m, 0, 1.4)[..., None]
    a, b = lin(dark) * .5, lin(light)
    g = b.mean(); b = (b * .74 + g * .26) * .82
    L.col = a * (1 - np.clip(m, 0, 1)) + b * m
    v = 1 - .55 * smooth(.45, .80, np.hypot(X / 100 - .5, Y / 100 - .5))
    L.col *= v[..., None]
    L.a[:] = 1
    L.X, L.Y = X, Y
    return L


# --- light ---------------------------------------------------------------------
def energy(L, m, col, k=1.0, core=.55, r=(1.2, 4, 11)):
    """Mask becomes light: white-hot inside, coloured haze outside."""
    c = lin(col); hot = c * (1 - core) + core
    L.add += hot * (m * .82 * k)[..., None]
    for rr, w in zip(r, (.62, .42, .32)):
        L.add += c * (blur(m, rr * L.ss) * w * k)[..., None]


def line(L, pts, w, col, k=1.0, smooth_=True, core=.6, taper=True):
    c = L.c
    if taper:          # brush stroke: thin at both ends
        P = spline(pts, 40) if smooth_ else np.array(pts, float)
        n = len(P); d = np.gradient(P, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-6
        t = np.linspace(0, 1, n); h = (np.sin(np.pi * t) ** .7 * w / 2)[:, None]
        poly(c, [tuple(p) for p in np.vstack([P + nn * h, (P - nn * h)[::-1]])]); m = L.fill()
    else:
        (curve if smooth_ else poly)(c, pts, False); m = L.stroke(w)
    energy(L, m, col, k, core)
    return m


def spline(pts, n=40):
    P = np.array(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    seg = len(P) - 3
    for i in range(seg):
        for t in np.linspace(0, 1, max(2, n // seg), endpoint=i == seg - 1):
            a, b, c, d = P[i:i + 4]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def slash(L, cx, cy, r, a0, a1, w, col, k=1.0, sq=1.0, rot=0, core=.6, seed=3):
    """Cut of light: a crescent with fibres along the stroke, brightest at the leading end."""
    Y, X = grid(L); t = math.radians(rot)
    x = (X - cx) * math.cos(t) + (Y - cy) * math.sin(t); y = (-(X - cx) * math.sin(t) + (Y - cy) * math.cos(t)) / sq
    rr = np.hypot(x, y); a = np.degrees(np.arctan2(y, x))
    span = a1 - a0; u = ((a - a0) % 360) / abs(span) if span > 0 else ((a0 - a) % 360) / abs(span)
    prof = np.where((u >= 0) & (u <= 1), np.abs(np.sin(np.pi * np.clip(u, 0, 1) ** 1.35)) ** .75, 0)
    half = w * prof * .5 + 1e-4
    off = (rr - r) / half
    body = np.clip(1 - np.abs(off), 0, 1) * (prof > .02)
    f = noise(L.ph, L.pw, 14, seed, 3)
    fib = .55 + .9 * np.interp((rr * 3.1 + f * 5) % 7, [0, 1, 3, 5, 7], [1, .5, .15, .6, 1])
    m = np.clip(body ** .8 * fib * (.35 + .85 * u.clip(0, 1)), 0, 1.3)
    edge = np.exp(-((off + .55) / .28) ** 2) * (prof > .05) * (.4 + .8 * u.clip(0, 1))
    c = lin(col)
    L.add += c * (m * 1.05 * k)[..., None] + (c * (1 - core) + core) * (edge * .95 * k)[..., None]
    for rad, ww in ((2.5, .32), (8, .30)):
        L.add += c * (blur(m + edge * .5, rad * L.ss) * ww * k)[..., None]


def ramp(v, cols):
    st = np.linspace(0, 1, len(cols)); C = np.stack([lin(c) for c in cols])
    return np.stack([np.interp(v, st, C[:, i]) for i in range(3)], -1)


FIRE = ('000000', '3a0804', 'a82408', 'f0701a', 'ffc04a', 'fff4c8')
VIOLET = ('000000', '16062e', '4a1a8e', 'a04ae8', 'e6a0ff', 'fff0ff')
BLUE = ('000000', '04162e', '0a4a9a', '3aa0f0', 'a0e4ff', 'f4ffff')
GREEN = ('000000', '06200c', '1e6a24', '6cc83c', 'd0f08a', 'fbffe0')
ROSE = ('000000', '2a0614', '8a1440', 'f04a80', 'ffb0c4', 'fff4f4')


def fire(L, m, cols=FIRE, k=1.0, rise=16, seed=5, scale=20, dens=1.0):
    """Mask burns: the shape is pulled upwards by rising noise and coloured by heat."""
    h, w = L.ph, L.pw; s = L.ss
    n = noise(h, w, scale * s, seed, 4, (.7, 1.5)); n2 = noise(h, w, scale * .4 * s, seed + 9, 4, (.6, 1.4))
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    acc = np.zeros((h, w), np.float32)
    for i in range(6):
        t = i / 5
        dy = t * rise * s * (.5 + n * 1.3); dx = (n2 - .5) * rise * s * .9 * (t + .15)
        acc = np.maximum(acc, map_coordinates(blur(m, 1.0 * s + t * 1.5 * s), [Y + dy, X + dx], order=1) * (1 - t * .75))
    v = np.clip(acc * (.35 + 1.05 * n2 + .35 * n) * dens, 0, 1)
    v = v ** 1.35 * .92
    c = ramp(v, cols)
    L.col *= (1 - np.clip(v * 1.3, 0, .9))[..., None]
    L.add += c * .85 * k
    L.add += ramp(np.full_like(v, .62), cols) * (blur(v, 7 * s) * .30 * k)[..., None]


def smoke(L, m, col, k=.8, seed=8, scale=26):
    n = noise(L.ph, L.pw, scale * L.ss, seed, 5); n2 = noise(L.ph, L.pw, scale * .5 * L.ss, seed + 3, 4)
    Y, X = np.mgrid[0:L.ph, 0:L.pw].astype(np.float32)
    b = map_coordinates(blur(m, 3.2 * L.ss), [Y + (n - .5) * 26 * L.ss, X + (n2 - .5) * 26 * L.ss], order=1)
    d = np.clip(b * (.4 + 1.2 * n2), 0, 1)
    gy, gx = np.gradient(blur(d, 2 * L.ss)); lit = np.clip(.55 - (gx * .6 + gy * .9) * 14, .15, 1.3)
    L.over(lin(col) * lit[..., None], d * k)


def bolt(L, a, b, col, k=1.0, seed=1, jag=9, w=2.2, branches=3):
    r = rng(seed); a, b = np.array(a, float), np.array(b, float)
    def path(p, q, amp, dep):
        pts = [p, q]
        for _ in range(dep):
            o = []
            for i in range(len(pts) - 1):
                m = (pts[i] + pts[i + 1]) / 2; d = pts[i + 1] - pts[i]; nn = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
                o += [pts[i], m + nn * (r.random() - .5) * 2 * amp]
            pts = o + [pts[-1]]; amp *= .55
        return pts
    main = path(a, b, jag, 4)
    poly(L.c, [tuple(p) for p in main], False); energy(L, L.stroke(w), col, k, .8)
    for i in range(branches):
        s = main[r.integers(2, len(main) - 3)]; d = (b - a) * (.25 + .25 * r.random()); an = (r.random() - .5) * 1.8
        e = s + np.array([d[0] * math.cos(an) - d[1] * math.sin(an), d[0] * math.sin(an) + d[1] * math.cos(an)])
        poly(L.c, [tuple(p) for p in path(s, e, jag * .5, 3)], False); energy(L, L.stroke(w * .5), col, k * .7, .7)


def motes(L, n, col, seed=1, box=(6, 6, 94, 94), r=(.4, 1.3), k=1.0, streak=None):
    q = rng(seed); m = np.zeros((L.ph, L.pw), np.float32)
    for i in range(n):
        x, y = q.uniform(box[0], box[2]), q.uniform(box[1], box[3]); s = q.uniform(*r)
        if streak:
            L.c.move_to(x, y); L.c.line_to(x + streak[0] * s, y + streak[1] * s); m = np.maximum(m, L.stroke(s * .9) * q.uniform(.5, 1))
        else:
            L.c.new_path(); L.c.arc(x, y, s, 0, T); m = np.maximum(m, L.fill() * q.uniform(.4, 1))
    energy(L, m, col, k, .7, (1, 2.5, 5))


def halo(L, x, y, r, col, k=1.0, w=1.4, sq=1.0):
    c = L.c; c.save(); c.translate(x, y); c.scale(1, sq); c.new_path(); c.arc(0, 0, r, 0, T); c.restore(); energy(L, L.stroke(w), col, k)


def burst(L, x, y, col, n=14, r0=8, r1=46, k=1.0, seed=2, w=3.0):
    q = rng(seed); m = 0
    for i in range(n):
        a = T * i / n + q.uniform(-.14, .14); l = r1 * q.uniform(.6, 1); s = w * q.uniform(.4, 1)
        dx, dy = math.cos(a), math.sin(a)
        poly(L.c, [(x + dx * r0 - dy * s * .5, y + dy * r0 + dx * s * .5), (x + dx * l, y + dy * l), (x + dx * r0 + dy * s * .5, y + dy * r0 - dx * s * .5)])
        m = np.maximum(m, L.fill())
    energy(L, m * .8, col, k, .35)
    L.radial(x, y, r0 * 2.6, col, 1.2 * k, 1.6); L.radial(x, y, r0 * 1.2, 'fff6e6', 1.5 * k, 1.4)


# --- props ---------------------------------------------------------------------
def tf(L, x, y, rot=0, s=1.0, flip=1):
    c = L.c; c.save(); c.translate(x, y); c.rotate(math.radians(rot)); c.scale(s * flip, s)


def un(L):
    L.c.restore()


def cut(L, f, x=0, y=0, rot=0, s=1.0, flip=1):
    tf(L, x, y, rot, s, flip); f(L.c); un(L); return L.fill()


def pen(L, f, w, x=0, y=0, rot=0, s=1.0, flip=1):
    tf(L, x, y, rot, s, flip); f(L.c); un(L); return L.stroke(w * s)


def katana(L, x, y, rot, s=1.0, col='e6ecf2', hilt='2a2430', glow=None):
    m = cut(L, lambda c: (c.move_to(-3.2, 8), c.curve_to(-2.6, -20, -4.6, -44, -9, -66), c.curve_to(-3, -48, 1.8, -24, 2.8, 8), c.close_path()), x, y, rot, s)
    if glow:
        L.bloom(m, glow, 1.2, (2, 6, 14))
    L.lit(m, col, 'steel', 2.6 * s, 1.2, shadow=.6, profile='chisel', core=(glow, .55) if glow else None)
    L.lit(cut(L, lambda c: ell(c, 0, 9.5, 7.5, 2.6), x, y, rot, s), 'c9a86a', 'gold', 2, 1, shadow=.6)
    L.lit(cut(L, lambda c: rr(c, -2.6, 11, 5.2, 24, 2), x, y, rot, s), hilt, 'leather', 2, 1, shadow=.6)
    m = 0
    for i in range(5):
        m = np.maximum(m, pen(L, lambda c: (c.move_to(-2.4, 14 + i * 4.4), c.line_to(2.4, 16.4 + i * 4.4)), 1.0, x, y, rot, s))
    L.lit(m, 'c9b488', 'cloth', .8, 1, shadow=.4, soft=.6)


def staff_(L, a, b, w=6, col='7a5436', cap='c9a86a'):
    L.c.move_to(*a); L.c.line_to(*b); L.lit(L.stroke(w), col, 'wood', w * .5, 1, shadow=.6)
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a)
    for p in (a, b - d * 7):
        q = p + d * 7; L.c.set_line_cap(cairo.LINE_CAP_BUTT); L.c.move_to(*p); L.c.line_to(*q); m = L.stroke(w + 1.8); L.c.set_line_cap(cairo.LINE_CAP_ROUND)
        L.lit(m, cap, 'bronze', w * .5, 1, shadow=.4)


def rr(c, x, y, w, h, r):
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()


def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(math.radians(rot)); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, T); c.restore(); c.close_path()


def star(c, x, y, r, n=4, k=.3, rot=-90):
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n); q = r if i % 2 == 0 else r * k
        (c.move_to if i == 0 else c.line_to)(x + q * math.cos(a), y + q * math.sin(a))
    c.close_path()


def coin(L, x, y, r, sq=1.0, rot=0, col='d8ae58'):
    L.lit(cut(L, lambda c: ell(c, 0, 0, r, r * sq), x, y, rot), col, 'gold', r * .22, 1, shadow=.7)
    L.lit(cut(L, lambda c: ell(c, 0, 0, r * .74, r * .74 * sq), x, y, rot), col, 'gold', r * .12, -.8, shadow=.3, soft=.6)
    m = cut(L, lambda c: (star(c, 0, 0, r * .52, 4, .36), None)[1], x, y, rot) if sq > .6 else None
    if m is not None:
        L.lit(m, 'f0d79c', 'gold', r * .14, 1, shadow=.6, soft=.8)


def flask(L, x, y, s, liquid, glow=.6, glass='cfe0e6', cork=True, fillh=.62):
    body = cut(L, lambda c: (c.move_to(-6, -30), c.line_to(6, -30), c.line_to(6, -14), c.curve_to(26, -6, 28, 30, 0, 32), c.curve_to(-28, 30, -26, -6, -6, -14), c.close_path()), x, y, 0, s)
    L.lit(body, '3a4850', 'glass', 7 * s, 1, shadow=.6, a=.72)
    Y, X = grid(L); top = y + (32 - 46 * fillh) * s + np.sin(X * .22 / s) * 1.3 * s
    lq = blur(body, .5 * L.ss) * smooth(-.6, .6, Y - top) * (edt(body > .5) / L.ss > 2.0 * s)
    L.lit(lq, liquid, 'gem', 10 * s, .7, shadow=0, tex=.3); L.bloom(lq, liquid, glow * .45, (2, 6, 12))
    L.light(blur(lq, 5 * L.ss) * lq, liquid, glow * .30)
    L.light(pen(L, lambda c: (c.move_to(-15, 2), c.curve_to(-18, 10, -16, 20, -9, 25)), 2.4, x, y, 0, s), 'ffffff', .75)
    L.light(pen(L, lambda c: (c.move_to(-3, -26), c.line_to(-3, -15)), 1.4, x, y, 0, s), 'ffffff', .5)
    L.lit(cut(L, lambda c: rr(c, -8, -33, 16, 5, 2), x, y, 0, s), 'b9c9d0', 'glass', 2, 1, shadow=.4)
    if cork:
        L.lit(cut(L, lambda c: rr(c, -5, -42, 10, 11, 2), x, y, 0, s), 'a5794c', 'wood', 3, 1, shadow=.5)


# --- people --------------------------------------------------------------------
# pose: head, neck, hip, elbows, hands, knees, feet (L,R) in a 100 box, figure about 78 high
POSES = {
    'stand': dict(h=(50, 17), n=(50, 27), p=(50, 53), e=((39, 39), (61, 39)), w=((37, 53), (63, 53)), k=((45, 70), (55, 70)), f=((43, 90), (57, 90))),
    'guard': dict(h=(47, 22), n=(48, 32), p=(50, 56), e=((36, 40), (60, 42)), w=((40, 30), (52, 34)), k=((37, 66), (62, 70)), f=((33, 88), (68, 89))),
    'lunge': dict(h=(60, 24), n=(56, 33), p=(44, 54), e=((68, 40), (44, 44)), w=((82, 36), (34, 52)), k=((62, 62), (28, 68)), f=((66, 86), (12, 84))),
    'high': dict(h=(50, 26), n=(50, 35), p=(48, 58), e=((38, 24), (62, 24)), w=((44, 10), (57, 9)), k=((38, 70), (58, 72)), f=((32, 90), (66, 90))),
    'spin': dict(h=(50, 22), n=(50, 32), p=(50, 55), e=((34, 36), (66, 34)), w=((18, 38), (82, 30)), k=((40, 66), (64, 66)), f=((36, 88), (74, 78))),
    'leap': dict(h=(58, 18), n=(54, 27), p=(44, 46), e=((66, 34), (42, 34)), w=((80, 26), (30, 26)), k=((60, 54), (30, 56)), f=((74, 64), (14, 66))),
    'run': dict(h=(60, 18), n=(56, 28), p=(48, 52), e=((64, 42), (44, 40)), w=((76, 36), (34, 48)), k=((64, 60), (40, 70)), f=((60, 80), (18, 76))),
    'roar': dict(h=(50, 18), n=(50, 29), p=(50, 54), e=((32, 38), (68, 38)), w=((22, 52), (78, 52)), k=((40, 70), (60, 70)), f=((34, 90), (66, 90))),
    'arms_up': dict(h=(50, 24), n=(50, 33), p=(50, 57), e=((34, 26), (66, 26)), w=((30, 8), (70, 8)), k=((44, 73), (56, 73)), f=((41, 91), (59, 91))),
    'kneel': dict(h=(50, 30), n=(50, 40), p=(48, 62), e=((38, 50), (62, 50)), w=((46, 62), (58, 62)), k=((66, 66), (36, 82)), f=((66, 90), (20, 90))),
    'cast': dict(h=(42, 20), n=(43, 30), p=(42, 55), e=((58, 34), (34, 42)), w=((74, 30), (30, 54)), k=((48, 70), (34, 70)), f=((54, 90), (26, 89))),
    'noodle': dict(h=(50, 18), n=(50, 28), p=(52, 53), e=((36, 26), (66, 40)), w=((24, 14), (80, 48)), k=((42, 68), (66, 62)), f=((50, 90), (62, 84))),
    'elbow': dict(h=(48, 20), n=(49, 30), p=(50, 55), e=((28, 30), (70, 28)), w=((40, 20), (60, 18)), k=((38, 68), (62, 68)), f=((30, 88), (70, 88))),
    'moonw': dict(h=(56, 18), n=(54, 28), p=(46, 53), e=((44, 42), (66, 38)), w=((56, 48), (72, 24)), k=((44, 72), (60, 64)), f=((34, 90), (66, 88))),
    'lobster': dict(h=(50, 26), n=(50, 36), p=(50, 58), e=((30, 32), (70, 32)), w=((24, 14), (76, 14)), k=((34, 70), (66, 70)), f=((28, 90), (72, 90))),
    'slide': dict(h=(34, 28), n=(38, 37), p=(52, 58), e=((26, 46), (54, 34)), w=((14, 52), (70, 26)), k=((66, 64), (44, 76)), f=((86, 80), (24, 88))),
    'dive': dict(h=(72, 34), n=(64, 38), p=(44, 46), e=((76, 48), (72, 26)), w=((90, 50), (88, 24)), k=((30, 56), (26, 42)), f=((10, 60), (8, 38))),
    'sit': dict(h=(46, 24), n=(47, 34), p=(48, 60), e=((36, 46), (58, 48)), w=((44, 58), (66, 60)), k=((68, 62), (66, 58)), f=((68, 84), (72, 82))),
    'wave': dict(h=(50, 20), n=(50, 30), p=(50, 55), e=((38, 42), (66, 26)), w=((36, 56), (72, 9)), k=((45, 72), (55, 72)), f=((43, 91), (57, 91))),
    'talk': dict(h=(48, 20), n=(48, 30), p=(48, 55), e=((34, 40), (62, 40)), w=((24, 30), (76, 34)), k=((44, 72), (54, 72)), f=((41, 91), (58, 91))),
    'land': dict(h=(50, 34), n=(50, 43), p=(46, 62), e=((62, 54), (30, 46)), w=((60, 82), (14, 38)), k=((66, 68), (30, 80)), f=((70, 90), (14, 88))),
}


def cap(L, p, q, a, b):
    p, q = np.array(p, float), np.array(q, float); d = q - p; n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
    c = L.c; c.new_path(); an = math.atan2(d[1], d[0])
    c.arc(p[0], p[1], a, an + math.pi / 2, an + 3 * math.pi / 2); c.arc(q[0], q[1], b, an - math.pi / 2, an + math.pi / 2); c.close_path()
    return L.fill()


def figure(L, pose, x=50, y=50, s=1.0, col='14161c', rim=('ffd8a0', 1.6), flip=1, coat=None, light=0.0, hair=True, mat='cloth', skirt=True):
    """Back-lit person. Dark body, hard rim of light; coat tails and hair give the silhouette its cut."""
    P = POSES[pose]; f = lambda p: (x + (p[0] - 50) * s * flip, y + (p[1] - 50) * s)
    parts = []
    hip, neck, head = P['p'], P['n'], P['h']
    m = np.zeros((L.ph, L.pw), np.float32); u = lambda *a: np.maximum(m, cap(L, *a))
    for i in (0, 1):
        o = -3.0 if i == 0 else 3.0
        m = u(f((hip[0] + o, hip[1])), f(P['k'][i]), 5.0 * s, 3.7 * s); m = u(f(P['k'][i]), f(P['f'][i]), 3.6 * s, 2.3 * s)
        fx = 1 if P['f'][i][0] >= hip[0] else -1
        m = u(f((P['f'][i][0] - fx * .5, P['f'][i][1] + .5)), f((P['f'][i][0] + fx * 5.0, P['f'][i][1] + 1.8)), 2.5 * s, 1.6 * s)
    d = np.array(hip) - np.array(neck); n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    N, H = np.array(neck), np.array(hip)
    pts = [N - n * 9.5 + d * .06, N + n * 9.5 + d * .06, N + n * 8.2 + d * .45, H + n * 6.0 - d * .1, H + n * 7.0 + d * .12, H - n * 7.0 + d * .12, H - n * 6.0 - d * .1, N - n * 8.2 + d * .45]
    curve(L.c, [f(p) for p in pts], k=.45); m = np.maximum(m, L.fill())
    if coat or skirt:
        t = coat or 0.32; w = 1.0 + (.35 if coat else .1)
        pts = [H + n * 6.5 - d * .15, H + n * 10 * w + d * t, H + n * 3 + d * (t * .82), H - n * 4 + d * (t * 1.05), H - n * 11 * w + d * (t * .9), H - n * 6.5 - d * .15]
        curve(L.c, [f(p) for p in pts], k=.5); m = np.maximum(m, L.fill())
    for i in (0, 1):
        sh = N + n * (9.0 if i == 0 else -9.0) + d * .07
        if (sh[0] - neck[0]) * (P['e'][i][0] - neck[0]) < 0:
            sh = N - n * (9.0 if i == 0 else -9.0) + d * .07
        m = u(f(sh), f(P['e'][i]), 3.9 * s, 3.0 * s); m = u(f(P['e'][i]), f(P['w'][i]), 3.0 * s, 2.2 * s)
        L.c.new_path(); L.c.arc(*f(P['w'][i]), 2.7 * s, 0, T); m = np.maximum(m, L.fill())
    m = u(f(neck), f(head), 2.9 * s, 3.0 * s)
    L.c.new_path(); ell(L.c, *f(head), 5.6 * s, 6.9 * s); m = np.maximum(m, L.fill())
    if hair:
        hx, hy = head; k = 1
        for (a, b, r) in (((hx - 4, hy - 3), (hx - 11, hy + 3), 3), ((hx - 2, hy - 5), (hx - 9, hy - 6), 2.6), ((hx + 1, hy - 5), (hx - 3, hy - 10), 2.6), ((hx - 4, hy + 1), (hx - 9, hy + 9), 2.4)):
            m = u(f(a), f(b), r * s, .5 * s)
    old = L.rim; L.rim = rim
    L.lit(m, col, mat, 4.2 * s, 1.15, shadow=.35, wear=0, sat_dirt=False)
    L.rim = old
    # the light behind eats into the outline, from one side only
    b = blur(m, 1.5 * L.ss); gy, gx = np.gradient(b); g = np.hypot(gx, gy) + 1e-6
    d = np.clip((gx * -.62 + gy * .78) / g, 0, 1) ** 1.2
    e = np.clip(blur(1 - m, .9 * L.ss) * m * 2.3, 0, 1) ** 1.5
    L.add += lin(rim[0]) * (e * (d * .85 + .05) * .8 * rim[1])[..., None]
    if light:
        L.light(m, rim[0], light)
    return f(P['w'][0]), f(P['w'][1])


def save(L, exposure=1.0):
    return L.image(exposure, 1.12, .010, (128, 128))
