"""Tweaker: a grimy long coat hung with racks of glass vials, breathing mask, goggles on the brow, fingerless gloves."""
from ..kit import *
from . import wear, meta
meta('tweaker', '3a3122', '2b3326', keep=True, glow='8fbf3a')
L, B, S, BR = 'Primary.leather', 'Fixed.hide', 'Secondary.cloth', 'Metal.brass'
def vials(P, st, xs, k, side=0., h=.004, glow=(0, 3), seed=1):
    """glass tubes in leather loops along a strap; some of them glow"""
    r = np.random.default_rng(seed)
    for i, x in enumerate(xs):
        s = r.uniform(.85, 1.1); g, cp = vial(.0095 * k, .062 * k * s, 7); lay = lambda q: place(q, (0, -.030 * k, .010 * k), (0, 0, 1), (.10 * r.normal(), 1, 0)); f = lambda q: st.bind(st.put(q, x, side, h)); liq = 'Glow.gem' if i % 5 in glow else 'Fixed.gem'; P.add(liq, f(lay(g)), 60, 0); P.add('Fixed.wood' if i % 2 else BR, f(lay(cp)), 40)
        lp = grid(np.array([[(np.sin(t) * .0125 * k, y, .010 * k + np.cos(t) * .0125 * k) for t in np.radians(np.linspace(-100, 100, 6))] for y in (-.006 * k, .008 * k)])); P.add(B, f(rim_of(_flipto(lp, A(0, 0, 1)), 0, .002)), 40)
@wear('tweaker', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist'] - .01 * k
    sh = jacket(c, z['hip'] + .04 * k, .5, (.02, .75), .008, belt=belt, L=.034, sim=True, steps=90); sf = sh.faces((sh.p[:, 1] < c.ym + .05)[sh.f].all(1)); P.add('Fixed.linen', sf, 70, dirt=.0); P.add('Skin', c.bare(lambda o: smin(neckline(c, o, -.09, .7), o.z - z['sh'] + .03 * k, .12 * k - o.ax)))
    # coat body, open down the front on a slouched line
    q = jacket(c, z['hip'] + .02 * k, 1.90, (.018, .55), lambda o: .020 + .012 * o.armw * ss(.5, 1.6, o.arm) + .010 * ss(belt, z['hip'], o.z) * (1 - o.armw), L=.027, ease=lambda o: (1.04 + .13 * o.armw * bump(o.arm, 1.1, .5) + .10 * o.armw * ss(1.4, 1.8, o.arm), 1.05), stiff=1.88, kb=.07); o = c.co(q); op = lambda o: np.where(o.y < c.ym, np.abs(o.x) - (.052 + .10 * ss(z['chest'] - .1, z['neck'], o.z) * .3) * k, .08); w = cut(q, op(o)); P.add(L, rim_of(w, 2, .005), dirt=.3); beads(P, w, B, sel=lambda p: (p[:, 1] < c.ym) & (np.abs(p[:, 0]) < .12 * k), r=.003); u = Under(w); t = Under(noarm(w)); o = c.co(w)
    panel(P, w, smin((.30 - o.at) * .24, o.z - z['sh'] + .055 * k + .03 * np.sin(o.x * 14)), B, .005, .006, L, .003, .010 * k); cf = panel(P, w, smin(o.arm - 1.60, 1.89 - o.arm) * .26, B, .005, .006, L, .003, back=1)
    for a, zz in ((62, belt + .10 * k), (-62, belt + .10 * k)): M = fmap(c, t, zz, a, (.09, .09), .004, 1.5); pl = plate(M, shape((-.055 * k, -.045 * k), (.055 * k, -.045 * k), (.055 * k, .035 * k), (-.055 * k, .035 * k)), L, B, .005, .0016, .005, .03, .006); fl = plate(Off(M, .009), shape((-.058 * k, .044 * k), (-.058 * k, .012 * k), (0, .002 * k), (.058 * k, .012 * k), (.058 * k, .044 * k)), L, B, .004, .0016, .005, .03, .002); P.plates(pl + fl + [(BR, M_stud(M, 0, .012 * k, .006, .012))], t, rigid=False)
    # tails, patched and stained
    for a0, a1 in ((24, 186), (174, 336)): s = skirt(c, t, z['hip'] + .06 * k, lambda a: (.34 + .035 * np.sin(np.radians(a * 5)) + .03 * np.sin(np.radians(a * 11))) * k, (a0, a1), .17, .004 + .006 * (a0 < 90), .040, 1.25, clear=.046, steps=150, waves=(9, .008 * k)); P.add(L, rim_of(s, 0, .006), 50, dirt=1.); P.add(S, lining(s, .006), 60, dirt=.6); beads(P, s, B, sel=lambda p: p[:, 2] < z['hip'], r=.0032, step=.05); us = Under(s)
    # collar half up, one side folded
    g, _, a = collar(c, w, .085, .030, (30, 330), rows=4, L=.020, hf=lambda a: 1 + .25 * np.sin(np.radians(a * .9)), curl=.010); P.add(L, rim_of(g, 99, .006)); beads(P, g, B, r=.003)
    # racks: crossed bandoliers and a hip rack
    tt = P_under(P, c); f = lambda s, d: [A(s * .11 * k, .03, z['sh'] + .03 * k), A(s * .085 * k, -.14, z['chest'] + .10 * k), A(0, -.21, z['chest'] - .02 * k - d), A(-s * .10 * k, -.17, belt + .09 * k - d), A(-s * .165 * k, -.02, belt + .04 * k - d), A(-s * .10 * k, .13, belt + .10 * k), A(s * .04 * k, .14, z['chest'] + .06 * k)]
    b1 = Strap(tt, f(1, 0), .044 * k, .005, .005, True, tight=12); P.add(B, b1.bind(b1.body())); vials(P, b1, .085 + np.arange(7) * .040, k)
    b2 = Strap(P_under(P, c), f(-1, .03 * k), .034 * k, .005, .004, True, tight=12); straps_with_buckle(P, b2, .20, 'Secondary.leather', BR, hole=4)
    w1 = loop(P_under(P, c), c, belt - .035 * k, .050 * k, .005, .006, tilt=-.03 * k); P.add(B, w1.bind(w1.body())); P.add(BR, w1.bind(w1.put(buckle(.055 * k, .060 * k, .0034), .5)), 40); vials(P, w1, .56 + np.arange(5) * .036, k, glow=(1,), seed=4)
    for x, s in ((.32, 1.), (.41, .8)): [P.add(m, w1.bind(w1.put(b_, x, .040 * k, .002, -1))) for m, b_ in zip(('Secondary.leather', 'Secondary.leather', BR), pouch(.075 * k * s, .085 * k * s, .040 * k))]
    # copper flask and hose over the left shoulder
    M = armcyl(c, u, .1, .5, (-90, 90), .004); Q = curve([A(.10 * k, .135, z['chest'] - .02 * k), A(.13 * k, .15, z['chest'] + .10 * k), A(.125 * k, .06, z['sh'] + .085 * k), A(.105 * k, -.05, z['sh'] + .06 * k), A(.085 * k, -.14, z['chest'] + .10 * k)], 7); Q = P_under(P, c).push(Q, .010)[0]; h = rope(smoothline(Q, 1), .0085 * k, 7); P.add('Fixed.cord', t.bind(h), 70)
    fl = lathe([(.001, -.085), (.030, -.080), (.037, -.060), (.037, .050), (.030, .070), (.012, .078), (.012, .095), (.001, .097)], 12); fl = place(fl, (0, 0, 0), (0, 0, 1), (0, 1, 0), k); p = A(.095 * k, .155, z['chest'] - .06 * k); p = t.push(p[None], .040 * k)[0][0]; fl.p = fl.p + p; P.add('Metal.bronze', t.bind(fl, p)); [P.add(B, t.bind(_tubeband(p + A(0, 0, d * k), .039 * k, .016 * k), p)) for d in (-.045, .03)]
    return P
def _tubeband(p, r, h): a = np.arange(12) / 12 * 2 * np.pi; return orient(grid(np.array([[p + A(np.cos(t) * r * f, np.sin(t) * r * f, zz) for t in a] for zz, f in ((-h / 2, .94), (-h / 2, 1), (h / 2, 1), (h / 2, .94))]), True), p)
class Off(Map):
    """the same map, lifted"""
    def __init__(s, M, h): s.M, s.h_ = M, h; s.sgn = M.sgn
    def pos(s, uv): return s.M(uv, s.h_)[0]
    def __call__(s, uv, h=0.): return s.M(uv, np.asarray(h, float) + s.h_)
@wear('tweaker', 'legs')
def _(c):
    P, q = simple_trousers(c, S, off=lambda o: .012 + .012 * bump(o.leg, .8, .6) * o.legw, kb=.05, ease=lambda o: (1.06 + .10 * bump(o.leg, 1., .3) + .12 * ss(1.4, 1.9, o.leg), 1.08), belt=B); k = c.k; o = c.co(q); f = np.interp(o.leg, [0, 1, 2], [c.J['hip'][1], c.J['knee'][1], c.J['ankle'][1]]) - .01 - o.y
    panel(P, q, smin(.15 - np.abs(o.leg - 1.0), f * 5, (o.x - .05) * 5) * .4, 'Primary.leather', .0035, .005, B, .0024); panel(P, q, smin(.17 - np.abs(o.leg - .55), f * 5, (-o.x - .05) * 5) * .4 + .003 * noise(o.p, 30), 'Fixed.suede', .0035, .005, 'Fixed.cord', .002); u = Under(q)
    for i, t in enumerate((.36, .50)): wrapstrap(P, c, u, t, .026 * k, B, BR, .30, limb='leg', slope=.006, mir=i == 1)
    return P
@wear('tweaker', 'hands')
def _(c):
    P, q, u = simple_gloves(c, 'Primary.leather', 1.66, .42, .003, .009, strap=B, metal=BR, knuckle=BR); k = c.k; wrapstrap(P, c, u, 1.78, .018 * k, B, BR, .5); [wrapstrap(P, c, u, t, .020 * k, 'Fixed.linen', bk=False, slope=.006 * (-1) ** i, th=.0028, mir=False) for i, t in enumerate((2.12, 2.3, 2.45))]; return P
@wear('tweaker', 'feet')
def _(c): P, q, u = simple_boots(c, 'Primary.leather', 'Fixed.leather', 1.50, (1.58, 1.70, 1.82), B, BR, .06, S, B, None, heel=.026, point=.15, folds=.006, slouch=.003); return P
@wear('tweaker', 'head')
def _(c):
    P = Piece(c); k = c.k; h = c.u('head'); J = c.J; ez = J['eye'][2]; H1 = {'head': 1.}
    # goggles pushed up on the brow
    R_, D_, th = headring(c, ez + .058 * k, .012, 36, tilt=-.006); st = Strap(h, R_, .026 * k, .003, .010, True, tight=3, smooth=False); P.add(B, onhead(st.body())); M = headmap(c, h, ez + .01 * k, ez + .11 * k, (-90, 90), .016)
    for s in (1, -1):
        p, n = (x[0] for x in M(A([[s * .034 * k, .050 * k]]))); n = unit(n + A(0, -.6, .1)); P.add(BR, onhead(place(lathe([(.029, -.018), (.031, .004), (.030, .012), (.025, .014), (.024, .008)], 14), p, n, s=k))); P.add('Glow.gem', onhead(place(lathe([(.0245, .008), (.016, .0125), (.0, .0145)], 12), p, n, s=k)), 70, 0); [P.add(BR, onhead(place(stud(.003, .003, 5), p + (np.cos(a) * unit(np.cross(n, A(0, 0, 1))) + np.sin(a) * A(0, 0, 1)) * .0275 * k + n * .012 * k, n))) for a in np.arange(4) * np.pi / 2 + .8]
    p, n = (x[0] for x in M(A([[0, .050 * k]]), .004)); P.add(BR, onhead(place(box(.016 * k, .010 * k, .008 * k), p, n)))
    # breathing mask with two filters
    M = headmap(c, h, ez - .118 * k, ez - .02 * k, (-118, 118), .013, smooth=2.); pl = plate(M, shape((-.014 * k, .012 * k), (.014 * k, .012 * k), (.036 * k, .034 * k), (.058 * k, .044 * k), (.060 * k, .066 * k), (.034 * k, .092 * k, 1), (0, .100 * k, 1), (-.034 * k, .092 * k, 1), (-.060 * k, .066 * k), (-.058 * k, .044 * k), (-.036 * k, .034 * k)), 'Primary.leather', B, .005, .002, .004, .016, .010, hf=lambda uv: .008 * np.exp(-(uv[:, 0] / .012) ** 2)); P.plates(pl, h, H1)
    for s in (1, -1):
        p, n = (x[0] for x in M(A([[s * .036 * k, .070 * k]]), .010)); n = unit(n + A(s * .35, 0, -.35)); P.add('Metal.bronze', onhead(place(lathe([(.017, -.004), (.018, .008), (.021, .010), (.021, .026), (.017, .029), (.016, .026), (.003, .026), (0, .027)], 12), p, n, s=k)))
        for zz, off in ((.035, .012), (.070, .004)): Q = curve([M(A([[s * .056 * k, (.050 if zz < .05 else .062) * k]]), .004)[0][0], M(A([[s * .095 * k, zz * k]]), .002)[0][0], A(s * .072 * k, c.hy + .04 * k, ez + (.03 - zz) * k), A(0, c.hy + .115 * k, ez + (.012 - zz * .5) * k)], 5); b = Strap(h, Q, .012 * k, .003, .006, tight=6, step=.02); P.add(B, onhead(b.body(ridge=False)))
    p, n = (x[0] for x in M(A([[0, .064 * k]]), .017)); P.add(BR, onhead(place(lathe([(.012, -.003), (.012, .006), (.008, .008), (.008, .004), (0, .004)], 10), p, n, s=k))); return P
