"""hunt_boreas : the North Wind. Nine metres of white-grey feathers, a scaled breast, a raptor's skull with swept horns, a tail that ends in a brush."""
from beast import *
S = dict(hip=(0, 1.30, 2.42), mid=(0, .15, 2.50), sh=(0, -1.30, 2.62), rib=(0, -.55, 2.15), nk1=(0, -1.95, 3.12), nk=(0, -2.12, 3.82), nose=(0, -3.5, 3.50), jaw0=(0, -2.40, 3.52), jaw1=(0, -3.3, 3.25), t=[(0, 1.75, 2.42), (0, 2.45, 2.28), (0, 3.2, 2.06), (0, 4.0, 1.86), (0, 4.8, 1.80), (0, 5.6, 1.98)],
    f0=(.55, -1.05, 2.25), f1=(.76, -.62, 1.36), f2=(.74, -1.02, .62), f3=(.76, -1.20, .10), h0=(.42, 1.15, 2.20), h1=(.74, .72, 1.30), h2=(.68, 1.62, .78), h3=(.70, 1.34, .10), e0=(.2, -2.3, 4.0), e1=(.4, -1.9, 4.3))
H = 2.42; L = 2.6; HO, HP, HK = A([0, -2.18, 3.78]), 16, 1.42      # head origin and pitch
def hd(p): return A(p, float) @ E(HP).T * HK + HO
def hi(P): return (P - HO) @ E(HP) / HK
W0, W1, W2, W3 = v3(.80, -1.05, 2.86), v3(1.20, .42, 3.06), v3(1.24, -1.25, 2.66), v3(1.20, .10, 2.12)
def winga(t, flap=0., tw=0.):
    """0 folded .. 1 spread, flap degrees up"""
    q = lambda a: a * t; a1, a2, a3 = q(-58), q(70), q(-80); o = {'wing_0_L': (0, 0, -88 * t - flap)}; o['wing_1_L'] = (a1, 0, 0); o['wing_2_L'] = (a2 - a1, 0, 0); o['wing_3_L'] = (a3 - a2, 0, 0)
    for i, a in enumerate((-82, -73, -63, -52, -41, -30)): o[f'pri_{i + 1}_L'] = (q(a) - a3 + tw * (i - 1), 0, 0)
    for i, a in enumerate((-20, -11, -4, 3)): o[f'sec_{i + 1}_L'] = (q(a) - a2, 0, 0)
    return pose(o, {k[:-1] + 'R': (v[0], -v[1], -v[2]) for k, v in o.items()})
def head_field(q):
    s = np.abs(q[:, :1]) * v3(1, 0, 0) + q * v3(0, 1, 1); f = sm([ell(q, (0, -.22, .05), (.235, .34, .235)), Sweep([(0, -.02, -.06), (0, -.40, -.01), (0, -.70, .00)], [(.19, .20, .17), (.21, .17, .15), (.145, .12, .09)])(q)], .10)
    f = smin(f, cone(s, (.075, -.72, .145), (.215, -.30, .215), .035, .062), .05); f = smin(f, cone(s, (.215, -.30, .20), (.235, -.02, .14), .05, .04), .06); f = smin(f, ell(s, (.155, -.30, -.085), (.075, .20, .11)), .07)          # brow, temple, cheek
    f = ssub(f, sph(s, (.232, -.455, .088), .078), .030); f = smin(f, torus(s, (.205, -.455, .085), (1, -.25, .1), .066, .014), .02); return f + .004 * fbm(q, 9, 3)
BEAK = Sweep([(0, -.56, .035), (0, -.76, .040), (0, -.95, -.015), (0, -1.05, -.12), (0, -1.045, -.235)], [(.150, .125, .075), (.112, .118, .060), (.070, .080, .050), (.036, .040, .035), (.006, .008, .008)])
JAW = Sweep([(0, -.12, -.155), (0, -.45, -.150), (0, -.74, -.128), (0, -.93, -.125)], [(.150, .050, .065), (.120, .038, .060), (.068, .028, .042), (.010, .014, .014)])
@model('monsters/hunt_boreas')
def boreas():
    own('Skin', 'fur', '#9b9fa8', .95); own('Shank', 'scales', '#5c6068', .9, nk=1.3); own('Breast', 'horn', '#e4e6ea', .85, nk=.6); own('Beak', 'horn', '#34373d', .8, nk=.45); own('HornB', 'horn', '#8a8d92', 1., nk=.7); own('Feather', 'feather', '#ffffff', .72, cut=.4, two=True, nk=1.2); own('CFur', 'furcard', '#ffffff', .8, cut=.35, two=True)
    ex = []
    for s, k in (('L', 1), ('R', -1)):
        m = lambda p: A(p, float) * v3(k, 1, 1); ex += [('wing_0_' + s, 'chest', m(W0), m(W0) + [0, .1, 0]), ('wing_1_' + s, 'wing_0_' + s, m(W0), m(W1)), ('wing_2_' + s, 'wing_1_' + s, m(W1), m(W2)), ('wing_3_' + s, 'wing_2_' + s, m(W2), m(W3))]
        for i in range(6): p = W2 + (W3 - W2) * (.94 - .175 * i); ex.append((f'pri_{i + 1}_{s}', 'wing_3_' + s, m(p), m(p + [0, 1.5, -.3])))
        for i in range(4): p = W2 + (W1 - W2) * (.12 + .25 * i); ex.append((f'sec_{i + 1}_{s}', 'wing_2_' + s, m(p), m(p + [0, 1.2, -.3])))
        ex.append(('crest_' + s, 'head', m(hd((.13, -.10, .2))), m(hd((.25, .5, .45)))))
    rg = beast_rig(S, 5, ex, {'tail_3': (90, 9, 0), 'tail_4': (70, 8, 0), 'tail_5': (55, 7, 0), 'crest_L': (240, 12, 0), 'crest_R': (240, 12, 0)}, ears=False)
    # ---- trunk
    neck = [(0, -1.05, 2.45), (0, -1.70, 2.72), (0, -2.02, 3.20), (0, -2.10, 3.62), (0, -2.22, 3.84)]; tail = [(0, 1.35, 2.38)] + S['t']
    tr = Sweep([(0, 1.85, 2.36), (0, 1.25, 2.28), (0, .45, 2.18), (0, -.45, 2.12), (0, -1.15, 2.22), (0, -1.60, 2.38)], [(.36, .36, .38), (.66, .58, .64), (.66, .66, .72), (.82, .72, .98), (.80, .68, .98), (.50, .50, .64)])
    nk = Sweep(neck, [(.62, .54, .74), (.54, .46, .64), (.43, .40, .46), (.35, .34, .36), (.27, .26, .28)]); tl_ = Sweep(tail, [(.36, .36, .36), (.29, .27, .27), (.20, .19, .19), (.15, .145, .145), (.115, .11, .11), (.09, .085, .085), (.055, .05, .05)])
    fu = Sweep([(.40, -1.10, 2.50), (.60, -.98, 2.05), (.76, -.62, 1.36)], [(.32, .44, .44), (.28, .40, .36), (.19, .22, .21)], (0, -1, 0)); fl = Sweep([(.76, -.62, 1.40), (.75, -.86, 1.02), (.74, -1.02, .62), (.755, -1.12, .30)], [(.19, .21, .22), (.18, .20, .20), (.128, .135, .135), (.130, .15, .14)], (0, -1, 0))
    hu = Sweep([(.34, 1.25, 2.30), (.58, 1.02, 1.85), (.74, .72, 1.30)], [(.36, .60, .54), (.34, .56, .50), (.21, .25, .23)], (0, -1, 0)); hl = Sweep([(.74, .74, 1.34), (.71, 1.18, 1.06), (.68, 1.62, .78)], [(.21, .25, .26), (.18, .19, .26), (.115, .12, .14)], (0, -1, 0)); hm = Sweep([(.68, 1.63, .80), (.69, 1.50, .45), (.70, 1.36, .20)], [(.120, .135, .14), (.112, .13, .12), (.13, .15, .15)], (0, -1, 0))
    ftf = lambda s: toes(s, S['f3'], .0, .125, .60, (-34, 0, 34), .36, yaw=8); fth = lambda s: toes(s, S['h3'], .0, .125, .58, (-32, 0, 32), .34, yaw=8)
    def f(P):
        s = sym(P); t = smin(tr(P), nk(P), .22); t = smin(t, tl_(P), .16); t = smin(t, ell(s, (.42, -.95, 2.42), (.30, .52, .44)), .14); a = smin(fu(s), smin(fl(s), ell(s, (.80, -.66, 1.36), (.10, .12, .13)), .07), .10); a = smin(a, ftf(s), .06); h = smin(hu(s), smin(hl(s), smin(hm(s), sph(s, (.68, 1.70, .80), .125), .05), .05), .10); h = smin(h, fth(s), .06); return smin(smin(t, a, .13), h, .15) + .010 * fbm(P, 3.2, 3)
    body_ = sdf(f, (-1.1, -2.45, -.02), (1.1, 5.7, 4.2), .076, .42)
    rg.wskin(body_, ['body', 'chest', 'neck_1', 'neck_2', 'head'] + [f'tail_{i}' for i in range(1, 6)] + [a + b + c for a in ('fore', 'hind') for b in ('_up', '_lo', '_ft') for c in ('_L', '_R')] + [f'toe_{a}_{b}' for a in 'fh' for b in 'LR'], 6, .05, 5, {'body': 1.7, 'chest': 1.8, 'neck_1': 1.3}); ribs(rg, body_, (0, -.5, 2.1), (.9, .9, .8))
    low = lambda c: np.where(c[:, 1] < .2, 1.42, 1.18) - c[:, 2]; legs, body_ = body_.split(~((low(body_.cen()) > 0) & (np.abs(body_.cen()[:, 0]) > .3)), 'Skin'); legs.mat = 'Shank'
    legs = uvflow(legs, [([(q * .75, -.8, 1.5), (q * .74, -1.02, .62), (q * .76, -1.15, .12)], (0, -1, .1)) for q in (1, -1)] + [([(q * .74, .9, 1.25), (q * .68, 1.62, .78), (q * .70, 1.40, .12)], (0, -1, .1)) for q in (1, -1)], .62); legs.paint(lambda P, N: (.55 + .55 * ssm(.0, 1.2, P[:, 2]))[:, None] * v3(1., 1., 1.02))
    body_ = uvflow(body_, [(neck[::-1] + [(0, -.2, 2.3), (0, 1.2, 2.35)] + S['t'], UPZ), ], .9); body_.paint(lambda P, N: (v3(.95, .97, 1.) * (1 - .45 * ssm(1.9, 3., P[:, 2]) * (P[:, 1] > -1.6) * (P[:, 1] < 2.2))[:, None]) * .8)
    # ---- head
    lo, hi_ = v3(-.52, -3.75, 2.85), v3(.52, -1.85, 4.45); hf = lambda P: head_field(hi(P)) * HK; head = sdf(hf, lo, hi_, .032, .55, 'Skin'); head = uvbox(head, .6); rg.w1(head, 'head'); head.paint(v3(.70, .71, .74)).paint(lambda P, N: (1 - .90 * np.exp(-((np.abs(hi(P)) - v3(.20, .47, .085)) ** 2).sum(1) / .009))[:, None])
    bk = sdf(lambda P: ssub(BEAK(hi(P)), cone(np.abs(hi(P)) * v3(1, 0, 0) + hi(P) * v3(0, 1, 1), (.108, -.68, .075), (.10, -.74, .070), .018), .012) * HK, lo, hi_, .024, .32, 'Beak'); bk = uvflow(bk, [([hd(p) for p in ((0, -.3, 0), (0, -.76, .02), (0, -1.0, -.03), (0, -1.05, -.24))], UPZ)], .4); rg.w1(bk, 'head'); bk.paint(lambda P, N: (.75 + .9 * ssm(-.60, -.72, hi(P)[:, 1]) * (1 - ssm(-.86, -1.04, hi(P)[:, 1])))[:, None])
    jw = sdf(lambda P: JAW(hi(P)) * HK, lo, hi_, .028, .35, 'Beak'); jw = uvflow(jw, [([hd(p) for p in ((0, 0, -.16), (0, -.5, -.15), (0, -.95, -.12))], UPZ)], .4); rg.w1(jw, 'jaw'); mouth = gm(ball((0, 0, 0), (.09, .26, .03), 'x', 7, 10), 'Skin').move(0, -.50, -.115); mouth.xf(E(HP) * HK, HO).paint(v3(.35, .16, .15)); rg.w1(mouth, 'jaw'); ms = [body_, legs, head, bk, jw, mouth]
    for q in (1, -1):
        e = eyeball(hd((q * .188, -.452, .085)), .062, E(HP) @ v3(q * .86, -.5, .02), 1); ms.append(rg.w1(e, 'head')); n = 'LR'[q < 0]
        h1 = horn([hd(p) for p in ((q * .135, -.18, .20), (q * .22, .08, .36), (q * .33, .42, .42), (q * .40, .78, .34), (q * .39, 1.06, .40))], np.array([.092, .078, .058, .034, .006]), 'HornB', 12, 26, 1., ridge=.10, rk=11); ms.append(rg.w1(h1, 'head')); h2 = horn([hd(p) for p in ((q * .20, -.12, .02), (q * .30, .06, .06), (q * .36, .30, .02), (q * .35, .48, .07))], np.array([.052, .044, .026, .005]), 'HornB', 8, 14, 1., ridge=.08, rk=6); ms.append(rg.w1(h2, 'head'))
    # ---- breast scales: thick keeled plates, big in the middle
    sc = scale_proto('Breast', nx=3, ny=3)
    Pn = lambda c: ((-(c[:, 1] + .72) + .55 * (2.1 - c[:, 2])) > .0) & (c[:, 2] < 3.25 - .5 * np.abs(c[:, 0])) & (np.abs(c[:, 0]) < .56) & (c[:, 2] > 1.05) & (c[:, 1] < -.2)
    Q, nn, Sz = surf_rows(f, lambda z: -1.25 - .55 * ssm(2.6, 3.3, z), 3.42, 1.16, lambda z: .135 + .085 * ssm(3.4, 2.3, z) - .06 * ssm(1.7, 1.2, z), lambda z: 74, lambda z: .72 + .2 * ssm(3.3, 2.5, z) - .25 * ssm(1.8, 1.2, z)); d = v3(0, .22, -1) + 0 * Q; d = unit(d - (d * nn).sum(1, keepdims=True) * nn); rr = np.random.RandomState(3); g0 = G(Q, np.zeros((1, 3), int), n=nn); rg.wnear(g0, body_)
    st = stamp(sc, Q - d * Sz[:, None] * .25 + nn * .012, unit(d + nn * .20), nn, np.c_[Sz * 1.12, Sz * 1.38, Sz] * (1 + .05 * rr.randn(len(Q), 1)), g0.w); st.paint(np.repeat((1 + .12 * rr.randn(len(Q), 1)) * (v3(.90, .93, 1.) * (1 - .40 * ssm(.45, .95, np.abs(nn[:, :1])))), st.per, 0)); ms.append(st)
    # ---- feathers
    white, grey, slate = v3(.86, .89, .94), v3(.36, .395, .47), v3(.055, .064, .090)
    flow = lambda P: np.where((P[:, 2] > 2.62)[:, None] & (P[:, 1] < -1.5)[:, None], v3(0, .55, -1.), v3(0, 1, -.22)) + np.where((P[:, 1] > 1.7)[:, None], v3(0, .6, .1), v3(0, 0, 0)) - np.c_[0 * P[:, 0], 0 * P[:, 0], .55 * ((P[:, 2] < 2.2) & (P[:, 1] < 1.8))]
    def tone(P, N):
        k = ssm(2.0, 2.95, P[:, 2]) * (1 - .6 * ssm(-1.4, -2.0, P[:, 1])); b = .5 + .5 * np.sin(P[:, 1] * 9 + 2 * np.sin(P[:, 0] * 4)); c = white * (1 - k)[:, None] + grey * k[:, None]; return c * (.86 + .16 * b)[:, None]
    ms += [coat(body_, .205, .60, .26, flow, 'Feather', [4, 5, 6], 8, lambda c: (~Pn(c)) & (c[:, 1] > -1.35) & (c[:, 1] < 1.9) & (c[:, 2] > 1.25), tone, np.random.RandomState(5), .10, .0, .17, .07, ny=3, root=.42)]
    ms += [coat(body_, .150, lambda P: .42 + .26 * ssm(3.7, 2.8, P[:, 2]), lambda P: .125 + .05 * ssm(3.7, 2.8, P[:, 2]), lambda P: v3(0, .75, -.8) + np.c_[P[:, 0] * .6, 0 * P[:, 0], 0 * P[:, 0]], 'Feather', [6, 7, 6, 5], 8, lambda c: (~Pn(c)) & (c[:, 1] <= -1.30) & (c[:, 2] > 2.2), lambda P, N: white * (.92 + .14 * N[:, 2:]), np.random.RandomState(6), .16, .0, .24, .08, ny=3, root=.45)]
    ms += [coat(body_, lambda P: .13 - .03 * ssm(2, 5, P[:, 1]), .36, .15, lambda P: v3(0, 1, -.1), 'Feather', [4, 5, 6], 8, lambda c: (c[:, 1] >= 1.9) & (c[:, 1] < 5.0), lambda P, N: (white * .92 * (1 - .35 * ssm(.2, 1, N[:, 2:]))), np.random.RandomState(7), .10, .0, .17, .05, nx=1, ny=3, root=.45)]
    lg = lambda c: (np.abs(c[:, 0]) > .3) & (c[:, 2] <= 1.75) & (c[:, 1] > -1.2); ms += [coat(cat([body_, legs.keep(legs.cen()[:, 2] > .92).m('Skin')]), .135, .56, .21, (0, .32, -1), 'Feather', [6, 7, 5], 8, lg, lambda P, N: white * .86, np.random.RandomState(9), .15, 0, .16, .08, ny=3, root=.40)]
    fm = lambda P: np.where((np.abs(hi(P)[:, 0]) < .3)[:, None], v3(0, 1, 0), v3(0, 1, 0)) @ E(HP).T; hq = lambda c: (hi(c)[:, 1] > -.60) & (np.linalg.norm(np.abs(hi(c)) - v3(.215, .46, .09), axis=1) > .105); ms += [coat(head, .062, lambda P: .15 + .22 * ssm(-.55, .10, hi(P)[:, 1]), lambda P: .055 + .03 * ssm(-.5, .1, hi(P)[:, 1]), fm, 'Feather', [4, 5, 6], 8, hq, lambda P, N: white * (.98 - .5 * ssm(.35, .95, N[:, 2:])) * (1 - .55 * np.exp(-((np.abs(hi(P)) - v3(.19, .40, .10)) ** 2).sum(1, keepdims=True) / .016)), np.random.RandomState(10), .16, .012, .20, .05, nx=1, ny=2, root=.55)]
    # crest and beard: long narrow plumes
    rs = np.random.RandomState(11); cr = []
    for q in (1, -1):
        k = 11; u = np.linspace(0, 1, k); p = np.array([hd((q * (.05 + .16 * x), -.30 + .30 * x, .245 - .05 * x)) for x in u]); d = np.array([E(HP) @ unit(v3(q * (.06 + .34 * x), 1, .34 - .42 * x)) for x in u]); g = cards(p, d, np.array([E(HP) @ v3(q * .35, -.5, 1)] * k), .55 + .42 * np.sin(u * 2.4) * (1 + .1 * rs.randn(k)), .11, 'Feather', [0, 1, 2, 3, 4, 0, 1, 2, 3, 4, 5], bend=.22, rgb=np.array([slate * 2.2 if i % 3 else white for i in range(k)]), raise_=.15, rs=rs, ny=5, root=.6, tipc=v3(.35, .36, .40)); cr.append(rg.w1(g, 'crest_' + 'LR'[q < 0]))
    k = 26; p = np.array([hd((rs.randn() * .07, -.55 + .60 * i / k, -.185 + rs.randn() * .01)) for i in range(k)]); cr.append(rg.w1(cards(p, np.array([v3(rs.randn() * .12, .55 + .2 * i / k, -1) for i in range(k)]), np.array([v3(math.sin(i * 2.4), -.6 * math.cos(i * 2.4), -.2) for i in range(k)]), .22 + .30 * np.linspace(0, 1, k), .085, 'Feather', rs.choice([6, 7], k), rgb=white * .95, rs=rs, ny=3), 'jaw')); ms += cr
    # ---- wings, folded along the flank
    arm = tubeg([W0, W0 + (W1 - W0) * .5 + [.05, 0, .05], W1, ], [.20, .16, .12], 'Skin', 9, 8, tile=.8); rg.w1(arm, 'wing_1_L'); fa = tubeg([W1, (W1 + W2) / 2 + [.02, 0, -.02], W2], [.12, .125, .10], 'Skin', 9, 8, tile=.8); rg.w1(fa, 'wing_2_L'); hn = tubeg([W2 + [0, -.03, .02], (W2 + W3) / 2, W3], [.11, .085, .04], 'Skin', 8, 7, tile=.8); rg.w1(hn, 'wing_3_L'); wl = [arm, fa, hn]
    out = v3(1, .02, .25)
    def row(n, a, b, d0, d1, l0, l1, w, cols, c0, c1, bones, off, seed, bend=.05, tipc=1., raise_=.02, ny=5, jit=.02, side=0.):
        r = np.random.RandomState(seed); u = (np.arange(n) + .5) / n; p = a + (b - a) * u[:, None] + out * off + r.randn(n, 3) * .012; d = d0 + (d1 - d0) * u[:, None] + r.randn(n, 3) * jit; g = cards(p, d, out + r.randn(n, 3) * .04, (l0 + (l1 - l0) * u) * (1 + .05 * r.randn(n)), w, 'Feather', r.choice(cols, n), bend=bend, cup=.12, rgb=(c0 + (c1 - c0) * u[:, None]) * (1 + .13 * r.randn(n, 1)), tipc=tipc, raise_=raise_, rs=r, ny=ny, root=.5, side=side, nmix=.4)
        bi = [rg.id[bones[min(len(bones) - 1, int(x * len(bones)))]] for x in u]; w_ = np.zeros((n, len(rg.names))); w_[np.arange(n), bi] = 1; g.w = np.repeat(w_, g.per, 0); wl.append(g)
    for a_, sp in ((arm, .16), (fa, .13), (hn, .11)): wl.append(coat(a_, sp, .40, .19, v3(.10, 1, -.55), 'Feather', [4, 5, 6], 8, lambda c: c[:, 1] < 9, lambda P, N: white * (.95 - .2 * ssm(.2, 1, N[:, 2:])), np.random.RandomState(21), .10, .0, .22, .08, nx=1, ny=3, root=.45))
    PR = [f'pri_{i}_L' for i in range(1, 7)]; SE = [f'sec_{i}_L' for i in range(1, 5)]; pale = grey * 1.2
    row(12, W3 + [0, .02, 0], W2 + [0, .15, -.05], v3(.02, 1, -.30), v3(.03, 1, -.52), 3.7, 2.9, .46, [0, 1, 2, 3], slate * .8, slate * 1.25, PR, .0, 1, .06, v3(.75, .75, .8), ny=6, side=-.03)
    row(12, W2 + [0, .05, .0], W1 + [0, .0, .02], v3(.03, 1, -.50), v3(-.02, 1, -.34), 2.6, 2.2, .44, [0, 1, 2, 3], slate * 1.15, slate * 1.7, SE, .07, 2, .08, v3(1.5, 1.5, 1.45), ny=5)
    row(15, W2 + [0, .0, .05], W1 + [0, .1, .06], v3(.04, 1, -.50), v3(0, 1, -.30), 1.65, 1.4, .40, [4, 5, 3], slate * 1.9, grey * .62, SE, .13, 3, .10, v3(1.6, 1.6, 1.5), ny=4)
    row(12, W3 + [0, -.2, .02], W2 + [0, .0, .02], v3(.03, 1, -.42), v3(.04, 1, -.55), 1.5, 1.35, .38, [4, 5, 3], slate * 1.2, slate * 2., PR, .08, 4, .10, v3(1.4, 1.4, 1.35), ny=4)
    row(17, W2 + [0, -.06, .08], W1 + [0, .1, .11], v3(.05, 1, -.50), v3(0, 1, -.28), 1.05, .95, .32, [4, 5, 6], grey * .55, grey * .9, SE, .19, 5, .12, v3(1.35, 1.35, 1.3), .05, ny=3)
    row(20, W2 + [0, -.12, .10], W1 + [0, .05, .14], v3(.06, 1, -.42), v3(0, 1, -.2), .58, .60, .22, [4, 5, 6], grey * .9, white * .85, ['wing_2_L'], .22, 6, .14, 1., .10, ny=3, jit=.06)
    row(16, W2 + [.02, -.14, -.02], W3 + [0, -.3, .04], v3(.03, 1, -.62), v3(.05, 1, -.42), .62, .7, .23, [4, 5, 6], white * .8, grey, ['wing_3_L'], .14, 7, .14, 1., .08, ny=3, jit=.05)
    row(26, W0 + [-.2, -.25, .02], W1 + [-.25, .25, .10], v3(.12, 1, -.22), v3(-.02, 1, -.30), .85, 1.15, .30, [4, 5, 6], white * .85, grey, ['wing_1_L'], .16, 8, .16, v3(.8, .8, .82), .14, ny=3, jit=.08)
    row(20, W0 + [-.05, -.32, -.08], W1 + [-.12, .0, .02], v3(.15, 1, -.42), v3(.02, 1, -.34), .62, .8, .26, [4, 5, 6], white * .95, pale, ['wing_1_L'], .24, 9, .16, 1., .14, ny=3, jit=.09)
    ms += wl + [g.mirror(rg) for g in wl]
    # ---- tail brush
    k = 58; u = rs.rand(k) ** .8; tp = [tl_.at(.86 + .14 * x, rs.rand() * 360) for x in u]; p = np.array([a for a, _ in tp]); n = np.array([b for _, b in tp]); d = unit(v3(0, 1, .22) + n * (.20 + .25 * rs.rand(k, 1))); g = cards(p, d, n, .75 + .55 * rs.rand(k), .15 + .07 * rs.rand(k), 'Feather', rs.choice([6, 7, 6, 3], k), rgb=np.where(rs.rand(k, 1) < .3, slate * 2.4, white * .95), bend=.12, raise_=.05, rs=rs, ny=4, tipc=v3(.55, .57, .62), root=.5); ms.append(rg.w1(g, 'tail_5'))
    # ---- claws
    for q in (1, -1):
        s = 'LR'[q < 0]
        for k, b in (('f3', 'toe_f_'), ('h3', 'toe_h_')): c = claws(S[k], 0, .125, .60 if k == 'f3' else .58, .36, (-34, 0, 34) if k == 'f3' else (-32, 0, 32), .35, 8); ms += [rg.w1(x if q > 0 else x.mirror(), b + s) for x in c]
    ms = finish(ms, 5., 1.1, rays=26)
    # ---- movement
    A_ = pose(winga(0)); wf = lambda t: {'wing_0_L': (0, 0, -2.2 * sin(2 * pi * t * 2 - .6)), 'wing_0_R': (0, 0, 2.2 * sin(2 * pi * t * 2 - .6)), 'pri_1_L': (1.5 * sin(2 * pi * t), 0, 0), 'pri_1_R': (1.5 * sin(2 * pi * t), 0, 0), 'crest_L': (3 * sin(4 * pi * t), 0, 0), 'crest_R': (3 * sin(4 * pi * t), 0, 0)}
    acts = dict(idle=idle4(H, 6., 5, 1., 14, wf, 5), walk=walk4(H, 1.7, 1.9, 'walk', .13, 5, 1., 1., wf))
    wx = lambda d: (lambda k: winga(*d[k]) if k in d else {}); acts['attack'] = bites(H, 5, .26, 1.1, 1.3, extra=dict(wind=winga(.10), hit=winga(.16)), claw=0)
    acts['special'] = keys([(0, F4), (.5, pose(F4, {'@body': (0, .1 * H, -.10 * H), 'neck_1': (14, 0, 0), 'neck_2': (8, 0, 0)}, winga(.35, -10))), (1.2, pose(F4, {'body': (-14, 0, 0), '@body': (0, .06 * H, .02 * H), 'neck_1': (-10, 0, 0), 'neck_2': (-8, 0, 0), 'head': (8, 0, 0), 'jaw': (12, 0, 0), '>fL': (0, 0, .05, 0)}, winga(1., 38))), (2.1, pose(F4, {'body': (-18, 0, 0), '@body': (0, .06 * H, .03 * H), 'neck_1': (-16, 0, 0), 'neck_2': (-12, 0, 0), 'head': (12, 0, 0), 'jaw': (28, 0, 0), '>fL': (0, .2, .55, -40), '>fR': (0, .2, .55, -40)}, winga(1., 50))), (2.41, pose(F4, {'body': (6, 0, 0), '@body': (0, -.16 * H, -.10 * H), 'neck_1': (14, 0, 0), 'neck_2': (8, 0, 0), 'head': (-14, 0, 0), 'jaw': (32, 0, 0)}, winga(.92, -26, 8))), (2.6, pose(F4, {'body': (4, 0, 0), '@body': (0, -.12 * H, -.08 * H), 'neck_1': (10, 0, 0), 'head': (-8, 0, 0), 'jaw': (18, 0, 0)}, winga(.8, -30, 10))), (3.0, F4)], over=lambda t: {'wing_3_L': (3 * shake(t, 9) * pulse(t, 1.2, 2.2, .2), 0, 0), 'wing_3_R': (3 * shake(t, 9) * pulse(t, 1.2, 2.2, .2), 0, 0)})
    acts['hit'] = hits(H, 5, .55); acts['die'] = dies(H, 1.06, 5, 2.6, 13, 37, .20, wx({.2: (.4, 20), .5: (.3, 0), .8: (.45, -10), 1.: (.55, -16)})); acts['slam'] = slam4(H, L, 3., 34, 5, wx(dict(crouch=(.15, 0), up=(.85, 40), down=(.7, -14)))); acts['sweep'] = sweep4(H, 2.7, 5, 1, wx(dict(wind=(.2, 0), hit=(.42, 6))), tk=1.5); acts['enrage'] = roar4(H, 2.8, 5, wx(dict(wind=(.1, 0), roar=(.95, 30))), 10, 24)
    return ms, rg, acts
