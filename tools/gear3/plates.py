"""The wardrobe workshop, part 2: plates over a surface map, relief ornament, straps, skirts, fittings, fur and feathers."""
from .core import *
import sys
# ---------------------------------------------------------------- surface maps: (u, v) in metres -> point and normal
class Map:
    def __call__(s, uv, h=0.):
        uv = np.atleast_2d(np.asarray(uv, float)); e = 2e-3; p = s.pos(uv); a = s.pos(uv + [e, 0]) - s.pos(uv - [e, 0]); b = s.pos(uv + [0, e]) - s.pos(uv - [0, e]); n = unit(np.cross(a, b)) * s.sgn; return p + n * np.asarray(h, float).reshape(-1, 1), n
def _env(r, sm, it=4):
    """fill the misses and draw a smooth hull over a height grid"""
    ok = np.isfinite(r); x = np.where(ok, r, 0); w = ok.astype(float); s = 1.
    while (w < .05).any() and s < 60: a, b = gaussian_filter(x * ok, s), gaussian_filter(ok.astype(float), s); m = (w < .05) & (b > .02); x[m] = a[m] / b[m]; w[m] = 1; s *= 1.6
    r = x.copy()
    for _ in range(it): r = np.maximum(gaussian_filter(r, sm, mode='nearest'), x)
    return gaussian_filter(r, sm * .5, mode='nearest')
class Cyl(Map):
    """wrapped round an axis a -> b. u = angle * R measured from ref, v = distance from a along the axis. extra(u, v) adds distance from the axis"""
    def __init__(s, u, a, b, ref, th=(-180, 180), v=None, off=.006, smooth=2., extra=None, far=.45, n=(49, 40)):
        s.a = np.asarray(a, float); ax = np.asarray(b, float) - s.a; s.L = np.linalg.norm(ax); s.ax = ax / s.L; s.ref = unit(np.asarray(ref, float) - (np.asarray(ref, float) @ s.ax) * s.ax); s.sd = np.cross(s.ax, s.ref); s.extra = extra; v = v or (0, s.L); s.th = np.radians(th); s.v = v; T, V = np.meshgrid(np.linspace(*s.th, n[0]), np.linspace(*v, n[1])); D = np.cos(T)[..., None] * s.ref + np.sin(T)[..., None] * s.sd; O = s.a + V[..., None] * s.ax; t, k, _ = u.t.rays((O + D * far).reshape(-1, 3), -D.reshape(-1, 3), far); r = np.where(k >= 0, far - t, np.nan).reshape(T.shape); s.g = _env(r, smooth) + off; s.R = float(np.median(s.g)); s.n = n; s.sgn = 1; m = A([[(s.th[0] + s.th[1]) / 2 * s.R, (v[0] + v[1]) / 2]]); s.sgn = 1 if ((s(m)[1] * (s.pos(m) - s.a - s.ax * m[0, 1])).sum() > 0) else -1
    def pos(s, uv):
        T = uv[:, 0] / s.R; i = (T - s.th[0]) / (s.th[1] - s.th[0]) * (s.n[0] - 1); j = (uv[:, 1] - s.v[0]) / (s.v[1] - s.v[0]) * (s.n[1] - 1); r = map_coordinates(s.g, [j, i], order=3, mode='nearest'); r = r + (s.extra(uv[:, 0], uv[:, 1]) if s.extra else 0); return s.a + uv[:, 1:2] * s.ax + r[:, None] * (np.cos(T)[:, None] * s.ref + np.sin(T)[:, None] * s.sd)
class Flat(Map):
    """projected along a direction: o = centre, n = outward, up = direction of v; u runs to the viewer's right"""
    def __init__(s, u, o, n, up=(0, 0, 1), size=(.2, .2), off=.006, smooth=2., extra=None, far=.3, g=40):
        s.o = np.asarray(o, float); s.nn = unit(np.asarray(n, float)); up = np.asarray(up, float); s.up = unit(up - (up @ s.nn) * s.nn); s.rt = np.cross(s.up, s.nn); s.extra = extra; s.size = size; s.gn = g; x = np.linspace(-1, 1, g); X, Y = np.meshgrid(x * size[0], x * size[1]); O = s.o + X[..., None] * s.rt + Y[..., None] * s.up + s.nn * far; t, k, _ = u.t.rays(O.reshape(-1, 3), -s.nn[None], 2 * far); s.g = _env(np.where(k >= 0, far - t, np.nan).reshape(X.shape), smooth) + off; s.sgn = 1; s.sgn = 1 if s(A([[0, 0]]))[1][0] @ s.nn > 0 else -1
    def pos(s, uv): i, j = ((uv[:, k] / s.size[k] + 1) / 2 * (s.gn - 1) for k in (0, 1)); h = map_coordinates(s.g, [j, i], order=3, mode='nearest') + (s.extra(uv[:, 0], uv[:, 1]) if s.extra else 0); return s.o + uv[:, :1] * s.rt + uv[:, 1:2] * s.up + h[:, None] * s.nn
class Strip(Map):
    """along a line on a surface: u = distance along it, v = sideways"""
    def __init__(s, P, N, closed=False, off=0.):
        s.sgn = 1; s.cl = closed; P, N = np.asarray(P, float), np.asarray(N, float); T, N, S = frames(P, N, closed)
        if closed: P, N, S = (np.concatenate([a, a[:1]]) for a in (P, N, S))
        s.P, s.N, s.S = P + N * off, N, S; s.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s.L = s.l[-1]
    def f(s, a, x): x = x % s.L if s.cl else x; return np.stack([np.interp(x, s.l, a[:, i]) for i in range(3)], 1)
    def pos(s, uv): return s.f(s.P, uv[:, 0]) + s.f(s.S, uv[:, 0]) * uv[:, 1:2]
    def __call__(s, uv, h=0.): uv = np.atleast_2d(np.asarray(uv, float)); n = unit(s.f(s.N, uv[:, 0])); return s.pos(uv) + n * np.asarray(h, float).reshape(-1, 1), n
# ---------------------------------------------------------------- 2D
def inside(P, q):
    x, y = q[:, 0][:, None], q[:, 1][:, None]; a, b = P, np.roll(P, -1, 0); c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-12, b[:, 1] - a[:, 1]) + a[:, 0]); return c.sum(1) % 2 == 1
def pdist(P, q, closed=True):
    a = P if closed else P[:-1]; b = np.roll(P, -1, 0) if closed else P[1:]; v = b - a; t = np.clip(((q[:, None] - a) * v).sum(2) / (v * v).sum(1).clip(1e-15), 0, 1); return np.linalg.norm(q[:, None] - a - t[..., None] * v, axis=2).min(1)
def area(P): x, y = P.T; return .5 * (x * np.roll(y, -1) - y * np.roll(x, -1)).sum()
def sample(P, step):
    """walk a polygon, keep its corners"""
    o = []
    for a, b in zip(P, np.roll(P, -1, 0)): n = max(1, int(round(np.linalg.norm(b - a) / step))); o.append(a + (b - a) * np.arange(n)[:, None] / n)
    return np.concatenate(o)
def inset(P, d):
    e = np.roll(P, -1, 0) - P; n = unit(np.stack([-e[:, 1], e[:, 0]], 1)); m = np.roll(n, 1, 0) + n; k = (m * n).sum(1).clip(.35); return P + m / k[:, None] * d
def shape(*pts, n=6, step=.016):
    """outline from corner points; a point given as (x, y, 1) is rounded, so runs of them become curves"""
    P = [tuple(p) + (0,) if len(p) == 2 else tuple(p) for p in pts]; m = len(P); o = []
    for i, (x, y, r) in enumerate(P):
        if not r: o.append([(x, y)]); continue
        b = A(x, y); a, c = A(*P[i - 1][:2]), A(*P[(i + 1) % m][:2]); a = (a + b) / 2 if P[i - 1][2] else a + (b - a) * .35; c = (c + b) / 2 if P[(i + 1) % m][2] else c + (b - c) * .35; t = np.linspace(0, 1, n)[:, None]; o.append((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c)
    P = np.concatenate([np.asarray(x, float) for x in o]); P = P[np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > 1e-5]; P = P[::-1] if area(P) < 0 else P; return sample(P, step)
def flipx(P): return (np.asarray(P) * [-1, 1])[::-1]
def fill(C, L):
    """triangles inside a closed outline: (points, faces), the outline points come first"""
    lo, hi = C.min(0), C.max(0); X, Y = np.meshgrid(np.arange(lo[0], hi[0], L), np.arange(lo[1], hi[1], L * .866)); X[1::2] += L / 2; g = np.stack([X.ravel(), Y.ravel()], 1); g = g[inside(C, g)] if len(g) else g; g = g[pdist(C, g) > L * .55] if len(g) else g; Q = np.concatenate([C, g]); T = Delaunay(Q + np.sin(np.arange(2 * len(Q))).reshape(-1, 2) * 1e-7).simplices; c = Q[T].mean(1); a = Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]; ar = a[0][:, 0] * a[1][:, 1] - a[0][:, 1] * a[1][:, 0]; T = np.where(ar[:, None] < 0, T[:, ::-1], T); return Q, T[inside(C, c) & (np.abs(ar) > 1e-9)]
def _rings(M, R, close=True):
    """stitch contours [(2D points, height)] to a part, sharp from ring to ring"""
    P = [M(c, h)[0] for c, h in R]; n = len(P[0]); i = np.arange(n); j = (i + 1) % n if close else i[:-1] + 1; i = i if close else i[:-1]; F = np.concatenate([np.concatenate([np.stack([k * n + i, k * n + j, (k + 1) * n + j], 1), np.stack([k * n + i, (k + 1) * n + j, (k + 1) * n + i], 1)]) for k in range(len(P) - 1)]); uv = np.concatenate([np.c_[c[:, 0], c[:, 1] + .3 * h] for c, h in R]); return Part(np.concatenate(P), F, uv)
class Plate(list): pass
def plate(M, out, mat='Metal.dark', rim='Trim.silver', w=.007, hi=.0022, t=.0035, L=.02, puff=.0, hf=None, back=False, edge=.0012, wear=.8, steps=()):
    """a metal or hardened leather plate with thickness and a raised rim. out = outline (shape()), w = rim width (0 = none), puff = dome height, hf(uv) = own relief. Returns [(material, part)]"""
    hf = hf or (lambda uv: 0 * uv[:, 0]); O = Plate(); O.h = lambda uv: hf(uv) + puff * (1 - np.exp(-(pdist(out, uv) / .03) ** 1.5)); H = lambda c, h=0.: h + hf(c) + puff * (1 - np.exp(-(pdist(out, c) / .03) ** 1.5)); c0, c1 = out, inset(out, edge); s = M.sgn
    if w: a, b = inset(out, w - edge), inset(out, w); r = _rings(M, [(c0, H(c0, -t)), (c0, H(c0, hi - edge * .6)), (c1, H(c1, hi)), (a, H(a, hi)), (b, H(b, -.0004))]); n = len(out); r.c[n:3 * n, 1] = wear; r.c[3 * n:4 * n, 1] = wear * .8; r.c[4 * n:, 0] = .5; O.append((rim, r)); C, lo = b, 0.
    else: r = _rings(M, [(c0, H(c0, -t)), (c0, H(c0, -edge)), (c1, H(c1))]); r.c[len(out):, 1] = wear; O.append((mat, r)); C, lo = c1, 0.
    for d, h in steps: a, b = inset(out, w + d), inset(out, w + d + abs(h)); O.append((mat, _rings(M, [(C, H(C, lo)), (a, H(a, lo)), (b, H(b, lo + h))]))); C, lo = b, lo + h
    Q, T = fill(C, L); p, _ = M(Q, H(Q, lo)); f = Part(p, T, Q); f.c[:len(C), 0] = .72; O.append((mat, f))
    if back: Q, T = fill(out, L * 1.4); p, _ = M(Q, H(Q, -t)); f = Part(p, T[:, ::-1], Q); f.c[:, 0] = .6; O.append((mat, f))
    if s < 0:
        for _, x in O: x.f = x.f[:, ::-1].copy()
    return O
def stroke(M, pts, w=.006, h=.0025, ends=(.05, .05), n=10, base=0., flat=0.):
    """a tapered raised stroke along 2D control points: one leaf, tendril, flame, claw mark. flat > 0 gives a broad top"""
    P = curve(np.asarray(pts, float), max(2, n // max(len(pts) - 1, 1))) if len(pts) > 2 else np.linspace(pts[0], pts[1], n); T = unit(np.gradient(P, axis=0)); S = np.stack([-T[:, 1], T[:, 0]], 1); x = np.linspace(0, 1, len(P)); k = np.where(x < .5, ends[0] + (1 - ends[0]) * np.sin(np.pi * x), ends[1] + (1 - ends[1]) * np.sin(np.pi * x)); q = [(-.5, 0), (-.5 * flat, 1), (.5 * flat, 1), (.5, 0)] if flat else [(-.5, 0), (0, 1), (.5, 0)]; b = base(P) if callable(base) else base; R = [M(P + S * (a * w * k)[:, None], b - .0007 + (z * (h + .0007)) * (k ** .6))[0] for a, z in q]; g = grid(np.stack(R, 1)); m = len(q); g.c[:, 1] = np.tile([0, .7, 0] if m == 3 else [0, .7, .7, 0], len(P)); g.c[:, 0] = np.tile([.55, 1, .55] if m == 3 else [.55, 1, 1, .55], len(P)); return _out(g, *M(P))
def _flip(g): g = g.copy(); g.f = g.f[:, ::-1].copy(); return g
def band(M, pts, w=.004, h=.0016, closed=False, base=0.):
    """a flat raised line with mitred corners (meander, borders)"""
    P = np.asarray(pts, float); e = np.roll(P, -1, 0) - P; n = unit(np.stack([-e[:, 1], e[:, 0]], 1)); a = np.roll(n, 1, 0)
    if not closed: a[0] = n[0]; n[-1] = a[-1]
    m = a + n; m = m / (m * n).sum(1).clip(.4)[:, None]; b = base(P) if callable(base) else base; R = np.stack([M(P + m * (k * w), b + z)[0] for k, z in ((-.5, -.0006), (-.36, h), (.36, h), (.5, -.0006))], 1); R = np.concatenate([R, R[:1]]) if closed else R; g = grid(R); g.c[:, 1] = np.tile([0, .7, .7, 0], len(R)); g.c[:, 0] = np.tile([.6, 1, 1, .6], len(R)); return _out(g, *M(P))
def meander(L, h=.018, n=None):
    """our Greek key as one open line, L long, h high, starting at (0, 0)"""
    n = n or max(1, int(round(L / (h * 1.5)))); s = L / n; o = [(0, 0)]
    for i in range(n): x = i * s; o += [(x + .02 * s, 0), (x + .02 * s, h), (x + .78 * s, h), (x + .78 * s, h * .33), (x + .40 * s, h * .33), (x + .40 * s, h * .64), (x + .56 * s, h * .64)][:7] if False else [(x, h), (x + .74 * s, h), (x + .74 * s, h * .34), (x + .36 * s, h * .34), (x + .36 * s, 0), (x + s, 0)]
    return A(o)
def tr(P, x=0, y=0, a=0, s=1., flip=False): P = np.asarray(P, float) * [(-s if flip else s), s]; a = np.radians(a); return P @ A([np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]) + [x, y]
def flames(s=1.):
    """our flame / wind scroll, unit height about 1: list of (points, width)"""
    return [([(0, 0), (.10, .30), (-.02, .62), (.12, 1.0)], .16), ([(.03, .06), (.30, .22), (.34, .52), (.20, .70)], .12), ([(.0, .10), (-.22, .28), (-.20, .55), (-.34, .74)], .12), ([(.16, .10), (.44, .10), (.60, .30), (.50, .46), (.40, .36)], .09), ([(-.10, .12), (-.36, .10), (-.50, .26), (-.42, .40), (-.34, .32)], .09)]
def laurel(L=1., n=6):
    """a laurel branch from (0,0) up to (0,L)"""
    o = [([(0, 0), (.02 * L, L * .5), (0, L)], .035 * L)]
    for i in range(n): y = L * (.08 + .86 * i / n); l = L * (.30 - .02 * i); o += [([(0, y), (sd * l * .45, y + l * .30), (sd * l * .62, y + l * .85)], .10 * L) for sd in (-1, 1)]
    return o + [([(0, L * .92), (.01, L * 1.05), (0, L * 1.2)], .10 * L)]
def waves(n, s): return [([(i * s, 0), (i * s + .55 * s, .10 * s), (i * s + .85 * s, .50 * s), (i * s + .55 * s, .80 * s), (i * s + .30 * s, .58 * s), (i * s + .48 * s, .42 * s)], .13 * s) for i in range(n)]
def relief(M, motif, x=0, y=0, a=0, s=1., flip=False, h=.0025, n=9, base=0., k=1.): return join([stroke(M, tr(p, x, y, a, s, flip), w * s * k, h, n=n, base=base) for p, w in motif])
# ---------------------------------------------------------------- fittings: built round the origin, front +Z, up +Y
def lathe(prof, n=10, start=0.):
    """profile (radius, height along Z) turned round Z"""
    a = np.arange(n) / n * 2 * np.pi + start; P = np.array([[(r * np.cos(t), r * np.sin(t), z) for t in a] for r, z in prof]); q = grid(P, True, flip=False); return orient(q, A(0, 0, np.mean([z for _, z in prof])))
def stud(r=.005, h=.003, n=7): q = lathe([(r, -.001), (r * .8, h * .7), (r * .0, h)], n); q.c[:, 1] = .35 + .4 * (q.p[:, 2] > h * .5); return q
def spike(r=.008, h=.03, n=6): q = lathe([(r, -.001), (r * .92, h * .12), (r * .55, h * .5), (0, h)], n); q.c[:, 1] = ss(.2 * h, h, q.p[:, 2]) * .8; return q
def button(r=.011, h=.004, n=12): q = lathe([(r, -.001), (r, h * .7), (r * .86, h), (r * .70, h), (r * .62, h * .55), (r * .2, h * .6), (0, h * .9)], n); q.c[:, 1] = np.where(np.abs(q.p[:, 2] - h) < 1e-4, .75, 0); q.c[:, 0] = np.where(np.abs(q.p[:, 2] - h * .55) < 1e-4, .45, 1); return q
def bar(P, r=.002, n=4, closed=False, up=(0, 0, 1)): a = (np.arange(n) + .5) / n * 2 * np.pi; P = np.asarray(P, float); q = sweep(P, np.tile(A(*up), (len(P), 1)), np.stack([np.cos(a), np.sin(a)], 1) * r * (1.25 if n == 4 else 1), closed, ring=True); q = orient(q, P.mean(0)) if not closed else _tube(q, P); return q
def _tube(q, P):
    x = q.p[q.f]; f = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); c = x.mean(1); k = np.linalg.norm(c[:, None] - P, axis=2).argmin(1); return q if ((c - P[k]) * f).sum() > 0 else _flip(q)
def rrect(w, h, r, n=3): return np.array([(sx * (w / 2 - r) + r * np.cos(t), sy * (h / 2 - r) + r * np.sin(t), 0) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(t0 + np.linspace(0, 90, n))])
def buckle(w=.034, h=.03, r=.0024, prong=True):
    """frame with a bar and a tongue; the strap runs along X"""
    q = [bar(rrect(w, h, min(w, h) * .22, 2), r, 4, True), bar([(-w * .12, -h / 2, 0), (-w * .12, h / 2, 0)], r * .8)]
    if prong: q.append(bar([(-w * .12, 0, r), (w * .2, 0, r * 1.5), (w * .54, 0, r * .9)], r * .75))
    q = join(q); q.c[:, 1] = np.where(q.p[:, 2] > r * .3, .6, .1); q.p[:, 2] += r * .6; return q
def ringm(R=.012, r=.002, n=12): a = np.arange(n) / n * 2 * np.pi; return bar(np.stack([R * np.cos(a), R * np.sin(a), a * 0], 1), r, 4, True)
def gem(w=.012, h=.016, d=.006, n=8): a = (np.arange(n) + .5) / n * 2 * np.pi; f = lambda k, z: [(np.cos(t) * w / 2 * k, np.sin(t) * h / 2 * k, z) for t in a]; q = orient(grid(np.array([f(1, -.001), f(1, d * .35), f(.62, d)]), True), A(0, 0, 0)); return join([q, orient(Part(np.array(f(.62, d)), np.array([(0, i, i + 1) for i in range(1, n - 1)]), np.array(f(.62, d))[:, :2]), n=(0, 0, 1))])
def box(w, h, d, b=.004): 
    """bevelled box, back at z = 0"""
    r = lambda k, z: rrect(w - 2 * k, h - 2 * k, max(b * 1.6 - k, .0008), 2) + A(0, 0, z); q = orient(grid(np.array([r(0, 0), r(0, d - b), r(b, d)]), True), A(0, 0, d / 2)); c = r(b, d); return join([q, orient(Part(c, np.array([(0, i, i + 1) for i in range(1, len(c) - 1)]), c[:, :2]), n=(0, 0, 1))])
def pouch(w=.08, h=.08, d=.035):
    """belt bag: [(slot name, part)] -> leather body with flap, brass stud"""
    P = []; 
    for z, k, o in ((0, .92, 0), (d * .35, 1.04, -.004), (d * .8, .98, -.003), (d, .74, 0)): P.append(rrect(w * k, h * k, h * .26 * k, 3) + A(0, o - .06 * h * (z > 0), z))
    b = orient(grid(np.array(P), True), A(0, 0, d / 2)); c = P[-1]; b = join([b, orient(Part(c, np.array([(0, i, i + 1) for i in range(1, len(c) - 1)]), c[:, :2]), n=(0, 0, 1))]); y = np.linspace(-1, 1, 7); fl = []
    for t, (yy, z) in enumerate([(h * .50, .002), (h * .53, d * .5), (h * .47, d + .004), (h * .2, d + .008), (-h * .08, d + .006)]): fl.append([(x * w * (.54 if t < 4 else .40), yy - (.02 * h * abs(x) ** 3) + (.12 * h * x * x if t == 4 else 0), z - .004 * abs(x) ** 3) for x in y])
    f = orient(grid(np.array(fl)), A(0, 0, 0)); f = rim_of(f, 0, .003); s = place(stud(.007, .004), (0, -h * .01, d + .006)); return b, f, s
def vial(r=.009, h=.055, n=8):
    """glass tube standing along +Y: (glass, liquid, cap)"""
    a = np.arange(n) / n * 2 * np.pi; R = lambda rr, y: [(rr * np.cos(t), y, rr * np.sin(t)) for t in a]; g = orient(grid(np.array([R(r * .1, 0), R(r * .75, .003), R(r, .009), R(r, h * .8), R(r * .55, h * .9), R(r * .55, h)]), True), A(0, h / 2, 0)); c = orient(grid(np.array([R(r * .72, h * .94), R(r * .72, h * 1.12), R(.0003, h * 1.13)]), True), A(0, h, 0)); return g, c
def chain(P, link=.012, r=.0016, up=(0, 0, 1), flat=False):
    """real links along a path"""
    Q = resample(P, link * .72); o = []; n = 6
    for i in range(len(Q) - 1):
        d = Q[i + 1] - Q[i]; c = (Q[i + 1] + Q[i]) / 2; x = unit(d); a = np.asarray(up, float); a = unit(a - (a @ x) * x); b = np.cross(x, a); s = b if i % 2 or flat else a; t = np.arange(n) / n * 2 * np.pi + np.pi / n; L = c + np.outer(np.cos(t), x) * link * .56 + np.outer(np.sin(t), s) * link * .34; o.append(_tube(sweep(L, np.tile(np.cross(x, s), (n, 1)), A((-1, 0), (0, 1), (1, 0), (0, -1)) * r, True, ring=True), L))
    q = join(o); q.c[:, 1] = .45; return q
def rope(P, r=.006, n=6, twist=0): 
    P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); N = np.cross(T, A(0, 0, 1) + T[:, [1, 2, 0]] * .01); N = unit(np.where(np.linalg.norm(N, axis=1, keepdims=True) < .1, A(1, 0, 0), N)); a = np.arange(n) / n * 2 * np.pi; q = sweep(P, N, np.stack([np.cos(a), np.sin(a)], 1) * r, ring=True); q = _tube(q, P); q.uv = q.uv * 1.; return q
def tassel(at, L=.09, r=.012, down=(0, 0, -1), n=9):
    """bound head and a skirt of threads"""
    d = unit(A(*down)); a = unit(np.cross(d, A(.3, 1, .2))); b = np.cross(d, a); at = np.asarray(at, float); R = lambda k, z, j=0: [at + d * z * L + (np.cos(t) * a + np.sin(t) * b) * r * k * (1 + (j if i % 2 else -j)) for i, t in enumerate(np.arange(n) / n * 2 * np.pi)]; q = orient(grid(np.array([R(.1, -.02), R(.55, .02), R(.62, .12), R(.36, .20), R(.75, .30, .1), R(1.0, .65, .16), R(1.05, .95, .24), R(.8, 1.02, .4)]), True), at + d * L * .5); q.c[:, 0] = .75 + .25 * np.sin(np.arange(len(q.p)) * 2.1); return q
def feather(L=.2, w=.045, bend=.15, n=7, tip=.0):
    """one feather along +Y, front +Z, slightly cupped, both sides"""
    t = np.linspace(0, 1, n); k = np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .55 * (1 - .35 * t); k[-1] = .02; y = L * t; z = -bend * L * t ** 2; P = np.stack([np.stack([s * w / 2 * k + .06 * w * t * 0, y + (.10 * w if s else 0) * -1 * abs(s), z + (.004 if s == 0 else -.0025 * abs(s))], 1) for s in (-1, 0, 1)], 1); q = orient(grid(P), n=(0, 0, 1)); q.c[:, 0] = np.tile([.95, .62, .95], n) * np.repeat(.55 + .45 * ss(0, .5, t), 3); q.c[:, 1] = 0; b = _flip(q); b.p = b.p - A(0, 0, .0012); b.c[:, 0] *= .7; return join([q, b])
def tufts(P, N, D, L=.04, w=.011, lift=.45, rnd=None, curl=.5):
    """fur as real pointed locks: roots P, normals N, lie direction D"""
    r = rnd or np.random.default_rng(3); n = len(P); D = unit(D - (D * N).sum(1, keepdims=True) * N + r.normal(0, .22, (n, 3))); l = (L if np.ndim(L) else np.full(n, L)) * r.uniform(.7, 1.25, n); S = unit(np.cross(D, N) + r.normal(0, .15, (n, 3))); d0 = unit(D + N * lift); o = []; t = [0, .4, .75, 1.]; G = np.zeros((n, 4, 3, 3))
    for i, a in enumerate(t): c = P - N * .004 + (d0 * a + (D - N * .35 - d0) * curl * a * a) * l[:, None]; k = w * A(1., .95, .55, .04)[i] * r.uniform(.8, 1.2, n)[:, None]; G[:, i, 0], G[:, i, 1], G[:, i, 2] = c - S * k / 2, c + N * k * .32, c + S * k / 2
    F = []; 
    for i in range(3):
        for j in range(2): a, b, c_, d = i * 3 + j, i * 3 + j + 1, i * 3 + 3 + j, i * 3 + 4 + j; F += ([(a, b, d), (a, d, c_)] if i < 2 else [(a, b, d)] if j == 0 else [(a, b, c_)])
    F = np.array(F); q = Part(G.reshape(-1, 3), (F[None] + np.arange(n)[:, None, None] * 12).reshape(-1, 3), np.tile(np.array([(j * .5 * w, -i * .33 * np.mean(l)) for i in range(4) for j in range(3)]), (n, 1)) + np.repeat(r.uniform(0, 1, (n, 2)), 12, 0)); x = q.p[q.f]; f = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); s = (f * np.repeat(N, len(F), 0)).sum(1).sum(); q = q if s > 0 else _flip(q); q.c[:, 0] = np.tile(np.repeat([.35, .7, .95, 1.], 3), n); return q
def scatter(q, n, rnd=None):
    """even random points on a part: positions, normals, weights function"""
    r = rnd or np.random.default_rng(1); x = q.p[q.f]; ar = np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1); c = np.cumsum(ar); k = np.searchsorted(c, (np.arange(n) + r.uniform(0, 1, n)) / n * c[-1]).clip(0, len(ar) - 1); b = r.dirichlet((1, 1, 1), n); N = q.normals()[q.f[k]]; return (x[k] * b[..., None]).sum(1), unit((N * b[..., None]).sum(1))
# ---------------------------------------------------------------- straps
class Strap:
    """a belt of leather drawn tight over what is below. pts = rough 3D control points; closed = a loop. P, N = its centre line afterwards"""
    def __init__(s, u, pts, w=.03, t=.004, lift=.002, closed=False, step=.026, tight=30, smooth=True):
        s.u, s.w, s.t, s.cl = u, w, t, closed; P = resample(curve(pts, 8, closed) if smooth else pts, step, closed); P0 = P.copy(); lo = lift
        for i in range(tight):
            P = smoothline(P, 1, closed) if i else P; Q, N = u.push(P, lo); P = Q if closed else np.r_[Q[:1], Q[1:-1], Q[-1:]]
            if not closed: P[0], P[-1] = u.push(P0[:1], lo)[0][0], u.push(P0[-1:], lo)[0][0]
            if i % 6 == 5: P = resample(P, step, closed)
        N = u.near(P)[1]
        for _ in range(4): N = unit((np.roll(N, 1, 0) + 2 * N + np.roll(N, -1, 0)) if closed else np.r_[N[:1], N[:-2] + 2 * N[1:-1] + N[2:], N[-1:]])
        T, N, S = frames(P, N, closed); h = np.full(len(P), -1.)
        for o in (-.5, -.25, 0, .25, .5): d, k, _ = u.t.rays(P + S * o * w + N * .05, -N, .09); h = np.maximum(h, np.where(k >= 0, .05 - d, -1))
        h = np.maximum(h + lo, 0); g = h.copy()
        for _ in range(5): g = np.maximum(h, (np.roll(g, 1) + g + np.roll(g, -1)) / 3 if closed else np.r_[g[:1], (g[:-2] + g[1:-1] + g[2:]) / 3, g[-1:]])
        s.P, s.N = P + N * g[:, None], N; s.map = Strip(s.P, s.N, closed, t); s.L = s.map.L
    def body(s, ends=None, ridge=None, edge=.7):
        w, t = s.w, s.t; ridge = w > .034 if ridge is None else ridge; e = min(.0035, w * .16); sec = [(-w / 2, -t * .6), (-w / 2, t * .7), (-w / 2 + e * .4, t), (-w / 2 + e, t * .72), (w / 2 - e, t * .72), (w / 2 - e * .4, t), (w / 2, t * .7), (w / 2, -t * .6)] if ridge else [(-w / 2, -t * .6), (-w / 2, t * .8), (-w / 2 + .0012, t), (w / 2 - .0012, t), (w / 2, t * .8), (w / 2, -t * .6)]
        k = np.ones(len(s.P))
        if ends: l = s.map.l[:len(k)]; k = np.minimum(np.where(ends[0], np.sqrt(np.clip(l / (w * .5), .02, 1)), 1), np.where(ends[1], np.sqrt(np.clip((s.L - l) / (w * .7), .02, 1)), 1))
        q = sweep(s.P, s.N, sec, s.cl, np.stack([k, np.ones(len(k))], 1)); m = len(sec); i = np.arange(len(q.p)) % m; n = len(s.P) + (1 if s.cl else 0); q.c[:n * m, 1] = np.where(np.isin(i[:n * m], (1, 2, m - 2, m - 3) if ridge else (1, m - 2)), edge, 0); q.c[:n * m, 0] = np.where(np.isin(i[:n * m], (0, m - 1)), .4, np.where(np.isin(i[:n * m], (3, m - 4)) & bool(ridge), .6, 1)); return orient(q, n=None, c=s.P.mean(0)) if s.cl else _out(q, s.P, s.N)
    def bind(s, q, at=None):
        """everything on the strap moves with the point of the layer below its centre line"""
        return s.u.bind(q, at) if at is not None else s.u.bind(q, s.P[np.linalg.norm(q.p[:, None] - s.P, axis=2).argmin(1)])
    def at(s, x): x = x * s.L if abs(x) <= 1 else x; p, n = s.map(A([[x, 0]])); T = unit(s.map(A([[min(x + .004, s.L), 0]]))[0] - s.map(A([[max(x - .004, 0), 0]]))[0]); return p[0], n[0], T[0]
    def put(s, q, x, side=0., h=0., flip=1): p, n, T = s.at(x); S = np.cross(n, T); return place(q, p + n * h + S * side, n, S * flip)
    def holes(s, x0, n=5, gap=.022, r=.0028): return join([s.put(lathe([(r * 1.5, 0), (r, .0008), (r * .7, -.0006), (0, -.0006)], 6), x0 + i * gap / s.L, h=-.0010) for i in range(n)])
    def studs(s, n, r=.004, h=.0025, side=0., a=.03, b=.97): return join([s.put(stud(r, h), x, side, -.0012) for x in np.linspace(a, b, n)])
def _out(q, P, N): x = q.p[q.f]; f = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); k = np.linalg.norm(x.mean(1)[:, None] - P, axis=2).argmin(1); up = (f * N[k]).sum(1); return q if up.sum() > 0 else _flip(q)
def loop(u, c, z, w=.045, t=.0045, lift=.002, tilt=0., centre=None, n=40, **k):
    """belt round the trunk at height z(angle) or z; tilt lifts its left side"""
    th = np.arange(n) / n * 2 * np.pi - np.pi; D = np.stack([np.sin(th), -np.cos(th), 0 * th], 1); o = A(0, c.ym, 0) if centre is None else np.asarray(centre, float); zz = z(th) if callable(z) else np.full(n, float(z)); P = np.stack([D[:, 0], D[:, 1], zz + tilt * D[:, 0]], 1) * A(1, 1, 1) + o * A(1, 1, 0); t_, k_, _ = u.t.rays(P * A(0, 0, 1) + o * A(1, 1, 0) + D * .5, -D, .5); r = np.where(k_ >= 0, .5 - t_, .15)[:, None]; P = o * A(1, 1, 0) + D * (r + .01) + A(0, 0, 1) * P[:, 2:]; return Strap(u, P, w, t, lift, True, **k)
# ---------------------------------------------------------------- skirts and coat tails
def hang(c, q, soft=1., side=.93, split=True):
    """weights for cloth that hangs from the hips: front and back follow their cloth bones, the sides the thighs"""
    k = c.k; x, y, z = q.p.T; r = np.hypot(x, y - c.ym).clip(1e-6); co = -(y - c.ym) / r; hip = c.J['hip'][2]; t = ss(hip + .05 * k, hip - .20 * k, z) * soft; F = ss(.74, .985, co); B = ss(.58, .97, -co); S = 1 - np.maximum(F, B); lo = ss(.74 * k, .52 * k, z); w = np.zeros_like(q.w); w[:, ID['hips']] = 1 - t; add = lambda n, v: w.__setitem__((slice(None), ID[n]), w[:, ID[n]] + v)
    for b, m in (('front', F), ('back', B)): add(f'cloth_{b}_1', t * m * (1 - lo)); add(f'cloth_{b}_2', t * m * lo)
    L = ss(-.03, .03, x); add('upper_leg_L', t * S * L * side); add('upper_leg_R', t * S * (1 - L) * side); add('hips', t * S * (1 - side)); o = q.copy(); o.w = w; return o
def skirt(c, u, z0, z1, th=(-180, 180), flare=.10, off=.012, L=.03, ease=1.12, pleat=None, clear=.03, sim=True, steps=170, kb=.06, legs=None, side=.93, seed=.004, fold=0., g=.0006, soft=1., grow_=None, waves=None, keep=.6):
    """a hanging panel from height z0 to z1 (numbers or functions of the angle in degrees, 0 = front, 90 = left side) over the angle range th. flare = extra radius at the hem per metre; ease = surplus width at the hem, it turns into folds"""
    f = lambda v, a: np.broadcast_to(v(a) if callable(v) else float(v), a.shape).astype(float); cl = th[1] - th[0] >= 359.9; o = A(0, c.ym, 0); rm = .2; n = max(4, int(np.radians(th[1] - th[0]) * (rm + .06) / L * (1.0 + (ease - 1) * .5))); a = np.linspace(*th, n + 1); a = a[:-1] if cl else a; Z0, Z1 = f(z0, a), f(z1, a); m = max(3, int((Z0 - Z1).max() / L)); T = np.linspace(0, 1, m + 1)[:, None]; Z = Z0 + (Z1 - Z0) * T; R = np.radians(a); D = np.stack([np.sin(R), -np.cos(R), 0 * R], 1); 
    def cast(w, zz, dflt, far=.6): O = o + D[None] * far + zz[..., None] * A(0, 0, 1); t, k, _ = w.t.rays(O.reshape(-1, 3), np.broadcast_to(-D, O.shape).reshape(-1, 3), far); return np.where(k >= 0, far - t, dflt).reshape(zz.shape)
    r0 = cast(u, Z[:1], .15)[0]; r0 = r0 + off; r0 = (np.roll(r0, 1) + r0 * 2 + np.roll(r0, -1)) / 4 if cl else r0; b = cast(legs or c.u('legs'), Z, 0.) + clear; b = _env(np.where(b > clear, b, np.nan), 1.6, 3) if (b > clear).any() else b; dz = Z0 - Z; fl = flare(a)[None] if callable(flare) else flare; r = np.maximum.accumulate(np.maximum(r0 + fl * dz, np.where(dz > .015, b * ss(0, .05, dz) + r0 * (1 - ss(0, .05, dz)), 0)), 0)
    if waves: r = r + waves[1] * ss(.02, .55, dz) * (1 + np.sin(np.radians(a[None]) * waves[0] + .7 * np.sin(a[None] * .05 + dz * 3)) + .35 * np.sin(np.radians(a[None]) * waves[0] * 2.3 + 1))
    if pleat is not None: r = r + pleat(a[None], T, dz)
    P = o + D[None] * r[..., None] + Z[..., None] * A(0, 0, 1); 
    if grow_: P = grow_(P, a, T)
    q = grid(P, cl); q = orient(q, o + A(0, 0, Z.mean())) if cl or th[1] - th[0] > 150 else _flipto(q, D.mean(0)); q.w[:, ID['hips']] = 1
    if sim:
        tp = Topo(q); row = tp.get(np.repeat(np.arange(m + 1), n + 1 if not cl else n + 1)); E = lambda co_: (np.full(len(co_.z), 1.0), 1 + (ease - 1) * np.repeat(T[:, 0], n + 1)); pin = lambda co_: (np.repeat(np.arange(m + 1), n + 1) == 0) * 1.
        q = c.sim(q, E, clear * .8, pin, u=legs or c.u('legs'), steps=steps, kb=kb, g=g, seed=seed, D=A(0, 0, -1), shape=1.)
    if fold: q = repose(q, (lambda t: t.get(q.p) + t.normals(t.get(q.p)) * (noise(t.get(q.p) * A(1, 1, .15), 18) * fold)[:, None])(Topo(q)))
    q = hang(c, q, soft, side); _, _, gg = u.near(np.c_[q.p[:, :2], np.maximum(q.p[:, 2], Z0.min() - .02)]); d = gg(u.d); _, _, g2 = (legs or c.u('legs')).near(q.p); d2 = g2((legs or c.u('legs')).d); k = ss(0, .25, Z0.max() - q.p[:, 2])[:, None]; q.m = {'build': q.p + d * (1 - k) + np.where(np.abs(d2) > np.abs(d), d2, d) * k * A(1, 1, 0)}; s = soften(q, 4); s.w = q.w; return thin(s, keep, 4e-9) if keep < 1 else s
def _flipto(q, n): x = q.p[q.f]; f = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); return q if (f @ n).sum() > 0 else _flip(q)
# ---------------------------------------------------------------- the finished piece
class Pack(glbw.Glb):
    """the shared writer with 8-bit weights and joints, 16-bit indices and no shape normals: a third smaller"""
    def mesh(s, name, prims, morphs=()):
        P = []; up = glbw.up
        for mt, d in prims:
            k = np.argsort(-d['w'], 1)[:, :4]; w = np.take_along_axis(d['w'], k, 1); w = np.where(w < .006, 0, w); w /= w.sum(1, keepdims=True).clip(1e-9); q = np.round(w * 255); q[:, 0] += 255 - q.sum(1); n = len(d['p']); big = n > 65000
            a = dict(POSITION=s.acc(up(d['p']), 'VEC3', tgt=34962, mm=True), NORMAL=s.acc(up(d['n']), 'VEC3', tgt=34962), TEXCOORD_0=s.acc(np.c_[d['uv'][:, 0], 1 - d['uv'][:, 1]], 'VEC2', tgt=34962), COLOR_0=s.acc(np.clip(np.round(d['c'] * 255), 0, 255), 'VEC4', 5121, tgt=34962, norm=True), JOINTS_0=s.acc(np.where(q > 0, k, 0), 'VEC4', 5121, tgt=34962), WEIGHTS_0=s.acc(q, 'VEC4', 5121, tgt=34962, norm=True))
            P.append(dict(attributes=a, indices=s.acc(d['f'].reshape(-1), 'SCALAR', 5125 if big else 5123, tgt=34963), material=s.mat(mt), targets=[dict(POSITION=s.acc(up(d['m'][m][0]), 'VEC3', tgt=34962, mm=True)) for m in morphs]))
        s.j['meshes'].append(dict(name=name, primitives=P, weights=[0.] * len(morphs), extras=dict(targetNames=list(morphs)))); s.j['nodes'].append(dict(name=name, mesh=len(s.j['meshes']) - 1, skin=0)); s.j['nodes'][0]['children'].append(len(s.j['nodes']) - 1)
SCUFF = dict(dark=.52, steel=.45, bronze=.45, brass=.40, silver=.2)
class Piece:
    def __init__(s, c): s.c = c; s.I = []; s.T = {}
    def add(s, mat, q, crease=45, wear=None, dirt=0.):
        if isinstance(q, list): q = join(q)
        q = q.copy(); surf = mat.split('.')[-1]; fr = sys._getframe(1); fr = fr if '/sets/' in fr.f_code.co_filename else fr.f_back if '/sets/' in fr.f_back.f_code.co_filename else fr.f_back.f_back; ln = 'L%d' % fr.f_lineno; s.T[ln] = s.T.get(ln, 0) + len(q.f); wear = {'steel': .8, 'dark': .8, 'silver': .7, 'brass': .7, 'gold': .55, 'bronze': .7, 'leather': .5, 'hide': .5}.get(surf, .22) if wear is None else wear; s.I.append([mat, q, crease, wear, dirt]); return q
    def plates(s, P, u, bones=None, crease=35, wear=None, mir=False, rigid=True):
        """add a plate() list (or [(mat, part)]) stiffened onto layer u, optionally on both sides. All parts of one call share their weights"""
        P = [x for x in P if len(x[1].f)]; al = join([q for _, q in P]); b = u.rigid(al, bones) if rigid else u.bind(al); i = 0
        for m, q in P:
            n = len(q.p); g = q.copy(); g.w = b.w[i:i + n]; g.m = {'build': b.m['build'][i:i + n]}; i += n; s.add(m, g, crease, wear)
            if mir: s.add(m, mirror(g), crease, wear)
    def under(s, *extra): return Under(join([i[1] for i in s.I] + list(extra)))
    def finish(s, name, ao=True, nd=48, budget=15000):
        # faces buried under other layers go first, then the big cloth parts are thinned to the budget
        s.I = [i for i in s.I if len(i[1].f)]; allq = join([Part(i[1].p, i[1].f) for i in s.I]); x = allq.p[allq.f]; fn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); T = Tree(allq.p, allq.f); op = np.zeros(len(x)); u = unit(fn)
        for b in ((.34, .33, .33), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)): op = np.maximum(op, T.ao((x * A(b)[:, None]).sum(1) + u * .0006, u, 14, .0004, .045))
        o = 0; tot = []
        for i in s.I: n = len(i[1].f); k = op[o:o + n] > .035; o += n; i[1] = i[1].faces(k) if k.any() else None
        s.I = [i for i in s.I if i[1] is not None]; tot = sum(len(i[1].f) for i in s.I); big = [i for i in s.I if len(i[1].f) > 500]; bt = sum(len(i[1].f) for i in big)
        if tot > budget and big:
            r = max((budget - (tot - bt)) / bt, .30)
            for i in big: i[1] = thin(i[1], r, 1.5e-9)
            t2 = sum(len(i[1].f) for i in s.I); small = [i for i in s.I if 60 < len(i[1].f) and i not in big] if t2 > budget * 1.05 else []; b2 = sum(len(i[1].f) for i in small)
            for i in small: i[1] = thin(i[1], max((budget - (t2 - b2)) / b2, .45), 3e-9)
        s.raw = tot; groups = {}; 
        for m, q, cr, wr, dr in s.I:
            if 'build' not in q.m: q.m['build'] = q.p.copy()
            assert (q.w.sum(1) > .5).all(), (name, m, 'has loose vertices'); groups.setdefault(m, []).append((shade(q, cr, wr, SCUFF.get(m.split('.')[-1], 0) * min(wr / .8, 1)), dr))
        allp = join([q for g in groups.values() for q, _ in g]); tree = Tree(np.concatenate([allp.p, s.c.form.p + s.c.form.normals() * -.004]), np.concatenate([allp.f, s.c.form.f + len(allp.p)])) if ao else None; prims = []; tot = 0
        for m, g in groups.items():
            q = join([a for a, _ in g]); n = np.concatenate([a.nrm for a, _ in g]); nb = np.concatenate([a.nrb for a, _ in g]); dr = np.concatenate([np.full(len(a.p), d) for a, d in g])
            if ao: a = tree.ao(q.p + n * .0008, n, nd, .0012, .13); q.c[:, 0] = np.clip(q.c[:, 0] * np.clip(a * 1.12, 0, 1) ** 1.25, 0, 1)
            q.c[:, 2] = np.clip(q.c[:, 2] + dr * ss(.55 * s.c.k, .05, q.p[:, 2]) * (.6 + .5 * noise(q.p, 14)), 0, 1); prims.append((m, dict(p=q.p, n=n, uv=q.uv[:, :2], f=q.f, w=q.w, c=q.c, m={'build': (q.m['build'] - q.p, nb - n)}))); tot += len(q.f)
        if os.environ.get('G3'): print('  '.join(f'{a}={b}' for a, b in sorted(s.T.items(), key=lambda x: -x[1])[:14]))
        g = Pack(); g.skeleton(body.rest(s.c.sex)); g.mesh(name, prims, ['build']); os.makedirs(OUT, exist_ok=True); g.save(f'{OUT}{name}_{s.c.sex}.glb'); return tot
def thin(q, r, maxe=1e9):
    """fewer triangles where the surface is calm; folds, hems, seams of the UVs and dark creases stay"""
    t = Topo(q); cnt = np.bincount(q.key, minlength=t.n); f = decimate(t.get(q.p), t.F, q.f, (cnt > 1) | t.border, t.get(q.c[:, 0]) + .5 * t.get(q.c[:, 1]), int(len(q.f) * r), maxe); o = q.copy(); o.f = f.astype(int); return o.compact()
def shade(q, crease, wear, scuff=0.):
    """corner normals with hard edges above the crease angle, welded again; edge wear from convexity"""
    F = q.f; K = q.key[F]; m = len(F); cs = np.cos(np.radians(crease)); fn = lambda p: np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]); f0, fb = fn(q.p), fn(q.m['build']); u0 = unit(f0); k = K.reshape(-1); fc = np.repeat(np.arange(m), 3); o = np.argsort(k, kind='stable'); k_, f_ = k[o], fc[o]; st = np.r_[0, np.nonzero(np.diff(k_))[0] + 1]; cnt = np.diff(np.r_[st, len(k_)]); rep = np.repeat(cnt, cnt); a = np.repeat(np.arange(len(k_)), rep); b = np.repeat(np.repeat(st, cnt), rep) + (np.arange(len(a)) - np.repeat(np.cumsum(rep) - rep, rep)); ok = (u0[f_[a]] * u0[f_[b]]).sum(1) > cs
    N = np.zeros((3 * m, 3)); B = np.zeros((3 * m, 3)); ia = o[a[ok]]; ib = f_[b[ok]]
    for i in range(3): N[:, i] = np.bincount(ia, f0[ib, i], 3 * m); B[:, i] = np.bincount(ia, fb[ib, i], 3 * m)
    N, B = unit(N), unit(B); v = F.reshape(-1); h = np.c_[v, np.round(N * 60).astype(int)]; _, i, inv = np.unique(h, axis=0, return_index=True, return_inverse=True); vi = v[i]; r = q._all(lambda x: x[vi]); r.f = inv.reshape(-1, 3); r.key = q.key[vi]; r.nrm, r.nrb = N[i], B[i]
    if wear:
        t = Topo(q); x = t.get(q.p); n = t.normals(x); e = t.e; l = np.linalg.norm(x[e[:, 0]] - x[e[:, 1]], axis=1).clip(1e-5); d = (x[e[:, 0]] - x[e[:, 1]]); c = np.bincount(e[:, 0], (d * n[e[:, 0]]).sum(1) / l, t.n) - np.bincount(e[:, 1], (d * n[e[:, 1]]).sum(1) / l, t.n); c = c / t.deg[:, 0]; r.c[:, 1] = np.clip(np.maximum(r.c[:, 1], ss(.10, .42, c)[r.key]) * wear * (1.1 + .5 * noise(r.p, 45)), 0, 1); r.c[:, 1] = np.where(r.c[:, 1] < .22, 0, r.c[:, 1]); r.c[:, 1] = np.maximum(r.c[:, 1], scuff * ss(.25, .75, noise(r.p, 38))); r.c[:, 0] *= 1 - .45 * ss(.06, .35, -c)[r.key]
    else: r.c[:, 1] = 0
    return r
__all__ = [n for n in globals() if not n.startswith('__')]
