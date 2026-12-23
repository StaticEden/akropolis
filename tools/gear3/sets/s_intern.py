"""Intern: a dark tailored battle-mage uniform with silver frogging, half cape, sash and exactly one ornate glove."""
from ..kit import *
from . import wear, meta
meta('intern', '1a1e2a', '4b1528', keep=True, glow='6f8fe0')
C, S, V, G, B = 'Primary.wool', 'Secondary.silk', 'Trim.silver', 'Metal.gold', 'Fixed.hide'
@wear('intern', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist'] - .005 * k; q = jacket(c, z['hip'] + .02 * k, 2.0, off=lambda o: .0115 + .008 * ss(belt, z['hip'], o.z) * (1 - o.armw), belt=belt, L=.026, stiff=1.62, ease=lambda o: (1.01 + .07 * o.armw * bump(o.arm, 1.05, .4), 1.02 + .03 * o.armw)); o = c.co(q)
    for x in (.075,): q = seam(q, np.where((o_ := c.co(q)).armw < .3, o_.ax - x * k - .03 * ss(belt, z['sh'], o_.z), .5))
    q = seam(q, (o_ := c.co(q)).arm - .10); o = c.co(q); u = Under(q); t = Under(noarm(q)); throat(P, c, 'Fixed.linen'); P.add(C, rim_of(q, 1, .004), 60)
    # fitted front panel with frogging, piped edges
    d = lambda o: rmin(.088 * k + .045 * k * ss(belt, z['sh'], o.z) - np.abs(o.x), smin(o.z - belt + .02 * k, neckline(c, o, .018, .6)), .02) - .5 * (o.y > c.ym) - .5 * o.armw; pn = panel(P, q, d(o), C, .004, .0055, V, .003, .009 * k); tp = Under(noarm(pn))
    for i in range(6):
        zz = lerp(belt + .045 * k, z['neck'] - .115 * k, i / 5); w = (.060 + .036 * i / 5) * k; F = fmap(c, tp, zz, 0, (.16 * k, .05 * k), .0015, 1.2); O = [band(F, [(-w, -.010 * k), (-w * .5, 0), (0, .002 * k), (w * .5, 0), (w, -.010 * k)], .0052 * k, .0026)] + [stroke(F, [(s * w * .98, -.010 * k), (s * (w + .010 * k), -.020 * k), (s * (w - .006 * k), -.026 * k), (s * (w - .014 * k), -.014 * k)], .005 * k, .0026, n=7) for s in (1, -1)]; P.plates([(V, join(O))] + [(G, M_stud(F, s * w * .52, 0, .0085 * k, .001)) for s in (1, -1)], tp, rigid=False)
    cf = panel(P, q, smin(o.arm - 1.58 - .10 * np.abs(np.sin(np.arctan2(o.y - J['wrist'][1], o.ax - J['wrist'][0]))), 1.99 - o.arm) * .26, S, .005, .006, V, .0032, back=1); g, _, a = collar(c, q, .070, .008, (5, 355), rows=3, L=.017); P.add(C, rim_of(g, 99, .005)); beads(P, g, V, r=.0032); cg = Under(g)
    for s, j in ((1, 2), (-1, -3)): p = g.p[2 * len(a) + (j if j > 0 else len(a) + j)]; n = cg.near(p[None])[1][0]; P.add(G, cg.bind(place(star4(.013 * k), p, n), p), 25)
    # peplum tails, short front, long back
    for a0, a1 in ((30, 184), (176, 330)): s = skirt(c, t, belt - .01 * k, lambda a: lerp(z['hip'] - .06 * k, .50 * k, ss(40, 150, np.abs((a + 180) % 360 - 180))), (a0, a1), .13, .006 + .005 * (a0 < 90), .040, 1.10, clear=.036, steps=130); P.add(C, rim_of(s, 0, .006), 60, dirt=.2); P.add(S, lining(s, .006)); beads(P, s, V, sel=lambda p: p[:, 2] < belt - .05, r=.0036, step=.045)
    # shoulder boards, right one with fringe
    for s in (1, -1): M = armcyl(c, u, -.34, .22, (-90, 90), .008, ref=(.35, -.05, 1)); L_ = np.linalg.norm(J['elbow'] - J['shoulder']) * .56; pl = plate(M, shape((-.022 * k, .0), (0, -.012 * k, 1), (.022 * k, .0), (.034 * k, L_ * .72), (.026 * k, L_, 1), (-.026 * k, L_, 1), (-.034 * k, L_ * .72)), S, V, .0045, .0022, .006, .02, .003); pl += [(V, relief(M, laurel(1., 4), 0, L_ * .86, 180, L_ * .55, n=5, base=pl.h))]; Q = Piece(c); Q.plates(pl, u, {'shoulder_L': .7, 'upper_arm_L': .3}); [P.add(m, q_ if s > 0 else mirror(q_), cr, w_) for m, q_, cr, w_, _d in Q.I]
    # half cape from the left shoulder, silver chain across the chest
    ca = cape(P, c, P_under(P, c), S, C, lambda a: (.62 + .10 * np.sin(np.radians(a - 60))) * k, (98, 236), z['sh'] + .075 * k, .10, .045, off=.018, folds=.012, nf=6, pipe=V, soft=.7); tt = P_under(P, c)
    e = [A(.12 * k, -.09, z['sh'] + .02 * k), A(-.095 * k, -.10, z['sh'] + .015 * k)]
    for d_ in (.05, .085): Q = curve([e[0], lerp(*e, .5) + A(0, -.12, -d_ * k), e[1]], 12); Q = tt.push(Q, .009)[0]; P.add(V, tt.bind(chain(Q, .015 * k, .0018, (0, -1, 0))), 50)
    for x in e: p, n, _ = tt.near(x[None]); P.add(G, tt.bind(place(medal(.019 * k), p[0] + n[0] * .004, n[0]), p[0]), 25)
    # sash and dress belt
    s, us = sash(P, c, q, belt - .040 * k, belt + .042 * k, S, .012, .0035, -48, ((-6, .44), (7, .56)), wd=.065); b = loop(us, c, belt, .024 * k, .004, .002); P.add(B, b.bind(b.body(ridge=False))); P.add(G, b.bind(b.put(medal(.024 * k), .5)), 25); return P
@wear('intern', 'legs')
def _(c): P, q = simple_trousers(c, C, side=V, off=.0085, ease=lambda o: (1.01 + .05 * bump(o.leg, 1., .2) + .05 * ss(1.5, 1.95, o.leg), 1.03), belt=B); return P
@wear('intern', 'hands')
def _(c):
    P = Piece(c); k = c.k; J = c.J; q = gloves(c, 1.84, .0028, 1., .006); L_ = q.faces((q.p[:, 0] > 0)[q.f].all(1)); R_ = q.faces((q.p[:, 0] < 0)[q.f].all(1)); P.add(B, rim_of(L_, 1, .0025)); P.add('Fixed.linen', rim_of(R_, 1, .0025)); u = Under(L_); HD, HF, HN = body.handframe(J); beads(P, R_, V, sel=lambda p: p[:, 2] > J['wrist'][2] + .01, r=.0022)
    # the one glove: silver filigree, rings on chains, a lens in the palm's back
    M = Flat(u, (J['wrist'] + J['knuckle'] + J['rknuckle']) / 3 - HN * .02, -HN, -HD, (.06 * k, .07 * k), .003, 1.5); pl = plate(M, shape((0, .046 * k), (.026 * k, .030 * k, 1), (.036 * k, 0, 1), (.026 * k, -.030 * k, 1), (0, -.042 * k), (-.026 * k, -.030 * k, 1), (-.036 * k, 0, 1), (-.026 * k, .030 * k, 1)), 'Metal.steel', V, .004, .002, .003, .014, .004); p, n = (x[0] for x in M(A([[0, 0]]), .005)); pl += [('Glow.gem', place(gem(.020 * k, .024 * k, .008 * k, 10), p, n)), (G, place(ringm(.0135 * k, .0018, 12), p, n))] + [(V, relief(M, waves(2, 1.), -.020 * k, y * k, a, .016 * k, n=6, base=pl.h)) for y, a in ((.016, 0), (-.030, 0))]; P.plates(pl, u, {'hand_L': 1})
    for f, bn in ((2, 'fingers'), (3, 'fingers'), (4, 'ring'), (5, 'ring')):
        F = J['F'][f]; w = (.0100 if f < 5 else .0088) * k; P.plates(fingerplate(u, F[0], F[1], -HN, w, V, t=.0018), u, {bn + '_L': 1.}, crease=40); P.plates(fingerplate(u, F[1], F[2], -HN, w * .92, 'Metal.steel', t=.0018) + fingerplate(u, F[2], F[3], -HN, w * .84, V, claw=.012 * k, t=.0018), u, {bn + '2_L': 1.}, crease=40); a, b = M(A([[(f - 3.4) * -.010 * k if HF @ M.rt < 0 else (3.4 - f) * .010 * k, -.034 * k]]), .003)[0][0], F[0] - HN * .014 * k; P.add(G, u.bind(chain(np.linspace(a, b, 3), .008 * k, .0011, -HN), (a + b) / 2), 50)
    M = armcyl(c, u, 1.82, 1.995, (-178, 178), .006); wrapstrap(P, c, u, 1.87, .030 * k, 'Metal.steel', bk=False, mir=False, th=.004); [wrapstrap(P, c, u, t, .006 * k, G, bk=False, mir=False, th=.006) for t in (1.835, 1.905)]; return P
@wear('intern', 'feet')
def _(c): P, q, u = simple_boots(c, 'Primary.leather', 'Fixed.leather', 1.16, (1.86,), B, V, .0, None, None, V, heel=.030, point=.36, folds=.002, ease=.004); k = c.k; M = legcyl(c, u, 1.12, 1.5, (-100, 100), .004); pl = [(V, relief(M, laurel(1., 5), 0, .13 * k, 180, .10 * k, n=5))]; P.plates(pl, u, mir=True, rigid=False); return P
@wear('intern', 'head')
def _(c):
    """a soft cap worn far to one side, silver badge, two short ribbons"""
    P = Piece(c); k = c.k; h = c.u('head'); ez = c.J['eye'][2]; R_, D_, th = headring(c, ez + .080 * k, .010, 32, tilt=-.012 * k); ax = R_.mean(0); R_ = R_ + A(0, 0, 1) * ((R_[:, 0] - ax[0]) * -.28)[:, None]; st = Strap(Under(c.reg['head']), R_, .022 * k, .004, .006, True, tight=1, smooth=False); P.add(B, onhead(st.body(ridge=False))); G_ = []
    for x, s, lift in ((0, 1.0, .004), (.15, 1.16, .012), (.35, 1.28, .026), (.55, 1.25, .040), (.75, 1.05, .048), (.9, .62, .050), (1., .02, .046)): sh = A(-.030 * k, .006 * k, 0) * ss(0, .6, x); G_.append(ax + (R_ - ax) * A(s, s, 1 - x * .9) + sh + A(0, 0, lift * k) - A(0, 0, 1) * np.clip(-(R_[:, 0]) - .02, 0, 1)[:, None] * .22 * np.sin(np.pi * min(x, 1)) + D_ * (.004 * np.sin(th * 5 + x * 6) * np.sin(np.pi * x))[:, None])
    q = orient(grid(np.array(G_), True), ax + A(0, 0, .02)); P.add(C, onhead(q), 70); p, n, T = st.at(.60); P.add(V, onhead(place(medal(.020 * k), p + n * .004 + A(0, 0, .012 * k), n + A(0, 0, .2))), 25)
    p, n, T = st.at(.66)
    for i in range(2): P.add('Fixed.bone', onhead(place(feather((.13 - .03 * i) * k, .024 * k, .35), p + n * .006, n + A(0, 0, .1), A(.5 + .3 * i, .55, .9))), 60, 0)
    return P
