"""The 16 styles. Local head axes: x = character's left, y = back, z = up (about -.1 .. .1). Every style returns cards (dict) and extras (material, dict)."""
import numpy as np
from .hair import grow, cards, tie, ss, un, V
STYLE = {}
def style(i):
    def d(f): STYLE[i] = f; return f
    return d
rs = lambda s: np.random.default_rng(s)
def combed(px=.018, fwd=.9, side=1., back=1.1, down=.35, top=.03):
    """falls away from a parting at x = px: fringe forward, sides down, back down"""
    def f(q, t):
        x, y, z = q[:, 0] - px, q[:, 1], q[:, 2]; s = np.tanh(x / .018); fr = ss(.015, -.045, y); bk = ss(.0, .06, y); return V(s * side * (1 - .55 * bk) * (.55 + .45 * (1 - fr)), -fwd * fr + back * bk + .15 * (1 - fr) * (1 - bk), -down - .5 * ss(.07, .0, z))
    return f
def layerset(h, n, length, flow, seed=0, width=.026, where=None, cols=(0, 1, 2, 3, 4), lift=.3, grav=1., off=(.004, .012), curl=None, layer=.6, taper=(.75, 1., .35), stiff=.72, var=.18, steps=10, bend=.35, twist=.15, target=None, cling=.30, part=None):
    P, N = h.roots(n, where, seed); r = rs(seed + 50); q = h.loc(P); L = (length(q) if callable(length) else np.full(len(P), length)) * h.k * (1 + r.normal(size=len(P)) * var).clip(.55, 1.5); G = grow(h, P, N, L, flow, lift, grav, stiff, off, steps, curl, target, seed, cling, part); return cards(h, G, width * h.k * (1 + r.normal(size=len(P)) * .18).clip(.6, 1.5), r.choice(cols, len(P)), taper, bend, np.clip(layer + r.normal(size=len(P)) * .15, 0, 1), twist, 3, seed)
FR = lambda q: (q[:, 1] < -.030) & (q[:, 2] > .02)
def cover(h, length, flow, seed, n=170, **k):
    """opaque under-layer, with extra short cards along the hairline and the parting so no skin shows"""
    a = layerset(h, n, length, flow, seed, .034, cols=(0, 1, 2), off=(.002, .005), lift=.08, layer=.12, **k); b = layerset(h, 90, .035, flow, seed + 70, .026, lambda q: q[:, 2] > .015, (0, 1), .10, .5, (.0015, .004), layer=.2, steps=5, taper=(1., 1., .6)); from .hair import join; return join([a, b])
@style(1)
def messy(h):      # short, uneven fringe over the brow, soft nape
    f = combed(.022, 1.0, .95, 1.0, .30); L = lambda q: .070 + .035 * ss(.0, -.06, q[:, 1]) + .035 * ss(-.0, -.07, q[:, 2])
    def loose(q, t): r = np.sin(q[:, 0] * 90 + q[:, 1] * 60); return f(q, t) + V(r * .45, np.cos(q[:, 0] * 70) * .25, .15 * r)
    return [cover(h, .062, f, 1), layerset(h, 150, L, loose, 2, .024, lift=.55, off=(.006, .016), grav=.8, cols=(1, 2, 3, 4)), layerset(h, 85, lambda q: L(q) * 1.12, loose, 3, .017, lift=.9, off=(.010, .024), grav=.75, cols=(3, 4, 5, 6), layer=.95, twist=.6),
            layerset(h, 26, lambda q: .088 + .02 * np.sin(q[:, 0] * 80), lambda q, t: V(-(q[:, 0] - .02) * 3 + .25, -1.2 + 1.1 * t, -.5), 4, .019, FR, (3, 4, 5, 6), .7, 1.3, (.010, .010), layer=1., twist=.4)]
@style(2)
def longstraight(h):
    f = combed(.0, .5, 1.1, 1.0, .5); L = lambda q: .40 + .10 * ss(-.02, .06, q[:, 1]) - .06 * ss(.0, -.06, q[:, 1])
    side = lambda q, t: f(q, t) + V(np.sign(q[:, 0]) * .5 * ss(-.0, -.05, q[:, 1]), .75 * ss(.0, -.05, q[:, 1]) * ss(.05, .5, t), 0)
    return [cover(h, L, side, 1, 150, steps=16, part=.0), layerset(h, 150, L, side, 2, .030, lift=.25, off=(.005, .012), grav=1.6, cols=(0, 1, 2, 3), steps=16, part=.0, var=.08), layerset(h, 70, L, side, 3, .020, lift=.4, off=(.008, .017), grav=1.5, cols=(3, 4, 5, 6), layer=.95, steps=16, part=.0, twist=.3),
            layerset(h, 20, lambda q: .085, lambda q, t: V(q[:, 0] * 6, -1.1 + 1.0 * t, -.6), 4, .018, lambda q: FR(q) & (abs(q[:, 0]) < .045), (3, 4, 5), .5, 1.3, (.008, .008), layer=1.)]
def tailset(h, at, seed, length, n=64, spread=.02, width=.028, grav=1.7, out=(0, .8, .2), curl=None, off=.012):
    """a gathered tail: guides start at the tie"""
    r = rs(seed); a = r.random(n) * 6.283; rad = np.sqrt(r.random(n)) * .013 * h.k; o = un(np.array(out, float)); u = un(np.cross(o, [1, .02, 0])); v = np.cross(o, u); d = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]; P = at + d * rad[:, None]; N = un(o + d * (spread * 30 * (rad / .013))[:, None] * .35)
    G = grow(h, P, N, length * h.k * (1 + r.normal(size=n) * .10), lambda q, t: np.broadcast_to(o * .4, q.shape) + d * .10, 1.6, grav, .74, (.004, off), 16, curl, None, seed, 0.); return cards(h, G, width * h.k, r.choice([0, 1, 2, 3, 4], n), (.45, 1., .3), .5, .3 + .7 * (rad / (.013 * h.k)), .5, 3, seed, face=un(np.array([0, 1., .15])))
def gather(h, at, n, seed, layer=.6, width=.028, off=.006, where=None, slack=0.):
    """hair combed tight towards a tie"""
    P, N = h.roots(n, where, seed); r = rs(seed + 9); D = np.linalg.norm(at - P, axis=1); m = 11; t = np.linspace(0, 1, m); G = np.zeros((len(P), m, 3)); G[:, 0] = P + N * .001
    for i in range(1, m): q = P + (at - P) * t[i]; lift = np.sin(np.pi * t[i]) * (.35 * D + slack); out = un(q - h.cen); q = q + out * lift[:, None]; rr = np.linalg.norm(q - h.cen, axis=1); G[:, i] = h.push(q, off + slack * np.sin(np.pi * t[i])) if i < m - 1 else at + r.normal(size=(len(P), 3)) * .004
    for i in range(1, m - 1):       # hug the skull
        _, j = h.T.query(G[:, i]); dd = ((G[:, i] - h.P[j]) * h.N[j]).sum(1); G[:, i] -= h.N[j] * np.clip(dd - off - slack, 0, 1)[:, None] * (1 - ss(.75, 1., t[i]))
    return cards(h, G, width * h.k, r.choice([0, 1, 2], len(P)), (.9, 1., .55), .25, layer, .0, 3, seed)
def fringe(h, seed, n=26, px=.015, length=.09, width=.018, spread=5., curve=1.05, lift=.55, where=None):
    return layerset(h, n, lambda q: length + .012 * np.sin(q[:, 0] * 90 + seed), lambda q, t: V((q[:, 0] - px) * spread * 3, -1.1 + curve * t, -.55), seed, width, where or FR, (3, 4, 5, 6), lift, 1.3, (.008, .009), layer=1., twist=.35)
def locks(h, seed, length=.17, n=7, width=.018):
    """loose strands in front of the ears"""
    return layerset(h, n * 2, length, lambda q, t: V(np.sign(q[:, 0]) * .5, -.35 + .25 * t, -1.), seed, width, lambda q: (abs(q[:, 0]) > .050) & (q[:, 1] < -.012) & (q[:, 2] > -.005) & (q[:, 2] < .05), (3, 4, 5, 6), .35, 1.5, (.006, .010), layer=1., twist=.5, steps=12, part=.0)
@style(3)
def ponytail(h):
    at = h.cen + np.array([0, .108, .058]) * h.k; return [cover(h, .03, lambda q, t: un(np.array([0, .1, .06]) - q), 1, 120), gather(h, at, 120, 2), gather(h, at, 60, 3, .9, .020, .009), tailset(h, at + np.array([0, .012, .004]), 4, .40, 72), fringe(h, 5, 22), locks(h, 6, .16), tie(h, at + np.array([0, .010, .003]), .019 * h.k, (0, .9, .25))]
@style(4)
def lowtails(h):   # two low tails over the shoulders
    o = [cover(h, .03, lambda q, t: un(V(np.sign(q[:, 0]) * .06, .07, -.05) - q), 1, 120)]
    for s in (1, -1):
        at = h.cen + np.array([s * .060, .062, -.066]) * h.k; w = lambda q, s=s: q[:, 0] * s > -.002; o += [gather(h, at, 75, 2 + s, .6, where=w), gather(h, at, 34, 6 + s, .95, .019, .009, w), tailset(h, at, 10 + s, .30, 44, out=(s * .8, -.15, -.5), width=.024), tie(h, at + np.array([s * .006, 0, -.006]), .015 * h.k, (s * .8, -.1, -.5))]
    return o + [fringe(h, 15, 24, .0), locks(h, 16, .13)]
@style(5)
def sidepart(h):   # neat, side parting, short sides
    f = combed(.034, .75, 1.15, 1.05, .25); L = lambda q: .040 + .055 * ss(.005, .06, q[:, 2]) + .02 * ss(0, -.05, q[:, 1]); sweep = lambda q, t: f(q, t) + V(np.where(q[:, 0] < .034, -.9, .3) * ss(.02, -.05, q[:, 1]), .9 * ss(.0, -.05, q[:, 1]), .35 * (1 - t))
    return [cover(h, .045, f, 1), layerset(h, 150, L, sweep, 2, .024, lift=.45, off=(.005, .012), grav=.7, cols=(0, 1, 2, 3)), layerset(h, 70, lambda q: L(q) * 1.1, sweep, 3, .016, lambda q: q[:, 2] > .01, (3, 4, 5), .8, .6, (.009, .018), layer=.95, twist=.3)]
@style(6)
def mane(h):       # swept back, layered, down to the shoulders
    f = lambda q, t: V(np.sign(q[:, 0]) * .55 + q[:, 0] * 4, 1.0 - .3 * t, .5 - 1.4 * t + .25 * np.sin(q[:, 0] * 120)); L = lambda q: .16 + .10 * ss(-.03, .05, q[:, 1])
    return [cover(h, L, f, 1, 140, steps=12), layerset(h, 130, L, f, 2, .027, lift=.8, off=(.008, .020), grav=.9, cols=(1, 2, 3, 4), steps=12, twist=.4), layerset(h, 90, lambda q: L(q) * 1.1, f, 3, .019, lift=1.2, off=(.014, .032), grav=.8, cols=(3, 4, 5, 6), layer=.95, steps=12, twist=.7), locks(h, 4, .15, 5)]
@style(7)
def braid(h):
    at = h.cen + np.array([.020, .082, -.055]) * h.k; o = [cover(h, .03, lambda q, t: un(np.array([.02, .08, -.06]) - q), 1, 120), gather(h, at, 120, 2), gather(h, at, 55, 3, .9, .020, .009, slack=.003)]; L = .36 * h.k; m = 44; t = np.linspace(0, 1, m); path = at + np.stack([.035 * ss(0, .5, t) + .02 * t, .020 - .10 * ss(.25, .9, t) * 0 + .015 * np.sin(t * 2), -L * t], 1)
    for i in range(1, m): path[i] = h.push(path[i:i + 1], .022)[0]
    for k in range(3):
        a = t * 6.283 * 5.2 + k * 2.094; r = .013 * h.k * (1 - .45 * t); c = path + np.stack([np.sin(a) * r * 1.25, np.sin(2 * a) * r * .55, 0 * a], 1); G = np.repeat(c[None], 4, 0); 
        for j, (dx, dy) in enumerate([(0, .004), (.004, -.002), (-.004, -.002), (0, -.004)]): G[j] += np.array([dx, dy, 0]) * h.k
        o.append(cards(h, G, .023 * h.k, [0, 1, 2, 0], (1., 1., .7), .9, .75, .0, 3, 20 + k, face=un(np.array([0, 1., 0]))))
    end = path[-1]; return o + [tailset(h, end, 8, .07, 18, width=.014, out=(0, .1, -1)), tie(h, end, .010 * h.k, (0, .05, -1)), fringe(h, 9, 22, .02), locks(h, 10, .14)]
@style(8)
def undercut(h):   # shaved sides, long top falling to one side
    top = lambda q: q[:, 2] > .030 + .012 * ss(.0, .06, q[:, 1]); f = lambda q, t: V(-1.0 + .2 * t, -.35 + .55 * t, .35 - 1.1 * t); L = lambda q: .105 + .03 * ss(.0, -.05, q[:, 1])
    return [cover(h, .012, combed(), 1, 150), layerset(h, 105, L, f, 2, .025, top, (0, 1, 2, 3), .7, .9, (.006, .014), twist=.2), layerset(h, 60, lambda q: L(q) * 1.1, f, 3, .017, top, (3, 4, 5, 6), 1., .9, (.012, .024), layer=.95, twist=.4)]
@style(9)
def curls(h):
    f = lambda q, t: un(q + 1e-5) + V(0 * t, 0 * t, -.3 * t); L = lambda q: .085 + .02 * ss(.05, -.05, q[:, 2])
    return [cover(h, .03, combed(), 1, 120), layerset(h, 170, L, f, 2, .017, lift=1.6, off=(.004, .02), grav=.35, cols=(1, 2, 3, 4), cling=0., curl=(.010, 2.6), steps=16, twist=1.), layerset(h, 120, lambda q: L(q) * 1.12, f, 3, .014, lift=2., off=(.006, .03), grav=.4, cols=(3, 4, 5), cling=0., curl=(.012, 2.9), layer=.95, steps=16, twist=1.)]
@style(10)
def oneeye(h):     # long fringe over one eye, short back
    f = combed(-.030, .8, 1.0, 1.0, .3); L = lambda q: .062 + .06 * ss(.0, -.05, q[:, 1]) * (q[:, 0] > -.03) + .03 * ss(.0, -.07, q[:, 2])
    return [cover(h, .06, f, 1), layerset(h, 140, L, f, 2, .025, lift=.5, off=(.006, .014), grav=.9, cols=(1, 2, 3)), layerset(h, 60, L, f, 3, .017, lift=.8, off=(.010, .021), grav=.9, cols=(3, 4, 5, 6), layer=.95, twist=.5),
            layerset(h, 34, lambda q: .135 + .02 * ss(-.02, .04, q[:, 0]), lambda q, t: V(.55 - .35 * t, -1. + 1.15 * t, -.45), 4, .020, lambda q: FR(q) & (q[:, 0] > -.036), (2, 3, 4, 5), .6, 1.4, (.009, .010), layer=1., twist=.25, steps=12)]
@style(11)
def bun(h):
    at = h.cen + np.array([0, .098, .052]) * h.k; r = .030 * h.k; o = [cover(h, .03, lambda q, t: un(np.array([0, .1, .05]) - q), 1, 120), gather(h, at, 120, 2), gather(h, at, 50, 3, .9, .020, .009)]; c = at + un(np.array([0, .9, .35])) * r * .75; rr = rs(4); G = []
    for i in range(46): ax = un(rr.normal(size=3) * np.array([.7, 1, .7]) + np.array([0, .9, .3])); u = un(np.cross(ax, [.3, .1, 1])); v = np.cross(ax, u); a = np.linspace(0, 4.2, 11) + rr.random() * 6.28; k = rr.uniform(.80, 1.02); lat = rr.uniform(-.5, .5); G.append(c + (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) * r * k * np.sqrt(1 - lat ** 2) + ax * lat * r)
    G = np.array(G); q = cards(h, G, .022 * h.k, rr.choice([0, 1, 2, 3], 46), (.8, 1., .6), .5, .7, .0, 3, 7); q['n'] = un(q['n'] * .4 + un(q['p'] - c) * .6)
    b = un(np.array([.8, .1, .35])); u = un(np.cross(b, [0, 1, 0])); v = np.cross(b, u); L = np.linspace(-1, 1, 9); a = np.linspace(0, 6.283, 9)[:-1]; P = np.concatenate([c + b * l * .085 * h.k + (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) * .0022 * (1.6 if l > .8 else 1 - .5 * (l < -.8)) for l in L]); F = [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8) for i in range(8) for j in range(8)] + [(i * 8 + j, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(8) for j in range(8)]
    return o + [q, ('Trim.silver', dict(p=P, n=np.tile(u * np.cos(a)[:, None] + v * np.sin(a)[:, None], (9, 1)), uv=P[:, :2], c=np.tile([1, .4, 0, 1.], (72, 1)), f=np.array(F))), fringe(h, 8, 16, .03), locks(h, 9, .18, 6)]
@style(12)
def longwavy(h):
    f = combed(.012, .4, 1.1, 1.0, .45); side = lambda q, t: f(q, t) + V(np.sign(q[:, 0]) * .45 * ss(-.0, -.05, q[:, 1]), .7 * ss(.0, -.05, q[:, 1]) * ss(.05, .5, t), 0); L = lambda q: .33 + .07 * ss(-.02, .06, q[:, 1])
    return [cover(h, L, side, 1, 140, steps=18, part=.012), layerset(h, 135, L, side, 2, .028, lift=.5, off=(.008, .020), grav=1.2, cols=(0, 1, 2, 3), steps=18, part=.012, curl=(.012, 1.8), twist=.6), layerset(h, 85, L, side, 3, .019, lift=.7, off=(.012, .028), grav=1.2, cols=(3, 4, 5, 6), layer=.95, steps=18, part=.012, curl=(.015, 2.), twist=.9), locks(h, 4, .22, 5)]
@style(13)
def slick(h):      # combed straight back
    f = lambda q, t: V(q[:, 0] * 5, 1., .45 - 1.3 * t - .6 * ss(.0, .08, q[:, 1])); L = lambda q: .10 - .03 * ss(.0, .07, q[:, 1])
    return [cover(h, .07, f, 1), layerset(h, 150, L, f, 2, .025, lift=.35, off=(.005, .011), grav=.8, cols=(0, 1, 2, 3)), layerset(h, 60, L, f, 3, .016, lambda q: q[:, 2] > 0, (3, 4, 5), .6, .7, (.008, .016), layer=.95, twist=.2)]
@style(14)
def bob(h):
    f = combed(.012, .55, 1.05, 1.0, .45); L = lambda q: .150 + .015 * ss(.0, -.05, q[:, 1]) - .035 * ss(.0, .07, q[:, 1]) * ss(.03, -.06, q[:, 2]); g = lambda q, t: f(q, t) + V(-np.sign(q[:, 0]) * .9 * ss(.6, 1, t), 0 * t, 0 * t) + V(np.sign(q[:, 0]) * .4 * ss(-.0, -.05, q[:, 1]), .55 * ss(.0, -.05, q[:, 1]) * ss(.05, .4, t), 0)
    return [cover(h, L, g, 1, 150, steps=12), layerset(h, 150, L, g, 2, .028, lift=.35, off=(.006, .015), grav=1.4, cols=(0, 1, 2, 3), steps=12, var=.05), layerset(h, 60, L, g, 3, .018, lift=.5, off=(.010, .019), grav=1.4, cols=(3, 4, 5), layer=.95, steps=12, var=.06), fringe(h, 4, 26, .005, .080, .019)]
@style(15)
def halfup(h):     # upper half tied, lower half long
    at = h.cen + np.array([0, .104, .030]) * h.k; up = lambda q: q[:, 2] > .012 - .02 * ss(0, .06, q[:, 1]); lo = lambda q: (q[:, 1] > -.005) & (q[:, 2] < .03); f = combed(.0, .3, .6, 1., .8)
    return [cover(h, .03, lambda q, t: un(np.array([0, .1, .03]) - q), 1, 110), layerset(h, 90, .34, f, 2, .030, lo, (0, 1, 2, 3), .2, 1.6, (.004, .012), layer=.45, steps=16, var=.08), gather(h, at, 95, 3, where=up), gather(h, at, 44, 4, .9, .020, .009, up), tailset(h, at, 5, .27, 40), tie(h, at + np.array([0, .008, 0]), .015 * h.k, (0, .9, .05), 'Trim.silver'), fringe(h, 6, 22, .02), locks(h, 7, .20, 6)]
@style(16)
def wolf(h):       # layered, volume on top, long at the nape
    f = combed(.010, .95, .9, 1.05, .15); w = lambda q, t: f(q, t) + V(np.sin(q[:, 1] * 95) * .35, .1 * t, .4 * (1 - t) * ss(.03, .07, q[:, 2])); L = lambda q: .085 + .09 * ss(.02, .07, q[:, 1]) * ss(.03, -.03, q[:, 2]) + .02 * ss(0, -.05, q[:, 1])
    return [cover(h, .06, f, 1), layerset(h, 145, L, w, 2, .025, lift=.8, off=(.008, .018), grav=.75, cols=(1, 2, 3, 4), steps=12, twist=.3), layerset(h, 95, lambda q: L(q) * 1.1, w, 3, .017, lift=1.25, off=(.014, .030), grav=.7, cols=(3, 4, 5, 6), layer=.95, steps=12, twist=.7), fringe(h, 4, 24, .02, .095)]
