"""Cosmetics: static, modelled in armature space (character at rest, 1.80 m), exported with the origin at the rest head of the bone.
Attach: BoneAttachment3D on `head` or `chest`, child transform basis = inverse of the bone's rest basis."""
from kit import *
HEAD = v3(0, .008, 1.575); CHEST = v3(0, .005, 1.22); CH = v3(0, .0, 1.545)
HR = [(.000, .0060, .0640, -.0480, -.056), (.005, .0145, .0690, -.0400, -.054), (.012, .0215, .0715, -.0290, -.050), (.022, .0305, .0722, -.0130, -.044), (.034, .0400, .0728, .0060, -.034), (.048, .0500, .0738, .0300, -.022), (.062, .0590, .0748, .0520, -.010),
 (.078, .0668, .0752, .0720, .000), (.095, .0720, .0752, .0880, .006), (.115, .0760, .0772, .0990, .010), (.138, .0790, .0815, .1060, .012), (.162, .0802, .0842, .1080, .012), (.186, .0785, .0830, .1050, .012), (.208, .0725, .0765, .0960, .012), (.228, .0615, .0640, .0810, .012), (.245, .0450, .0460, .0600, .011), (.257, .0265, .0270, .0370, .010), (.264, .0080, .0080, .0130, .010)]
_sk = Loft((0, 0, 0), (0, 0, .264), (1, 0, 0), [[z / .264, w, w, f + c, b - c, 0, c] for z, w, f, b, c in HR], 2.12)     # same skull as ak/face.py
def skull(P): return _sk(P - CH)
def hairy(P, t=.018): return smin(ell(P, CH + v3(0, .014, .140), (.080 + t, .096 + t, .126 + t)), ell(P, CH + v3(0, .010, .115), (.078 + t * .7, .086 + t * .5, .10)), .02)     # skull plus a normal head of hair
EYE = CH + v3(.037, -.078, .101); EAR = CH + v3(.0775, .018, .092)
def cosm(name, org):
    def d(fn): REG['cosmetics/' + name] = lambda: ([m.move(-org) for m in fn()],); return fn
    return d
def mm(ms): return ms + [m.mirror() for m in ms]
def ringpts(z, off, tilt=0., n=48, y0=.012, f=hairy):
    """closed curve lying on the hair at height z above the chin, tilt lifts the front"""
    a = np.arange(n) / n * 2 * pi; D = np.stack([sin(a), -cos(a), 0 * a], 1); c = CH + v3(0, y0, z); D = unit(D + v3(0, 0, 1) * (tilt * -D[:, 1:2])); P = c + D * .3; Q = march(f, P, -D); return Q + D * off, D

@cosm('glasses_round', HEAD)
def _():
    mats(Trim='#c98f35', Glow__glint=('#ffffff', '#b0b0b0'), Pad='#5a3648')
    c = EYE + v3(.0015, -.016, -.003); n = unit(v3(.14, -1, 0)); B = basis(n, (1, 0, 0)); a = np.arange(26) / 26 * 2 * pi; L = [tube(c + (np.stack([cos(a) * .0315, sin(a) * .0315, 0 * a], 1)) @ B.T, .0027, 'Trim', 7, closed=True)]
    e = c + B @ v3(.0315, 0, 0) if (B @ v3(1, 0, 0))[0] > 0 else c + B @ v3(-.0315, 0, 0); L.append(tube([e + v3(0, 0, .006), e + v3(.012, .012, .008), EAR + v3(.012, -.01, .022), EAR + v3(.010, .018, .016), EAR + v3(.006, .032, -.006)], [.0026, .0026, .0024, .0024, .0030], 'Trim', 6, 14)); L.append(ball(e + v3(0, 0, .006), .0045, 'Trim', 6))
    for x, w in ((-.010, .0042), (.001, .0018)): L.append(plate(A([(x - w, -.017), (x + w, -.017), (x + w + .012, .017), (x - w + .012, .017)]), .0008, 'Glow.glint').xf(B, c + n * .001))
    q = c + v3(-.030, -.0002, .008); return mm(L) + [tube([q, q * v3(.4, 1, 1) + v3(0, -.003, .005), q * v3(-.4, 1, 1) + v3(0, -.003, .005), q * v3(-1, 1, 1)], .0026, 'Trim', 7, 11)]
@cosm('shades_star', HEAD)
def _():
    mats(Trim='#f2a92e', Shade='#d6287a', Shade__top='#5b2bb0', Glow__glint=('#ffffff', '#b0b0b0'))
    c = EYE + v3(.004, -.018, .0); n = unit(v3(.20, -1, .02)); B = basis(n, (1, 0, 0)); o = chaikin(star2(5, .050, .0285, pi / 2 + .12), 1, .16); fr = plate(o, .0062, 'Trim'); le = plate(o * .80, .0078, 'Shade', .25); le.paint(lambda P: -(P[:, 1] + .25 * P[:, 0] - .004), 'Shade.top'); L = [m.xf(B, c) for m in (fr, le)]
    for x, w in ((-.013, .0036), (-.004, .0016)): L.append(plate(A([(x - w, -.008), (x + w, -.008), (x + w + .010, .016), (x - w + .010, .016)]), .0006, 'Glow.glint').xf(B, c + n * .0043))
    e = c + v3(.040, .010, .012); L.append(tube([e, e + v3(.010, .020, .004), EAR + v3(.013, -.008, .022), EAR + v3(.010, .020, .014), EAR + v3(.006, .034, -.008)], [.0036, .0034, .003, .003, .0036], 'Trim', 6, 14, flat=1.6)); return mm(L) + [tube([c + v3(-.030, -.002, .008), v3(0, c[1] - .004, c[2] + .010), (c + v3(-.030, -.002, .008)) * v3(-1, 1, 1)], .0034, 'Trim', 7, 7)]
@cosm('mask_fox', HEAD)
def _():
    # festival mask pushed up on the side of the head
    mats(Mask='#e2dad2', Red='#d63a34', Gold='#e0a23a', Ink='#2a1a2e', Rope='#c8323a', Pink='#f0a0a0')
    f = lambda P: (lambda q: ssub(smin(smin(smin(ell(P, (0, .010, .012), (.076, .044, .074)), chain(P, [(0, -.018, -.018), (0, -.058, -.036)], [.034, .011], .01), .030), ell(q, (.036, -.016, -.022), (.030, .022, .024)), .02), chain(q, [(.040, .008, .062), (.056, .010, .118)], [.030, .004], .01), .016), ell(P, (0, .046, .0), (.082, .050, .080)), .008))(sym(P))
    m = body(f, (-.10, -.08, -.09), (.10, .05, .14), .0062, 'Mask', .5); s = lambda P: sym(P); fr = lambda P: 9. * (P[:, 1] > .016)
    m.paint(lambda P: (lambda q: ell(q * v3(1, 0, 1), (.046, 0, .080), (.013, 9, .030)) + 0 * q[:, 0])(s(P)) + fr(P), 'Pink'); eyeq = lambda P, k: (lambda u, v: np.maximum(np.abs(v - .10 * u - 6 * u * u * .8) * 1.5 + np.abs(u) * .55 - k, 0 * u - 9))(s(P)[:, 0] - .034, P[:, 2] - .010)
    m.paint(lambda P: eyeq(P, .0215) + fr(P), 'Red'); m.paint(lambda P: eyeq(P, .0135) + fr(P), 'Ink'); m.paint(lambda P: np.linalg.norm(P - v3(0, -.066, -.030), axis=1) - .014, 'Ink'); m.paint(lambda P: np.minimum(np.hypot(P[:, 0] / .55, P[:, 2] - .046) - .017, 9) + fr(P), 'Red'); m.paint(lambda P: np.hypot(P[:, 0] / .55, P[:, 2] - .046) - .008 + fr(P), 'Gold')
    for k in (0, 1): m.paint(lambda P: (lambda q: np.maximum(np.abs(q[:, 2] + .030 + .014 * k + .30 * (q[:, 0] - .045)) - .0026, np.abs(q[:, 0] - .054) - .015))(s(P)) + fr(P), 'Red')
    d = unit(v3(.80, -.52, .34)); p = march(hairy, (CH + v3(0, .012, .165) + d * .3)[None], -d[None])[0]; up = v3(-.10, .42, 1); B = np.stack([unit(np.cross(d, up)) * -1, -d, v3(0, 0, 0)], 1); z = np.cross(B[:, 0], B[:, 1]); B[:, 2] = z
    m.scale(.90).xf(B, p + d * .0); g = [m]; Q, D = ringpts(.186, .002, -.12); g.append(tube(Q, .0036, 'Rope', 6, closed=True)); k = Q[40]; g += [ball(k + D[40] * .004, .010, 'Rope', 6), tube([k, k + D[40] * .02 + v3(0, 0, -.03), k + D[40] * .018 + v3(.008, 0, -.075)], [.004, .004, .006], 'Rope', 6, 7), tube([k, k + D[40] * .02 + v3(-.01, .01, -.03), k + D[40] * .02 + v3(-.016, .012, -.062)], [.004, .004, .006], 'Rope', 6, 7)]; return g
@cosm('halo_gold', HEAD)
def _():
    mats(Glow=('#ffd95a', '#e8a020'), Glow__soft=('#fff3b8', '#e8c868'), Trim='#e8a92e')
    c = CH + v3(0, .035, .335); B = basis(unit(v3(0, .24, 1)), (1, 0, 0)); a = np.arange(48) / 48 * 2 * pi; r = lambda R_, z=0: c + np.stack([cos(a) * R_, sin(a) * R_, 0 * a + z], 1) @ B.T
    g = [tube(r(.112), .0068, 'Glow', 8, closed=True), tube(r(.090), .0028, 'Glow.soft', 6, closed=True)]
    for i in range(12): t = i / 12 * 2 * pi; L = .040 if i % 3 == 0 else .024; g.append(lens(L, .0095 if i % 3 == 0 else .007, .005, 'Trim' if i % 3 else 'Glow', 6, peak=.35, rootw=.3).xf(B @ frame((cos(t), sin(t), 0), (0, 0, 1)), c + B @ v3(cos(t) * .126, sin(t) * .126, 0)))
    return g
@cosm('cat_ears', HEAD)
def _():
    mats(Fur='#3a2f4e', Pink='#ff94ad', Trim='#f0b440', Bow='#ff4f7a')
    a = np.linspace(-1.42, 1.42, 25); D = np.stack([sin(a), 0 * a, cos(a)], 1); c = CH + v3(0, .006, .115); Q = march(hairy, c + D * .3, -D); g = [tube(Q + D * .003, .0050, 'Fur', 7, up=v3(0, 1, 0), flat=.6)]
    p = Q[17] + D[17] * -.004; d = unit(v3(.36, .02, 1)); B = basis(d, v3(1, -.25, 0)); f = lambda P: ssub(smax(cone(P * v3(1, 1.9, 1), (0, 0, -.004), (.006, 0, .080), .047, .0025), -(P[:, 2] + .006), .022), ell(P, (0, -.030, .024), (.030, .021, .040)), .008); e = body(f, (-.06, -.04, -.012), (.06, .04, .095), .0052, 'Fur', .55); e.paint(lambda P: np.maximum(ell(P, (0, -.030, .024), (.033, .0245, .043)), P[:, 1] + .002), 'Pink'); e.xf(B, p); g += mm([e])
    b = p + v3(-.004, -.030, .000); g += [ball(b, .0135, 'Trim', 8), lens(.036, .015, .008, 'Bow', 6, peak=.6, rootw=.3).xf(frame((1, -.2, .35), (0, -1, 0)), b + v3(0, .004, .010)), lens(.036, .015, .008, 'Bow', 6, peak=.6, rootw=.3).xf(frame((-1, -.2, .35), (0, -1, 0)), b + v3(0, .004, .010)), ball(b + v3(0, .0, .011), .0075, 'Bow', 6)]; return g
@cosm('flower_crown', HEAD)
def _():
    mats(Leaf='#58b04e', Leaf__dark='#2f8a5a', Vine='#6b8f3a', Rose='#ff6f91', Lilac='#b58cf0', Cream='#f3e3c0', Heart='#ffc23a')
    Q, D = ringpts(.186, .006, .22, 40); g = [tube(Q, .0056, 'Vine', 5, closed=True)]; rs = np.random.RandomState(4)
    for i in range(0, 40, 2): t = unit(Q[(i + 1) % 40] - Q[i - 1]); s = 1 if i % 4 else -1; g.append(lens(.048, .012, .0036, 'Leaf' if i % 4 else 'Leaf.dark', 5, .15, rootw=.3).xf(frame(t * .6 + D[i] * .5 + v3(0, 0, .75 * s), D[i]), Q[i]))
    for i, (r, col) in {0: (.030, 'Rose'), 4: (.022, 'Lilac'), 36: (.024, 'Cream'), 8: (.026, 'Cream'), 32: (.022, 'Lilac'), 12: (.021, 'Rose'), 28: (.024, 'Rose'), 18: (.022, 'Lilac'), 23: (.022, 'Cream')}.items():
        n = unit(D[i] + v3(0, 0, .35)); B = basis(n); c = Q[i] + n * .008
        for k in range(5): a = k / 5 * 2 * pi + i; g.append(lens(r, r * .50, .0032, col, 5, .30, peak=.64, rootw=.3).xf(B @ frame((cos(a), sin(a), .12), (0, 0, 1)), c))
        g.append(ball(c + n * .004, r * .27, 'Heart', 5))
    return g
@cosm('headphones', HEAD)
def _():
    mats(Shell='#d9ccd6', Teal='#23b5b5', Pad='#3d3350', Glow=('#7dfcff', '#20b8d0'), Trim='#ff7d4a')
    a = np.linspace(-1.46, 1.46, 27); D = np.stack([sin(a), 0 * a, cos(a)], 1); c = CH + v3(0, .016, .100); Q = march(hairy, c + D * .3, -D); Q = Q + D * .006; Q[[0, -1]] = Q[[1, -2]] + v3(0, 0, -.02); g = [tube(Q, .0082, 'Shell', 8, up=v3(0, 1, 0), flat=.62, prof=circ(1.5, 8, 1.)), tube(Q[7:20] - D[7:20] * .007, .0080, 'Pad', 7, up=v3(0, 1, 0), flat=.7)]
    p = CH + v3(.098, .018, .100); B = basis(unit(v3(1, -.06, .06)), (0, 0, 1)); L = [lathe([(0, -.016), (.030, -.016), (.040, -.010), (.041, -.002), (.036, .004), (0, .004)], 'Pad', 20).xf(B, p), lathe([(0, .0), (.036, .002), (.042, .006), (.042, .016), (.034, .025), (.024, .027), (0, .026)], 'Shell', 22).xf(B, p), lathe([(.018, .022), (.021, .030), (.028, .030), (.030, .022)], 'Glow', 20).xf(B, p), plate(star2(5, .016, .0075), .007, 'Trim').xf(B, p + B @ v3(0, 0, .028))]
    L.append(tube([p + v3(.004, 0, .034), p + v3(.004, 0, .060), Q[-3] + v3(.004, 0, 0)], [.010, .011, .010], 'Teal', 8, 6, flat=.8)); h = p * v3(-1, 1, 1); return g + mm(L) + [tube([h + v3(-.012, -.024, -.024), h + v3(.004, -.066, -.052), h + v3(.040, -.094, -.066)], [.0032, .0030, .0030], 'Teal', 6, 10), ball(h + v3(.043, -.095, -.067), (.0095, .008, .008), 'Pad', 6)]
@cosm('crown_tiny', HEAD)
def _():
    mats(Trim='#f0ae2c', Red='#d8304c', Blue=('#4fb8ff', '#0c3050'), Pearl='#f0e6e0', Velvet='#a01f48')
    d = unit(v3(.42, -.10, 1)); p = march(lambda P: hairy(P, .022), (CH + v3(0, .015, .17) + d * .3)[None], -d[None])[0]; B = basis(d, (1, 0, 0)); n = 40; a = np.arange(n) / n * 2 * pi; sp = np.abs(((a / (2 * pi) * 5) % 1) - .5) * 2; h = .026 + .034 * sp ** 1.4; R0 = .040
    rows = [np.stack([cos(a) * r, sin(a) * r, z], 1) for r, z in ((R0, 0 * a), (R0 + .003, .003 + 0 * a), (R0 + .001, .010 + 0 * a), (R0 + .002 + .10 * h, h * .75), (R0 + .003 + .14 * h, h), (R0 - .001 + .14 * h, h), (R0 - .003 + .08 * h, h * .6), (R0 - .004, .006 + 0 * a), (R0 - .003, 0 * a))]; m = gridm(np.array(rows), True, mat='Trim'); m = m if (m.norm() * m.V * v3(1, 1, 0))[n * 1:n * 3].sum() > 0 else m.flip(); g = [m, ball((0, 0, .008), (R0 - .003, R0 - .003, .026), 'Velvet', 8)]
    a2 = np.arange(28) / 28 * 2 * pi; g.append(tube(np.stack([cos(a2) * (R0 + .002), sin(a2) * (R0 + .002), .005 + 0 * a2], 1), .0042, 'Trim', 6, closed=True))
    for i in range(5): t = (i + 0) / 5 * 2 * pi; r = R0 + .004 + .14 * .060; g.append(ball((cos(t) * r, sin(t) * r, .064), .0062, 'Pearl', 6)); t += pi / 5; r = R0 + .006; g.append(ball((0, 0, 0), (.0068, .0034, .0082), 'Red' if i % 2 else 'Blue', 6).xf(frame((0, 0, 1), (cos(t), sin(t), 0))[:, [0, 2, 1]] * v3(1, 1, -1), (cos(t) * r, sin(t) * r, .017)))
    return [m.xf(B, p - d * .006) for m in g]
@cosm('horns_neon', HEAD)
def _():
    mats(Horn='#3b2a66', Glow__a=('#ff4fd8', '#d01898'), Glow__b=('#4ff0ff', '#10a8d0'), Band='#241a40')
    d = unit(v3(.62, -.42, .80)); p = march(hairy, (CH + v3(0, .012, .150) + d * .3)[None], -d[None])[0] - d * .012; C = resample([p, p + v3(.030, -.012, .030), p + v3(.066, .004, .070), p + v3(.070, .010, .120), p + v3(.044, -.010, .162)], 24); m = tube(C, interp([.021, .020, .016, .011, .0012], 24), 'Horn', 12)
    s = np.linspace(0, 1, 24); t = lambda P: s[np.linalg.norm(P[:, None] - C[None], axis=2).argmin(1)]; from scipy.spatial import cKDTree; F = resample(C, 400); kd = cKDTree(F); u = lambda P: kd.query(P)[1] / 399.
    for a, b, k in ((.24, .30, 'Glow.a'), (.42, .485, 'Glow.a'), (.60, .67, 'Glow.b'), (.78, 1.1, 'Glow.b')): m.paint(lambda P: np.abs(u(P) - (a + b) / 2) - (b - a) / 2, k)
    a = np.arange(16) / 16 * 2 * pi; B = basis(unit(C[2] - C[0])); return mm([m, tube(C[2] + np.stack([cos(a) * .0225, sin(a) * .0225, 0 * a], 1) @ B.T, .0050, 'Band', 7, closed=True)])

# ------------------------------------------------------------------ back
def harness(mat='Strap', w=.012, z=1.38):
    """two shoulder loops that sit outside ordinary tops"""
    L = tube([(.085, .150, z + .02), (.098, .118, z + .115), (.108, .020, z + .155), (.108, -.085, z + .105), (.112, -.150, z - .02), (.128, -.120, z - .16), (.150, -.02, z - .23), (.120, .115, z - .22), (.088, .150, z - .20)], w, mat, 8, 34, up=v3(1, 0, 0), flat=.0 + 2.2); return mm([L])
@cosm('wings_feather', CHEST)
def _():
    mats(White='#d6d2dc', Tip='#a9b4e6', Cover='#e6ddd8', Trim='#e8b04a'); g = []
    W = resample([(.045, .135, 1.36), (.17, .20, 1.60), (.33, .24, 1.80), (.48, .26, 1.84), (.58, .26, 1.76)], 60); g.append(tube(W, interp([.030, .034, .028, .020, .006], 60)[::4], 'Cover', 9, 15) if False else tube(W[::4], interp([.026, .034, .028, .020, .006], 15), 'Cover', 9))
    def row(k0, k1, n, Ls, w, a0, a1, mt, off, tip, th=.006):
        for i in range(n):
            t = i / (n - 1); k = int(k0 + (k1 - k0) * t); a = rad(a0 + (a1 - a0) * t); L = np.interp(t, np.linspace(0, 1, len(Ls)), Ls); m = lens(L, w, th, mt, 6, .10, .08, peak=.62, rootw=.35)
            if tip: m.paint(lambda P: L * (1 - tip) - P[:, 1] + 1.2 * np.abs(P[:, 0]), 'Tip')
            g.append(m.xf(frame((sin(a), .10, -cos(a)), (0, 1, .12)), W[k] + v3(0, off, -.006)))
    row(6, 59, 10, (.40, .52, .62, .62, .46), .052, -6, 84, 'White', .000, .30); row(4, 54, 8, (.24, .30, .33, .26), .042, 0, 70, 'White', .012, 0); row(2, 52, 8, (.14, .17, .17, .13), .036, 0, 58, 'Cover', .024, 0); return mm(g)
@cosm('wings_neon', CHEST)
def _():
    mats(Core='#2b2350', Glow__a=('#53f4ff', '#12a0c8'), Glow__b=('#ff58d6', '#c01890'), Trim='#c9c4e8'); g = []
    def shard(L, w, a, p, col):
        o = A([(-.30 * w, 0), (.35 * w, .05 * L), (.55 * w, .55 * L), (.05 * w, L), (-.5 * w, .46 * L)]); B = frame((sin(rad(a)), .16, cos(rad(a))), (0, 1, 0)); c = o.mean(0); return [plate(o, .012, col).xf(B, p), plate(c + (o - c) * .70, .022, 'Core').xf(B, p + B @ v3(0, .010, 0))]
    for L, w, a, p, c in ((.62, .15, 38, (.10, .165, 1.40), 'Glow.a'), (.55, .13, 68, (.13, .175, 1.35), 'Glow.b'), (.44, .11, 100, (.13, .18, 1.28), 'Glow.a'), (.30, .085, 134, (.11, .175, 1.22), 'Glow.b')): g += shard(L, w, a, A(p), c)
    for p, r in (((.42, .22, 1.78), .020), ((.60, .24, 1.58), .015), ((.54, .23, 1.36), .017)): g.append(plate(circ(r, 4), .010, 'Glow.b').xf(basis((0, 1, 0)), p))
    return mm(g) + [plate(chaikin([(-.05, -.09), (.05, -.09), (.075, .02), (.045, .10), (-.045, .10), (-.075, .02)], 1, .15), .035, 'Trim').xf(basis((0, 1, 0)), (0, .142, 1.34)), plate(circ(.030, 6), .045, 'Glow.a').xf(basis((0, 1, 0)), (0, .145, 1.34))]
@cosm('wings_paper', CHEST)
def _():
    # folded from the good exam paper, ruled lines and one red mark included
    mats(Paper='#ded8d2', Shade='#b9b8d6', Line='#8fb4ea', Red='#e2453c', Tape='#e8c25a'); g = []; r0 = v3(.055, .150, 1.36); n = 7; Ls = [.62, .68, .66, .60, .52, .42, .30]
    tip = lambda i, up: r0 + v3(sin(rad(28 + 19 * i)), .10 + (.05 if up else -.035), cos(rad(28 + 19 * i))) * Ls[min(i, 6)]
    for i in range(n - 1):
        for k in (0, 1):
            am = 28 + 19 * (i + .5); q = [r0, tip(i, 1) if k == 0 else r0 + v3(sin(rad(am)), -.02, cos(rad(am))) * (Ls[i] + Ls[i + 1]) * .455, r0 + v3(sin(rad(am)), -.02, cos(rad(am))) * (Ls[i] + Ls[i + 1]) * .455 if k == 0 else tip(i + 1, 1)]; m = sheet(q, [[0, 1, 2]], .0045, 'Paper' if k == 0 else 'Shade')
            if k == 0: [m.paint(lambda P: np.abs(np.linalg.norm(P - r0, axis=1) - d) - .0028, 'Line', 'Paper') for d in (.16, .22, .28, .34, .40, .46, .52)]
            if i == 1 and k == 0: m.paint(lambda P: np.abs(np.linalg.norm(P - r0 - (tip(1, 1) - r0) * .60 - v3(.018, 0, -.012), axis=1) - .022) - .0045, 'Red')
            g.append(m)
    g.append(plate(A([(-.035, -.012), (.035, -.012), (.035, .012), (-.035, .012)]), .006, 'Tape').xf(frame((0, 0, 1), (0, 1, 0)), (.055, .155, 1.355))); return mm(g) + [sheet([(-.07, .140, 1.42), (.07, .140, 1.42), (.06, .140, 1.28), (0, .140, 1.25), (-.06, .140, 1.28)], [[0, 1, 2, 3, 4]], .016, 'Paper')]
@cosm('cape_star', CHEST)
def _():
    mats(Night='#2d3a8c', Night__low='#6a3fae', Lining='#c94f8e', Glow__star=('#ffe58a', '#c89020'), Trim='#e8ae3e'); nu, nv = 34, 20
    u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); U, V_ = np.meshgrid(u, v, indexing='ij'); wd = .165 + .185 * V_ ** .9; fold = .020 * V_ ** .8 * sin(U * 13.5 + .6 * V_); back = .125 + .035 * (1 - U ** 2) + .115 * V_ ** 1.3; wrap = .14 * np.abs(U) ** 3 * (1 - V_ * .55); x = wd * sin(U * 1.25) / sin(1.25); y = back - wrap - .055 * U ** 2 + fold; z = 1.462 - .03 * U ** 2 * (1 - V_) - V_ * (.86 + .035 * cos(U * 13.5))
    P = np.stack([x, y, z], -1); m = gridm(P, mat='Night'); m = m if m.norm()[:, 1].mean() > 0 else m.flip(); n = m.norm(); m.paint(lambda P: P[:, 2] - .82 - .035 * sin(P[:, 0] * 22), 'Night.low'); i = gridm(P, mat='Lining'); i.V -= n * .008; i = i if i.norm()[:, 1].mean() < 0 else i.flip(); g = [m, i]
    ed = [P[0], P[-1], P[:, -1]]; g += [tube(e - v3(0, .003, 0), .0075, 'Trim', 6) for e in ed]
    from scipy.interpolate import RegularGridInterpolator as RG; f = RG((u, v), P); fn = RG((u, v), n[:nu * nv].reshape(nu, nv, 3))
    for a, b, r in ((-.45, .22, .036), (.30, .34, .050), (-.12, .52, .030), (.62, .58, .030), (-.62, .62, .044), (.12, .74, .040), (-.30, .84, .028), (.05, .14, .022), (.52, .84, .034), (-.75, .40, .020), (.60, .16, .020)): c = f((a, b)); k = unit(fn((a, b))); g.append(plate(star2(4 if r < .03 else 5, r, r * (.30 if r < .03 else .45), pi / 2 + a), .012, 'Glow.star').xf(frame((0, 0, 1), k), c + k * .008))
    col = tube([(.160, .06, 1.455), (.105, .135, 1.485), (0, .165, 1.495), (-.105, .135, 1.485), (-.160, .06, 1.455)], [.020, .030, .032, .030, .020], 'Night', 9, 18, flat=.8); return g + [col] + mm([plate(star2(5, .036, .017), .014, 'Trim').xf(basis((.3, -1, .1)), (.128, -.118, 1.425)), tube([(.152, .05, 1.46), (.155, -.05, 1.462), (.132, -.112, 1.43)], .008, 'Trim', 6, 8)]) + [tube([(.128, -.122, 1.42), (.06, -.150, 1.385), (0, -.158, 1.375), (-.06, -.150, 1.385), (-.128, -.122, 1.42)], .0052, 'Trim', 6, 14)]
@cosm('frog_pack', CHEST)
def _():
    mats(Frog='#5fbf4a', Belly='#e3e6a8', Strap='#a5653a', Trim='#f0b440', Eyes=('#ff9b2f', '#402000'), Bow='#ff6f8f')
    f = lambda P: (lambda q: smin(smin(ell(P, (0, .245, 1.25), (.150, .105, .150)), ell(q, (.075, .235, 1.395), (.052, .050, .052)), .03), ell(P, (0, .235, 1.33), (.135, .095, .085)), .04))(sym(P)); m = body(f, (-.19, .10, 1.06), (.19, .38, 1.48), .0135, 'Frog', .5); m.paint(lambda P: np.hypot(P[:, 0] / .100, (P[:, 2] - 1.195) / .085) - 1 + 9 * (P[:, 1] < .26), 'Belly'); m.grad((0, 0, 1.08), (0, 0, 1.25), (.80, .88, .80), (1, 1, 1)); g = [m]
    fc = Face(f, (.078, .30, 1.405), (.18, 1, .10)); g += mm(eye(fc, .034, .036, n=18, p=2., isize=.84, side=-1, lid=(.62, 0))); k = Face(f, (0, .30, 1.31), (0, 1, 0)); g += [k.stroke([(-.085, .016), (-.045, -.006), (0, -.002), (.045, -.006), (.085, .016)], [.002, .0055, .0045, .0055, .002], 'Lash', 18)]; g += mm([blush(Face(f, (.092, .28, 1.312), (.5, 1, 0)), (0, 0), .016, .010)])
    g += mm([tube([(.125, .235, 1.21), (.160, .285, 1.17), (.135, .325, 1.13)], [.028, .026, .032], 'Frog', 8, 7), ball((.085, .285, 1.10), (.050, .070, .032), 'Frog', 7), tube([(.085, .155, 1.40), (.098, .118, 1.495), (.108, .020, 1.535), (.108, -.085, 1.485), (.112, -.152, 1.36), (.128, -.122, 1.22), (.150, -.02, 1.15), (.120, .135, 1.15)], .0095, 'Strap', 8, 30, up=v3(1, 0, 0), flat=2.2), ball((.114, -.158, 1.34), (.018, .010, .014), 'Trim', 6), lens(.055, .026, .010, 'Bow', 6, peak=.62, rootw=.3).xf(frame((1, 0, .2), (0, 1, 0)), (0, .335, 1.225))]); return g + [ball((0, .342, 1.225), .013, 'Bow', 6)]
@cosm('sword_huge', CHEST)
def _():
    # far too large, still has the price tag
    mats(Blade='#aab2cf', Edge='#e4e8f4', Trim='#e0a236', Wrap='#c23a45', Core='#4a3f66', Glow=('#7df0ff', '#1890c0'), Tag='#e9d7a8', Ink='#2a1a2e'); o = A([(-.12, 0), (.12, 0), (.135, .30), (.105, .42), (.135, .56), (.150, 1.16), (.0, 1.42), (-.105, 1.22), (-.125, .60)]); m = plate(o, .038, 'Blade', .3)
    e = plate(np.stack([np.r_[o[1:7, 0], o[1:7, 0][::-1] * .74], np.r_[o[1:7, 1], o[1:7, 1][::-1] * .975 + .01]], 1), .044, 'Edge', .3); g = [m, e]; g += [plate(chaikin(A([(-.055, .10), (.040, .10), (.045, .95), (-.005, 1.05), (-.060, .95)]), 1, .12), .048, 'Core'), plate(BOLT * v3(.055, .20, 0)[:2] + A([-.010, .78]), .056, 'Glow')] + [plate(circ(.020, 6) + A([-.008, .20 + .11 * i]), .056, 'Glow') for i in range(3)]
    g += [plate(chaikin(A([(-.19, -.02), (-.10, .035), (.10, .035), (.19, -.02), (.16, -.06), (.05, -.045), (-.05, -.045), (-.16, -.06)]), 1), .075, 'Trim'), tube([(0, -.04, 0), (0, -.36, 0)], .021, 'Core', 10, 8), lathe([(0, -.03), (.03, -.028), (.036, 0), (.024, .022), (0, .024)], 'Trim', 12, ax=(0, -1, 0)).move(0, -.385, 0)]; h = np.linspace(0, 1, 60); g.append(tube(np.stack([cos(h * 50) * .022, -.07 - h * .27, sin(h * 50) * .022], 1), .0065, 'Wrap', 5))
    g += [tube([(.02, -.38, .0), (.06, -.43, .02), (.07, -.48, .02)], .0025, 'Ink', 5, 6), plate(A([(.03, -.60), (.11, -.60), (.11, -.51), (.07, -.48), (.03, -.51)]), .006, 'Tag').move(0, 0, .02), plate(A([(.045, -.555), (.095, -.555), (.095, -.547), (.045, -.547)]), .010, 'Ink').move(0, 0, .02), plate(A([(.045, -.575), (.080, -.575), (.080, -.567), (.045, -.567)]), .010, 'Ink').move(0, 0, .02)]
    a = rad(148); B = frame((sin(a), -.02, cos(a)), (0, 1, 0)); return [m.xf(B, v3(-.30, .190, 1.72)) for m in g] + [tube([(-.17, .14, 1.42), (-.10, -.06, 1.50), (.02, -.165, 1.34), (.16, -.12, 1.16), (.185, .06, 1.08), (.10, .165, 1.12)], .011, 'Core', 8, 26, up=v3(0, 0, 1), flat=2.)]
@cosm('balloon_bunch', CHEST)
def _():
    mats(Red='#f0504a', Blue='#3f9df0', Yellow='#f7c234', Pink='#ff86b4', Mint='#56cfa8', String='#f0e6dc', Glow__glint=('#ffffff', '#a0a0a0'), Bag='#8a5a3c'); g = []; kn = v3(0, .165, 1.30)
    for p, r, c, k in (((-.02, .30, 2.42), .135, 'Red', 0), ((.24, .36, 2.22), .120, 'Blue', 0), ((-.27, .34, 2.18), .125, 'Yellow', 1), ((.10, .46, 1.98), .105, 'Mint', 0), ((-.10, .47, 2.02), .115, 'Pink', 2)):
        p = v3(*p); ax = unit(p - kn + v3(0, 0, .6)); B = basis(ax, (1, 0, 0))
        if k == 0: a = np.linspace(0, pi, 13); m = lathe(np.stack([sin(a) * r * (1 - .12 * cos(a)), -cos(a) * r * 1.16], 1), c, 18).xf(B, p)
        elif k == 1: m = plate(chaikin(star2(5, r * 1.35, r * .72), 2, .25), r * .85, c, .42).xf(np.stack([v3(1, 0, 0), ax, np.cross(v3(1, 0, 0), ax)], 1), p)
        else: m = plate(heart2(r * 1.15), r * .95, c, .42).xf(np.stack([v3(1, 0, 0), ax, np.cross(v3(1, 0, 0), ax)], 1), p)
        b = p - ax * r * (1.18 if k == 0 else .95 if k == 1 else 1.12); g += [m, lathe([(0, .018), (.006, .014), (.016, -.008), (0, -.010)], c, 8).xf(B, b), tube([b, (b + kn) / 2 + v3(p[0] * .35, .05, .0), kn], .0022, 'String', 4, 12)]
        if k == 0: h = unit(v3(-.55, -.75, .45)); g.append(ball((0, 0, 0), (r * .20, r * .10, .006), 'Glow.glint', 6).xf(basis(h, (1, 0, .5)), p + h * r * 1.02))
    return g + [ball(kn, .022, 'String', 6), lathe([(0, -.085), (.052, -.080), (.066, -.02), (.050, .040), (.022, .052), (.036, .072), (0, .068)], 'Bag', 14).move(0, .170, 1.25), tube([(cos(a) * .026, .170 + sin(a) * .026, 1.302) for a in np.arange(12) / 12 * 2 * pi], .006, 'Red', 6, closed=True)] + harness('Bag', .0085)
