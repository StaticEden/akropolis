"""Ragged: a long oxblood scarf over patched linen and leather, wrapped forearms and shins, rope for a belt."""
from ..kit import *
from . import wear, meta
meta('ragged', '3e1214', '3a2a1d', keep=True)
def wraps(P, c, u, t0, t1, n, w, mat='Fixed.linen', limb='arm', seed=0):
    for i, t in enumerate(np.linspace(t0, t1, n)): wrapstrap(P, c, u, t, w * c.k * (1 + .15 * np.sin(i * 2.7 + seed)), mat, x=.5, bk=False, limb=limb, slope=.012 * (-1) ** i, start=i * .5, th=.0028, lift=.0012 + .0018 * (i % 2))
@wear('ragged', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; belt = z['waist'] - .02 * k; L = 'Secondary.leather'
    q = jacket(c, z['hip'] + .05 * k, 1.38, (.020, .70), lambda o: .012 + .012 * o.armw * ss(.3, 1.2, o.arm) + .010 * ss(belt, z['hip'], o.z) * (1 - o.armw), belt=belt, L=.026, ease=lambda o: (1.05 + .12 * o.armw, 1.07 + .06 * o.armw), kb=.05); P.add('Fixed.linen', rim_of(q, 2, .003), 70); u = Under(q); o = c.co(q)
    P.add('Skin', c.bare(lambda o: smax(smin(1.95 - o.arm, o.arm - 1.25) * .2, smin(neckline(c, o, -.09, .7), o.z - z['sh'] + .03 * k, .12 * k - o.ax))))
    # leather jerkin, open on a slant, ragged hem, big stitches
    rag = lambda p, a=.005, f=22: a * noise(p, f, 2); d = lambda o: smin(o.z - z['hip'] - .085 * k + .02 * k * np.sin(o.th * 2 + .5) + rag(o.p), (.10 - o.arm) * .24, neckline(c, o, .035, .8), np.where(o.y < c.ym, np.abs(o.x - .035 * k - .20 * (o.z - z['chest'])) - .012 * k, .05))
    jk = panel(P, q, d(o), L, .006, .006, None, back=1); beads(P, jk, 'Fixed.cord', r=.0024); uj = Under(join([q, jk])); tu = Under(noarm(join([q, jk])))
    for i in range(5): zz = lerp(belt + .06 * k, z['chest'] + .10 * k, i / 4); x = .035 * k + .20 * (zz - z['chest']); st = Strap(tu, [A(x - .030 * k, -.3, zz + .012 * k * (-1) ** i), A(x, -.3, zz), A(x + .030 * k, -.3, zz - .012 * k * (-1) ** i)], .006 * k, .004, .001, tight=3, step=.012); P.add('Fixed.cord', st.bind(st.body(ridge=False)), 60)
    # patches
    for a, zz, w, h, r, m in ((-50, z['chest'] - .06 * k, .05, .045, 12, 'Primary.wool'), (150, z['chest'] + .02 * k, .06, .05, -14, 'Fixed.suede'), (55, belt + .05 * k, .038, .042, 8, 'Fixed.suede')):
        M = fmap(c, tu, zz, a, (.09, .09), .003, 1.2); out = tr(shape((-w, -h), (w * .9, -h * .8), (w, h), (-w * .8, h * .9)), a=r, s=k); P.plates([(m, x) for _, x in plate(M, out, m, m, .0, t=.004, L=.03, wear=.4)] + [('Fixed.cord', join([stroke(M, [e - (i_ - e) * .10, i_ + (i_ - e) * .1], .0032, .003, n=3) for e, i_ in zip(out[::2], inset(out, .012 * k)[::2])]))], tu, rigid=False)
    # one shoulder of hardened leather
    Q = Piece(c); pauldron(c, Q, u, 3, .22, .05, .10, -.38, .008, .016, L, L, None, .008, .016, mir=False, off=.014, hi=.0014); [P.add(m, mirror(q_), cr, w_) for m, q_, cr, w_, _d in Q.I]
    # cross strap, rope belt, bag
    st = Strap(P_under(P, c), [A(.11 * k, -.02, z['sh'] + .05 * k), A(.07 * k, -.15, z['chest'] + .06 * k), A(-.05 * k, -.18, z['chest'] - .08 * k), A(-.155 * k, -.03, belt + .01 * k), A(-.08 * k, .12, belt + .12 * k), A(.06 * k, .12, z['chest'] + .06 * k)], .032 * k, .0045, .003, True, tight=12); straps_with_buckle(P, st, .16, L, 'Metal.brass')
    s = skirt(c, tu, belt - .01 * k, lambda a: z['hip'] - (.16 + .05 * np.sin(np.radians(a * 3)) + .03 * np.sin(np.radians(a * 7))) * k, (-160, 130), .18, .010, .036, 1.25, clear=.032, steps=130); P.add('Primary.wool', rim_of(s, 0, .006), 70, dirt=.4); P.add('Primary.wool', lining(s, .006), 70)
    ub = Under(join([noarm(q), noarm(jk), s]))
    for i in range(3): r = loop(ub, c, belt + (.018 - .018 * i) * k, .012, .004, .004, tilt=.02 * (i - 1) * k); P.add('Fixed.cord', r.bind(rope_loop(r.P + r.N * .004, .0085 * k)), 70)
    a = r.at(.46); [P.add('Fixed.cord', x, 70) for x in ropeends(ub, a[0] + a[1] * .012, a[1], k)]
    b = pouch(.10 * k, .095 * k, .045 * k); [P.add(m, r.bind(r.put(x, .28, .045 * k, .006, -1))) for m, x in zip((L, L, 'Metal.brass'), b)]
    scarf(P, c, u, 'Primary.wool', 3, .034, None, ((-34, .40, .11), (165, .78, .15)), .040, .016); return P
def rope_loop(P, r): n = 6; a = np.arange(n) / n * 2 * np.pi; Q = np.concatenate([P, P[:1]]); T = np.roll(P, -1, 0) - np.roll(P, 1, 0); N = np.tile(A(0, 0, 1), (len(P), 1)); return _tube(sweep(P, N, np.stack([np.cos(a), np.sin(a)], 1) * r, True, ring=True), P)
def ropeends(u, p, n, k):
    o = []; s = np.cross(A(0, 0, 1), n); kn = orient(lathe([(.001, -.012), (.013, -.006), (.017, .002), (.012, .012), (.001, .016)], 8), A(0, 0, 0)); o.append(u.bind(place(kn, p, n, s=k), p))
    for d, l in ((-.02, .17), (.018, .24)): Q = curve([p, p + s * d * k + n * .012 - A(0, 0, .05 * k), p + s * d * 1.6 * k + n * .008 - A(0, 0, l * k)], 6); Q = u.push(Q, .010)[0]; o.append(u.bind(rope(Q, .0070 * k))); t = tassel(Q[-1], .05 * k, .012 * k); o.append(u.bind(t, Q[-1]))
    return o
@wear('ragged', 'legs')
def _(c):
    P, q = simple_trousers(c, 'Secondary.linen', off=lambda o: .011 + .016 * bump(o.leg, .75, .5) * o.legw, ease=lambda o: (1.05 + .10 * bump(o.leg, 1., .3) + .10 * ss(1.4, 1.9, o.leg), 1.07), kb=.05, bottom=1.93); k = c.k; o = c.co(q)
    for sx, l0, m in ((1, .98, 'Fixed.suede'), (-1, .62, 'Primary.wool')): d = smin(.13 - np.abs(o.leg - l0), (np.interp(o.leg, [0, 1, 2], [c.J['hip'][1], c.J['knee'][1], c.J['ankle'][1]]) - .012 - o.y) * 5, (o.x * sx - .05) * 5) * .4 + .004 * noise(o.p, 30); panel(P, q, d, m, .003, .0045, 'Fixed.cord', .002)
    u = Under(q); wraps(P, c, u, 1.38, 1.86, 7, .040, limb='leg'); return P
@wear('ragged', 'hands')
def _(c):
    P, q, u = simple_gloves(c, 'Fixed.linen', 1.30, .30, .0022, .006); wraps(P, c, u, 1.36, 1.92, 9, .032); k = c.k; wrapstrap(P, c, u, 1.60, .020 * k, 'Secondary.leather', 'Metal.brass', .5, lift=.0075); wrapstrap(P, c, u, 2.40, .024 * k, 'Fixed.linen', bk=False, slope=.010); return P
def P_u(P): return Under(join([q for m, q, *_ in P.I if m != 'Skin']))
@wear('ragged', 'feet')
def _(c):
    P, q, u = simple_boots(c, 'Secondary.leather', 'Fixed.leather', 1.72, (), 'Secondary.leather', 'Metal.brass', .0, folds=.006, heel=.014, point=.22, slouch=.004); k = c.k; wraps(P, c, u, 1.58, 1.84, 5, .034, limb='leg', seed=2); wrapstrap(P, c, u, 1.74, .020 * k, 'Secondary.leather', 'Metal.brass', .27, limb='leg', lift=.0065); return P
@wear('ragged', 'head')
def _(c):
    P = Piece(c); k = c.k; cr, b, un, R0, D = brimhat(c, .120, .012, .040, .115, (0, .0), .012, wob=.014, front=.06); [P.add('Secondary.cord', x, 60) for x in (cr, b, un)]; h = Under(cr); st = Strap(h, R0 + A(0, 0, .016 * k), .028 * k, .004, .002, True, tight=3, smooth=False); P.add('Fixed.leather', onhead(st.body())); P.add('Primary.wool', onhead(st.put(box(.02 * k, .036 * k, .012, .004), .30)))
    for i in range(2): P.add('Fixed.bone', onhead(st.put(place(feather((.13 - .03 * i) * k, .026 * k, .3), (0, 0, 0), (0, .25, 1), (.8 + .3 * i, .9, 0)), .30, .01, .008)))
    return P
