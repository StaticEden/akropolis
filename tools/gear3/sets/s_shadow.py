"""Shadow: a floor-length robe of black silk and wool, tall bent hat, wide layered sleeves, silver thread and far too much gold chain."""
from ..kit import *
from . import wear, meta
meta('shadow', '121117', '241a33', keep=False)
K, W2, V, O = 'Primary.silk', 'Secondary.wool', 'Trim.silver', 'Metal.gold'
def bell(P, c, u, t0, t1, flare, mat, lin, pipe=None, drop=.05, off=.012, n=20, L=.035):
    """wide hanging sleeve on both forearms, longer underneath"""
    J = c.J; k = c.k; P3 = lambda t: J['shoulder'] + (J['elbow'] - J['shoulder']) * t if t < 1 else J['elbow'] + (J['wrist'] - J['elbow']) * (t - 1); m = 8; R = []; ax2 = unit(J['wrist'] - J['elbow'])
    for i in range(m + 1):
        v = i / m; t = lerp(t0, t1, v); ce = P3(t); ax = unit(P3(t + .02) - P3(t - .02)); dn = A(0, 0, -1) - ax * -ax[2]; dn = unit(dn); sd = np.cross(ax, dn); a = np.arange(n) / n * 2 * np.pi; DD = np.cos(a)[:, None] * dn + np.sin(a)[:, None] * sd; T, h, _ = u.t.rays(ce + DD * .2, -DD, .2); r = np.where(h >= 0, .2 - T, .04) + off; r = r + flare * k * v ** 1.6 * (.35 + .65 * (.5 + .5 * np.cos(a)) ** 1.0) + .006 * k * np.sin(a * 5 + v) * v; R.append(ce + DD * r[:, None] + ax2 * (drop * k * v ** 2 * (.5 + .5 * np.cos(a)))[:, None] - A(0, 0, 1) * (drop * .6 * k * v ** 2 * (.5 + .5 * np.cos(a)) ** 2)[:, None])
    g = grid(np.array(R), True); g = _tube(g, np.array(R).mean(1)); b = c.u('arm').bind(g, np.repeat(np.array([P3(lerp(t0, min(t1, 1.92), i / m)) for i in range(m + 1)]), n + 1, 0), 3); [P.add(mat, x, 70) for x in (rim_of(b, 0, .003), mirror(rim_of(b, 0, .003)))]; [P.add(lin, x, 70) for x in (lining(b, .003), mirror(lining(b, .003)))]
    if pipe: beads(_Two(P), b, pipe, sel=lambda p: p[:, 2] < J['elbow'][2] - .06 * k, r=.0035)
    return b
@wear('shadow', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist']; q = jacket(c, z['hip'] + .03 * k, 1.45, off=lambda o: .012 + .008 * ss(belt, z['hip'], o.z) * (1 - o.armw), belt=belt, L=.030); o = c.co(q); throat(P, c); P.add(K, rim_of(q, 1, .003), 60); u = Under(q); t = Under(noarm(q))
    # inner sleeve, wool over-sleeve
    s1 = c.shell(lambda o: smin(o.arm - 1.2, 2.02 - o.arm) * .25, .030, .008, 6); P.add(W2, rim_of(s1, 1, .003)); bell(P, c, u, 1.02, 1.95, .115, K, W2, V, .10); bell(P, c, u, .66, 1.50, .060, W2, K, V, .05, .034)
    # stole: wide wool front edges, silver key pattern down both sides
    d = lambda o: rmin(.105 * k - np.abs(o.ax - .068 * k) - .055 * k, smin(o.z - belt - .0, neckline(c, o, .015, .6)), .01) - .4 * (o.y > c.ym) - .5 * o.armw; st = panel(P, q, d(o), W2, .005, .006, V, .0028)
    yk = lambda o: smin((.34 - o.at) * .24, o.z - z['sh'] - .005 * k + .10 * np.sin(o.ax * 22) * .3 * k, neckline(c, o, .01, .6)); ys = panel(P, q, yk(o), W2, .010, .010, V, .0032, .012 * k, back=1)
    # robe skirts, front edges overlap, silver hem
    hem = .045 * k
    for a0, a1, off in ((-5, 354, .010),):
        s = skirt(c, t, belt - .01 * k, hem, (a0, a1), .11, off, .046, 1.30, clear=.034, steps=150, side=.93, waves=(11, .013 * k)); P.add(K, rim_of(s, 0, .006), 70, dirt=.9); P.add(W2, lining(s, .006), 70, dirt=.6); beads(P, s, V, sel=lambda p: (p[:, 2] < belt - .06), r=.0042, step=.05); us = Under(s)
        for p, n, cl in lines(s, s.p[:, 2] - .115 * k):
            p, n = resample(p, .02, cl, n); p, n = us.push(p, .001); Mh = Strip(p, n); key = meander(Mh.L * .97, .040 * k, max(3, int(Mh.L / (.062 * k)))); P.add(V, us.bind(band(Mh, key + [Mh.L * .015, -.02 * k], .0042, .0016)), 40, 0.)
    g, _, a = collar(c, q, .125, .050, (22, 338), rows=5, belly=-.004, hf=lambda a: 1 + .28 * np.cos(np.radians(a - 180)), L=.02, curl=.012); P.add(W2, rim_of(g, 0, .005)); P.add(K, lining(g, .005)); beads(P, g, V, r=.0034)
    g2, _, a = collar(c, q, .070, .006, (4, 356), rows=3, L=.02, off=-.012); P.add(K, rim_of(g2, 99, .004)); P.add(O, Under(g2).bind(place(gem(.020 * k, .026 * k, .008), g2.p[2 * len(a)] + A(0, -.006, 0), (0, -1, .2))))
    # belt with hanging medallions, tabard
    tb = skirt(c, Under(join([noarm(q), s])), belt, .24 * k, (-19, 19), .16, .022, .045, 1.02, sim=False, clear=.060); P.add(W2, rim_of(tb, 0, .004), 60, dirt=.3); P.add(K, lining(tb, .004)); beads(P, tb, V, r=.0036, step=.05); ut = Under(tb)
    Mt = Flat(ut, A(0, -.25, .60 * k), (0, -1, .12), (0, 0, 1), (.10 * k, .34 * k), .001, 1.); P.plates([(V, join([relief(Mt, laurel(1., 6), 0, -.24 * k, 0, .20 * k, n=5, h=.002), relief(Mt, flames() + [(tr(p, flip=True), w) for p, w in flames()[1:]], 0, .03 * k, 0, .13 * k, n=7, h=.002), relief(Mt, waves(3, 1.), -.045 * k, -.29 * k, 0, .03 * k, n=7, h=.002)]))], ut, rigid=False)
    b = loop(Under(join([noarm(q), tb])), c, belt, .052 * k, .005, .008); P.add('Fixed.hide', b.bind(b.body())); P.add(O, b.bind(b.put(medal(.040 * k), .5)), 25); [P.add(O, b.bind(b.put(star4(.015 * k), x)), 25) for x in np.r_[np.linspace(.04, .43, 7), np.linspace(.57, .96, 7)]]
    # the chain: big gold links, double, with a coin the size of a saucer
    ut = P_under(P, c)
    for i, (dp, li, r) in enumerate(((.20, .034, .0046), (.29, .044, .0060))): Q = curve([A(s_ * x, y, zz) for s_, x, y, zz in ((1, .085 * k, .02, z['neck'] - .02 * k), (1, .105 * k, -.10, z['chest'] + .16 * k), (1, .06 * k, -.2, z['neck'] - dp * .78 * k), (1, 0, -.2, z['neck'] - dp * k), (-1, .06 * k, -.2, z['neck'] - dp * .78 * k), (-1, .105 * k, -.10, z['chest'] + .16 * k), (-1, .085 * k, .02, z['neck'] - .02 * k))], 10); Q = ut.push(ut.push(Q, .012)[0], .012)[0]; Q = smoothline(Q, 2); Q = ut.push(Q, .011)[0]; P.add(O, ut.bind(chain(Q, li * k, r * k, (0, -1, .2), True)), 60)
    m = Q[len(Q) // 2]; n = ut.near(m[None])[1][0]; P.add(O, ut.bind(place(join([medal(.044 * k)]), m - A(0, 0, .045 * k) + n * .006, n), m), 25); return P
@wear('shadow', 'legs')
def _(c): P, q = simple_trousers(c, 'Primary.wool', side='Trim.silver', belt='Fixed.hide'); return P
@wear('shadow', 'hands')
def _(c):
    P, q, u = simple_gloves(c, 'Primary.leather', 1.70, 1., .0028, .008); k = c.k; J = c.J; HD, HF, HN = body.handframe(J)
    for f, m in ((2, O), (3, V), (5, O)): a, b = J['F'][f][0], J['F'][f][1]; ce = lerp(a, b, .45); d = unit(b - a); r = ringm(.0110 * k, .0024 * k, 10); R_ = place(r, ce, d, -HN); g = place(gem(.012 * k, .014 * k, .006 * k), ce - HN * .0125 * k, -HN, d); bn = 'fingers_L' if f < 4 else 'ring_L'; P.plates([(m, R_), ('Glow.gem' if f == 3 else m, g)], u, {bn: 1}, mir=True)
    o = c.co(q); panel(P, q, (1.92 - o.arm) * .26, W2, .003, .005, V, .003); return P
@wear('shadow', 'feet')
def _(c):
    P, q, u = simple_boots(c, 'Primary.leather', 'Fixed.leather', 1.45, (1.66, 1.80), 'Fixed.hide', O, .10, W2, None, V, toe=.030, point=.62, heel=.030); return P
@wear('shadow', 'head')
def _(c):
    P = Piece(c); k = c.k; cr, b, un, R0, D = brimhat(c, .165, .022, .036, .33, (.05, .15), .008, wob=.016, front=.05, crush=.008); P.add('Primary.felt', cr, 70); P.add('Primary.felt', b, 70); P.add(W2, un, 70); h = Under(cr); beads(P, b, V, sel=lambda p: np.hypot(p[:, 0], p[:, 1] - c.hy) > .2 * k, r=.004, step=.04)
    st = Strap(h, R0 + A(0, 0, .024 * k), .040 * k, .004, .003, True, tight=3, smooth=False); P.add('Fixed.hide', onhead(st.body())); P.add(O, onhead(st.put(buckle(.050 * k, .052 * k, .0038), .5)), 40); [P.add(V, onhead(st.put(star4(.013 * k), x)), 25) for x in np.r_[np.linspace(.06, .40, 5), np.linspace(.60, .94, 5)]]
    Q = np.array([p + A(0, 0, .050 * k - .030 * k * np.cos(t * 1.0) * 0) for p, t in zip(R0, range(36))]); Q = h.push(Q, .006)[0]; P.add(O, onhead(chain(np.r_[Q, Q[:1]], .022 * k, .0026 * k, (0, 0, 1))), 60)
    for mm in P.I: mm[1] = onhead(mm[1])
    return P
