"""Grill: a master smith's plate, black from years of fire, coals glowing behind the vents, a long leather apron and very large gauntlets."""
from ..kit import *
from . import wear, meta
meta('grill', '3a2418', '1b1a1b', keep=False, glow='ff6a1c')
D, S_, B, L, BR = 'Metal.dark', 'Metal.steel', 'Fixed.hide', 'Primary.leather', 'Metal.bronze'
def vents(M, x, y, w, h, n, gap, hf, a=0.):
    """slots with embers behind a raised frame"""
    O = []
    for i in range(n):
        yy = y + i * gap; o = tr(shape((-w / 2, 0, 1), (-w / 2 + h, h * .5), (w / 2 - h, h * .5), (w / 2, 0, 1), (w / 2 - h, -h * .5), (-w / 2 + h, -h * .5), n=3), 0, 0, a) + A(x, yy); Q, T = fill(o, .03); p, _ = M(Q, hf(Q) + .0008); g = Part(p, T, Q); g = _out(g, *M(o.mean(0)[None])); g.c[:, 0] = 1; O.append(('Glow.gem', g)); f = band(M, o, .0065, .0045, True, base=hf); O.append((S_, f))
    return O
@wear('grill', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist'] - .02 * k; q = jacket(c, z['hip'] - .01 * k, 1.9, off=lambda o: .013 + .008 * ss(belt, z['hip'], o.z) * (1 - o.armw), belt=belt, L=.030, stiff=1.7); throat(P, c); P.add('Secondary.quilt', rim_of(q, 1, .004)); u = Under(q); t = Under(noarm(q)); W_ = (.175 if not c.f else .150) * k
    # breast and back plates like a furnace door
    for th, sg in ((0, 1), (180, 0)):
        M = fmap(c, t, z['chest'] + .035 * k, th, (.26 * k, .24 * k), .020, 2.6); pl = plate(M, shape((-W_ * .55, .115 * k), (0, .080 * k, 1), (W_ * .55, .115 * k), (W_ * .86, .10 * k), (W_ * .84, .045 * k, 1), (W_, .0), (W_ * .98, -.10 * k), (W_ * .55, -.155 * k), (-W_ * .55, -.155 * k), (-W_ * .98, -.10 * k), (-W_, .0), (-W_ * .84, .045 * k, 1), (-W_ * .86, .10 * k)), D, S_, .010, .0035, .008, .028, .012 if sg else .006)
        if sg: pl += vents(M, 0, -.095 * k, .150 * k, .015 * k, 4, .032 * k, pl.h)
        pl += [(BR, M_stud(M, x * W_, y * k, .0075 * k, .008)) for x, y in ((-.76, .082), (.76, .082), (-.86, -.03), (.86, -.03), (-.86, -.085), (.86, -.085), (-.35, .085), (.35, .085))]; P.plates(pl, t)
    # belly lames
    for i in range(2): M = fmap(c, t, belt + (.050 - .028 * i) * k, 0, (.22 * k, .08 * k), .018 - .004 * i, 2.2); P.plates(plate(M, shape((-W_ * .92, .022 * k), (W_ * .92, .022 * k), (W_ * .86, -.020 * k), (0, -.034 * k, 1), (-W_ * .86, -.020 * k)), D, S_, .006, .0025, .005, .03, .004), t)
    # gorget: a riveted steel ring, taller at the left
    g, _, a = collar(c, q, .085, .034, (-180, 179), rows=3, L=.022, hf=lambda a: 1 + .45 * np.sin(np.radians(a)) * .6, off=.018, top=.35); P.add(D, rim_of(g, 99, .006), 40); beads(P, g, S_, sel=lambda p: p[:, 2] > J['neck'][2] - .01, r=.006, u=Under(g))
    # shoulders: anvils
    def orn(P_, M, i, wi, l, v, b):
        if i == 0: return vents(M, 0, v + .060 * k, .10 * k, .013 * k, 2, .030 * k, b) + [(BR, M_stud(M, s * .085 * k, v + .085 * k, .010 * k, .006)) for s in (1, -1)]
        return [(BR, M_stud(M, x * wi, v + l * .55, .0065 * k, .002)) for x in (-.42, -.21, 0, .21, .42)]
    pauldron(c, P, u, 3, .34, .078, .135, -.50, .022, .016, D, S_, orn, .022, .016, off=.022, rimw=.010, hi=.0035, shrink=.95)
    M = armcyl(c, u, .78, 1.2, (-125, 125), .014, ref=(1, .55, .55)); P.plates(plate(M, shape((-.070 * k, .015 * k), (0, -.012 * k, 1), (.070 * k, .015 * k), (.062 * k, .10 * k), (0, .125 * k, 1), (-.062 * k, .10 * k)), D, S_, .007, .003, .005, .024, .014, back=True), u, mir=True)
    # apron: thick hide, scorched hem, towel ring and tools
    ap = skirt(c, P_under(P, c), belt - .01 * k, lambda a: (.36 + .03 * np.cos(np.radians(a * 4))) * k, (-62, 62), .12, .012, .038, 1.06, clear=.052, steps=130); P.add(L, rim_of(ap, 0, .008), 50, dirt=.9); P.add('Fixed.suede', lining(ap, .008), 60); beads(P, ap, B, r=.0055, step=.045); ua = Under(ap)
    Ma = Flat(ua, A(0, -.28, .66 * k), (0, -1, .1), (0, 0, 1), (.2 * k, .3 * k), .001, 1.2); P.plates([(L, x) for _, x in plate(Ma, shape((-.075 * k, -.02 * k), (.075 * k, -.02 * k), (.070 * k, .09 * k), (-.070 * k, .09 * k)), L, L, .006, .002, .005, .03, .004)] + [(BR, M_stud(Ma, s * .068 * k, .082 * k, .006 * k, .003)) for s in (1, -1)], ua, rigid=False)
    strips(P, c, t, belt - .02 * k, z['hip'] - .15 * k, 3, .125, D, None, (72, 172), .014, .20, None, .005, clear=.050); strips(P, c, t, belt - .02 * k, z['hip'] - .15 * k, 3, .125, D, None, (-172, -72), .014, .20, None, .005, clear=.050)
    b = loop(P_under(P, c), c, belt - .008 * k, .072 * k, .007, .006); P.add(B, b.bind(b.body())); P.add(S_, b.bind(b.put(buckle(.080 * k, .088 * k, .0055), .5)), 40); [P.add(BR, b.bind(b.studs(18, .0055 * k, .003, s * .024 * k))) for s in (1, -1)]
    for x, h, r in ((.30, .22, .010), (.345, .26, .009)):      # tongs and poker
        p, n, T = b.at(x); p = p + n * .016; Q = np.linspace(p + A(0, 0, .05 * k), p - A(0, 0, h * k), 6); Q = P_under(P, c).push(Q, .014)[0]; P.add(S_, b.bind(rope(Q, r * k * .6, 6), p), 60); P.add(BR, b.bind(place(ringm(.018 * k, .0035, 10), Q[0] + A(0, 0, .014 * k), n), p))
    P.add(BR, b.bind(b.put(ringm(.028 * k, .004, 14), .70, .05 * k, .004))); return P
@wear('grill', 'legs')
def _(c):
    P, q = simple_trousers(c, 'Secondary.quilt', off=.011, belt=B); k = c.k; u = Under(q)
    M = legcyl(c, u, .22, .80, (-125, 125), .013, ref=(.4, -1, 0)); pl = plate(M, shape((-.085 * k, .01 * k), (0, -.012 * k, 1), (.085 * k, .01 * k), (.078 * k, .19 * k), (0, .225 * k, 1), (-.078 * k, .19 * k)), D, S_, .008, .003, .005, .03, .008); pl += [(BR, M_stud(M, s * .068 * k, y * k, .006 * k, .005)) for s in (1, -1) for y in (.03, .10, .17)]; P.plates(pl, u, mir=True)
    M = legcyl(c, u, .84, 1.16, (-125, 125), .014); P.plates(plate(M, shape((-.062 * k, .055 * k), (-.040 * k, .0), (.040 * k, .0), (.062 * k, .055 * k), (.040 * k, .115 * k), (-.040 * k, .115 * k)), D, S_, .008, .003, .005, .022, .020, back=True), u, {'lower_leg_L': .5, 'upper_leg_L': .5}, mir=True); [wrapstrap(P, c, u, t, .028 * k, B, S_, .3, limb='leg') for t in (.36, .62)]; return P
@wear('grill', 'hands')
def _(c):
    P = Piece(c); k = c.k; J = c.J; q = gloves(c, 1.60, .0055, 1., .016); P.add(L, rim_of(q, 1, .004)); u = Under(q); HD, HF, HN = body.handframe(J); back = -HN
    M = armcyl(c, u, 1.18, 2.02, (-178, 178), .020, lambda U, V_: .030 * k * ss(.16 * k, -.02 * k, V_), ref=back, pad=.02); L_ = np.linalg.norm(J['wrist'] - J['elbow']) * .84; w = 2 * np.pi * M.R * .47; pl = plate(M, shape((-w, .03 * k), (-w * .5, .010 * k), (0, -.020 * k, 1), (w * .5, .010 * k), (w, .03 * k), (w * .80, L_), (0, L_ * 1.02, 1), (-w * .80, L_)), D, S_, .010, .0035, .006, .028, .006, back=True); pl += vents(M, 0, L_ * .40, .075 * k, .012 * k, 3, .030 * k, pl.h) + [(BR, M_stud(M, x * w, L_ * y, .0085 * k, .006)) for x in (-.55, .55) for y in (.2, .5, .8)]; P.plates(pl, u, {'lower_arm_L': 1.}, mir=True)
    M = Flat(u, (J['wrist'] + J['knuckle'] + J['rknuckle']) / 3 + back * .02, back, -HD, (.07 * k, .08 * k), .009, 1.5); pl = plate(M, shape((-.042 * k, .040 * k), (.040 * k, .042 * k), (.052 * k, -.020 * k), (.044 * k, -.046 * k), (-.044 * k, -.046 * k), (-.050 * k, -.020 * k)), D, S_, .007, .003, .006, .018, .010); P.plates(pl, u, {'hand_L': 1}, mir=True)
    for f, bn in ((2, 'fingers'), (3, 'fingers'), (4, 'ring'), (5, 'ring')):
        F = J['F'][f]; w = (.0148 if f < 5 else .0130) * k; P.plates(fingerplate(u, F[0], F[1], back, w * 1.12, D, t=.004) , u, {bn + '_L': 1.}, mir=True, crease=40); P.plates(fingerplate(u, F[1], F[2], back, w, S_, t=.0035) + fingerplate(u, F[2], F[3], back, w * .92, D, t=.0035, over=.05), u, {bn + '2_L': 1.}, mir=True, crease=40); P.plates([(BR, place(spike(.009 * k, .012 * k, 6), F[0] + back * (.016 * k) - HD * .002, back))], u, {'hand_L': .5, bn + '_L': .5}, mir=True)
    return P
@wear('grill', 'feet')
def _(c):
    P, q, u = simple_boots(c, L, 'Fixed.leather', 1.40, (1.55, 1.78), B, S_, .0, None, None, B, off=.017, heel=.034, point=.12, ease=.010, toe=.012); k = c.k; J = c.J; M = legcyl(c, u, 1.10, 1.95, (-120, 120), .010); l = np.linalg.norm(J['ankle'] - J['knee']) * .76; pl = plate(M, shape((-.078 * k, .05 * k), (0, .02 * k, 1), (.078 * k, .05 * k), (.058 * k, l), (-.058 * k, l)), D, S_, .009, .0035, .005, .03, .010, back=True); pl += vents(M, 0, l * .35, .07 * k, .011 * k, 3, .028 * k, pl.h); P.plates(pl, u, {'lower_leg_L': 1}, mir=True); sabaton(P, c, u, D, S_, 4, .005); return P
@wear('grill', 'head')
def _(c):
    """furnace visor: a smith's face guard with a slot for the eyes and a chimney of vents"""
    P = Piece(c); k = c.k; h = c.u('head'); ez = c.J['eye'][2]; H1 = {'head': 1.}; sk = headloft(c, [ez + .015 * k, ez + .045 * k, ez + .075 * k, ez + .10 * k], [.016, .018, .018, .016], 32); P.add(D, onhead(sk), 50); us = Under(join([sk, c.reg['head']]))
    R_, _, _ = headring(c, ez + .022 * k, .004, 36, u=Under(sk)); st = Strap(Under(sk), R_, .030 * k, .005, .003, True, tight=2, smooth=False); P.add(S_, onhead(st.body(ridge=False))); P.add(BR, onhead(st.studs(16, .0055 * k, .003, a=0, b=.94)))
    M = headmap(c, us, ez - .135 * k, ez + .055 * k, (-125, 125), .022, smooth=2.4, extra=lambda u_, v_: .020 * k * np.exp(-(u_ / (.055 * k)) ** 2) * ss(.03 * k, .13 * k, v_)); a = .150 * k
    up = shape((-a, .0), (a, .0), (a, .034 * k), (.012 * k, .044 * k), (0, .050 * k), (-.012 * k, .044 * k), (-a, .034 * k)); lo = shape((-a, .060 * k), (-.050 * k, .066 * k), (-.010 * k, .062 * k), (0, .054 * k), (.010 * k, .062 * k), (.050 * k, .066 * k), (a, .060 * k), (a * .92, .115 * k), (.055 * k, .172 * k), (0, .188 * k), (-.055 * k, .172 * k), (-a * .92, .115 * k)); hf = lambda uv: .010 * k * np.exp(-(np.abs(uv[:, 0]) / (.016 * k)))
    pl = plate(M, up, D, S_, .006, .003, .004, .02, .003, hf=hf, back=True); pl += plate(M, lo, D, S_, .007, .003, .004, .02, .005, hf=hf, back=True)
    for s in (1, -1): pl += vents(M, s * .046 * k, .095 * k, .040 * k, .008 * k, 4, .018 * k, lambda q: hf(q) + .005, s * -14) + [(BR, M_stud(M, s * .128 * k, .075 * k, .011 * k, .004))]
    P.plates(pl, us, H1)
    ch = grid(np.array([headring(c, ez + zz * k, of * k, 24, u=us, r0=.07 * k)[0] for zz, of in ((.02, .010), (-.03, .016), (-.08, .026), (-.115, .048))]), True); ch = orient(ch, A(0, c.hy, ez - .04)); ch = ch.faces((ch.p[:, 1] > c.hy + .012)[ch.f].all(1)); ch = onhead(ch); f = ss(ez - .04, ez - .11, ch.p[:, 2])[:, None]; w = np.zeros_like(ch.w); w[:, ID['neck']] = .7; w[:, ID['chest']] = .3; ch.w = ch.w * (1 - f) + w * f; P.add('Metal.chain', rim_of(ch, 0, .003), 80); P.add('Metal.chain', lining(ch, .003), 80)
    cr = [A(0, c.hy - .10 * k * np.cos(t) * 1.02, ez + .055 * k + (.080 * k) * np.sin(t)) for t in np.linspace(.15, np.pi - .15, 12)]; cr = Under(sk).push(np.array(cr), .001)[0]; N = Under(sk).near(cr)[1]; P.add(S_, onhead(_out(sweep(cr, N, A((-.012, -.004), (-.007, .016), (.007, .016), (.012, -.004)) * k), cr, N))); P.add(BR, onhead(join([place(stud(.004 * k, .003, 6), p + n * .0155 * k, n) for p, n in zip(cr[1:-1:2], N[1:-1:2])]))); return P
