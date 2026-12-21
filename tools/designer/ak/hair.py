"""Hair built from guided locks: each lock walks over the scalp along a flow field, then falls with gravity."""
from .race import *
AZ = np.radians([0, 25, 45, 62, 80, 98, 120, 150, 180]); HL = [.208, .207, .196, .160, .118, .122, .075, .046, .040]
def az(P): Q = A(P) - CH; return np.arctan2(np.abs(Q[:, 0]), -(Q[:, 1] - .01))
def hairline(P, up=0.): return (P[:, 2] - CH[2]) - np.interp(az(P), AZ, HL) - up
def scalp_dir(a, e):
    """azimuth (0 front, + to character's left, degrees), elevation degrees"""
    a, e = np.radians(a), np.radians(e); return np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e) * np.ones_like(a)], -1)
C0 = CH + v3(0, .012, .155)
def root(f, a, e): D = scalp_dir(A(a, float), A(e, float)); return march(f, C0 + D * .22, -D)
def cap(f, off=.007, up=0., mat='Hair', shade=.55, extra=None, dec=.5):
    m = cloth(f, lambda P: off * sstep(-.002, .022, hairline(P, up)) + .0012 * noise(P, 60, 2) + (0 if extra is None else extra(P)), lambda P: hairline(P, up), (symaxis(.100, .0085), axis(-.10, .145, .0085), axis(CH[2] + .02, CH[2] + .29, .0085)), t=0, mat=mat)
    if dec: m = m.remesh_decimate(dec)
    m.C[:] = shade; m.sharp[:] = 180; return m.bind(head=1)
def locks(f, roots, flow, length, lift, r, grav=.0, seg=9, n=7, curl=(0, 0), seed=0, flat=.42, tip=.10, collide=None, shade=(.72, 1.05), stiff=.55, sides=5, root_r=.6):
    """roots (k,3); flow(P)->(k,3) desired direction; length scalar/array; lift = height above the scalp (root->tip tuple)"""
    rs = np.random.RandomState(seed); k = len(roots); L = np.broadcast_to(length, (k,)) * (1 + .22 * (rs.rand(k) - .5)); P = roots.copy(); D = unit(flow(P)); C = [P.copy()]; g = collide or f
    N0 = unit(grad(f, P, 3e-3)); P = P + N0 * lift[0] * .5
    for i in range(seg):
        t = (i + 1) / seg; N = unit(grad(f, P, 3e-3)); fl = unit(flow(P)); near = np.exp(-np.maximum(f(P) - .03, 0) / .03)[:, None]
        D = unit(D * stiff + (1 - stiff) * (fl * near + (1 - near) * D) + v3(0, 0, -1) * grav * t); st = (L / seg)[:, None]; P = P + D * st
        h = (lift[0] + (lift[1] - lift[0]) * t) * (1 + .5 * (rs.rand(k) - .5)); d = g(P); push = np.maximum(h - d, 0)[:, None]; pull = np.minimum(h * 1.5 - d, 0)[:, None] * near * .5 * (1 - grav)
        P = P + unit(grad(g, P, 3e-3)) * (push + pull); C.append(P.copy())
    C = np.stack(C, 1); out = []
    if curl[0]:
        s = np.linspace(0, 1, seg + 1); ph = rs.rand(k) * 6.28
        for i in range(k):
            T, a, b = frames(C[i]); w = curl[1] * 2 * np.pi * s + ph[i]; C[i] = C[i] + (np.cos(w)[:, None] * a + np.sin(w)[:, None] * b) * (curl[0] * sstep(0, .3, s))[:, None]
    R_ = np.broadcast_to(r, (k,)) * (1 + .4 * (rs.rand(k) - .5)); cc = shade[0] + (shade[1] - shade[0]) * rs.rand(k)
    for i in range(k):
        up = unit(grad(f, C[i][:1], 3e-3))[0]; side = np.cross(up, unit(C[i][1] - C[i][0])); m = strand(C[i], R_[i], n if not curl[0] else max(n, 12), sides, flat, up=side, col=cc[i], tip=tip, root=root_r); t = np.repeat(np.linspace(.72, 1.08, n if not curl[0] else max(n, 12)), sides); t = np.r_[t, .7, 1.05]; m.C *= t[:, None]; out.append(m)
    return out
def fib(n, jitter=0., seed=0, emin=-60):
    """even directions on the scalp"""
    i = np.arange(n) + .5; e = np.degrees(np.arcsin(1 - i / n * (1 - np.sin(np.radians(emin))))); a = np.degrees(np.pi * (1 + 5 ** .5) * i) % 360 - 180; rs = np.random.RandomState(seed); return a + jitter * rs.randn(n), e + jitter * .5 * rs.randn(n)
def inside(f, a, e, up=.004): P = root(f, a, e); return P[hairline(P, up) > 0]
def finish(ms, long=False):
    m = join([x if x.W is not None else x.bind(head=1) for x in ms]); 
    if long: t = sstep(1.545, 1.40, m.V[:, 2]) * .85; m.W[:] = 0; m.W[:, R.ID['head']] = 1 - t; m.W[:, R.ID['chest']] = t
    m.sharp[:] = 180; return m
def around(axis_dir, up=.0):
    d = unit(A(axis_dir, float)); return lambda P: np.broadcast_to(d, P.shape)
def tang(f, d): return lambda P: (lambda n: d(P) - (d(P) * n).sum(1, keepdims=True) * n)(unit(grad(f, P, 3e-3)))
def away(c):
    c = A(c, float); return lambda P: P - c
def style1(f):
    """tousled crop, swept forward and to the side, short sides"""
    ms = [cap(f, .009)]; crown = CH + v3(.02, .06, .262); a, e = fib(95, 5, 1, -35); P = inside(f, a, e); top = P[:, 2] > CH[2] + .185
    fl = tang(f, lambda P: unit(P - crown) * v3(1, 1, .6) + v3(.45, -.35, 0) * (P[:, [2]] > CH[2] + .19)); ms += locks(f, P[top], fl, .085, (.010, .020), .0125, .10, seed=1); ms += locks(f, P[~top], fl, .045, (.006, .007), .0105, .25, seed=2, n=5)
    q = root(f, np.linspace(-42, 38, 9), np.full(9, 38.)); ms += locks(f, q, lambda P: np.broadcast_to(v3(.62, -.62, .42), P.shape), .080, (.016, .022), .0120, .55, seed=5, collide=f); return finish(ms)
def style2(f):
    """warrior's high tail: everything combed back into a tied tail"""
    knot = CH + v3(0, .098, .232); ms = [cap(f, .006, shade=.7)]; aa = np.r_[np.linspace(-100, 100, 27), np.linspace(105, 255, 13)]; aa = (aa + 180) % 360 - 180; hz = np.interp(np.abs(np.radians(aa)), AZ, HL) + .010
    D = np.stack([np.sin(np.radians(aa)), -np.cos(np.radians(aa)), 0 * aa], 1); P = march(f, C0 * v3(1, 1, 0) + v3(0, 0, CH[2]) + D * .2 + v3(0, 0, 1) * hz[:, None], -D); 
    for i, p in enumerate(P):
        m_ = np.stack([p * (1 - t) + knot * t for t in np.linspace(0, 1, 8)]); o = np.r_[.001, np.full(6, .0105), .006]; m_[:-1] = np.stack([snap(f, m_[j:j + 1], o[j])[0] for j in range(7)]); up = unit(grad(f, m_[3:4], 3e-3))[0]; ms.append(strand(m_, .0125, 9, 5, .38, up=np.cross(up, unit(m_[4] - m_[3])), tip=.5, col=.8 + .25 * ((i * 7) % 5) / 5))
    ms.append(lathe([(.010, -.012), (.0165, -.010), (.0185, 0), (.0165, .010), (.010, .012)], 12, 'Accent').xf(basis(v3(0, .75, .55))).move(knot + v3(0, .012, .008)))
    rs = np.random.RandomState(4)
    for i in range(16):
        an = i / 16 * 6.28; d = v3(np.cos(an), 0, np.sin(an)) * .014; e = v3(np.cos(an) * .034, 0, np.sin(an) * .016); C = [knot + v3(0, .008, .004) + d * .6, knot + v3(0, .040, .030) + d * 1.5, knot + v3(0, .075, -.03) + e, knot + v3(0, .075, -.13) + e * 1.3 + rs.randn(3) * .005, knot + v3(0, .045, -.24 - .05 * rs.rand()) + e * .8 + rs.randn(3) * .008]
        ms.append(strand(C, .0135, 10, 5, .55, col=.75 + .3 * rs.rand()))
    for s in (1, -1): q = root(f, [s * 52.], [18.]); ms += locks(f, q, lambda P: np.broadcast_to(v3(s * .25, -.45, -.9), P.shape), .12, (.010, .010), .0085, .3, seed=9)
    return finish(ms)
def style3(f):
    """big loose curls"""
    ms = [cap(f, .016, shade=.5, extra=lambda P: .006 * noise(P, 34, 5) * (hairline(P) > .01))]; a, e = fib(72, 4, 3, -38); P = inside(f, a, e, .002); N = lambda P: unit(grad(f, P, 3e-3)); ms += locks(f, P, lambda P: N(P) * .35 + unit(P - CH - v3(0, .03, .26)) * .8 + v3(0, -.15, 0), .085, (.016, .026), .0105, .35, seg=12, n=12, curl=(.0125, 1.7), seed=3, flat=.8, tip=.35, sides=4)
    q = root(f, np.linspace(-48, 48, 9), np.full(9, 40.)); ms += locks(f, q, lambda P: np.broadcast_to(v3(0, -.8, .3), P.shape), .075, (.018, .020), .0095, .8, seg=12, n=12, curl=(.011, 1.6), seed=8, flat=.8, tip=.35, sides=4); return finish(ms)
def style4(f):
    """long hair with a side part, falling behind the shoulders, small braid with a bead"""
    g = lambda P: np.minimum(f(P), body_neck(P)); ms = [cap(f, .008, shade=.6)]; part = -.018
    k = 19; y = np.linspace(-.062, .085, k); L = []; Rr = []
    for i, yy in enumerate(y): L.append([part + .003, yy, .2 + CH[2]]); Rr.append([part - .003, yy, .2 + CH[2]])
    for side, q in ((1, L), (-1, Rr)):
        q = A(q); q = march(f, q + v3(0, 0, .15), np.broadcast_to(v3(0, 0, -1), q.shape)); fr = np.clip((.02 - q[:, 1]) / .08, 0, 1)
        fl = lambda P, s=side: np.stack([np.full(len(P), s * 1.0) * np.clip((P[:, 2] - CH[2] - .07) / .10, .05, 1), .10 + .70 * (P[:, 1] < -.02) + .15 * (P[:, 2] < CH[2] + .10), np.full(len(P), -1.05)], 1)
        ms += locks(f, q, fl, .40 - .03 * fr, (.0085, .013), .0165, .35, seg=16, n=10, seed=11 + side, collide=g, stiff=.35, flat=.36, tip=.2)
        ms += locks(f, q[::2] + v3(side * .001, 0, .003), fl, .34, (.016, .020), .0150, .35, seg=16, n=10, seed=21 + side, collide=g, stiff=.35, flat=.36, tip=.2)
    a = np.r_[np.linspace(118, 180, 8), np.linspace(-180, -118, 8)]; q = root(f, a, np.full(16, 22.)); ms += locks(f, q, lambda P: np.broadcast_to(v3(0, .12, -1), P.shape), .33, (.012, .016), .0165, .3, seg=14, n=11, seed=31, collide=g, flat=.36, tip=.2)
    B = [CH + p for p in (v3(.074, -.030, .125), v3(.081, -.040, .09), v3(.078, -.045, .04), v3(.076, -.052, -.03), v3(.078, -.066, -.085))]
    for ph in (0, 2.09, 4.19): t = np.linspace(0, 1, 22); C = resample(B, 22); C[:, 0] += .0042 * np.sin(t * 34 + ph); C[:, 1] += .0036 * np.sin(t * 68 + 2 * ph) ; ms.append(strand(C, .0052, 22, 5, .8, tip=.7, col=.95))
    ms.append(lathe([(.003, -.008), (.0062, -.006), (.0072, 0), (.0062, .006), (.003, .008)], 10, 'Accent').move(B[-1])); return finish(ms, long=True)
STYLES = [style1, style2, style3, style4]
