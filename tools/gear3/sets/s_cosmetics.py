"""Clothes for the town: yukata (festival robe), techwear (black field gear), royal (court coat), cafe (waistcoat), swim (beach)."""
from ..kit import *
from .s_shadow import bell
from . import wear, meta
B, BZ, V, G, D, S_ = 'Fixed.hide', 'Metal.bronze', 'Trim.silver', 'Metal.gold', 'Metal.dark', 'Metal.steel'
def sandals(P, c, mat, th=.022, straps='Secondary.cord', block=False):
    """bare foot on a sole with a thong"""
    k = c.k; J = c.J; bare_feet(P, c); _, s = boots(c, 1.2, off=.004, toe=.004, heel=.0, point=.10); s = s.copy(); s.p[:, 2] *= .55; b = c.u('foot').bind(s, it=1); pair(P, mat, b, dirt=.5); u = c.u('foot'); t = (J['F'] and J['toe']) + A(-.020 * k, -.0, .0); top = lambda x, y: A(x, y, .3)
    for s_ in (-1, 1): pts = [A(J['ball'][0] - .022 * k, J['toe'][1] + .010, .012), A(J['ball'][0] - .012 * k + s_ * .012 * k, J['ball'][1] + .006, .075 * k), A(J['ankle'][0] + s_ * .038 * k, J['ankle'][1] - .055 * k, .020)]; Q = curve(pts, 7); Q = u.push(Q, .004)[0]; q = u.bind(rope(Q, .0048 * k, 6)); pair(P, straps, q, crease=60)
# ================================================================ yukata
meta('yukata', '1c2740', '6e2430', keep=True)
def prints(P, u, spots, k, mats=('Fixed.linen', 'Secondary.silk'), seed=1):
    """woven medallions: waves, fans and leaves, almost flat on the cloth"""
    r = np.random.default_rng(seed)
    for i, (p, n) in enumerate(spots):
        s = k * r.uniform(.050, .075); M = Flat(u, p, n, (0, 0, 1), (.09, .09), .0008, 1.); a = r.uniform(-25, 25); m = i % 3
        if m == 0: mo = [([(np.sin(t) * .15, np.cos(t) * .15), (np.sin(t + .12) * .55, np.cos(t + .12) * .55), (np.sin(t) * .95, np.cos(t) * .95)], .20) for t in np.arange(9) / 9 * 2 * np.pi]
        elif m == 1: mo = [([(np.cos(t) * q, np.sin(t) * q - .3) for t in np.linspace(.25, np.pi - .25, 5)], .09) for q in (.35, .6, .85, 1.1)]
        else: mo = laurel(1.5, 5)
        P.add(mats[i % 2], u.bind(relief(M, mo, 0, 0 if m < 2 else -s * .7, a, s, h=.0009, n=6)), 60, 0)
def spots(q, n, sel, seed=0): r = np.random.default_rng(seed); f = q.faces(sel(q.p[q.f].mean(1))); p, m = scatter(f, n, r); return list(zip(p, m))
@wear('yukata', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist'] - .01 * k; K = 'Primary.cloth'; zv = z['chest'] + .035 * k; Vx = lambda zz: np.clip(.62 * (zz - zv), 0, .078 * k); fr = c.J['neck'][1]
    q = jacket(c, z['hip'] + .02 * k, .75, (.010, .55), lambda o: .010 + .008 * o.armw, belt=belt, L=.028, ease=lambda o: (1.03, 1.04), steps=110, extra=lambda o: np.where(o.y < fr, (o.ax - Vx(o.z)), .05)); P.add(K, rim_of(q, 1, .003), 70); u = Under(q); t = Under(join([noarm(q), c.reg['body']])); P.add('Skin', c.bare(lambda o: smin(neckline(c, o, -.09, .55), Vx(o.z) + .012 * k - o.ax + .2 * (o.y > fr) * (o.z > z['neck'] - .05), o.z - zv + .02))); P.add('Skin', c.bare(lambda o: smin(o.arm - .8, 2. - o.arm) * .2)); sl = bell(P, c, u, .55, 1.62, .150, K, 'Secondary.silk', None, .10, .018, 22, .04); us = Under(sl)
    for i, (m, w, e, lo_) in enumerate((('Fixed.linen', .036, -.007, .0), ('Secondary.silk', .042, .010, .15))):
        for s in (-1, 1): zz = [z['neck'] - .030 * k, z['neck'] - .075 * k, z['neck'] - .115 * k, zv + .02 * k]; pts = [A(s * .022 * k, fr + .085 * k, z['neck'] + .004 * k), A(s * (.066 + e) * k, fr + .035 * k, z['neck'] - .010 * k)] + [A(s * (Vx(z_) + e * k), -.16 if z_ < z['neck'] - .05 * k else -.09, z_) for z_ in zz] + ([A(-s * .040 * k, -.18, zv - .07 * k), A(-s * .085 * k, -.17, belt + .07 * k)] if i else [A(-s * .012 * k, -.18, zv - .02 * k)]); st = Strap(t, pts, w * k, .0035, .003 + .0035 * i + (.002 if s > 0 else 0), tight=4, step=.030); P.add(m, st.bind(st.body(ridge=False)), 60)
    s = skirt(c, t, belt - .01 * k, .10 * k, (-14, 354), .045, .008, .046, 1.12, clear=.030, steps=150, waves=(7, .006 * k), side=.93); P.add(K, rim_of(s, 0, .006), 70, dirt=.2); P.add('Secondary.silk', lining(s, .006), 70); sk = Under(s)
    prints(P, sk, spots(s, 26, lambda p: (p[:, 2] < .62 * k) & (p[:, 2] > .17 * k), 3), k); L_ = Piece(c); prints(L_, us, spots(sl, 7, lambda p: p[:, 2] < J['elbow'][2] - .04, 5), k); [(P.add(m, q_, cr, 0), P.add(m, mirror(q_), cr, 0)) for m, q_, cr, *_ in L_.I]; prints(P, t, spots(q, 9, lambda p: (p[:, 1] > c.ym + .02) & (p[:, 2] > z['chest']) & (np.abs(p[:, 0]) < .12), 6), k)
    for p, n, cl in lines(s, s.p[:, 2] - .145 * k): p, n = resample(p, .02, cl, n); Mh = Strip(p, n, cl, .0006); w = .052 * k; P.add('Fixed.linen', sk.bind(join([stroke(Mh, tr(q_, 0, -.02 * k), wd * 1.0, .0010, n=6) for q_, wd in waves(int(Mh.L / w), w)])), 60, 0)
    hi = belt + (.075 if not c.f else .095) * k; lo = belt - .055 * k; so, uo = sash(P, c, q, lo, hi, 'Secondary.silk', .014, .0018); cd = loop(uo, c, (hi + lo) / 2, .012 * k, .006, .001); P.add('Fixed.cord', cd.bind(rope_(cd, .0055 * k)), 70); P.add(G, cd.bind(cd.put(medal(.017 * k), .5)), 25)
    b = A(0, .0, (hi + lo) / 2); T, _, _ = uo.t.rays(A(0, .5, b[2]), A(0, -1, 0), .6); p = A(0, .5 - T[0], b[2])      # the bow behind
    for s_ in (1, -1):
        for v, (dx, dz, w) in enumerate(((.135, .055, .085), (.11, -.10, .075))): Q = curve([p + A(0, .012, 0), p + A(s_ * dx * .5, .055, dz * .7) * k, p + A(s_ * dx, .040, dz) * k] + ([p + A(s_ * dx * .55, .022, dz * .45) * k, p + A(0, .016, 0)] if v == 0 else []), 6); w_ = sweep(Q, np.tile(A(0, .35, 1) if v == 0 else A(s_ * .2, 1, .3), (len(Q), 1)), A((-.5, 0), (0, .06), (.5, 0)) * w * k); P.add('Secondary.silk', uo.bind(rim_of(w_, 99, .004), p), 70)
    P.add('Secondary.silk', uo.bind(place(box(.045 * k, .055 * k, .035 * k, .012), p, (0, 1, 0)), p), 60); return P
def rope_(st, r): n = 6; a = np.arange(n) / n * 2 * np.pi; return _tube(sweep(st.P + st.N * r * .8, st.N, np.stack([np.cos(a), np.sin(a)], 1) * r, True, ring=True), st.P)
@wear('yukata', 'legs')
def _(c): P = Piece(c); z = Zs(c); q = trousers(c, z['waist'], .45, .005, L=.034, steps=70); P.add('Primary.cloth', rim_of(q, 1, .003), 70); bare_legs(P, c, .35, 2.0); return P
@wear('yukata', 'hands')
def _(c):
    P = Piece(c); bare_hands(P, c); u = c.under; k = c.k; [wrapstrap(P, c, u, t, w * k, m, bk=False, th=.005, lift=.002, mir=mi) for t, w, m, mi in ((1.90, .010, 'Secondary.cord', True), (1.84, .008, G, False), (1.95, .007, 'Primary.cord', False))]; return P
@wear('yukata', 'feet')
def _(c): P = Piece(c); sandals(P, c, 'Fixed.wood'); return P
# ================================================================ techwear
meta('techwear', '15161a', '26292e', keep=True, glow='c8502a')
@wear('techwear', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist'] - .01 * k; C, S = 'Primary.cloth', 'Secondary.hide'; q = jacket(c, z['hip'] - .03 * k, 1.98, off=lambda o: .017 + .012 * o.armw + .010 * ss(belt, z['hip'], o.z) * (1 - o.armw), L=.026, kb=.05, ease=lambda o: (1.05 + .13 * o.armw, 1.06), stiff=1.86); o = c.co(q); q = seam(q, np.where(o.y < c.ym, o.x + .03 * k + .16 * (o.z - z['chest']), .5)); o = c.co(q); throat(P, c); P.add(C, rim_of(q, 2, .004), 60); u = Under(q); t = Under(noarm(q))
    panel(P, q, smin((.46 - o.at) * .24, o.z - z['sh'] + .045 * k + .25 * np.clip(o.ax - .05, 0, 1) * .3, neckline(c, o, .012, .6)), S, .005, .007, None, stitch=.012 * k); panel(P, q, smin(.20 - np.abs(o.arm - 1.02), (o.y - J['elbow'][1] + .015) * 6) * .4 - (o.armw < .5) * .1, S, .004, .006, S, .0022, .008); panel(P, q, smin(o.arm - 1.80, 1.97 - o.arm) * .26, S, .004, .006, None, back=1)
    g, _, a = collar(c, q, .125, .020, (-14, 334), rows=5, L=.018, belly=.006); P.add(C, rim_of(g, 99, .007), 60); cu = Under(g); beads(P, g, S, r=.0035); m = len(a); st = Strap(cu, g.p[3 * m:4 * m][1:-1:2], .024 * k, .004, .001, tight=3, smooth=False); straps_with_buckle(P, st, .90, S, S_, hole=0)
    # chest rig with two pouches, dangling straps
    for s in (1, -1): h = Strap(P_under(P, c), [A(s * .085 * k, -.17, z['chest'] + .0 * k), A(s * .10 * k, -.13, z['chest'] + .13 * k), A(s * .11 * k, -.02, z['sh'] + .07 * k), A(s * .10 * k, .10, z['chest'] + .14 * k), A(s * .05 * k, .14, z['chest'] - .02 * k)], .038 * k, .005, .003, tight=10); straps_with_buckle(P, h, .20, S, S_, hole=0)
    r = loop(P_under(P, c), c, z['chest'] - .035 * k, .046 * k, .005, .004); P.add(S, r.bind(r.body())); P.add(S_, r.bind(r.put(box(.045 * k, .036 * k, .012 * k, .004), .5)), 35); [P.add(m_, r.bind(r.put(b_, x, .018 * k, .002, -1))) for x in (.385, .615) for m_, b_ in zip((S, S, S_), pouch(.085 * k, .10 * k, .034 * k))]
    for x, l in ((.44, .17), (.56, .24), (.70, .30), (.28, .20)): p, n, T = r.at(x); Q = P_under(P, c).push(np.linspace(p - A(0, 0, .018 * k), p - A(0, 0, l * k), 9), .012)[0]; w = sweep(Q, np.tile(n, (9, 1)), A((-.5, 0), (-.4, .15), (.4, .15), (.5, 0)) * .016 * k); w = _out(w, Q, np.tile(n, (9, 1))); P.add(S, t.bind(rim_of(w, 99, .0025)), 50); P.add('Glow.gem' if l == .24 else S_, t.bind(place(box(.018 * k, .022 * k, .006 * k, .002), Q[-1] + n * .002, n), Q[-1]), 35, .3)
    M = armcyl(c, u, .30, .72, (-90, 90), .004, ref=(1, 0, .4)); P.plates(plate(M, shape((-.040 * k, .0), (.040 * k, .0), (.040 * k, .085 * k), (-.040 * k, .085 * k)), S, S, .004, .0014, .006, .03, .008) + [('Glow.gem', box_on(M, .0, .018 * k, .046 * k, .005 * k, .010))], u, rigid=False)
    b = loop(P_under(P, c), c, belt - .03 * k, .044 * k, .005, .006); P.add(S, b.bind(b.body())); P.add(S_, b.bind(b.put(box(.056 * k, .046 * k, .012 * k, .004), .5)), 35); [P.add(m_, b.bind(b.put(b_, x, .040 * k, .002, -1))) for x in (.28, .74) for m_, b_ in zip((S, S, S_), pouch(.10 * k, .12 * k, .045 * k))]; return P
def box_on(M, u, v, w, h, up=.004): p, n = (x[0] for x in M(A([[u, v]]), up)); e = unit(M(A([[u + .01, v]]))[0][0] - M(A([[u - .01, v]]))[0][0]); return place(box(w, h, .003, .001), p, n, np.cross(n, e))
@wear('techwear', 'legs')
def _(c):
    P, q = simple_trousers(c, 'Primary.cloth', off=lambda o: .013 + .024 * o.legw * ss(-.1, .4, o.leg) * ss(2.0, 1.5, o.leg), kb=.05, ease=lambda o: (1.06 + .10 * bump(o.leg, 1., .35) + .16 * ss(1.4, 1.85, o.leg), 1.08), knee='Secondary.hide', belt='Secondary.hide'); k = c.k; u = Under(q)
    M = legcyl(c, u, .30, .80, (-110, 110), .006, ref=(1, .1, 0)); P.plates(plate(M, shape((-.060 * k, 0), (.060 * k, 0), (.060 * k, .135 * k), (-.060 * k, .135 * k)), 'Primary.cloth', 'Secondary.hide', .005, .0014, .012, .03, .016) + plate(M, shape((-.063 * k, -.006 * k), (.063 * k, -.006 * k), (.063 * k, .038 * k), (0, .050 * k), (-.063 * k, .038 * k)), 'Secondary.hide', 'Secondary.hide', .004, .0014, .005, .03, .003, hf=lambda uv: .017 + 0 * uv[:, 0]), u, mir=True, rigid=False)
    for t, mi in ((.26, True), (.64, False), (1.24, True), (1.42, True)): wrapstrap(P, c, u, t, .022 * k, 'Secondary.hide', S_, .12, limb='leg', mir=mi)
    return P
@wear('techwear', 'hands')
def _(c): P, q, u = simple_gloves(c, 'Primary.hide', 1.80, .42, .003, .008, strap='Secondary.hide', knuckle=None, back=lambda M, k: plate(M, shape((-.028 * k, -.014 * k), (.028 * k, -.010 * k), (.030 * k, -.036 * k), (-.032 * k, -.038 * k)), 'Secondary.hide', 'Secondary.hide', .0, .0, .007, .014, .005)); return P
@wear('techwear', 'feet')
def _(c): P, q, u = simple_boots(c, 'Primary.hide', 'Fixed.leather', 1.52, (1.60, 1.72, 1.84), 'Secondary.hide', S_, .05, 'Secondary.hide', 'Secondary.hide', None, off=.016, heel=.030, point=.08, folds=.004, width=.010); return P
# ================================================================ royal
meta('royal', '161d31', '5c1a20', keep=True)
@wear('royal', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist']; K, S = 'Primary.wool', 'Secondary.silk'; q = jacket(c, z['hip'] + .03 * k, 1.99, off=lambda o: .012 + .008 * ss(belt, z['hip'], o.z) * (1 - o.armw), belt=belt, L=.027, stiff=1.6, ease=lambda o: (1.01 + .06 * o.armw * bump(o.arm, 1.05, .4), 1.02 + .03 * o.armw)); o = c.co(q); q = seam(q, o.arm - .11); o = c.co(q); q = seam(q, np.where(o.y > c.ym, o.ax - (.045 + .06 * ss(belt, z['sh'], o.z)) * k, .5)); o = c.co(q); u = Under(q); t = Under(noarm(q)); throat(P, c, 'Fixed.linen'); P.add(K, rim_of(q, 1, .004), 60)
    pn = panel(P, q, rmin((.074 + .062 * ss(belt, z['neck'] - .12 * k, o.z)) * k - np.abs(o.x), smin(o.z - belt, neckline(c, o, .015, .6)), .02) - .5 * (o.y > c.ym) - .5 * o.armw, S, .0045, .006, G, .0036, .010 * k); tp = Under(noarm(pn)); cf = panel(P, q, smin(o.arm - 1.52 - .14 * np.abs(np.sin(np.arctan2(o.y - J['wrist'][1], o.ax - J['wrist'][0]) * 1.)), 1.98 - o.arm) * .26, S, .006, .007, G, .0036, back=1)
    for i in range(5):
        zz = lerp(belt + .045 * k, z['neck'] - .125 * k, i / 4); w = (.050 + .058 * i / 4) * k
        for s in (1, -1): F = fmap(c, tp, zz, 0, (.17 * k, .06 * k), .0015, 1.2); P.plates([(G, join([stroke(F, [(s * .014 * k, 0), (s * w * .6, .006 * k), (s * w, -.004 * k), (s * (w + .004 * k), -.018 * k), (s * (w - .012 * k), -.018 * k)], .0062 * k, .003, n=9), stroke(F, [(s * .014 * k, -.004 * k), (s * w * .5, -.014 * k), (s * w * .75, -.026 * k)], .0050 * k, .0026, n=6)])), (G, place(button(.0085 * k, .004, 10), *[x[0] for x in F(A([[s * .012 * k, 0]]), .001)]))], tp, rigid=False)
    for a0, a1 in ((17, 186), (174, 343)):
        s = skirt(c, t, belt - .01 * k, lambda a: lerp(.52, .24, ss(20, 160, np.abs((a + 180) % 360 - 180))) * k, (a0, a1), .13, .005 + .006 * (a0 < 90), .044, 1.14, clear=.042, steps=150, waves=(7, .006 * k)); P.add(K, rim_of(s, 0, .006), 60, dirt=.3); P.add(S, lining(s, .006)); beads(P, s, G, sel=lambda p: p[:, 2] < belt - .04, r=.0045, step=.05); us = Under(s)
        for p, n, cl in lines(s, sel=lambda p: p[:, 2] < belt - .04):
            p, n = resample(p, .02, cl, n); T, N, S2 = frames(p, n, cl); ins = us.push(p + S2 * .022 * k, 0)[0]; ins2 = us.push(p - S2 * .022 * k, 0)[0]; ins = ins if np.linalg.norm(us.near(p + S2 * .022 * k)[0] - p - S2 * .022 * k, axis=1).mean() < np.linalg.norm(us.near(p - S2 * .022 * k)[0] - p + S2 * .022 * k, axis=1).mean() else ins2; Mh = Strip(ins, us.near(ins)[1], cl, .0004); w = .045 * k; P.add(G, us.bind(join([stroke(Mh, tr(q_, 0, -.014 * k), wd, .0016, n=6) for q_, wd in waves(int(Mh.L / w), w * .85)]) if False else band(Mh, meander(Mh.L * .97, .016 * k, int(Mh.L / (.040 * k))) + A(Mh.L * .015, -.008 * k), .0032, .0014)), 40)
    g, _, a = collar(c, q, .080, .010, (4, 356), rows=4, L=.017); P.add(S, rim_of(g, 99, .005)); cg = Under(g); beads(P, g, G, r=.0036)
    for s in (1, -1): p = g.p[2 * len(a) + (4 if s > 0 else len(a) - 5)]; n = cg.near(p[None])[1][0]; M = Flat(cg, p + n * .01, n, (0, 0, 1), (.05, .04), .0008, 1.); P.add(G, cg.bind(relief(M, laurel(1., 4), 0, -.022 * k, s * 40, .042 * k, n=5), p), 40)
    # epaulettes with bullion fringe
    M = armcyl(c, u, -.42, .30, (-100, 100), .012, ref=(.45, -.05, 1)); L_ = np.linalg.norm(J['elbow'] - J['shoulder']) * .60; o_ = shape((-.024 * k, .0), (0, -.012 * k, 1), (.024 * k, .0), (.026 * k, L_ * .55), (.056 * k, L_ * .75, 1), (.040 * k, L_ * 1.04, 1), (0, L_ * 1.10, 1), (-.040 * k, L_ * 1.04, 1), (-.056 * k, L_ * .75, 1), (-.026 * k, L_ * .55)); pl = plate(M, o_, S, G, .006, .003, .008, .02, .006); pl += [(G, place(medal(.022 * k), *[x[0] for x in M(A([[0, L_ * .84]]), .007)]))]; fr = []
    for x, y in o_[(o_[:, 1] > L_ * .70)]:
        for d in (0, .5): p, n = (v[0] for v in M(A([[x, y]]), .002)); dn = unit(A(.18, 0, -1)); fr.append(rope(np.stack([p, p + n * .012 + dn * .016 * k, p + n * .013 + dn * .055 * k]), .0042 * k, 5))
    pl.append((G, join(fr))); P.plates(pl, u, {'upper_arm_L': .35, 'shoulder_L': .65}, mir=True, crease=45)
    # order sash, medals, aiguillette
    x = Strap(P_under(P, c), [A(-.10 * k, .0, z['sh'] + .06 * k), A(-.09 * k, -.13, z['chest'] + .12 * k), A(0, -.2, z['chest'] - .02 * k), A(.11 * k, -.15, belt + .06 * k), A(.15 * k, .0, belt + .02 * k), A(.05 * k, .13, z['chest'] - .04 * k), A(-.07 * k, .11, z['chest'] + .13 * k)], .062 * k, .0035, .004, True, tight=12, step=.03); P.add('Fixed.linen', x.bind(x.body(ridge=False)), 60); y = Strap(Under(x.body(ridge=False)), x.P, .034 * k, .003, .002, True, tight=2, step=.03, smooth=False); y.u = x.u; P.add(S, y.bind(y.body(ridge=False)), 60)
    tm = P_under(P, c)
    for i, (dx, dz) in enumerate(((.075, .0), (.108, .004), (.090, -.050))): p, n, _ = tm.near(A([[dx * k, -.3, z['chest'] + (.075 + dz) * k]])); T, h, _ = tm.t.rays(A([dx * k, -.5, z['chest'] + (.075 + dz) * k]), A(0, 1, 0)); p = A(dx * k, -.5 + T[0], z['chest'] + (.075 + dz) * k); n = tm.near(p[None])[1][0]; P.add(S if i % 2 else 'Fixed.linen', tm.bind(place(box(.018 * k, .026 * k, .003, .001), p, n), p)); P.add(G if i < 2 else V, tm.bind(place(medal((.013 if i < 2 else .017) * k) if i else star4(.017 * k), p - A(0, 0, .024 * k) + n * .003, n), p), 25)
    for d in (.10, .15): Q = curve([A(-.165 * k, -.06, z['sh'] + .01 * k), A(-.12 * k, -.22, z['chest'] + (.17 - d) * k), A(-.02 * k, -.22, z['chest'] + .115 * k)], 11); Q = tm.push(Q, .008)[0]; P.add(G, tm.bind(rope(Q, .0050 * k, 6)), 60)
    b = loop(P_under(P, c), c, belt - .002 * k, .050 * k, .005, .004); P.add(B, b.bind(b.body())); P.add(G, b.bind(b.put(medal(.034 * k), .5)), 25); P.add(G, b.bind(band(b.map, meander(b.L * .985, .024 * k, 28) - A(0, .012 * k), .0038, .0016, base=-.0012)), 40); return P
@wear('royal', 'legs')
def _(c): P, q = simple_trousers(c, 'Fixed.linen', side=G, off=.0085, ease=lambda o: (1.01 + .05 * bump(o.leg, 1., .2) + .05 * ss(1.5, 1.95, o.leg), 1.03), belt=B); return P
@wear('royal', 'hands')
def _(c): P, q, u = simple_gloves(c, 'Fixed.linen', 1.84, 1., .0028, .006); beads(P, q, G, sel=lambda p: p[:, 2] > c.J['wrist'][2], r=.0026); P.plates([(G, place(join([ringm(.0110 * c.k, .0022 * c.k, 10), place(gem(.012 * c.k, .015 * c.k, .006 * c.k), (0, .0115 * c.k, 0), (0, 1, 0))]), lerp(c.J['F'][4][0], c.J['F'][4][1], .45), c.J['F'][4][1] - c.J['F'][4][0], -body.handframe(c.J)[2]))], u, {'ring_L': 1.}); return P
@wear('royal', 'feet')
def _(c): P, q, u = simple_boots(c, 'Fixed.hide', 'Fixed.leather', 1.06, (1.84,), 'Fixed.hide', G, .13, 'Secondary.leather', None, G, heel=.032, point=.40, folds=.002, ease=.006); return P
@wear('royal', 'head')
def _(c):
    """a slim open crown over velvet"""
    P = Piece(c); k = c.k; h = c.u('head'); ez = c.J['eye'][2]; R_, _, th = headring(c, ez + .070 * k, .010, 40, tilt=-.004); st = Strap(h, R_, .024 * k, .004, .010, True, tight=2, smooth=False); P.add(G, onhead(st.body())); P.add(G, onhead(band(st.map, meander(st.L * .985, .012 * k, 24) - A(0, .006 * k), .0022, .0012, base=-.0012)), 40)
    for i in range(12):
        x = (i + .5) / 12 + .5 / 12; big = i % 2 == 0; p, n, T = st.at(x % 1); P.add(G, onhead(place(ornplate([(0, 2.4), (.22, 1.2), (.55, .9), (.30, .5), (.42, -.4), (-.42, -.4), (-.30, .5), (-.55, .9), (-.22, 1.2)] if big else [(0, 1.5), (.28, .5), (.34, -.4), (-.34, -.4), (-.28, .5)], .021 * k, .14), p + A(0, 0, .017 * k) + n * .001, n + A(0, 0, -.1))), 25)
        if big: P.add('Secondary.gem', onhead(place(gem(.008 * k, .011 * k, .004 * k), p + n * .003, n)), 25, 0)
    q = headloft(c, [ez + .066 * k, ez + .080 * k, ez + .098 * k], [.007, .010, .010], 28, capz=c.H + .022 * k); P.add('Secondary.suede', onhead(wrinkle(q, .003 * k, c, 30, 10)), 80); return P
# ================================================================ cafe
meta('cafe', '2a2320', '4a1f22', keep=True)
@wear('cafe', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist'] - .01 * k; q = jacket(c, z['hip'] + .03 * k, 1.12, (.010, .62), lambda o: .0085 + .003 * o.armw, belt=belt, L=.024, kb=.045, ease=lambda o: (1.03 + .06 * o.armw, 1.04), stiff=1.0); P.add('Fixed.linen', rim_of(q, 2, .003), 70); bare_chest(P, c, z['sh'] - .02); P.add('Skin', c.bare(lambda o: smin(o.arm - .95, 2. - o.arm) * .2)); o = c.co(q)
    rl = panel(P, q, smin(o.arm - .86, 1.10 - o.arm) * .26, 'Fixed.linen', .006, .009, None, back=1, puff=.004); u = Under(join([q, rl]))      # rolled sleeves
    vf = lambda o: smin((.035 - o.arm) * .24 + .0, neckline(c, o, .020, .6), o.z - belt + .015 * k + .035 * k * ss(.06, .0, np.abs(o.ax - .045 * k)) * (o.y < c.ym) * 0, np.where(o.y < c.ym, .30 * (z['chest'] + .055 * k - o.z) * 0 + smax(o.ax - .012 * k - .42 * np.clip(o.z - z['chest'] - .0 * k, 0, 1), -.001 + 0 * o.x + (z['chest'] + .0 * k - o.z) * 1.), .1), .155 * k - o.ax + 2. * np.clip(z['sh'] - .06 * k - o.z, 0, 1)); vs = panel(P, q, vf(o), 'Primary.wool', .006, .007, 'Secondary.silk', .0026, .009 * k); t = P_under(P, c)
    for i in range(5): zz = lerp(belt + .02 * k, z['chest'] - .015 * k, i / 4); T, h, _ = t.t.rays(A([.010 * k, -.5, zz]), A(0, 1, 0)); p = A(.010 * k, -.5 + T[0], zz); n = t.near(p[None])[1][0]; P.add('Metal.brass', t.bind(place(button(.0072 * k, .0035, 9), p, n), p), 30)
    for s, zz in ((1, z['chest'] + .02 * k), (1, belt + .045 * k), (-1, belt + .045 * k)): M = fmap(c, t, zz, s * 40, (.06, .05), .002, 1.); P.plates([('Primary.wool', x) for _, x in plate(M, shape((-.030 * k, -.006 * k), (.030 * k, -.002 * k), (.030 * k, .008 * k), (-.030 * k, .004 * k)), 'Primary.wool', 'Primary.wool', .0, .0, .003, .02, .001)], t, rigid=False)
    tt = P_under(P, c); w0 = z['chest'] + .02 * k      # watch chain
    e = [tt.near(A([[.012 * k, -.3, belt + .075 * k]]))[0][0], tt.near(A([[.105 * k, -.25, belt + .055 * k]]))[0][0]]; Q = curve([e[0], lerp(*e, .5) - A(0, .02, .045 * k), e[1]], 8); P.add('Metal.brass', tt.bind(chain(tt.push(Q, .007)[0], .010 * k, .0013, (0, -1, 0))), 50)
    g, _, a = collar(c, q, .040, .012, (6, 354), rows=3, L=.017, off=-.002); P.add('Fixed.linen', rim_of(g, 99, .004), 60)      # shirt collar folded down over a cravat
    for s in (1, -1): b_ = c.J['neck'] + A(0, 0, .010 * k); pts = [g.p[3 * len(a) + (0 if s > 0 else len(a) - 1)], g.p[3 * len(a) + (5 if s > 0 else len(a) - 6)]]; f = np.array([[pts[0], lerp(*pts, .5), pts[1]], [pts[0] + A(s * .010, -.010, -.022) * k, lerp(*pts, .5) + A(s * .010, -.012, -.024) * k, pts[1] + A(s * .012, -.006, -.022) * k], [pts[0] + A(s * .032, -.012, -.052) * k, lerp(*pts, .5) + A(s * .022, -.012, -.040) * k, pts[1] + A(s * .014, -.006, -.030) * k]]); q_ = _flipto(grid(f), A(0, -1, .3)); P.add('Fixed.linen', Under(g).bind(rim_of(q_, 99, .003)), 60)
    n0 = tt.near(A([[0, -.3, z['neck'] - .052 * k]])); p, n = n0[0][0], n0[1][0]; kn = lathe([(.0, -.004), (.012, .0), (.017, .008), (.013, .016), (0, .018)], 10); P.add('Secondary.silk', tt.bind(place(kn, p + A(0, 0, .018 * k), n, s=k), p), 60)
    for s in (1, -1): Q = curve([p + A(0, 0, .015 * k) + n * .008, p + A(s * .010, 0, -.02) * k + n * .012, p + A(s * .020, 0, -.075) * k + n * .007], 5); Q = tt.push(Q, .007)[0]; w_ = sweep(Q, np.tile(n + A(s * .3, 0, 0), (len(Q), 1)), A((-.5, 0), (-.1, .18), (.5, 0)) * .038 * k); w_ = _out(w_, Q, np.tile(n, (len(Q), 1))); P.add('Secondary.silk', tt.bind(rim_of(w_, 99, .003), p), 60)
    for s in (1, -1):
        Q_ = Piece(c); wrapstrap(Q_, c, Under(q), .74, .012 * k, B, 'Metal.brass', .5, mir=False, bk=False); [P.add(m, q_ if s > 0 else mirror(q_), cr, w_) for m, q_, cr, w_, _d in Q_.I]
    return P
@wear('cafe', 'legs')
def _(c):
    P, q = simple_trousers(c, 'Primary.wool', off=.0095, ease=lambda o: (1.02 + .06 * bump(o.leg, 1., .25) + .10 * ss(1.5, 1.95, o.leg), 1.04)); k = c.k; z = Zs(c); t = Under(noarm(q)); s = skirt(c, t, z['waist'] - .01 * k, .60 * k, (-84, 84), .06, .010, .042, 1.10, clear=.022, steps=120, waves=(5, .005 * k)); P.add('Secondary.linen', rim_of(s, 0, .004), 70, dirt=.0); P.add('Secondary.linen', lining(s, .004), 70); us = Under(join([noarm(q), s])); b = loop(us, c, z['waist'] - .012 * k, .034 * k, .003, .002); P.add('Secondary.linen', b.bind(b.body(ridge=False)), 60); M = Flat(Under(s), A(.05 * k, -.3, .76 * k), (0, -1, 0), (0, 0, 1), (.12, .12), .002, 1.2); P.plates([('Secondary.linen', x) for _, x in plate(M, shape((-.06 * k, -.055 * k), (.06 * k, -.055 * k), (.06 * k, .045 * k), (-.06 * k, .045 * k)), 'Secondary.linen', 'Secondary.linen', .005, .0014, .003, .03, .002)], Under(s), rigid=False); return P
@wear('cafe', 'hands')
def _(c): P = Piece(c); bare_hands(P, c); k = c.k; wrapstrap(P, c, c.under, 1.92, .018 * k, B, 'Metal.brass', .52, mir=False); p, n, _ = c.under.near((c.J['wrist'] + (c.J['elbow'] - c.J['wrist']) * .08 - body.handframe(c.J)[2] * .05)[None]); P.plates([('Metal.brass', place(button(.0165 * k, .006, 16), p[0] + n[0] * .003, n[0])), ('Fixed.linen', place(lathe([(.0135, .0036), (0, .0040)], 14), p[0] + n[0] * .003, n[0], s=k))], c.under, {'lower_arm_L': 1.}); return P
@wear('cafe', 'feet')
def _(c): P, q, u = simple_boots(c, 'Fixed.leather', 'Fixed.hide', 1.86, (), B, 'Metal.brass', .0, None, 'Primary.leather', None, off=.009, heel=.024, point=.34, folds=.001, toe=.010, ease=.002); return P
# ================================================================ swim
meta('swim', '2c4a54', 'b8ac94', keep=True)
@wear('swim', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; P.add('Skin', c.bare(lambda o: smin(2. - o.arm, smin(o.z - z['hip'] + .06 * k + 10 * o.armw, neckline(c, o, -.09, .7)) * 5) * .2))
    strp = []
    if c.f:      # a plain bandeau top with broad straps, worn under the shirt
        top = c.shell(lambda o: smin(o.z - z['chest'] + .075 * k, z['chest'] + .085 * k + .03 * k * bump(o.ax, .075 * k, .05 * k) * (o.y < c.ym) - .045 * k * (o.y > c.ym) * 0 - o.z, (.02 - o.arm) * .25, .3 - o.armw), .022, .0045, 10); top = thin(top, .6); P.add('Primary.cloth', rim_of(top, 1, .003), 70); tu = Under(top); beads(P, top, 'Primary.cloth', r=.0032)
        for s in (1, -1): st = Strap(Under(join([top, c.reg['torso']])), [A(s * .070 * k, -.18, z['chest'] + .095 * k), A(s * .085 * k, -.08, z['sh'] + .04 * k), A(s * .085 * k, .02, z['sh'] + .05 * k), A(s * .07 * k, .10, z['chest'] + .07 * k)], .024 * k, .003, .0015, tight=8); P.add('Primary.cloth', st.bind(st.body(ridge=False)), 60); strp.append(P.I[-1][1])
    else: top = None
    q = jacket(c, z['hip'] - .015 * k, .72, (.014, .60), lambda o: .011 + .006 * o.armw + .008 * ss(z['chest'], z['hip'], o.z), L=.028, kb=.04, ease=lambda o: (1.03, 1.05), stiff=.99, over=[c.skin.faces((LR(c.skin, 'hand', 'fingers', 'fingers2', 'ring', 'ring2', 'thumb', 'thumb2', 'foot', 'toe', 'upper_leg', 'lower_leg')[c.skin.f] < .5).all(1))] + strp + ([top] if top is not None else [])); w = cut(q, np.where((o := c.co(q)).y < c.ym, o.ax - (.060 + .020 * np.sin(o.z * 14)) * k - .10 * np.clip(o.z - z['chest'], 0, .12), .08)); P.add('Secondary.linen', rim_of(w, 99, .003), 75); beads(P, w, 'Secondary.linen', r=.003)
    g, _, a = collar(c, w, .042, .030, (40, 320), rows=3, L=.022, curl=-.0); P.add('Secondary.linen', rim_of(g, 99, .003), 75); u = Under(w); prints(P, u, spots(w, 9, lambda p: p[:, 2] < z['chest'] + .06, 4), k, ('Primary.cloth', 'Primary.cloth'), 2)
    cu = Under(join([c.reg['torso']] + ([top] if top is not None else []))); Q = curve([A(.055 * k, .01, z['neck'] - .02 * k), A(.05 * k, -.13, z['neck'] - .08 * k), A(0, -.18, z['neck'] - .125 * k), A(-.05 * k, -.13, z['neck'] - .08 * k), A(-.055 * k, .01, z['neck'] - .02 * k)], 7); Q = cu.push(Q, .003)[0]; P.add('Fixed.cord', cu.bind(rope(Q, .0022 * k, 5)), 60); m = Q[len(Q) // 2]; n = cu.near(m[None])[1][0]; P.add('Fixed.bone', cu.bind(place(blade(np.linspace(A(0, .010, .004), A(.004, -.034, .006), 6) * k, A(1, 0, 0), .014 * k, .005), m, n), m), 40); return P
@wear('swim', 'legs')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; P.add('Skin', c.bare(lambda o: smin((2.0 - o.leg) * .45, z['hip'] + .10 * k - o.z, .5 - o.armw)))
    if c.f:
        q = c.shell(lambda o: smin(z['hip'] + .055 * k - o.z, o.z - z['hip'] + .085 * k - .35 * o.ax, .3 - o.armw), .024, .0045, 8); q = thin(q, .7); P.add('Primary.cloth', rim_of(q, 1, .003), 70); t = Under(join([c.reg['legs'], c.reg['body'], q])); s = skirt(c, t, lambda a: z['hip'] + (.050 + .012 * np.cos(np.radians(a - 60))) * k, lambda a: (.40 + .34 * ss(40, -10, (a - 60 + 180) % 360 - 180) * ss(-120, -20, (a - 60 + 180) % 360 - 180)) * k, (64, 412), .07, .006, .040, 1.22, clear=.020, steps=150, waves=(9, .007 * k)); P.add('Secondary.silk', rim_of(s, 0, .004), 75); P.add('Secondary.silk', lining(s, .004), 75); us = Under(s); prints(P, us, spots(s, 16, lambda p: p[:, 2] < .74 * k, 8), k, ('Primary.cloth', 'Primary.cloth'), 5); tt = Under(join([t.q, s])); a = np.radians(60); D_ = A(np.sin(a), -np.cos(a), 0); T, _, _ = tt.t.rays(A(0, c.ym, z['hip'] + .045 * k) + D_ * .5, -D_, .5); p = A(0, c.ym, z['hip'] + .045 * k) + D_ * (.5 - T[0]); P.add('Secondary.silk', tt.bind(place(lathe([(0, -.004), (.017, .0), (.022, .009), (.015, .019), (0, .021)], 10), p, D_, s=k), p), 60)
        for d in (-.020, .022): sd = np.cross(A(0, 0, 1), D_); Q = curve([p + D_ * .012, p + sd * d * 1.4 * k + D_ * .020 - A(0, 0, .05 * k), p + sd * d * 2.0 * k + D_ * .016 - A(0, 0, .15 * k)], 5); Q = tt.push(Q, .012)[0]; w = sweep(Q, np.tile(D_, (len(Q), 1)), A((-.5, 0), (0, .15), (.5, 0)) * .040 * k); w = _out(w, Q, np.tile(D_, (len(Q), 1))); P.add('Secondary.silk', tt.bind(rim_of(w, 99, .003)), 60)
    else:
        q = trousers(c, z['hip'] + .060 * k, .66, lambda o: .010 + .024 * o.legw * ss(-.1, .5, o.leg), L=.026, kb=.05, ease=lambda o: (1.03, 1.08), steps=100); o = c.co(q); P.add('Primary.cloth', rim_of(q, 2, .003), 70); beads(P, q, 'Secondary.cord', r=.0032); panel(P, q, np.where((o.ax > J['hip'][0]) & (o.legw > .3) | (o.ax > J['hip'][0] * 1.3), .014 * k - np.abs(o.y - J['hip'][1] - .008), -.05), 'Secondary.linen', .002, .003, None); u = Under(noarm(q)); b = loop(u, c, z['hip'] + .045 * k, .026 * k, .003, .002); P.add('Primary.cloth', b.bind(b.body(ridge=False)), 60); p, n, T = b.at(.5)
        for d in (-.012, .012): Q = curve([p + n * .004, p + A(d * 1.2, 0, -.03) * k + n * .010, p + A(d * 1.8, 0, -.085) * k + n * .006], 5); P.add('Secondary.cord', u.bind(rope(u.push(Q, .006)[0], .0030 * k, 5)), 60)
    return P
@wear('swim', 'hands')
def _(c): P = Piece(c); bare_hands(P, c); k = c.k; [wrapstrap(P, c, c.under, t, w * k, m, bk=False, th=.004, lift=.0015, mir=False) for t, w, m in ((1.90, .009, 'Fixed.cord'), (1.94, .006, 'Primary.cord'), (1.86, .006, 'Secondary.cord'))]; return P
@wear('swim', 'feet')
def _(c): P = Piece(c); sandals(P, c, 'Fixed.leather', straps='Fixed.cord'); return P
