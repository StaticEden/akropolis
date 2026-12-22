"""Ronin: black lacquered lamellar over dark cloth, one great shoulder guard, a wide sash with long tails, split hakama, brow guard and half mask."""
from ..kit import *
from . import wear, meta
meta('ronin', '16171c', '4a1217', keep=True)
C, D, V, R, B = 'Primary.cloth', 'Metal.dark', 'Trim.silver', 'Secondary.silk', 'Fixed.hide'
def wave_(M, x, y, s, a=0, n=3, b=0., h=.0022): return relief(M, waves(n, 1.), x - s * n / 2 * np.cos(np.radians(a)), y, a, s, h=h, n=9, base=b)
@wear('ronin', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist'] - .01 * k; q = jacket(c, z['hip'], 1.30, (.035, .75), lambda o: .013 + .020 * ss(.3, 1.2, o.arm) * o.armw + .008 * ss(belt, z['hip'], o.z) * (1 - o.armw), belt=belt, L=.028, ease=lambda o: (1.03 + .08 * o.armw, 1.05 + .10 * o.armw * ss(.6, 1.5, o.arm))); P.add(C, rim_of(q, 2, .003)); u = Under(q); t = Under(noarm(q))
    P.add('Skin', c.bare(lambda o: smin(neckline(c, o, -.09, .6), o.z - z['sh'] + .06 * k, .12 * k - o.ax)))
    # crossed collars, two layers
    for i, (m, w) in enumerate((('Fixed.linen', .040), (R, .044), (C, .046))):
        for s in ((1, -1) if i < 2 else (-1, 1)):
            e = .017 * (2 - i); pts = [A(s * .035 * k, J['neck'][1] + .075 * k, z['neck'] - .012 * k), A(s * (.072 + e * .2) * k, J['neck'][1] + .02 * k, z['neck'] - .022 * k), A(s * (.066 - e) * k, -.11, z['neck'] - .085 * k), A(s * (.034 - e) * k, -.16, z['neck'] - .13 * k), A(-s * .004 * k, -.17, z['neck'] - .175 * k)]; st = Strap(t, pts, w * k, .0035, .002 + .003 * i + (.0015 if s < 0 else 0), tight=5, step=.030); P.add(m, st.bind(st.body(ridge=False)), 60)
    # cuirass: chest board, laced rows round the trunk
    M = Cyl(t, A(0, c.ym, z['chest'] + .10 * k), A(0, c.ym, belt - .02), A(0, -1, 0), (-180, 180), (-.06, .40 * k), .017, 2.); ci = 2 * np.pi * M.R
    lamellar(P, M, t, 4, ci * .985, .054 * k, D, R, .055 * k, cw=.042 * k)
    F = fmap(c, t, z['chest'] + .055 * k, 0, (.22 * k, .14 * k), .023, 2.2); wd = (.145 if not c.f else .122) * k; pl = plate(F, shape((-wd, -.048 * k), (0, -.055 * k, 1), (wd, -.048 * k), (wd * .96, .010 * k), (wd * .74, .060 * k), (.045 * k, .036 * k, 1), (0, .026 * k, 1), (-.045 * k, .036 * k, 1), (-wd * .74, .060 * k), (-wd * .96, .010 * k)), D, V, .006, .0026, .005, .026, .004); pl += [(V, wave_(F, 0, -.030 * k, .034 * k, n=5, b=pl.h))]; P.plates(pl, t)
    Bk = fmap(c, t, z['chest'] + .04 * k, 180, (.22 * k, .14 * k), .023, 2.2); pl = plate(Bk, shape((-wd, -.05 * k), (wd, -.05 * k), (wd * .9, .05 * k), (0, .085 * k, 1), (-wd * .9, .05 * k)), D, V, .006, .0026, .005, .03, .004); pl += [(V, relief(Bk, flames() + [(tr(p, flip=True), w) for p, w in flames()[1:]], 0, -.035 * k, 0, .10 * k, n=7, base=pl.h))]; P.plates(pl, t)
    for s in (1, -1): st = Strap(P_under(P, c), [A(s * .098 * k, -.13, z['chest'] + .10 * k), A(s * .10 * k, -.05, z['sh'] + .05 * k), A(s * .10 * k, .05, z['sh'] + .02 * k), A(s * .095 * k, .10, z['chest'] + .09 * k)], .036 * k, .005, .003, tight=10); straps_with_buckle(P, st, .16, B, V, hole=0)
    # the great guard: five lames, each with a row of plates, a crest on the cap. Right: a small one
    def big(P_, M_, i, wi, l, v, b): return [(V, relief(M_, flames() + [(tr(p, flip=True), w) for p, w in flames()[1:]], 0, v + .105 * k, 180, .105 * k, n=8, base=b, h=.003))] if i == 0 else [(R, join([band(M_, [(-wi * .43, v + l * f), (wi * .43, v + l * f)], .005, .0032, base=b) for f in (.34, .60)])), (V, join([M_stud(M_, x, v + l * .47, .0038, .0018) for x in np.linspace(-.40, .40, 7) * wi]))]
    pauldron(c, P, u, 5, .33, .066, .135, -.50, .020, .012, D, V, big, .016, .022, mir=False, off=.018, shrink=.955)
    Q = Piece(c); pauldron(c, Q, u, 2, .22, .055, .095, -.36, .008, .016, D, V, None, .006, .016, mir=False, off=.012); [P.add(m, mirror(q_), cr, w_) for m, q_, cr, w_, _d in Q.I]
    # sash, knot, long tails, tassets
    strips(P, c, t, belt - .03 * k, lambda a: z['hip'] - (.17 if abs(a) > 20 else .14) * k, 9, .085, B, V, (-176, 176), .014, .18, clear=.042)
    s, us = sash(P, c, q, belt - .052 * k, belt + .050 * k, R, .012, .0042, 38, ((-7, .62), (7, .78))); st = loop(us, c, belt, .016 * k, .006, .001); P.add('Fixed.cord', st.bind(st.body(ridge=False)))
    return P
@wear('ronin', 'legs')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J
    def off(o): a = np.arctan2(o.ax - np.interp(o.leg, [0, 1, 2], [J['hip'][0], J['knee'][0], J['ankle'][0]]), -(o.y - J['hip'][1])); w = ss(-.10, .9, o.leg) * o.legw; inn = ss(.2, -.7, np.sin(a)); return .010 + w * (.034 + .034 * np.clip(o.leg, 0, 2) - .030 * inn) * k + w * .013 * (np.abs((a * 9 / 2 / np.pi) % 1 * 2 - 1) - .5) * 2 * (1 - inn)
    q = trousers(c, z['waist'] + .02 * k, 1.86, off, L=.024, sim=False); q = wrinkle(q, .004, c, 14, 9); P.add(C, rim_of(q, 3, .003), 60, dirt=.6); beads(P, q, R, sel=lambda p: p[:, 2] < .4 * k, r=.003); u = Under(noarm(q))
    b = loop(u, c, z['waist'] - .01 * k, .040 * k, .004, .003); P.add(B, b.bind(b.body())); return P
@wear('ronin', 'hands')
def _(c):
    P, q, u = simple_gloves(c, 'Primary.leather', 1.10, 1., .003, .010, knuckle=D); k = c.k; J = c.J; HD, HF, HN = body.handframe(J); L_ = np.linalg.norm(J['wrist'] - J['elbow']); M = armcyl(c, u, 1.10, 1.98, (-150, 150), .010, ref=(1, .3, .55), pad=.02)
    for i, x in enumerate(np.linspace(-.060, .060, 5) * k): P.plates(plate(M, shape((x - .0125 * k, .02 * k + abs(x) * .4), (x, .008 * k + abs(x) * .4), (x + .0125 * k, .02 * k + abs(x) * .4), (x + .0108 * k, L_ * .84), (x, L_ * .87), (x - .0108 * k, L_ * .84)), D, V, .0035, .0018, .003, .03, .003), u, {'lower_arm_L': 1}, mir=True)
    for t in (1.26, 1.52, 1.78): wrapstrap(P, c, P_under2(P), t, .014 * k, R, V, .5, bk=False, lift=.001)
    M = Flat(u, (J['wrist'] + J['knuckle'] + J['rknuckle']) / 3 - HN * .02, -HN, -HD, (.06 * k, .07 * k), .004, 1.5); pl = plate(M, shape((-.034 * k, .034 * k), (.028 * k, .036 * k), (.038 * k, -.022 * k), (0, -.044 * k, 1), (-.036 * k, -.024 * k)), D, V, .0045, .002, .003, .016, .004); pl.append((V, wave_(M, 0, -.012 * k, .018 * k, n=3, b=pl.h))); P.plates(pl, u, {'hand_L': 1}, mir=True); return P
@wear('ronin', 'feet')
def _(c):
    P, q, u = simple_boots(c, 'Primary.leather', 'Fixed.leather', 1.52, (1.60,), B, V, 0, None, B, R, folds=.003, heel=.014, point=.30); k = c.k; J = c.J; M = legcyl(c, u, 1.10, 1.95, (-120, 120), .007); l = np.linalg.norm(J['ankle'] - J['knee']) * .74
    for i, x in enumerate(np.linspace(-.052, .052, 5) * k): P.plates(plate(M, shape((x - .012 * k, .045 * k + abs(x) * .5), (x, .030 * k + abs(x) * .5), (x + .012 * k, .045 * k + abs(x) * .5), (x + .010 * k, l * .96 - abs(x) * .4), (x, l - abs(x) * .4), (x - .010 * k, l * .96 - abs(x) * .4)), D, V, .0035, .0018, .003, .035, .003), u, {'lower_leg_L': 1}, mir=True)
    for t in (1.28, 1.80): wrapstrap(P, c, P_under2(P), t, .016 * k, R, V, .5, bk=False, limb='leg', lift=.001)
    sabaton(P, c, u, D, None, 3); return P
def P_under2(P): return Under(join([q for m, q, *_ in P.I if m[:4] != 'Skin']))
@wear('ronin', 'head')
def _(c):
    P = Piece(c); k = c.k; h = c.u('head'); J = c.J; ez = J['eye'][2]; H1 = {'head': 1.}
    R_, D_, th = headring(c, ez + .055 * k, .008, 36, tilt=.004); st = Strap(h, R_, .030 * k, .003, .006, True, tight=3, smooth=False); P.add(R, onhead(st.body(ridge=False)), 60)
    M = headmap(c, h, ez, ez + .11 * k, (-110, 110), .011); pl = plate(M, shape((-.082 * k, .036 * k), (-.05 * k, .020 * k), (-.018 * k, .012 * k), (0, -.012 * k), (.018 * k, .012 * k), (.05 * k, .020 * k), (.082 * k, .036 * k), (.078 * k, .066 * k), (.03 * k, .074 * k), (0, .088 * k), (-.03 * k, .074 * k), (-.078 * k, .066 * k)), D, V, .005, .0024, .003, .018, .003); pl += [(V, relief(M, flames() + [(tr(p, flip=True), w) for p, w in flames()[1:]], 0, .066 * k, 180, .050 * k, n=7, base=pl.h))] + [(V, M_stud(M, s * .070 * k, .051 * k, .004, .002)) for s in (1, -1)]; P.plates(pl, h, H1)
    # half mask: cheek to chin, a stern ridge over the nose
    J0 = ez - .118 * k; M = headmap(c, h, J0, ez - .005 * k, (-118, 118), .0125, smooth=2.0); a = .112 * k; pl = plate(M, shape((-.010 * k, .012 * k), (0, .004 * k), (.010 * k, .012 * k), (.024 * k, .032 * k), (.062 * k, .036 * k), (a, .020 * k), (a * .98, .050 * k), (.080 * k, .082 * k), (.040 * k, .112 * k, 1), (0, .122 * k, 1), (-.040 * k, .112 * k, 1), (-.080 * k, .082 * k), (-a * .98, .050 * k), (-a, .020 * k), (-.062 * k, .036 * k), (-.024 * k, .032 * k)), D, V, .0045, .0022, .003, .016, .002, hf=lambda uv: .007 * np.exp(-(uv[:, 0] / .010) ** 2) * ss(.055 * k, .02 * k, uv[:, 1])); pl += [(V, join([stroke(M, [(s * .020 * k, (.066 + i * .011) * k), (s * .042 * k, (.062 + i * .011) * k), (s * .062 * k, (.050 + i * .011) * k)], .0045, .0018, n=6, base=pl.h) for i in range(3) for s in (1, -1)]))]; P.plates(pl, h, H1)
    # knot and band ends behind
    p = R_[0]
    for s in (1, -1): Q = curve([p + A(0, .008, 0), p + A(s * .02, .035, -.03) * k, p + A(s * .035, .045, -.12) * k, p + A(s * .03, .055, -.24) * k], 5); w = sweep(Q, np.tile(A(s * .3, 1, .1), (len(Q), 1)), A((-1, 0), (0, .12), (1, 0)) * .016 * k); b = join([w, _flip(w)]); b.w[:] = 0; f = ss(ez - .02, ez - .12, b.p[:, 2]); b.w[:, ID['head']] = 1 - f; b.w[:, ID['hair_1']] = f; P.add(R, b, 70)
    return P
