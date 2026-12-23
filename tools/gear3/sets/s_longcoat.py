"""Longcoat: oxblood leather, slanted double-breasted front, a tall buckled collar and tails that split behind."""
from ..kit import *
from . import wear, meta
meta('longcoat', '32100f', '161415', keep=True)
@wear('longcoat', 'body')
def _(c):
    P = Piece(c); k = c.k; z = Zs(c); belt = z['waist']; hem = z['hip'] + .02 * k; L, B, S, T = 'Primary.leather', 'Secondary.hide', 'Metal.steel', 'Trim.silver'
    q = jacket(c, hem, 2.02, off=lambda o: .0085 + .0015 * o.armw + .010 * ss(belt, hem, o.z) * (1 - o.armw), belt=belt, L=.026, steps=150, stiff=1.45, ease=lambda o: (1.01 + .07 * o.armw * bump(o.arm, 1.05, .35), 1.02 + .02 * o.armw)); throat(P, c)
    o = c.co(q); q = seam(q, o.arm - .10); o = c.co(q); q = seam(q, np.where(o.y > c.ym - .02, o.x, .5)); base = Under(q); body_ = Under(noarm(q));     # slanted front panel, piped, two rows of buttons
    v = lambda o: ss(z['waist'] - .02 * k, z['neck'] - .10 * k, o.z); xr = lambda o: lerp(-.020, -.118, v(o)) * k; xl = lambda o: lerp(.085, .098, v(o)) * k; top = lambda o: neckline(c, o, .045, .6)
    f = lambda o: rmin(rmin(o.x - xr(o), xl(o) - o.x, .012), rmin(o.z - z['waist'] + .012 * k, top(o), .012), .01) - .5 * (o.y > c.ym) - .5 * o.armw
    yk = lambda o: smin((.40 - o.at) * .24, o.z - z['sh'] + .02 * k - .55 * np.clip(.17 * k - o.ax, 0, 1), neckline(c, o, .02, .6)); cfd = lambda o: smin(o.arm - 1.52, 2.0 - o.arm) * .26; o = c.co(q)
    P.add(L, hide(q, smax(f(o), yk(o), cfd(o))))
    pn = panel(P, q, f(o), L, pipe=B, r=.0036, stitch=0 if c.f else .012 * k, sel=lambda p: p[:, 1] < c.ym)
    bt = Under(noarm(pn))
    for i in range(5):
        for s, e in ((0, .026), (1, -.026)):
            zz = lerp(z['waist'] + .035 * k, z['neck'] - .142 * k, i / 4); w = ss(z['waist'] - .02 * k, z['neck'] - .10 * k, zz); x = (lerp(.085, .098, w) if s else lerp(-.020, -.118, w)) * k + e * k; t, h, _ = bt.t.rays(A([x, -.5, zz]), A([0, 1, 0]))
            if h[0] >= 0: p = A(x, -.5 + t[0], zz); n = bt.near(p[None])[1][0]; b = place(button(.0115 * k, .0045), p, n); P.add(T, bt.bind(b, p), 30)
    # shoulder yoke with strap, sleeve cuffs
    panel(P, q, yk(o), B, .0025, .004, L, .0028, .010 * k); cf = panel(P, q, cfd(o), B, .0055, .0065, L, .003, back=1); cu = Under(join([q, cf]))
    for i, t in enumerate((1.62, 1.75, 1.88)): wrapstrap(P, c, cu, t, .019 * k, L, S, .02 + .01 * i)
    wrapstrap(P, c, base, .47, .026 * k, B, S, .98)
    # tails
    fl = .16; U = c.u('legs'); up = Under(noarm(q)); hz = lambda a: lerp(.60, .40, ss(20, 150, np.abs(a))) * k
    for a0, a1, off in ((-16, 176, .010), (-176, 6, .004)): s = skirt(c, up, belt - .012 * k, hz, (a0, a1), flare=fl, off=off, L=.042, ease=1.16, clear=.044, steps=150); P.add(L, rim_of(s, 0, .006), 50, dirt=.7); P.add(B, lining(s, .006), 50, dirt=.7); beads(P, s, B, sel=lambda p: p[:, 2] < belt - .06, r=.0028, step=.03)
    # collar
    g, D, a = collar(c, q, .092, .008, (-10, 338), rows=5, belly=.004); P.add(L, rim_of(g, 99, .005)); cl = Under(g); n = c.J['neck']; beads(P, g, B, r=.0026)
    for i, h in enumerate((.32, .72)):
        r = int(round(h * 5)); m = len(a); pts = g.p[r * m:(r + 1) * m]; st = Strap(cl, np.r_[pts[2:-1:2], pts[-1:]], .019 * k, .0038, .001, tight=4, smooth=False); st2 = straps_with_buckle(P, st, .93 - .03 * i, B, S, ends=(0, 0), hole=0)
    # belts
    w = Under(join([noarm(q)])); b1 = loop(w, c, belt, .058 * k, .005, lift=.013); P.add(B, b1.bind(b1.body())); x = .47; P.add(S, b1.bind(b1.put(buckle(.062 * k, .070 * k, .0036), x))); P.add(T, b1.bind(b1.studs(22, .0036, .0022, .021 * k))); P.add(T, b1.bind(b1.studs(22, .0036, .0022, -.021 * k)))
    b2 = loop(Under(join([noarm(q), b1.bind(b1.body())])), c, belt - .055 * k, .030 * k, .0045, tilt=-.10 * k, lift=.016); straps_with_buckle(P, b2, .42, L, S)
    return P
@wear('longcoat', 'legs')
def _(c): P, q = simple_trousers(c, 'Secondary.suede', knee='Secondary.hide', belt='Secondary.hide'); u = Under(q); return P
@wear('longcoat', 'hands')
def _(c): P, q, u = simple_gloves(c, 'Secondary.hide', 1.72, 1., .003, .007, strap='Primary.leather'); [wrapstrap(P, c, u, t, .016 * c.k, 'Primary.leather', 'Metal.steel', .5) for t in (1.80,)]; return P
@wear('longcoat', 'feet')
def _(c): P, q, u = simple_boots(c, 'Secondary.hide', 'Fixed.leather', 1.20, (1.34, 1.50, 1.66, 1.82), 'Primary.leather', 'Metal.steel', .10, 'Primary.leather', None, 'Primary.leather', heel=.032, point=.34, folds=.005); return P
