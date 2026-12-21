from .gearlib import *
from .set_ragged import tw, flap, tassel
from .set_ronin import sph_m
PAL['hype'] = dict(Primary=m_('#efe8da', .75, detail='weave', scale=.10), Secondary=m_('#d63a6e', .7, detail='knit', scale=.10), Metal=m_('#b9bec8', .2, 1., detail='scratch', scale=.2), Trim=m_('#e0aa3c', .25, 1., detail='scratch', scale=.2), Glow=m_('#7ff0ff', .3, emit='#35dcff', estr=3.0))
def meander(f, C, h, off, mat='Trim', n=14, r=.0028, closed=True):
    """key pattern running along path C"""
    C = resample(np.r_[C, C[:1]] if closed else C, n * 6 + 1); pat = [(0, -1), (0, 1), (.70, 1), (.70, -.25), (.38, -.25), (.38, .35)]; P_ = []; cum = np.linspace(0, len(C) - 1, n + 1)
    ms = []
    for i in range(n):
        k0, k1 = cum[i], cum[i + 1]; pts = []
        for x, y in pat + [(.70, -1) if False else (.38, .35)]:
            k = k0 + (k1 - k0) * x; a = int(min(k, len(C) - 2)); p = C[a] + (C[a + 1] - C[a]) * (k - a); T = unit(C[a + 1] - C[a]); N = unit(grad(f, p[None], 3e-3))[0]; S1 = np.cross(N, T); pts.append(p + S1 * y * h)
        pts = snap(f, np.array(pts[:-1])); pts = pts + unit(grad(f, pts, 3e-3)) * off; ms.append(tube(resample_lin(pts, 11), r, 4, mat))
    return ms
@piece('hype', 'body')
def _():
    ms = [skin_torso(lambda c: (c[:, 2] > 1.30) | (c[:, 2] < 1.15)), skin_arms(.9)]
    jf = lambda P: .017 + .007 * fold(P, (.3, .1, 1), 11, 1, .6, 12) + .016 * np.exp(-((P[:, 2] - 1.155) / .022) ** 2)
    op = lambda P: np.where(P[:, 1] < 0, np.abs(P[:, 0]) - (.012 + .20 * np.maximum(0, P[:, 2] - 1.30)), .05)
    j = sheet(body, jf, [op, lambda P: 1.52 - P[:, 2] + .5 * np.maximum(0, np.abs(P[:, 0]) - .08), lambda P: P[:, 2] - 1.115, lambda P: .10 - np.where(isarm(P), armt(P), -1)], dec=.6); ms += hems(j, .0045, 'Trim', lambda P: (P[:, 1] < -.02) & (np.abs(P[:, 0]) < .12)) + [j.solidify(.005)]
    # balloon sleeves in the accent colour with ribbed cuffs
    s = sleeve(lambda P, t: .010 + .046 * np.sin(np.clip(t / 1.72, 0, 1) * np.pi) ** .7 * sstep(0, .5, t) + .010 * fold(P, ADIR, 11, 1, .8, 3) * sstep(.1, .4, t), .02, 1.62, .004, 'Secondary', r=.15); ms.append(s); fa = lambda P: arm(sym(P)); ms += both(*[ringm(fa, E_ + FD * (.150 + .012 * i), FD, .0072, .013, 'Primary', 26, r=.12) for i in range(3)])
    q = [ringm(lambda P: arm(sym(P)) - .034, S_ + ADIR * z, ADIR, .005, .022, m, 30, r=.16) for z, m in ((.13, 'Glow'), (.150, 'Trim'))]; ms += both(*q)
    # draped top beneath, gold chain
    tp = shell(lambda P: .007 + .005 * fold(P, (.8, 0, .7), 13, 1, .4, 7), [lambda P: arm_hole(P, .120, .100), neckline(.10, .06, .02, 1.45, 1.2), lambda P: P[:, 2] - 1.03], mat='Primary', g=(symaxis(.22, .0145), axis(-.19, .20, .0145), axis(.96, 1.52, .0165))); ms.append(tp)
    # hood lying on the back
    a = np.linspace(np.radians(52), np.radians(308), 26); rows = []
    for u in np.linspace(0, 1, 9): b_ = np.clip(-np.cos(a), 0, 1); r = .085 + .075 * np.sin(u * 2.4) * (.35 + .65 * b_) ; rows.append(np.stack([np.sin(a) * r * 1.05, -np.cos(a) * r + .024, 1.545 - .040 * u + .035 * np.sin(u * 3.1) - .075 * u * u * b_ - .02 * (1 - b_)], 1))
    h = grid(np.array(rows), mat='Primary'); h = h if (h.normals()[0][:, 2]).mean() > 0 else h.flip(); ms += [tw(x) for x in hems(h, .007, 'Secondary') + [h.solidify(.008)]]
    for s_ in (1, -1): p, n = at(lambda P: body(P) - jf(P), (s_ * .058, -.4, 1.45), (0, 1, 0)); ms += [tw(tube([p + n * .003, p + v3(s_ * .004, -.012, -.05), p + v3(s_ * .002, -.008, -.13)], .0038, 6, 'Trim', n=10)), tw(lathe([(.0045, -.012), (.0058, -.008), (.0058, .008), (.0045, .010)], 8, 'Metal').move(p + v3(s_ * .002, -.008, -.135)))]
    fc = lambda P: body(P) - .012; g = np.linspace(0, 1, 34); C = np.stack([.088 * np.cos(np.pi * (g * 1.5 - .25)) * -1, 0 * g, 0 * g], 1); L = resample([(-.085, .06, 1.505), (-.088, -.03, 1.475), (-.055, -.10, 1.39), (0, -.13, 1.325), (.055, -.10, 1.39), (.088, -.03, 1.475), (.085, .06, 1.505)], 30); L = snap(fc, L) + unit(grad(fc, snap(fc, L), 3e-3)) * .008
    ms += [tw(x) for x in chain_links(L, .0125, .0038, 'Trim')]; p, n = at(fc, (0, -.4, 1.300), (0, 1, 0)); ms += [tw(x) for x in lyre(p + n * .012, .036)]
    # asymmetric pleated chiton skirt
    sk = skirt(1.045, .56, .032, .065, 22, .0085, 0, 360, nu=108, nv=10, hem=lambda a: .16 * math.cos(math.radians(a - 60)) , mat='Primary', solid=False, seed=2); ms += hems(sk, .0045, 'Trim', lambda P: P[:, 2] < .85); ms.append(sk.solidify(.003))
    sk2 = skirt(1.045, .74, .040, .075, 12, .010, 175, 350, nu=48, nv=8, hem=lambda a: .10 * math.sin(math.radians(a * 2)), mat='Secondary', solid=False, seed=5); ms += hems(sk2, .004, 'Glow', lambda P: P[:, 2] < .9); ms.append(sk2.solidify(.004)); fb = lambda P: body(P) - .030
    ms.append(tw(ringm(fb, (0, .004, 1.045), (0, 0, 1), .024, .010, 'Secondary', 52, r=.4, prof='flat'))); ms += [tw(x) for x in meander(lambda P: body(P) - .040, ring_pts(lambda P: body(P) - .040, 1.045, 64), .0125, .002, 'Trim', 16)]
    return ms
def chain_links(C, L, r, mat):
    ms = []; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; n = int(d[-1] / (L * 1.35)); Q = resample_lin(C, n)
    for i in range(n - 1): t = unit(Q[i + 1] - Q[i]); a = np.arange(10) / 10 * 6.283; B = basis(t, v3(0, 0, 1) if i % 2 else v3(0, 1, .2)); ms.append(tube((Q[i] + Q[i + 1]) / 2 + np.cos(a)[:, None] * B[:, 2] * L * .88 + np.sin(a)[:, None] * B[:, 0] * L * .55, r, 5, mat, closed=True))
    return ms
def lyre(p, s):
    ms = []
    for k in (1, -1): t = np.linspace(0, 1, 14); ms.append(tube(p + np.stack([k * s * (.25 + .75 * np.sin(t * 2.6)) * (1 - .15 * t), 0 * t, s * (-1 + 2.3 * t)], 1) + v3(0, 0, 0), np.linspace(.0062, .0040, 14), 6, 'Trim', flat=.8))
    ms.append(tube([p + v3(-s * .95, 0, s * .95), p + v3(s * .95, 0, s * .95)], .0042, 6, 'Trim', n=4)); ms += [tube([p + v3(x * s, -.001, -s * .75), p + v3(x * s * 1.3, -.001, s * .95)], .0013, 4, 'Glow', n=3) for x in (-.35, 0, .35)]; return ms
@piece('hype', 'hands')
def _():
    g = hand_mesh(.0022, 'Secondary', .5); H = R.hand_local(g.centers(), 1); g.keep((H[:, 0] < .102) & ~((H[:, 1] > .050) & (H[:, 0] > .068))); f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); fr = np.stack([HD, HF, HN], 1); L = [g, ringm(f, W_ - FD * .010, FD, .015, .0065, 'Primary', 26, r=.08), ringm(f, W_ - FD * .010, FD, .0035, .0105, 'Glow', 26, r=.08)]
    for i in range(4): q = fpts(i)[0]; L.append(M(*sph_m(W_ + fr @ (q[0] - v3(.002, 0, .0125)), (.0080, .0080, .0070)), 'Trim'))
    b = disc(.017, .005, 'Trim', 18).xf(basis(-HN)).move(W_ + HD * .040 - HN * .0165); L += [b, disc(.010, .008, 'Glow', 12).xf(basis(-HN)).move(W_ + HD * .040 - HN * .0165)]; q = fpts(1)[0]; return [skin_hands()] + both(*L)
@piece('hype', 'legs')
def _():
    fo = lambda P: .016 + .026 * np.exp(-((P[:, 2] - .24) / .09) ** 2) + .012 * sstep(.95, .6, P[:, 2]) + .009 * fold(P, (.1, .1, 1), 11, 1, .7, 4) * (.35 + np.exp(-((P[:, 2] - .47) / .08) ** 2) + 1.2 * np.exp(-((P[:, 2] - .24) / .08) ** 2)); t = trousers(fo, .165, 1.02, 'Secondary', t=0); ms = [t.solidify(.004), skin_legs(0, .22)]; f = lambda P: leg(sym(P)); g = lambda P: body_foot(P) - fo(P)
    ms += both(*[ringm(f, (.108, .02, .150 + i * .013), (0, 0, 1), .0075, .010, 'Primary', 28, r=.13) for i in range(3)])
    for dy, m, w in ((-.013, 'Trim', .0055), (.006, 'Primary', .0085), (.026, 'Trim', .0055)): ms += both(ribbon(g, [(.24, dy, .97), (.24, dy, .72), (.22, dy - .005, .50), (.20, dy + .012, .34), (.19, dy + .012, .19)], w, .0025, m, 26, k=3))
    return ms
@piece('hype', 'feet')
def _():
    f = lambda P: shoe(sym(P)) - .006; b = sheet(f, lambda P: .001 + .012 * np.exp(-((P[:, 2] - .185) / .014) ** 2), [lambda P: .205 - .25 * np.maximum(P[:, 1], 0) * 0 - P[:, 2], lambda P: P[:, 0] - .001], (axis(.02, .20, .0095), axis(-.25, .13, .0100), axis(.0, .24, .0110)), 'Primary', .5); c = b.centers(); b.setmat('Secondary', (c[:, 1] > .035) & (c[:, 2] < .15)); b.setmat('Secondary', (c[:, 1] < -.165)); L = [b.solidify(.006)]
    L += [sole(.022, .014, 'Primary', z=-.002), sole(.010, .017, 'Glow', z=.019), sole(.012, .012, 'Primary', z=.028)]
    tg = tube([v3(.107, -.10, .085), v3(.107, -.055, .125), v3(.107, -.040, .175), v3(.107, -.052, .225)], [.024, .027, .028, .024], 10, 'Secondary', n=10, flat=.30, up=v3(1, 0, 0)); L.append(tg)
    for i in range(5): y, z = np.interp(i / 4, [0, .5, 1], [-.115, -.070, -.052]), np.interp(i / 4, [0, .5, 1], [.082, .115, .175]); L.append(tube([v3(.080, y + .014, z - .006), v3(.107, y - .008, z + .004), v3(.134, y + .014, z - .006)], .0048, 5, 'Trim' if i % 2 else 'Glow', n=6, flat=.6))
    for k in range(4): L.append(orient(leaf(.105 - .016 * k, .0165, 'Trim', bend=.18, nx=7), v3(.150, .035 - .010 * k, .110 + .016 * k), (.32, 1, .62 - .16 * k), (1, -.3, .1)))      # ankle wings
    L.append(ringm(f, (.107, -.02, .185), (0, .1, 1), .013, .017, 'Secondary', 28, r=.15)); return both(*L)
@piece('hype', 'head')
def _():
    f = skull; o = lambda P: .013 + .002 * np.abs(np.cos(np.arctan2(P[:, 0], P[:, 1] - .015) * 3)) ** 8 * -1; ln = lambda P: (P[:, 2] - CH[2]) - (.168 + .020 * sstep(.04, -.07, P[:, 1]) - .035 * sstep(.0, .09, P[:, 1])); c = sheet(f, o, ln, headg(zlo=.05, st=.0085), 'Primary', .6); cc = c.centers(); c.setmat('Secondary', np.abs(cc[:, 0]) > .040); ms = [c.solidify(.004), stud(.010, .008, 'Trim', 10).move(CH + v3(0, .016, .274))]
    # brim to the back
    u = np.linspace(-62, 62, 17); an = np.radians(180 + u); rows = []; z0 = CH[2] + .140
    for t in np.linspace(0, 1, 5): L_ = .102 + .075 * t * np.cos(np.radians(u) * 1.4).clip(0) ** .7; rows.append(np.stack([np.sin(an) * (.094 + .010 * t), -np.cos(an) * L_ * 1.18 + .008, z0 + .010 * np.abs(u / 62) ** 2 - .012 * t - .016 * (u / 62) ** 2 * t], 1))
    b = grid(np.array(rows), mat='Secondary'); b = b if b.normals()[0][:, 2].mean() > 0 else b.flip(); ms += hems(b, .0035, 'Trim', smooth=0) + [b.solidify(.005)]; q = ring_pts(lambda P: f(P) - .012, CH[2] + .166, 48, tilt=.024); ms.append(ribbon(lambda P: f(P) - .012, q, .010, .003, 'Trim', 48, closed=True))
    # laurel over the temples
    for s in (1, -1):
        for i in range(8): a = np.radians(s * (22 + i * 17)); d = v3(math.sin(a), -math.cos(a), 0); p = march(f, (CH + v3(0, .01, .188 - .003 * i) + d * .3)[None], -d[None])[0] + d * .017; tn = v3(s * math.cos(a), s * math.sin(a), 0) * 1.; 
        for i in range(9): a = np.radians(s * (18 + i * 16)); d = v3(math.sin(a), -math.cos(a), 0); p = march(f, (CH * v3(1, 1, 1) + v3(0, .01, .186 - .004 * i) + d * .3)[None], -d[None])[0] + d * .018; tn = -v3(math.cos(a), math.sin(a), 0) * s; ms += [orient(leaf(.040, .0105, 'Trim', bend=.15), p, tn + d * .35 + v3(0, 0, k), d) for k in (.75, -.45)]
    # headphones
    a = np.linspace(-1.55, 1.55, 26); C = CH + np.stack([.104 * np.sin(a), 0 * a + .016, .095 + .205 * np.cos(a) * .97], 1); ms += [tube(C, .0125, 8, 'Metal', flat=.55, up=v3(0, 1, 0)), tube((C + (C - (CH + v3(0, .016, .1))) * .05)[5:-5], .0065, 6, 'Glow', flat=1.4, up=v3(0, 1, 0))]
    for s in (1, -1): B = basis(v3(s, 0, .04)); p = CH + v3(s * .088, .016, .108); ms += [x.xf(B).move(p) for x in (lathe([(.026, -.006), (.038, -.003), (.041, .008), (.036, .016), (.034, .016)], 20, 'Secondary'), lathe([(.035, .014), (.037, .022), (.033, .031), (.020, .034), (.0002, .035)], 20, 'Primary'), lathe([(.024, .0325), (.026, .037), (.022, .038), (.020, .0345)], 20, 'Glow'), disc(.012, .040, 'Trim', 14))]
    return onhead(ms)
