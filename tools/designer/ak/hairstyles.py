"""Twelve anime hairstyles built from big shaped locks over a smooth cap. Shared by all races, skinned to head (long ones also neck/chest).
Vertex colour for char_hair.gdshader: r shade, g shine coordinate (.5 = ring), b random per lock, alpha looseness. uv: x along the lock, y across."""
from .races import *
C0 = CH + v3(0, .012, .140); _K = lambda P: skullf(P, HP0)
def D(a, e): a, e = np.radians(a), np.radians(e); return v3(np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e))
def S(d, lift=0.):
    """point `lift` above the scalp in direction d (unit vectors, k x 3)"""
    d = np.atleast_2d(d); p = march(_K, C0 + d * .24, -d, 40); return p + d * np.atleast_1d(lift)[:, None]
def slerp_(a, b, t): w = np.arccos(np.clip(a @ b, -1, 1)); return unit((np.sin((1 - t) * w)[:, None] * a + np.sin(t * w)[:, None] * b) / max(np.sin(w), 1e-6)) if w > 1e-3 else np.repeat(a[None], len(t), 0)
_AZ = [0, 25, 45, 58, 70, 80, 95, 108, 125, 150, 180]; _EL = [37, 37, 31, 17, -8, -26, -4, -24, -42, -46, -46]
def hl_el(az): return np.interp(np.abs((np.asarray(az) + 180) % 360 - 180), _AZ, _EL)
def shine(P):
    Q = P - C0; el = np.degrees(np.arctan2(Q[:, 2], np.hypot(Q[:, 0], Q[:, 1]))); r = np.linalg.norm(Q, axis=1); g = np.clip(.5 + (el - 40) / 110, .01, 1); return np.where((el > -5) & (r < .20), g, 0.)
class Style:
    def __init__(s, seed=1): s.ms = []; s.rs = np.random.RandomState(seed); s.seed = seed
    def rnd(s, a=1.): return (s.rs.rand() * 2 - 1) * a
    def add(s, m, tag=''): m.tag = tag; s.ms.append(m); return m
    def cap(s, off=.007, shade=.80, up=0., nu=48, nv=11, puff=None, tag=''):
        az = np.linspace(-180, 180, nu, endpoint=False); e0 = hl_el(az) + up; rows = []
        for i in range(nv):
            t = i / (nv - 1) * .985; el = e0 + (90 - e0) * t; d = np.stack([D(a, e) for a, e in zip(az, el)]); o = off * sstep(0, .16, t) + .0006
            if puff is not None: o = o + puff(az, el, t)
            rows.append(S(d, np.broadcast_to(o, (nu,))))
        G = np.array(rows); m = grid(G, closed_v=True, mat='Hair'); V = np.r_[m.V, S(D(0, 90), off)]; k = len(V) - 1; b = (nv - 1) * nu; i = np.arange(nu); F = np.r_[m.F, np.c_[b + i, b + (i + 1) % nu, np.full(nu, k), np.full(nu, -1)]]; m = M(V, F, 'Hair'); n, _ = m.normals()
        if (n * (m.V - C0)).sum() < 0: m.flip()
        t = np.r_[np.repeat(np.linspace(0, 1, nv), nu), 1]; m.C = np.stack([shade * (.86 + .14 * t), np.zeros(len(t)), np.full(len(t), .5)], 1); m.C[:, 1] = shine(m.V); m.CA = np.zeros(len(m.V)); m.uv = np.full((len(m.F), 4, 2), .5); m.uv[..., 0] = .1; m.sharp[:] = 180; return s.add(m.bind(head=1), tag or 'cap')
    def lock(s, P, w, th=.42, n=9, sh=(.62, 1.), loose=0., root=.55, peak=.35, tip=.0, pw=1.7, center=None, cup=1., long=False, tag='', twist=0., ridge=1., mat='Hair', up=None):
        """P waypoints root -> tip, w half width, th thickness ratio"""
        P = resample(A(P, float), n); t = np.linspace(0, 1, n); T = unit(np.gradient(P, axis=0)); c = C0 if center is None else A(center, float); q = P - c
        if long: q[:, 2] *= sstep(-.10, .02, P[:, 2] - CH[2])                       # falling hair faces away from the vertical axis
        N = unit(q) if up is None else np.tile(unit(up), (n, 1)); N = unit(N - (N * T).sum(1, keepdims=True) * T)
        for _ in range(2): N = unit(N + np.r_[N[:1], N[:-1]] + np.r_[N[1:], N[-1:]]); N = unit(N - (N * T).sum(1, keepdims=True) * T)
        if twist: a = np.radians(twist) * t; B_ = np.cross(T, N); N = N * np.cos(a)[:, None] + B_ * np.sin(a)[:, None]
        B_ = np.cross(T, N); W_ = w * np.where(t < peak, root + (1 - root) * np.sin(np.pi / 2 * t / peak), tip + (1 - tip) * np.clip(1 - (np.maximum(t - peak, 0) / (1 - peak)) ** pw, 0, 1)) + .0002
        x = A([-1, -.62, 0, .62, 1, .55, -.55]); h = A([0, .62, 1, .62, 0, -.42, -.42]) * A([1, 1, ridge, 1, 1, 1, 1]); R_ = np.maximum(np.linalg.norm(q, axis=1), .06)
        V = P[:, None] + B_[:, None] * (x[None] * W_[:, None])[..., None] + N[:, None] * ((h[None] * W_[:, None] * th) - cup * (x[None] * W_[:, None]) ** 2 / (2 * R_[:, None]))[..., None]
        m = grid(V, closed_v=True, mat=mat); n2, _ = m.normals(); ctr = np.repeat(P - N * 1e-4, 7, 0)
        if (n2 * (m.V - ctr)).sum() < 0: m.flip()
        V2 = np.r_[m.V, [P[0]]]; j = np.arange(7); cf = np.c_[np.full(7, len(m.V)), (j + 1) % 7, j, np.full(7, -1)]; I = np.r_[m.F, cf]; r = s.rs.rand(); m = M(V2, I, mat)
        tt = np.r_[np.repeat(t, 7), 0]; xx = np.r_[np.tile(x, n), 0]; inner = np.r_[np.tile(A([0, 0, 0, 0, 0, 1, 1]), n), 1]; m.C = np.stack([(sh[0] + (sh[1] - sh[0]) * sstep(0, .5, tt)) * (1 - .30 * inner) * (.97 + .06 * r), shine(V2) * (inner < .5), np.full(len(V2), .25 + .5 * r)], 1).clip(0, 1); m.CA = np.clip(loose * tt ** 1.3, 0, 1)
        uv = np.stack([tt, .5 + .5 * xx], 1); k = I.copy(); k[k < 0] = 0; m.uv = uv[k]; m.sharp[:] = 180
        m.W = np.zeros((len(V2), len(R.NAMES))); b = sstep(1.560, 1.40, V2[:, 2]) * .9 * long; m.W[:, R.ID['head']] = 1 - b; m.W[:, R.ID['neck']] = b * .25; m.W[:, R.ID['chest']] = b * .75; return s.add(m, tag)
    def arc(s, a0, e0, a1, e1, lift=(.004, .016, .010), w=.016, k=6, flick=None, jit=0., **q):
        """lock over the scalp from (a0, e0) to (a1, e1); flick = extra xyz at the tip"""
        a1 += s.rnd(jit); e1 += s.rnd(jit); t = np.linspace(0, 1, k); d = slerp_(D(a0, e0), D(a1, e1), t); l = np.where(t < .5, lift[0] + (lift[1] - lift[0]) * np.sin(np.pi * t), lift[1] + (lift[2] - lift[1]) * sstep(.5, 1, t)); P = S(d, l)
        if flick is not None: P = P + A(flick, float) * (t ** 2.2)[:, None]
        return s.lock(P, w, **q)
    def fall(s, a0, e0, a1, e1, pts, lift=(.004, .016, .014), w=.018, k=5, **q):
        """over the scalp to (a1, e1), then on through absolute points relative to CH"""
        t = np.linspace(0, 1, k); P = S(slerp_(D(a0, e0), D(a1, e1), t), np.interp(t, [0, .5, 1], lift)); return s.lock(np.r_[P, CH + A(pts, float)], w, **{**dict(n=12, long=True, loose=.8), **q})
    def sides(s, L=.05, w=.0135, az2=70, x=.0800, y=-.030, bend=.0, loose=.35):
        """the long strands in front of the ears; L = z of the tip above the chin"""
        for g in (1, -1): z0 = .118; s.lock(np.r_[S(np.stack([D(g * 34, 56), D(g * 56, 34), D(g * az2, 8)]), A([.006, .017, .013])), CH + A([[g * (x + .004), y - .012, z0 - .016], [g * (x + .001), y - .016, (z0 + L) / 2 + .002], [g * (x - .006 - bend), y - .014, L]])], w, n=11, sh=(.75, 1.02), loose=loose, tag='side')
    def tie(s, c, ax, r=.017, h=.010, mat='Accent'): m = lathe([(r * .7, -h), (r * 1.05, -h * .7), (r * 1.18, 0), (r * 1.05, h * .7), (r * .7, h)], 14, mat).xf(basis(ax)).move(c); m.sharp[:] = 180; m.CA = np.zeros(len(m.V)); return s.add(m.bind(head=1), 'tie')
def blob(s, c, r, seed=0, n=46, bump=.34, tag='puff', mat='Hair', squash=(1, 1, 1), step=.0105, loose=.25):
    """cloud of round curls"""
    i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5 ** .5) * i; d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) * A(squash); rs = np.random.RandomState(seed); rr = r * bump * (.85 + .4 * rs.rand(n)); c = A(c, float); pc = c + d * r * .80
    def f(P):
        o = np.linalg.norm((P - c) / A(squash), axis=1) - r * .80
        for q, k in zip(pc, rr): o = smin(o, np.linalg.norm(P - q, axis=1) - k, .0045)
        return o
    R_ = r * 1.30; V, F, _ = surface_nets(f, axis(c[0] - R_, c[0] + R_, step), axis(c[1] - R_, c[1] + R_, step), axis(c[2] - R_, c[2] + R_, step), relax=1); m = M(V, F, mat); dd = np.linalg.norm((V - c) / A(squash), axis=1) / r; m.C = np.stack([(.30 + .72 * sstep(.86, 1.10, dd)), np.zeros(len(V)), np.full(len(V), .5)], 1).clip(0, 1); m.uv = np.full((len(F), 4, 2), .5); m.uv[..., 0] = .3; m.CA = np.full(len(V), loose); m.sharp[:] = 180; return s.add(m.bind(head=1), tag)
def spike(s, a0, e0, a1, e1, L, up=.0, rad=.5, w=.028, lift=(.004, .020, .022), th=.46, **q):
    """lies on the head from (a0, e0) to (a1, e1), then shoots off along its own direction"""
    t = np.linspace(0, 1, 5); d = slerp_(D(a0, e0), D(a1, e1), t); P = S(d, np.interp(t, [0, .5, 1], lift)); T = unit(P[-1] - P[-2]); r = d[-1]; o = unit(T * (1 - rad * .5) + r * rad + v3(0, 0, up)); s.lock(np.r_[P, [P[-1] + o * L * .5 + r * .004, P[-1] + o * L + v3(0, 0, up * .15 * L)]], w * (1 + s.rnd(.12)), th, **{**dict(n=11, sh=(.62, 1.0), loose=.20, tag='spike', peak=.45, pw=1.5, root=.6), **q})
def bangs(s, spec, e0=66, lift=(.006, .030, .018), pw=1.6, **q):
    """clumps: (root az, tip az, tip el, width, [flick], side) - each gets a thinner companion that splits off near the tip"""
    for i, (a0, a, e, w, f) in enumerate(spec):
        k = 1 if a >= 0 else -1; s.arc(a0 + k * 2, e0 - 4, a + k * (8 + s.rnd(2)), e + 7 + s.rnd(3), (lift[0], lift[1] * .80, lift[2] * .75), w * .62, flick=f, n=10, tag='fringe', sh=(.62, .92), pw=pw, **q)
        s.arc(a0, e0, a, e, lift, w, flick=f, n=11, tag='fringe', sh=(.74, 1.02), pw=pw, peak=.48, **q)
# ------------------------------------------------------------------ the styles
def h01():
    """short and spiky, wind-blown to one side"""
    s = Style(1); s.cap(.014); c = (176, 74)
    for a in np.arange(108, 253, 24): spike(s, *c, a, -22, .046, -.30, .22, .030, sh=(.50, .92))
    for a in np.arange(96, 265, 28): spike(s, *c, a, -2, .058, -.05, .40, .035, sh=(.58, .96), lift=(.004, .026, .028))
    for a in (84, 116, 150, 186, 222, 256, 278): spike(s, *c, a, 24, .060, .22, .48, .036, (.004, .030, .034))
    for a0, e0, a, e, L, r, w in ((150, 62, 70, 52, .040, .30, .036), (205, 62, -68, 50, .044, .30, .036), (160, 66, 118, 46, .046, .34, .034), (205, 66, -122, 46, .046, .34, .034)): spike(s, a0, e0, a, e, L, .10, r, w, (.006, .030, .032))
    for a, x in ((-20, -.030), (24, .034)): s.lock([S(D(180, 74), .008)[0], S(D(a, 84), .030)[0], S(D(a, 78), .050)[0] + v3(x * .5, -.004, .010), S(D(a, 74), .056)[0] + v3(x, -.016, .020)], .013, n=9, tag='top', loose=.3, pw=1.4)       # two stubborn strands
    bangs(s, [(20, 50, 10, .0235, (.012, -.004, 0)), (12, 26, 5, .0250, (.006, -.008, -.002)), (4, 2, 3, .0245, (.004, -.010, -.002)), (-4, -22, 7, .0240, (-.002, -.008, 0)), (-12, -46, 9, .0235, (-.012, -.002, 0))], e0=70)
    for g in (1, -1): s.arc(g * 44, 54, g * 69, -18, (.006, .022, .016), .0180, flick=(g * .006, -.012, -.004), tag='side', n=10); s.arc(g * 62, 50, g * 88, -12, (.006, .026, .030), .0215, flick=(g * .022, .004, -.004), tag='side', n=10)
    return s
def longback(s, z=-.42, n=9, w=.027, wave=0., spread=1., y0=.118, fl=.0, loose=1., layers=2, stag=.05, wn=2.2):
    """curtain of long hair behind the shoulders. z = tip height relative to the chin"""
    for ly in range(layers):
        for i, u in enumerate(np.linspace(-1, 1, n - ly)):
            a = 180 - u * 82; zt = z + stag * abs(u) + s.rnd(.022) + ly * .045; xs = u * .098 * spread; yb = y0 - .055 * u * u + ly * .013; ph = i * 1.3 + ly; zz = np.linspace(.03, zt, 6); q = [[xs * (1 + .10 * k / 5 + fl * (k / 5) ** 2) + wave * np.sin(wn * k + ph), yb + .016 * np.sin(np.pi * k / 5) + wave * .8 * np.cos(wn * k + ph), zz[k]] for k in range(6)]
            s.fall(180 - u * 60, 64 - 8 * ly, a, 2, q, (.004, .018 + .010 * ly, .016 + .012 * ly), w * (1 - .12 * ly), loose=loose, n=15, sh=(.60 + .06 * ly, .98), th=.34, tag='back', peak=.55, root=.7, pw=2.2)
def h02():
    """long straight, blunt fringe"""
    s = Style(2); s.cap(.011); longback(s, -.47, 9, .0265)
    for a, e, w in ((-52, 8, .017), (-37, 3, .0215), (-19, 5, .0185), (-3, 2, .0225), (15, 4, .0185), (31, 3, .0205), (48, 7, .0185)): s.arc(a * .45, 72, a, e, (.006, .029, .018), w, n=11, tag='fringe', sh=(.74, 1.02), peak=.70, pw=2.8, root=.6, tip=.10)
    for a, e in ((-44, 7), (-11, 8), (24, 9)): s.arc(a * .4, 66, a, e, (.004, .022, .012), .015, n=9, tag='fringe', sh=(.6, .9), peak=.6)
    for g in (1, -1):
        s.fall(g * 40, 60, g * 68, 4, [[g * .083, -.040, .07], [g * .086, -.046, .0], [g * .092, -.060, -.09], [g * .090, -.074, -.19]], (.005, .022, .016), .0175, n=14, loose=.7, tag='side', peak=.6, pw=2.4, root=.7)
        s.fall(g * 60, 56, g * 92, 0, [[g * .096, .010, .05], [g * .102, .022, -.02], [g * .108, .050, -.12], [g * .100, .080, -.25]], (.005, .022, .020), .024, n=14, loose=.8, tag='back', peak=.55, pw=2.2, root=.7)
    return s
def swept_cap(s, knot, n=22, w=.019, off=.010):
    """hair combed from the hairline to a knot"""
    kd = unit(A(knot) - C0)
    for a in np.linspace(-172, 180, n):
        if abs(a) < 52: continue
        t = np.linspace(0, 1, 6); s.lock(np.r_[S(slerp_(D(a, hl_el(a) + 3), kd, t[:-1]), A([.0015, .009, .013, .014, .012]) * off / .010), [knot]], w, .32, n=9, sh=(.92, .86), root=.55, peak=.45, tip=.45, tag='comb')
def h03():
    """high ponytail with a swooping fringe"""
    s = Style(3); s.cap(.009, .86); k = S(D(180, 52), .024)[0]; swept_cap(s, k); s.tie(k + v3(0, .010, .006), v3(0, .85, .55), .0185, .011)
    for i in range(13):
        a = i * 2.4; r = .012 + .013 * (i % 3) / 2; c, n_ = np.cos(a), np.sin(a); L = -.30 - .05 * (i % 4); q = v3(c, 0, n_) * r; s.lock([k + v3(0, .006, .004) + q * .5, k + v3(0, .046, .030) + q * 1.4, k + v3(c * .030, .092, .006) + q * .9, k + v3(c * .048, .108 + n_ * .012, -.09), k + v3(c * .044, .098 + n_ * .016, -.20), k + v3(c * .022 + s.rnd(.01), .070 + n_ * .02, L)], .0225, .50, n=14, loose=1., center=k + v3(0, .06, -.12), sh=(.66, 1.), tag='tail', peak=.45, pw=1.8, cup=.4)
    bangs(s, [(22, 52, 2, .021, (.004, 0, 0)), (20, 36, 12, .019, (.002, -.004, 0)), (18, 4, 14, .0185, (-.004, -.006, 0)), (16, -14, 7, .0225, (-.006, -.008, 0)), (14, -34, 0, .0245, (-.008, -.006, -.002)), (12, -54, -8, .0220, (-.006, -.002, -.004))], e0=60)
    s.sides(.030, .0110); return s
def h04():
    """twin tails"""
    s = Style(4); s.cap(.009, .86)
    for g in (1, -1):
        k = S(D(g * 118, 34), .022)[0]; kd = unit(k - C0)
        for a in np.r_[np.linspace(58, 172, 9), 12]:
            d0 = D(g * a, hl_el(a) + 3 if a > 20 else 50); t = np.linspace(0, 1, 6); s.lock(np.r_[S(slerp_(d0, kd, t[:-1]), A([.0015, .009, .012, .013, .012])), [k]], .0185, .32, n=9, sh=(.92, .84), root=.5, peak=.45, tip=.45, tag='comb')
        o = unit(v3(g * .9, .42, .10)); s.tie(k + o * .008, o, .0165, .010)
        for i in range(9):
            a = i * 2.4; q = (np.cos(a) * unit(np.cross(o, v3(0, 0, 1))) + np.sin(a) * v3(0, 0, 1)) * (.010 + .010 * (i % 3) / 2); c = q / .02; s.lock([k + o * .004 + q * .4, k + o * .040 + v3(0, 0, .020) + q, k + o * .080 + v3(0, 0, -.015) + c * .018, k + o * .092 + v3(0, 0, -.12) + c * .026, k + o * .082 + v3(0, .004, -.24) + c * .022, k + o * (.066 + .02 * (i % 2)) + v3(0, 0, -.35 - .035 * (i % 3)) + c * .010], .0215, .50, n=14, loose=1., center=k + o * .07 + v3(0, 0, -.12), sh=(.66, 1.), tag='tail', peak=.42, pw=1.7, cup=.4)
    bangs(s, [(14, 50, 3, .020, (.004, 0, 0)), (10, 32, 9, .021, (.002, -.004, 0)), (4, 10, 2, .0235, (.002, -.008, 0)), (-4, -10, 9, .019, (-.002, -.006, 0)), (-10, -28, 4, .022, (-.002, -.006, 0)), (-14, -50, 2, .020, (-.004, 0, 0))], e0=66, pw=1.9)
    s.sides(.010, .0115); return s
def h05():
    """rounded bob that turns in at the jaw"""
    s = Style(5); s.cap(.013)
    for ly in range(2):
        for a in np.arange(78 + ly * 9, 283 - ly * 8, 19): r = .104 + .010 * ly; x, y = np.sin(np.radians(a)), -np.cos(np.radians(a)); s.fall(a if abs(a - 180) > 60 else 180 + (a - 180) * .6, 62, a, 2, [[x * (r + .006), .014 + y * (r + .012), .060], [x * (r + .004), .014 + y * (r + .010), .018 + .018 * ly], [x * (r - .020), .014 + y * (r - .014), -.010 + .022 * ly + s.rnd(.004)]], (.005, .024 + .007 * ly, .026 + .008 * ly), .0225, n=12, loose=.30, long=False, tag='back', peak=.62, pw=2.6, root=.7, sh=(.62 + .05 * ly, 1.), th=.36)
    bangs(s, [(24, 52, 0, .021, (.004, 0, 0)), (22, 36, 9, .020, (.002, -.004, 0)), (18, 12, 10, .0225, (-.002, -.006, 0)), (14, -8, 5, .0225, (-.004, -.008, 0)), (10, -28, 3, .0230, (-.004, -.006, 0)), (6, -50, 0, .021, (-.004, 0, 0))], e0=66, pw=2.1)
    for g in (1, -1): s.fall(g * 44, 58, g * 67, 6, [[g * .087, -.036, .070], [g * .086, -.044, .026], [g * .070, -.056, -.006]], (.005, .024, .018), .0190, n=12, loose=.3, long=False, tag='side', peak=.6, pw=2.4)
    return s
def h06():
    """wild mane down to the shoulder blades"""
    s = Style(6); s.cap(.014)
    for a in np.arange(100, 261, 23): x, y = np.sin(np.radians(a)), -np.cos(np.radians(a)); s.fall(176, 70, a, 0, [[x * .118, .016 + y * .120, .04], [x * .120, .018 + y * .125, -.07], [x * (.150 + s.rnd(.02)), .030 + y * .150, -.27 + .10 * abs(x) + s.rnd(.03)]], (.005, .028, .030), .036, n=13, loose=.8, tag='back', sh=(.50, .92), th=.46, peak=.50, pw=1.5)
    for a in np.arange(92, 269, 29): x, y = np.sin(np.radians(a)), -np.cos(np.radians(a)); s.fall(176, 72, a, 12, [[x * .138, .014 + y * .138, .08], [x * .150, .016 + y * .152, .0], [x * (.205 + s.rnd(.02)), .025 + y * .200, -.10 + s.rnd(.03)]], (.005, .034, .038), .036, n=13, loose=.6, tag='back', sh=(.56, .98), th=.46, peak=.48, pw=1.45)
    for a in (76, 108, 142, 178, 214, 250, 284): spike(s, 176, 74, a, 20, .085, .05, .55, .040, (.006, .038, .044), loose=.4)
    for a0, e0, a, e, L, r, w in ((150, 62, 68, 48, .062, .32, .042), (205, 62, -66, 46, .068, .32, .042), (160, 66, 116, 42, .072, .36, .040), (205, 66, -120, 42, .072, .36, .040)): spike(s, a0, e0, a, e, L, .12, r, w, (.006, .036, .040))
    s.lock([S(D(180, 74), .008)[0], S(D(10, 84), .036)[0], S(D(20, 78), .062)[0] + v3(.010, 0, .012), S(D(20, 70), .066)[0] + v3(.040, -.016, .016)], .016, n=9, tag='top', loose=.4, pw=1.4)
    bangs(s, [(18, 54, -2, .0235, (.014, 0, -.004)), (12, 32, 3, .0260, (.008, -.008, -.002)), (4, 6, -4, .0250, (.004, -.012, -.004)), (-6, -18, 5, .0245, (-.004, -.008, 0)), (-14, -44, -1, .0255, (-.012, -.004, -.002))], e0=70, lift=(.006, .036, .022), pw=1.45)
    for g in (1, -1): s.fall(g * 46, 56, g * 72, 6, [[g * .094, -.030, .070], [g * .104, -.036, .010], [g * .098, -.056, -.075]], (.005, .026, .020), .0210, n=12, loose=.6, tag='side', pw=1.5)
    return s
def braid(s, C, r0, r1, n=12, loose=1., tag='tail', long=True):
    C = resample(A(C, float), n * 4); T, a, b = frames(C, up=v3(1, 0, 0)); ln = len(C); q = np.linspace(0, ln - 5, n).astype(int)
    for i, k in enumerate(q):
        g = 1 if i % 2 else -1; t = i / (n - 1); r = r0 + (r1 - r0) * t; e = min(k + 6, ln - 1); m1 = (k + e) // 2; c0 = C[k] + a[k] * g * r * .85; c1 = C[m1] + a[m1] * g * r * .55; c2 = C[e] - a[e] * g * r * .30
        s.lock([c0 - T[k] * r * .5, c0 + T[k] * r * .15, c1 + T[m1] * r * .15, c2 + T[e] * r * .3], r * .92, .95, n=8, center=C[m1] - T[m1] * .01, sh=(.70, 1.), tag=tag, root=.35, peak=.5, tip=.25, pw=2.2, cup=0, long=long); s.ms[-1].CA = np.full(len(s.ms[-1].V), loose * t)
    return C
def h07():
    """thick braid over the shoulder"""
    s = Style(7); s.cap(.009, .88); k = CH + v3(.052, .096, .052); swept_cap(s, k, 24, .020)
    C = braid(s, [k + v3(-.006, .006, .012), k + v3(.026, -.004, -.040), k + v3(.062, -.072, -.100), k + v3(.056, -.176, -.165), k + v3(.046, -.232, -.262), k + v3(.040, -.250, -.350)], .0250, .0155, 14, .55); e = C[-1]; tt = s.tie(e + v3(0, 0, .010), v3(0, .1, 1), .0125, .009); tt.W = None; tt.bind(chest=.7, neck=.2, head=.1); tt.CA[:] = .55
    for i in range(5): a = i * 1.257; s.lock([e + v3(0, 0, .006), e + v3(np.cos(a) * .012, np.sin(a) * .010, -.022), e + v3(np.cos(a) * .006, np.sin(a) * .005, -.066)], .0110, .6, n=6, center=e, long=True, tag='tail', cup=0); s.ms[-1].CA[:] = .55
    for a, e_ in ((-58, -4), (-44, 5), (-28, 10), (-12, 17)): s.arc(16 + a * .15, 62, a, e_, (.004, .025, .015), .0190, n=10, tag='fringe', sh=(.74, 1.02), pw=1.7)
    for a, e_ in ((24, 20), (40, 12), (55, -2)): s.arc(20, 60, a, e_, (.004, .024, .015), .0180, n=10, tag='fringe', sh=(.74, 1.02), pw=1.7)
    s.sides(.018, .0105); return s
def h08():
    """undercut: shaved sides, long top thrown to the right"""
    s = Style(8); s.cap(.0035, .52)
    for y in np.linspace(-.8, .95, 9):      # the top falls over one side
        a0 = np.interp(y, [-1, 1], [18, 168]); a1 = np.interp(y, [-1, -.4, .3, 1], [-44, -66, -104, -150]); e1 = np.interp(y, [-1, -.4, .4, 1], [8, -8, 4, 10]); s.arc(a0, 58, a1, e1 + s.rnd(3), (.006, .036, .024), .0225, k=8, n=12, tag='fringe' if y < 0 else 'top', sh=(.74, 1.02), pw=1.55, flick=(-.010, 0, -.004), peak=.45)
    for a0, a1, e1 in ((0, -20, 12), (4, -34, 4), (150, -128, 12), (60, -84, -6)): s.arc(a0, 62, a1, e1, (.010, .044, .032), .0210, k=8, n=12, tag='top', sh=(.80, 1.), pw=1.5, flick=(-.016, -.004, -.002))
    for a0, a1, e in ((26, 30, 30), (60, 52, 36), (110, 92, 40), (150, 140, 42)): s.arc(a0 - 40, 78, a1, e, (.010, .024, .010), .0200, tag='top', n=8, sh=(.80, 1.))
    return s
def h09():
    """curly puffs with a curly fringe"""
    s = Style(9); s.cap(.010, .74)
    for g in (1, -1): k = S(D(g * 128, 44), .0)[0]; o = unit(k - C0 + v3(0, 0, .02)); s.tie(k + o * .008, o, .023, .010); blob(s, k + o * .080, .076, 3 + g, 60, .30)
    for i, a in enumerate(np.linspace(-56, 56, 8)): blob(s, S(D(a, 27 - 5 * (i % 2) - .003 * a * a), .012)[0], .0185, i, 9, .52, 'fringe', step=.0062, loose=0.)
    for i, a in enumerate(np.linspace(-44, 44, 6)): blob(s, S(D(a, 45), .012)[0], .0200, i + 9, 9, .52, 'top', step=.0070, loose=0.)
    for g in (1, -1):
        blob(s, S(D(g * 70, 0), .008)[0], .0145, 20, 8, .5, 'side', step=.0058, loose=0.); c0 = S(D(g * 72, -12), .008)[0]
        C = [c0 + v3(g * (.004 + .0075 * np.sin(t * 16)), -.010 + .0075 * np.cos(t * 16), -.085 * t) for t in np.linspace(0, 1, 16)]; s.lock(C, .0070, .9, n=26, center=C[8] + v3(-g * .05, 0, 0), sh=(.8, 1.), loose=.5, root=.8, peak=.5, tip=.3, tag='side', cup=0)
    return s
def h10():
    """side-swept, chin length, one eye half hidden"""
    s = Style(10); s.cap(.012)
    for ly in range(2):
        for a in np.arange(96, 262 - ly * 8, 20): x, y = np.sin(np.radians(a)), -np.cos(np.radians(a)); r = .100 + .008 * ly; s.fall(180 + (a - 180) * .7, 62, a, 0, [[x * r, .014 + y * (r + .010), .050], [x * (r - .002), .012 + y * (r + .008), .004 + .03 * ly], [x * (r + .010), .016 + y * (r + .022), -.030 + .036 * ly + s.rnd(.012)]], (.005, .022 + .008 * ly, .022 + .008 * ly), .0225, n=12, loose=.4, long=False, tag='back', pw=1.6, sh=(.6 + .05 * ly, 1.))
    for a0, a, e, w_ in ((40, -8, 3, .0200), (40, -26, -8, .0225), (36, -43, -20, .0235), (30, -58, -24, .0225)): s.arc(a0, 58, a, e, (.005, .034, .020), w_, k=8, n=12, tag='fringe', sh=(.74, 1.02), pw=1.7, flick=(-.004, -.004, -.002), peak=.5)
    s.fall(24, 60, -70, 4, [[-.090, -.034, .070], [-.092, -.044, .010], [-.076, -.062, -.055]], (.005, .036, .022), .0230, n=13, loose=.4, long=False, tag='side', pw=1.7)
    for a, e in ((30, 21), (46, 10), (60, -8)): s.arc(42, 58, a, e, (.004, .020, .014), .0165, tag='fringe', sh=(.74, 1.02))
    s.fall(50, 52, 72, 4, [[.084, -.030, .070], [.083, -.036, .020]], (.004, .018, .014), .0145, n=11, loose=.3, long=False, tag='side', pw=1.6); return s
def h11():
    """bun with two needles and loose strands"""
    s = Style(11); s.cap(.009, .88); k = S(D(180, 58), .020)[0]; swept_cap(s, k, 24, .0195); o = unit(k - C0); c = k + o * .030; s.tie(k + o * .002, o, .026, .008); B = basis(o)
    for i in range(9):      # wrapped bun
        a = i * 2 * np.pi / 9; f = lambda t, r, h: c + (B[:, 0] * np.cos(a + t) + B[:, 1] * np.sin(a + t)) * r + o * h; s.lock([f(0, .034, -.022), f(.5, .046, -.006), f(1.1, .040, .018), f(1.7, .016, .032), f(2.1, .004, .034)], .0190, .75, n=9, center=c, sh=(.70, 1.), tag='bun', root=.6, peak=.4, tip=.2, cup=.6)
    m = lathe([(.0002, -.042), (.030, -.030), (.040, 0), (.030, .026), (.0002, .036)], 14, 'Hair').xf(B).move(c); m.C = np.tile(A([.70, 0, .5]), (len(m.V), 1)); m.CA = np.zeros(len(m.V)); m.sharp[:] = 180; m.uv = np.full((len(m.F), 4, 2), .3); s.add(m.bind(head=1), 'bun')
    for g in (1, -1):
        d = unit(v3(g * .92, .10, .42)); a_, b_ = c - d * .105, c + d * .105; n_ = tube([a_, c, b_], [.0016, .0034, .0036], 7, 'Accent', n=6); n_.sharp[:] = 180; n_.CA = np.zeros(len(n_.V)); s.add(n_.bind(head=1), 'needle')
        q = lathe([(.0002, -.010), (.0075, -.004), (.0085, .002), (.0045, .009), (.0002, .012)], 10, 'Accent').xf(basis(d)).move(b_ + d * .006); q.CA = np.zeros(len(q.V)); s.add(q.bind(head=1), 'needle'); s.lock([b_ + d * .004, b_ + v3(g * .006, 0, -.022), b_ + v3(g * .004, .002, -.052)], .0040, .8, n=5, center=b_ - d, loose=.8, tag='needle', mat='Accent', cup=0)
    for a, e in ((-50, 2), (-36, 9), (-20, 15)): s.arc(-4 + a * .12, 60, a, e, (.004, .023, .014), .0170, n=10, tag='fringe', sh=(.74, 1.02), pw=1.7)
    for a, e in ((14, 16), (32, 9), (48, 1)): s.arc(-2 + a * .12, 60, a, e, (.004, .023, .014), .0170, n=10, tag='fringe', sh=(.74, 1.02), pw=1.7)
    s.sides(-.022, .0105, loose=.5)
    for g in (1, -1): s.lock([S(D(g * 150, -36), .003)[0], CH + v3(g * .050, .098, .02), CH + v3(g * .054, .092, -.045)], .0085, n=7, loose=.4, tag='nape')
    return s
def h12():
    """long loose waves"""
    s = Style(12); s.cap(.014); longback(s, -.40, 8, .0310, .0135, 1.12, y0=.124, fl=.18, stag=.07, wn=1.75)
    bangs(s, [(20, 54, -8, .0225, (.010, 0, 0)), (16, 36, 5, .0235, (.008, -.004, 0)), (12, 18, 16, .018, (.004, -.004, 0)), (-10, -22, 9, .0225, (-.006, -.006, 0)), (-14, -42, 0, .0240, (-.010, -.002, 0)), (-18, -57, -12, .021, (-.010, 0, 0))], e0=66, lift=(.005, .033, .020), pw=1.7)
    for g in (1, -1):
        s.fall(g * 24, 62, g * 68, 6, [[g * .098, -.036, .070], [g * .084, -.046, .010], [g * .106, -.062, -.060], [g * .086, -.078, -.130], [g * .102, -.084, -.200]], (.005, .030, .020), .0210, n=18, loose=.7, tag='side', peak=.6, pw=1.9)
        s.fall(g * 56, 58, g * 90, 2, [[g * .112, .006, .055], [g * .100, .018, -.015], [g * .122, .040, -.095], [g * .102, .066, -.180], [g * .118, .080, -.265]], (.005, .028, .024), .0270, n=18, loose=.8, tag='back', peak=.55, pw=1.9)
    return s
ALL = [h01, h02, h03, h04, h05, h06, h07, h08, h09, h10, h11, h12]
def hatline(P): return (P[:, 2] - CH[2]) - (.176 + .022 * sstep(.02, -.07, P[:, 1]) - .040 * sstep(.0, .10, P[:, 1]))
def under(ms):
    """what stays visible below a hat: tamed, cut at the hat line"""
    o = []
    for m in ms:
        if m.tag in ('puff', 'bun', 'needle', 'top'): continue
        q = m.copy(); z = q.V[:, 2] - CH[2]; d = _K(q.V); lim = np.where(z > .05, .013, .035); ax = C0 * v3(1, 1, 0) + v3(0, 0, 1) * np.maximum(q.V[:, [2]], C0[2] - .06); near = sstep(-.03, .05, z) * (m.tag != 'tail'); ex = np.maximum(d - lim, 0) * near * .85; q.V = q.V - unit(q.V - ax) * ex[:, None]; c = q.centers(); k = hatline(c) < 0
        if m.tag == 'tail' and (c[:, 2] - CH[2] > .10).mean() > .9: continue
        if k.sum() < 3: continue
        if m.tag == 'tail': k &= c[:, 2] - CH[2] < .065
        if k.sum() < 3: continue
        q.keep(k); o.append(q)
    return o
def build_hair(i): s = ALL[i - 1](); return {'Hair': join(s.ms), 'HairUnder': join(under(s.ms))}
