"""Hype: a cropped leather jacket with bright plates over draped chiton cloth, straps on one side only, metal at the ankles. A performer with armour."""
from ..kit import *
from . import wear, meta
meta('hype', '1b1a1e', '8d8472', keep=True, glow='3aa7b8')
L, W2, V, G, B = 'Primary.leather', 'Secondary.linen', 'Trim.silver', 'Metal.gold', 'Fixed.hide'
@wear('hype', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist'] - .02 * k
    # chiton: fine folds falling from the left shoulder to the right hip
    q0 = jacket(c, z['hip'] + .02 * k, -.05 if 0 else .25, (.030, .8), .010, belt=belt, L=.020, sim=False); o = c.co(q0); dd = unit(A(-.45, 0, -1)); t = Topo(q0); x = t.get(q0.p); s_ = x @ A(1, 0, -.45); amp = .0065 * ss(z['neck'], z['chest'], x[:, 2]); q0 = repose(q0, x + t.normals(x) * (amp * (np.sin(s_ * 210 + 2.2 * noise(x, 7)) + .9))[:, None]); q0 = thin(q0, .62, 1e-9); P.add(W2, rim_of(cut(q0, np.where(o_y(q0, c), 1., 1.)), 1, .003), 75); P.add('Skin', c.bare(lambda o: smax(smin(neckline(c, o, -.09, .8), o.z - z['sh'] + .08 * k, .13 * k - o.ax), smin(o.arm - 1.30, 2.0 - o.arm) * .2))); t0 = Under(noarm(q0))
    # jacket: cropped, open, one lapel folded
    hem = z['chest'] - .07 * k; q = jacket(c, lambda o: hem + .035 * k * ss(0, .12, -o.y + c.ym) - .02 * k, 1.42, (.012, .6), lambda o: .013 + .008 * o.armw, L=.026, stiff=1.30, over=[q0], ease=lambda o: (1.03 + .12 * o.armw * bump(o.arm, 1., .4), 1.04)); op = lambda o: np.where(o.y < c.ym, np.abs(o.x - .010 * k) - (.040 + .16 * ss(hem, z['neck'], o.z) * .32) * k, .08); w = cut(q, op(c.co(q))); P.add(L, rim_of(w, 2, .005)); beads(P, w, V, r=.0034); u = Under(w); tw = Under(noarm(w)); o = c.co(w)
    panel(P, w, smin(.055 * k - np.abs(np.abs(o.x - .010 * k) - (.080 + .02 * ss(hem, z['neck'], o.z)) * k), c.ym - o.y, o.z - hem - .055 * k, neckline(c, o, .03, .6)), B, .005, .006, V, .0028); panel(P, w, smin(o.arm - 1.14, 1.41 - o.arm) * .26, B, .0045, .006, V, .003, back=1)
    g, _, a = collar(c, w, .075, .020, (36, 324), rows=3, L=.020); P.add(L, rim_of(g, 99, .005)); beads(P, g, V, r=.003)
    # plates: left shoulder fans out like a wing, right carries three studded straps
    def orn(P_, M, i, wi, l, v, b): return [(V, relief(M, flames(), 0, v + .085 * k, 180, .085 * k, n=7, base=b))] if i == 0 else [(V, relief(M, waves(4, 1.), -.058 * k, v + .014 * k, 0, .026 * k, n=7, base=b))]
    pauldron(c, P, u, 4, .25, .050, .100, -.42, .022, .016, 'Metal.steel', G, orn, .012, .020, mir=False, off=.014)
    for i in range(4):
        a0 = J['shoulder'] + A(-.03 + .012 * i, .02 + .022 * i, .075 - .008 * i) * k; tt = np.linspace(0, 1, 7)[:, None]; h_ = (.20 - .026 * i) * k; Q = a0 + (A(.55 + .14 * i, .35 + .10 * i, 1. - .16 * i) * tt + A(.18, .02, -.08) * tt ** 2) * h_ * .8; P.plates([('Metal.steel' if i % 2 else G, blade(Q, A(1, -.6, -.6), .034 * k, .006))], u, {'upper_arm_L': .35, 'shoulder_L': .65}, crease=25)
    Q_ = Piece(c); [wrapstrap(Q_, c, u, t_, .020 * k, B, V, .5, mir=False, studs=9) for t_ in (.45, .58, .71)]; [P.add(m, mirror(q_), cr, w_) for m, q_, cr, w_, _d in Q_.I]
    for s, zz in ((1, .02), (-1, -.03)): M = fmap(c, tw, z['chest'] + .06 * k + zz * k, s * 38, (.08, .08), .008, 1.5); pl = plate(M, shape((0, -.045 * k), (.030 * k, -.015 * k), (.028 * k, .030 * k), (-.028 * k, .036 * k), (-.030 * k, -.015 * k)), 'Metal.steel', G, .005, .002, .004, .018, .005); pl.append(('Glow.gem', place(gem(.014 * k, .020 * k, .006), *[x[0] for x in M(A([[0, .004]]), .005)]))); P.plates(pl, tw)
    # girdle, diagonal straps, side drape
    s = skirt(c, t0, belt, lambda a: z['hip'] - (.10 + .42 * ss(-20, 140, a) * ss(200, 150, a)) * k, (-60, 200), .16, .010, .034, 1.3, clear=.034, steps=130, waves=(17, .010 * k)); P.add(W2, rim_of(s, 0, .005), 75, dirt=.2); P.add(W2, lining(s, .005), 75); beads(P, s, G, sel=lambda p: p[:, 2] < belt - .05, r=.004, step=.04)
    tt = Under(join([noarm(q0), s])); b = loop(tt, c, belt, .064 * k, .005, .010); P.add(B, b.bind(b.body())); key = meander(b.L * .985, .030 * k, 26); P.add(G, b.bind(band(b.map, key - A(0, .015 * k), .0044, .0018, base=-.0012)), 40)
    b2 = loop(Under(join([noarm(q0), s, b.bind(b.body())])), c, belt - .050 * k, .028 * k, .0045, .008, tilt=.07 * k); straps_with_buckle(P, b2, .40, L, V); p, n, T = b2.at(.62); [P.add(G, b2.bind(chain(tt.push(curve([b2.at(x0)[0], lerp(b2.at(x0)[0], b2.at(x1)[0], .5) - A(0, 0, d * k), b2.at(x1)[0]], 9), .010)[0], .014 * k, .0018, n)), 50) for x0, x1, d in ((.55, .72, .07), (.58, .70, .12))]
    x = Strap(tt, [A(.05 * k, -.2, z['chest'] - .02 * k), A(-.03 * k, -.2, z['chest'] - .10 * k), A(-.11 * k, -.14, belt + .02 * k)], .024 * k, .004, .004, tight=8); straps_with_buckle(P, x, .45, B, V, hole=3); return P
def o_y(q, c): return q.p[:, 1] < 9
@wear('hype', 'legs')
def _(c):
    P, q = simple_trousers(c, 'Primary.leather', side='Trim.silver', off=.009, knee=B); k = c.k; J = c.J; u = Under(q); o = c.co(q)
    for i, t in enumerate((.26, .42, .58)): wrapstrap(P, c, u, t, .024 * k, B, V, .30, limb='leg', mir=False, slope=.008, studs=0)
    Q = Piece(c); M = legcyl(c, u, .20, .80, (-120, 120), .010, ref=(.9, -.8, 0)); pl = plate(M, shape((-.06 * k, 0), (0, -.02 * k, 1), (.06 * k, 0), (.055 * k, .12 * k), (0, .17 * k), (-.055 * k, .12 * k)), 'Metal.steel', G, .006, .0024, .004, .026, .006); pl.append((V, relief(M, flames() + [(tr(p, flip=True), w) for p, w in flames()[1:]], 0, .13 * k, 180, .11 * k, n=7, base=pl.h))); Q.plates(pl, u); wrapstrap(Q, c, u, .30, .022 * k, B, V, .8, limb='leg', mir=False); wrapstrap(Q, c, u, .50, .022 * k, B, V, .8, limb='leg', mir=False); [P.add(m, mirror(q_), cr, w_) for m, q_, cr, w_, _d in Q.I]; return P
@wear('hype', 'hands')
def _(c):
    P, q, u = simple_gloves(c, 'Primary.leather', 1.74, .40, .003, .007, knuckle='Metal.steel'); k = c.k; M = armcyl(c, u, 1.30, 1.98, (-178, 178), .010)
    for i, t in enumerate((1.80, 1.86, 1.92)): wrapstrap(P, c, u, t, .010 * k, G if i != 1 else 'Metal.steel', bk=False, th=.0045, lift=.003 + .002 * (i % 2))
    return P
@wear('hype', 'feet')
def _(c):
    P, q, u = simple_boots(c, 'Primary.leather', 'Fixed.leather', 1.62, (1.80,), B, V, .05, B, 'Metal.steel', V, heel=.030, point=.32, folds=.003); k = c.k; J = c.J
    for i, t in enumerate((1.70, 1.735, 1.77)): wrapstrap(P, c, u, t, .009 * k, G if i != 1 else 'Metal.steel', bk=False, limb='leg', th=.005, lift=.005 + .003 * (i == 1), slope=.004 * (i - 1))
    p0 = J['ankle'] + A(.052, .012, .050) * k      # small steel wings at the heel
    for i in range(3): tt = np.linspace(0, 1, 6)[:, None]; Q = p0 + (A(.14 + .1 * i, .95, .9 - .42 * i) * tt + A(0, .1, .25) * tt ** 2) * (.085 - .014 * i) * k; P.plates([(G if i == 1 else 'Metal.steel', blade(Q, A(0, -.7, .7), .024 * k, .004))], u, {'foot_L': .3, 'lower_leg_L': .7}, mir=True, crease=25)
    return P
@wear('hype', 'head')
def _(c):
    P = Piece(c); k = c.k; h = c.u('head'); ez = c.J['eye'][2]; R_, D_, th = headring(c, ez + .066 * k, .009, 40, tilt=.012); st = Strap(h, R_, .012 * k, .003, .009, True, tight=2, smooth=False); P.add(G, onhead(st.body(ridge=False))); n = 7
    for s in (1, -1):
        for i in range(n): x = .5 + s * (.055 + i * .046); f = ornplate([(0, 1.3), (.30, .55), (.34, 0), (.14, -.5), (-.14, -.5), (-.34, 0), (-.30, .55)], (.021 - .0008 * i) * k, .22); p, nn, T = st.at(x); P.add(G if i % 2 else V, onhead(place(f, p + nn * .003 + A(0, 0, .008 * k), nn + A(0, 0, .15), unit(A(0, 0, 1) + T * (.9 * s if T @ A(s, 0, 0) > 0 else -.9 * s)))), 25)
    p, nn, T = st.at(.5); P.add('Glow.gem', onhead(place(gem(.016 * k, .022 * k, .007 * k), p + nn * .003, nn)), 25, 0); P.add(G, onhead(place(ornplate([(0, 1.5), (.7, .7), (.8, -.6), (0, -1.6), (-.8, -.6), (-.7, .7)], .015 * k, .1), p + nn * .001, nn)), 25)
    return P
