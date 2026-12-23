"""Blackguard: worn black plate over padded leather. One shoulder carries three claw blades, a slanted war belt hangs with keys and chain."""
from ..kit import *
from . import wear, meta
meta('blackguard', '15161a', '3b1219', keep=True)
D, V, L, B, S = 'Metal.dark', 'Trim.silver', 'Primary.leather', 'Fixed.hide', 'Secondary.suede'
def crest(M, x, y, s, a=0., k=1., h=.0026, b=0.): return relief(M, flames() + [(tr(p, flip=True), w) for p, w in flames()[1:]], x, y, a, s, h=h, k=k, n=7, base=b)
@wear('blackguard', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); belt = z['waist'] - .03 * k; hem = z['hip'] - .01 * k
    q = jacket(c, hem, 2.02, off=lambda o: .012 + .010 * ss(belt, hem, o.z) * (1 - o.armw), belt=belt, L=.027, stiff=1.6); o = c.co(q); tr_ = noarm(q); body_ = Under(tr_)
    # quilted leather bodice with ribbed panels
    for x in (.035, .075, .115): q = seam(q, np.where((o := c.co(q)).z < z['sh'] - .02 * k, np.abs(o.x + .012 * k) - x * k, .5) + .5 * o.armw, .004, .0028)
    throat(P, c); P.add(L, rim_of(q, 1, .004)); base = Under(q); body_ = Under(noarm(q))
    # breastplate in two lapped halves with a raised crest
    M = fmap(c, body_, z['chest'] + .03 * k, 0, (.24 * k, .22 * k), .012, 2.4, extra=lambda u, v: .012 * k * np.exp(-(u / .03) ** 2) * ss(-.14, .05, v)); w = .150 * k if not c.f else .128 * k; tp = .105 * k
    w = (.158 if not c.f else .136) * k; tp = .125 * k; half = shape((.004, tp - .030 * k), (.050 * k, tp - .012 * k), (.088 * k, tp + .012 * k), (w * .80, tp - .01 * k), (w * .84, .055 * k, 1), (w * 1.0, .010 * k, 1), (w, -.05 * k), (w * .97, -.115 * k), (.075 * k, -.118 * k), (.030 * k, -.145 * k), (.004, -.185 * k)); lo = tr(half, 0, -.004)
    for fl in (1, -1):
        out = lo if fl > 0 else flipx(lo); pl = plate(M, out, D, V, .0075, .003, .005, .026, .006); pl.append((V, relief(M, flames(), fl * .060 * k, -.085 * k, fl * -20, .120 * k, fl < 0, .003, 8, .0055))); P.plates(pl, body_)
    M2 = fmap(c, body_, z['chest'] + .03 * k, 0, (.24 * k, .22 * k), .019, 2.4, extra=lambda u, v: .012 * k * np.exp(-(u / .03) ** 2) * ss(-.14, .05, v)); P.plates(plate(M2, shape((0, -.165 * k), (.016 * k, -.07 * k), (.022 * k, .035 * k, 1), (0, .062 * k), (-.022 * k, .035 * k, 1), (-.016 * k, -.07 * k)), D, V, .005, .003, .008, .02, .004), body_)
    # shoulders: lames both sides, three blades on the left
    def orn(P_, M, i, wi, l, v, b): return [(V, join([crest(M, 0, v + .078 * k, .095 * k, 180, b=b), crest(M, -.082 * k, v + .080 * k, .060 * k, 195, b=b)]))] if i == 0 else [(V, join([M_stud(M, u, v + l * .55, .0045, .004) for u in np.linspace(-.42, .42, 5) * wi]))]
    pauldron(c, P, base, 4, .29, .058, .118, orn=orn, puff=.012, flare=.016, at=-.40, off=.016)
    J = c.J
    for i in range(3):
        a = J['shoulder'] + A(-.030 + .030 * i, .015 - .012 * i, .070 + .000 * i) * k; t = np.linspace(0, 1, 9)[:, None]; h = (.17 - .025 * i) * k; Q = a + A(.35, .10, 1.) * h * t + A(.10, .02, -.0) * h * (np.sin(t * 2.2) - .4 * t) * 1.2; Bl = blade(Q, A(1, -.9, -.2), .030 * k * (1 - .10 * i), .007); P.plates([(V if i == 1 else 'Metal.steel', Bl)], base, {'upper_arm_L': .35, 'shoulder_L': .65}, crease=25, wear=.9)
    # elbows, forearms
    for a0, a1, ww, off, pf in ((.80, 1.22, .150, .012, .010), (1.24, 1.86, .185, .010, .004)):
        M = armcyl(c, base, a0, a1, (-125, 125), off, lambda U, V_: .008 * ss(.05, 0, V_), ref=(1, .55, .55) if a1 < 1.3 else (1, .25, .5)); l = np.linalg.norm(J['elbow'] - J['wrist']) * (a1 - a0) if a1 > 1.3 else .115 * k; W_ = ww * k
        out = shape((-W_ / 2, .012 * k), (0, -.020 * k, 1), (W_ / 2, .012 * k), (W_ * .42, l * .8), (0, l * 1.12), (-W_ * .42, l * .8)); pl = plate(M, out, D, V, .006, .0025, .004, .024, pf, back=True)
        if a1 < 1.3: sp = place(spike(.013 * k, .055 * k, 5), *[x[0] for x in M(A([[0, l * .42]]), .008)]); pl += [('Metal.steel', sp)]
        else: pl += [(V, crest(M, 0, l * .52, .075 * k, 180, b=pl.h)), (V, crest(M, 0, l * .56, .070 * k, b=pl.h))]
        P.plates(pl, base, mir=True)
    for t in (1.33, 1.72): wrapstrap(P, c, base, t, .020 * k, B, V, .52)
    # collar: tall folded leather, clasped off centre
    g, _, a = collar(c, q, .112, .030, (14, 368), rows=5, belly=.006, hf=lambda a: 1 + .12 * np.cos(np.radians(a - 190)) * -1, L=.018); P.add(L, rim_of(g, 99, .005)); cl = Under(g); beads(P, g, V, r=.0026)
    m = len(a)
    for r in (1, 3): p = g.p[r * m + m - 3]; n = cl.near(p[None])[1][0]; P.add(V, cl.bind(place(star4(.021 * k), p + n * .003, n, (0, .1, 1)), p), 25)
    # crossed baldrics, arrowheads, medallion
    chest = P_under(P, c); f = lambda pts: [A(x * k, y, zz) for x, y, zz in pts]
    b1 = Strap(chest, f([(.125, .02, z['sh'] + .035 * k), (.095, -.13, z['chest'] + .10 * k), (0, -.20, z['chest'] + .005 * k), (-.10, -.17, belt + .10 * k), (-.155, -.04, belt + .02 * k), (-.12, .11, belt + .06 * k), (.02, .14, z['chest'] + .02 * k), (.11, .08, z['sh'] + .02 * k)]), .046 * k, .005, .003, True, tight=12); P.add(B, b1.bind(b1.body())); P.add(V, b1.bind(b1.studs(30, .0034, .0024, .016 * k))); P.add(V, b1.bind(b1.studs(30, .0034, .0024, -.016 * k)))
    b2 = Strap(P_under(P, c), f([(-.125, .02, z['sh'] + .03 * k), (-.10, -.13, z['chest'] + .08 * k), (-.02, -.20, z['chest'] - .03 * k), (.09, -.17, belt + .10 * k), (.15, -.04, belt + .03 * k), (.11, .11, belt + .06 * k), (-.02, .14, z['chest']), (-.11, .08, z['sh'] + .02 * k)]), .034 * k, .0045, .003, True, tight=12); straps_with_buckle(P, b2, .19, B, V, hole=5)
    s0 = b1.map.l[(np.abs(b1.P[:, 2] - z['chest'] + .03 * k) + np.where(b1.P[:, 1] < c.ym, 0, 9.)).argmin()] / b1.L
    for i in range(4): x = s0 + (.075 + i * .040 if b1.P[3, 0] > b1.P[8, 0] else -.075 - i * .040); P.add(V, b1.bind(b1.put(arrow(.030 * k, .058 * k), x, -.030 * k, .001, -1)), 25)
    fr = np.where(b1.P[:, 1] < c.ym, 0, 9.); d = (np.abs(b1.P[:, 2] - z['chest'] + .03 * k) + fr).argmin(); p, n, T = b1.at(b1.map.l[d]); P.add(V, b1.bind(place(medal(.040 * k), p + n * .002, n), p), 25)
    # war belt, slanted second belt with chain, short hide faulds
    s = skirt(c, Under(noarm(q)), belt - .005 * k, lambda a: z['hip'] - (.10 + .05 * np.abs(np.sin(np.radians(a)))) * k, (-150, 150), .20, .008, .034, 1.35, clear=.030, steps=150); P.add(S, rim_of(s, 0, .006)); P.add(S, lining(s, .006))
    wb = Under(join([noarm(q)])); w1 = loop(wb, c, belt, .058 * k, .006, lift=.010); P.add(B, w1.bind(w1.body())); P.add(V, w1.bind(w1.put(buckle(.066 * k, .072 * k, .004), .5)))
    for i in [i for i in range(14) if i != 7]: P.add(V, w1.bind(w1.put(star4(.017 * k) if i % 2 else lozenge(.018 * k, .034 * k), i / 14, h=-.0005)), 25)
    w2 = loop(Under(join([noarm(q), s, w1.bind(w1.body())])), c, belt - .070 * k, .036 * k, .005, tilt=.06 * k, lift=.006); straps_with_buckle(P, w2, .06, B, V)
    for x0, x1, dp in ((.10, .24, .06), (.80, .93, .05)): a, b = w2.at(x0), w2.at(x1); t = np.linspace(0, 1, 14)[:, None]; Q = a[0] * (1 - t) + b[0] * t + (a[1] * (1 - t) + b[1] * t) * .010 - A(0, 0, 1) * dp * k * 4 * t * (1 - t); Q = Under(s).push(Q, .008)[0]; P.add(V, w2.bind(chain(Q, .014 * k, .0018, a[1])), 50)
    bp = pouch(.085 * k, .085 * k, .038 * k); x = .70; [P.add(m, w2.bind(w2.put(b_, x, .035 * k, .001, -1))) for m, b_ in zip((B, B, V), bp)]
    return P
@wear('blackguard', 'legs')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J
    q = trousers(c, z['waist'] + .02 * k, 1.97, .010); o = c.co(q); q = seam(q, np.where((o.ax > J['hip'][0]) & (o.legw > .5), o.y - J['hip'][1] - .01, .4)); P.add(S.replace('Secondary.suede', 'Primary.leather'), rim_of(q, 0, .003)); u = Under(q)
    for a0, a1, ww, l0, pf, cr in ((.18, .82, .170, .235, .010, 1), (.84, 1.16, .125, .125, .014, 0)):      # cuisses, poleyns
        M = legcyl(c, u, a0, a1, (-125, 125), .012, lambda U, V_: .006 * ss(.05, 0, V_), ref=(.45, -1, 0) if cr else (.1, -1, 0)); W_ = ww * k; l = l0 * k; out = shape((-W_ / 2, .015 * k), (0, -.012 * k, 1), (W_ / 2, .015 * k), (W_ * .47, l * .8), (0, l * 1.1), (-W_ * .47, l * .8)) if cr else shape((-W_ * .5, l * .5), (-W_ * .3, .004), (0, -.018 * k), (W_ * .3, .004), (W_ * .5, l * .5), (W_ * .3, l), (0, l * 1.1), (-W_ * .3, l))
        pl = plate(M, out, D, V, .0065, .0025, .004, .028, pf, back=not cr); pl.append((V, crest(M, 0, l * (.70 if cr else .72), (.12 if cr else .062) * k, 180, b=pl.h))); P.plates(pl, u, None if cr else {'lower_leg_L': .5, 'upper_leg_L': .5}, mir=True)
    for t in (.30, .66): wrapstrap(P, c, u, t, .026 * k, B, V, .30, limb='leg')
    return P
@wear('blackguard', 'hands')
def _(c):
    P = Piece(c); k = c.k; J = c.J; q = gloves(c, 1.80, .0032, 1., .012); P.add('Primary.leather', rim_of(q, 1, .003)); u = Under(q); HD, HF, HN = body.handframe(J); back = -HN
    M = Flat(u, (J['wrist'] + J['knuckle'] + J['rknuckle']) / 3 + back * .02, back, -HD, (.06 * k, .07 * k), .004, 1.5); out = shape((-.036 * k, .030 * k), (.030 * k, .034 * k), (.040 * k, -.020 * k), (.022 * k, -.044 * k), (0, -.036 * k), (-.022 * k, -.044 * k), (-.038 * k, -.022 * k)); pl = plate(M, out, D, V, .005, .002, .003, .016, .004); pl.append((V, crest(M, 0, .020 * k, .040 * k, 180, b=pl.h))); P.plates(pl, u, {'hand_L': 1}, mir=True)
    for f, (b1, b2) in {2: ('fingers', 'fingers2'), 3: ('fingers', 'fingers2'), 4: ('ring', 'ring2'), 5: ('ring', 'ring2')}.items():
        F = J['F'][f]
        for a, b, bn, w0 in ((F[0], F[1], b1, .0105), (F[1], F[2], b2, .0098), (F[2], F[3], b2, .0085)): P.plates(fingerplate(u, a, b, back, w0 * k * (.88 if f == 5 else 1), D if bn == b1 else 'Metal.steel', claw=.016 * k if b is F[3] else 0), u, {bn + '_L': 1.}, mir=True, crease=40)
    M = armcyl(c, u, 1.46, 2.02, (-150, 150), .012, lambda U, V_: .020 * k * ss(.10 * k, -.02 * k, V_), ref=back); L_ = np.linalg.norm(J['wrist'] - J['elbow']) * .56; W_ = .19 * k; out = shape((-W_ / 2, .02 * k), (-W_ * .25, .0), (0, -.045 * k), (W_ * .25, .0), (W_ / 2, .02 * k), (W_ * .40, L_ * .92), (0, L_ * 1.02, 1), (-W_ * .40, L_ * .92)); pl = plate(M, out, D, V, .007, .0026, .004, .024, .004, back=True); pl += [(V, crest(M, 0, L_ * .55, .080 * k, 180, b=pl.h)), (V, crest(M, 0, L_ * .60, .055 * k, b=pl.h))]; P.plates(pl, u, {'lower_arm_L': 1.}, mir=True)
    wrapstrap(P, c, u, 1.88, .022 * k, B, V, .52); return P
@wear('blackguard', 'feet')
def _(c):
    P = Piece(c); k = c.k; J = c.J; q, s = boots(c, 1.42, .014, .012, flare=.010, point=.42, heel=.026); q = bindfoot(c, q); pair(P, 'Primary.leather', rim_of(q, 1, .004), dirt=.8); pair(P, 'Fixed.leather', bindfoot(c, s), dirt=1.); u = Under(q)
    M = legcyl(c, u, 1.10, 1.98, (-120, 120), .008, lambda U, V_: .008 * ss(.06, 0, V_)); l = np.linalg.norm(J['ankle'] - J['knee']) * .80; W_ = .155 * k; out = shape((-W_ / 2, .05 * k), (-W_ * .3, .015 * k), (0, -.035 * k), (W_ * .3, .015 * k), (W_ / 2, .05 * k), (W_ * .36, l * .80), (W_ * .22, l), (0, l * .95), (-W_ * .22, l), (-W_ * .36, l * .80)); pl = plate(M, out, D, V, .0065, .0026, .004, .028, .006, hf=lambda uv: .006 * np.exp(-(uv[:, 0] / .012) ** 2), back=True); H_ = pl.h; pl += [(V, crest(M, 0, l * .36, .10 * k, 180, b=H_)), (V, crest(M, 0, l * .40, .075 * k, b=H_))]; P.plates(pl, u, {'lower_leg_L': 1.}, mir=True)
    sabaton(P, c, u, D, V); [wrapstrap(P, c, u, t, .022 * k, B, V, .28, limb='leg') for t in (1.50, 1.74)]; return P
@wear('blackguard', 'head')
def _(c):
    """brow and cheek blades on a leather band, hair stays free"""
    P = Piece(c); k = c.k; h = c.u('head'); ez = c.J['eye'][2]; H1 = {'head': 1.}; R_, _, th = headring(c, ez + .056 * k, .009, 36); st = Strap(h, R_, .022 * k, .003, .008, True, tight=2, smooth=False); P.add(B, onhead(st.body(ridge=False)))
    M = headmap(c, h, ez - .11 * k, ez + .11 * k, (-125, 125), .013, smooth=1.8); a = .116 * k; pl = plate(M, shape((0, .092 * k), (.014 * k, .070 * k), (.045 * k, .076 * k), (.072 * k, .090 * k), (.082 * k, .150 * k), (.060 * k, .205 * k), (.092 * k, .180 * k), (a, .110 * k), (a * 1.02, .055 * k), (.070 * k, .034 * k), (.020 * k, .018 * k), (0, -.020 * k), (-.020 * k, .018 * k), (-.070 * k, .034 * k), (-a * 1.02, .055 * k), (-a, .110 * k), (-.092 * k, .180 * k), (-.060 * k, .205 * k), (-.082 * k, .150 * k), (-.072 * k, .090 * k), (-.045 * k, .076 * k), (-.014 * k, .070 * k)), D, V, .0045, .0024, .0035, .014, .003, hf=lambda uv: .006 * np.exp(-(uv[:, 0] / .010) ** 2), back=True); pl += [(V, relief(M, two(flames()), 0, .066 * k, 180, .060 * k, n=7, base=pl.h))] + [(V, relief(M, flames(), s * .092 * k, .150 * k, 180, .060 * k, s > 0, n=6, base=pl.h)) for s in (1, -1)]
    for s in (1, -1): p = M(A([[s * .100 * k, .065 * k]]))[0][0]; t = np.linspace(0, 1, 8)[:, None]; Q = p + (A(s * .28, .55, .75) * t + A(s * .10, .35, .25) * t ** 2) * .115 * k; pl.append(('Metal.steel', blade(Q, A(0, -.6, .8), .030 * k, .006)))
    P.plates(pl, h, H1); return P
