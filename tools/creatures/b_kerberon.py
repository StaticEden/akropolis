"""hunt_kerberon : five metres at the shoulder, three heads, a mane of bronze blades, the broken chain still on the collar. Designed at 1 m, shipped x5"""
from beast import *
KK = 5.0
S = dict(hip=(0, .52, .84), mid=(0, .08, .90), sh=(0, -.44, .93), rib=(0, -.20, .78), nk1=(0, -.64, 1.03), nk=(0, -.84, 1.15), nose=(0, -1.28, 1.05), jaw0=(0, -.93, 1.09), jaw1=(0, -1.22, 1.0), t=[(0, .70, .86), (0, .88, .80), (0, 1.05, .68), (0, 1.19, .56), (0, 1.32, .50), (0, 1.46, .54)],
    f0=(.20, -.42, .74), f1=(.245, -.30, .46), f2=(.225, -.40, .20), f3=(.23, -.47, .035), h0=(.15, .50, .74), h1=(.23, .34, .46), h2=(.205, .66, .27), h3=(.215, .56, .035), e0=(.07, -.90, 1.22), e1=(.10, -.88, 1.33))
H, L = .84, .96
@model('monsters/hunt_kerberon')
def kerberon():
    furmats('#5e5450', 1.3); own('Bronze', 'patina', '#e0c8a8', .8, .85, nk=.8); own('Maw', 'molten', '#ffffff', 1., 0., cut=0., emi=(2.4, 1.5, 1.), emitex='molten_emi.jpg')
    hs = {}; ex = []; HD = {'': (0., 0.), '_L': (1., 34.), '_R': (-1., -34.)}
    for s in ('_L', '_R'):
        q = HD[s][0]; m = lambda p: A(p, float) * v3(q, 1, 1); a, b, c, d = v3(.14, -.50, .92), v3(.26, -.66, .97), v3(.40, -.80, 1.04), v3(.64, -1.12, .92); ex += [('sneck_1' + s, 'chest', m(a), m(b)), ('sneck_2' + s, 'sneck_1' + s, m(b), m(c)), ('shead' + s, 'sneck_2' + s, m(c), m(d)), ('sjaw' + s, 'shead' + s, m(c * .8 + d * .2 + [0, 0, -.05]), m(d + [0, 0, -.05]))]
    ex += [('chain_1', 'chest', (0, -.60, .72), (0, -.61, .60)), ('chain_2', 'chain_1', (0, -.61, .60), (0, -.61, .48)), ('chain_3', 'chain_2', (0, -.61, .48), (0, -.61, .36))]
    rg = beast_rig(S, 5, ex, {'tail_3': (80, 8, 0), 'tail_4': (65, 7, 0), 'tail_5': (50, 6, 0), 'chain_1': (60, 5, 14), 'chain_2': (45, 4, 14), 'chain_3': (40, 4, 14)})
    foot = lambda s: (paw(s, S['f3'], .060, .115), paw(s, S['h3'], .054, .105)); side = Sweep([(.05, -.42, .86), (.22, -.62, .95), (.38, -.80, 1.05)], [(.17, .17, .19), (.135, .14, .15), (.105, .11, .11)])
    def mus(P, s, d):
        d = smin(d, side(s), .07); d = smin(d, ell(s, (.165, -.36, .80), (.085, .17, .20)), .06); d = smin(d, ell(s, (.15, .50, .72), (.10, .19, .17)), .06); d = smin(d, ell(s, (.262, -.29, .47), (.030, .05, .05)), .03); d = smin(d, sph(s, (.205, .69, .285), .036), .03)
        w = np.exp(-((P[:, 1] + .12) / .30) ** 2) * ssm(.07, .13, s[:, 0]) * ssm(.95, .72, P[:, 2]); return d + .007 * w * np.sin(P[:, 1] * 62 + P[:, 2] * 14) + .004 * fbm(P, 12, 3)
    f, ch = quad_field(S, [((0, .74, .83), (.10, .10, .11)), ((0, .54, .80), (.165, .125, .155)), ((0, .22, .76), (.145, .135, .135)), ((0, -.12, .74), (.190, .185, .205)), ((0, -.40, .76), (.205, .210, .235)), ((0, -.58, .80), (.13, .15, .17))], [((0, -.38, .86), (.17, .17, .21)), ((0, -.60, 1.00), (.150, .135, .165)), ((0, -.84, 1.14), (.110, .105, .115))], np.array([(.070, .068, .07), (.052, .05, .052), (.040, .04, .04), (.032, .032, .032), (.026, .026, .026), (.012, .012, .012)]), [(.105, .15, .15), (.092, .115, .115), (.062, .066, .072)], [(.062, .070, .076), (.056, .062, .060), (.043, .046, .048)], [(.043, .046, .048), (.041, .046, .046), (.050, .052, .05)], [(.115, .185, .17), (.110, .165, .150), (.068, .078, .078)], [(.066, .080, .082), (.052, .054, .072), (.034, .038, .046)], [(.036, .042, .044), (.036, .043, .040), (.046, .05, .05)], (.075, .055), mus, foot)
    bd = sdf(f, (-.62, -1.02, -.005), (.62, 1.50, 1.30), .0185, .36, 'Coat'); bd = uvflow(bd, ch, .42); rg.wskin(bd, [b for b in qbones(5) if b not in ('head',)] + ['sneck_1_L', 'sneck_2_L', 'sneck_1_R', 'sneck_2_R'], 6, .02, 5, {'body': 1.7, 'chest': 1.9}); ribs(rg, bd, (0, -.18, .76), (.34, .36, .30))
    tone = lambda P, N: (v3(.17, .150, .145) * (1 - .55 * ssm(.45, .05, P[:, 2]))[:, None] + v3(.22, .10, .055) * (ssm(.75, .55, P[:, 2]) * ssm(.0, -.6, N[:, 2]))[:, None] * .5) * (.85 + .5 * (fbm(P, 5, 3, 3) + .2)[:, None]); bd.paint(tone); ms = [bd]
    # ---- three heads, not quite alike
    heads = [('', S['nk'], E(12), .50, 0., ('head', 'jaw'), ('ear_L', 'ear_R')), ('_L', (.36, -.78, 1.045), E(16, 36, 6), .46, 3, ('shead_L', 'sjaw_L'), ('shead_L',) * 2), ('_R', (-.36, -.78, 1.045), E(20, -36, -6), .46, 3, ('shead_R', 'sjaw_R'), ('shead_R',) * 2)]; HM = []
    for i, (s, o, R, k, _, bn, eb) in enumerate(heads):
        P, to, fr_ = canine(rg, A(o, float), R, k, bn, 1.36, 1.34, 1.5, 'Coat', 3, .029, .026, 1.35, 1.7, (.17, .150, .145), dec=.42, uvt=.42)
        glow = gm(ball((0, -.22, -.09), (.075, .10, .05), 'x', 6, 10), 'Maw'); glow.uv = glow.v[:, :2] * 2; glow.xf(R * 1., A(o, float), k); glow.aok = 0; rg.w1(glow, bn[0]); P.append(glow); ms += P; HM.append((to, fr_, R, k, bn))
        for q, e in ((1, eb[0]), (-1, eb[1])): torn = .75 if (i, q) in ((1, -1), (2, 1)) else 1.; ms += ear(rg, to((q * .135, -.10, .17)), to((q * (.26 + .05 * i), .06, .17 + .26 * torn)), R @ v3(q * .75, -.75, .1), .078 * k, e, 'Coat', 'Gum', .45, .4, rgb=v3(.17, .15, .145), n=7)
        for hq in (P[0],): ms.append(furcoat(hq, .026, .075, .040, lambda P, R=R: np.repeat((R @ v3(0, 1, -.15))[None], len(P), 0), lambda P, N: v3(.13, .112, .105) * (.8 + .5 * N[:, 2:]), lambda c, fr_=fr_: (fr_(c)[:, 1] > -.30) & (np.linalg.norm(np.abs(fr_(c)) * v3(1, 1, 1) - v3(.13, .40, .075), axis=1) > .10), (0, 2), 31 + i, .20, .08, 2))
    # ---- mane: rows of bronze blades down each neck, hair between them
    bl = scale_proto('Metal.bronze', .62, .30, .10, .06, .10, 2, 3, .38, 1.); bl.uv *= 1.; blades = []
    for j, (sw, n, r0, bones, al) in enumerate(((f.neck, 7, .055, ['neck_1', 'neck_2'], (.20, .97)), (side, 6, .048, ['sneck_1_L', 'sneck_2_L'], (.42, .97)))):
        rr = np.random.RandomState(40 + j)
        for i in range(n):
            t = al[0] + (al[1] - al[0]) * i / (n - 1); m = 13 if j == 0 else 11
            for a in range(m):
                an = (a + .5 * (i % 2)) / m * 360 - 180
                if abs(an) > 128 and j == 0 and i < 3: continue
                p, nn = sw.at(t, an); T = -(sw.C[min(len(sw.C) - 1, int(t * 71))] - sw.C[max(0, int(t * 71) - 3)]); d = unit(T); s_ = (.155 + .05 * math.cos(rad(an))) * (1.05 - .20 * t) * (1 + .12 * rr.randn()); g = stamp(bl, p + nn * .004, unit(d + nn * .42 + rr.randn(3) * .06)[None], nn[None], np.array([[s_ * .95, s_, s_]])); rg.w1(g, bones[min(1, int(t * 2))]); g.paint(.72 + .4 * rr.rand()); blades.append(g)
                if j == 1: blades.append(g.mirror(rg))
    ms += blades; hk = lambda P: np.where((P[:, 1] < -.5)[:, None], v3(0, .9, -.5), v3(0, 1, -.35))
    ms += [furcoat(bd, .034, .16, .050, hk, lambda P, N: tone(P, N) * 1.15, lambda c: (c[:, 2] > .60) & (c[:, 1] > -.52) & (c[:, 1] < .80), (0, 1, 2), 6, .15, .07), furcoat(bd, .030, .22, .07, (0, .9, .30), lambda P, N: v3(.075, .06, .055) + 0 * P, lambda c: (np.abs(c[:, 0]) < .055) & (c[:, 2] > .86) & (c[:, 1] > -.55) & (c[:, 1] < .62), (1, 3), 7, .42, .12, nx=2), furcoat(bd, .038, .13, .046, (0, .45, -1), lambda P, N: tone(P, N) * 1.1, lambda c: (c[:, 2] <= .60) & (c[:, 2] > .30) & (np.abs(c[:, 0]) > .10), (0, 2), 8, .16, .08), furcoat(bd, .022, .12, .045, (0, 1, -.3), lambda P, N: v3(.085, .07, .065) + 0 * P, lambda c: (c[:, 1] > .80), (0, 1), 9, .28, .10)]
    # ---- broken chain on a bronze collar
    for i, y in enumerate((0,)):
        cp = [f.neck.at(.13, a)[0] + f.neck.at(.13, a)[1] * .012 for a in np.arange(26) / 26 * 360]; c = tubeg(cp, .024, 'Metal.bronze', 8, closed=True, up=unit(f.neck.T[9]), flat=1.5, tile=.3); ms.append(rg.w1(c, 'chest'))
    for i in range(6): z = .70 - i * .052; a = np.arange(12) / 12 * 2 * pi; q = v3(1, 0, 0) if i % 2 else v3(0, 1, 0); ln = tubeg(np.array([v3(0, -.605, z) + q * .021 * cos(x) + v3(0, 0, 1) * .036 * sin(x) for x in a]), .0085, 'Metal.bronze', 6, closed=True, tile=.3); ms.append(rg.w1(ln, f'chain_{min(3, 1 + i // 2)}'))
    for q in (1, -1):
        for kk, b in (('f3', 'toe_f_'), ('h3', 'toe_h_')): ms += [rg.w1(x if q > 0 else x.mirror(), b + 'LR'[q < 0]) for x in pawclaws(S[kk], .060 if kk == 'f3' else .054, .115 if kk == 'f3' else .105, .052)]
    ms = finish(ms, 1., .24, rays=24, aomin=.12)
    # ---- movement: the side heads have their own mind
    sd = lambda p, y=0., r=0., j=0., p2=None, ry=None: {'sneck_1_L': (p * .5, y * .5, 0), 'sneck_2_L': (p * .5, y * .5, 0), 'shead_L': (p2 or 0, y * .3, r), 'sjaw_L': (j, 0, 0), 'sneck_1_R': (p * .5, -(y if ry is None else ry) * .5, 0), 'sneck_2_R': (p * .5, -(y if ry is None else ry) * .5, 0), 'shead_R': (p2 or 0, -(y if ry is None else ry) * .3, -r), 'sjaw_R': (j, 0, 0)}
    idl = lambda t: pose(sd(2 * sin(4 * pi * t - 1)), {'shead_L': (3 * sin(2 * pi * t * 2 + 1), 18 * pulse(t, .1, .35, .07) - 12 * pulse(t, .5, .62, .05), 5 * sin(2 * pi * t)), 'shead_R': (-8 * pulse(t, .4, .7, .08), -16 * pulse(t, .4, .7, .08) + 6 * sin(2 * pi * t), 0), 'sjaw_L': (9 * pulse(t, .12, .33, .04), 0, 0), 'sjaw_R': (4 + 3 * sin(12 * pi * t), 0, 0)})
    run = lambda t: pose(sd(4 * sin(4 * pi * t - .8)), {'sjaw_L': (8 + 4 * sin(4 * pi * t), 0, 0), 'sjaw_R': (6 + 4 * sin(4 * pi * t + 1), 0, 0)})
    e = lambda d: (lambda k: d.get(k, {})); acts = dict(idle=idle4(H, 5.5, 5, .9, 10, idl, 7), walk=walk4(H, 1.05, .40, 'trot', .13, 5, 1.1, 1.1, run))
    acts['attack'] = bites(H, 5, .28, 1., 1.3, 1, 1.1, dict(wind=sd(-22, 6, 0, 22), open=sd(-4, 0, 0, 38), hit=sd(24, -12, 8, 4)))
    T = 3.; h = T * .86; bark = lambda t: max(0, math.sin((t - 1.3) / .43 * 2 * pi)) * (1.2 < t < h + .1); acts['special'] = keys([(0, F4), (.5, pose(F4, {'@body': (0, .10 * H, -.12 * H), 'body': (4, 0, 0), 'neck_1': (-10, 0, 0), 'neck_2': (-14, 0, 0), 'head': (16, 0, 0)}, sd(-24, 14, 0, 4, 14))), (1.2, pose(F4, {'@body': (0, .12 * H, -.13 * H), 'body': (4, 0, 0), 'neck_1': (-14, 0, 0), 'neck_2': (-16, 0, 0), 'head': (20, 0, 0)}, sd(-28, 18, 0, 6, 18))), (h, pose(F4, {'@body': (0, -.14 * H, -.05 * H), 'body': (-2, 0, 0), 'neck_1': (8, 0, 0), 'neck_2': (4, 0, 0), 'head': (-14, 0, 0), 'jaw': (42, 0, 0)}, sd(8, 10, 0, 42, -12))), (h + .2, pose(F4, {'@body': (0, -.10 * H, -.05 * H), 'neck_1': (5, 0, 0), 'head': (-10, 0, 0), 'jaw': (30, 0, 0)}, sd(6, 8, 0, 30, -8))), (3.3, F4)], over=lambda t: {'jaw': (16 * bark(t), 0, 0), 'head': (-8 * bark(t), 0, 0), 'sjaw_L': (16 * bark(t + .14), 0, 0), 'shead_L': (-8 * bark(t + .14), 0, 0), 'sjaw_R': (16 * bark(t - .14), 0, 0), 'shead_R': (-8 * bark(t - .14), 0, 0), '@body': (0, 0, .012 * H * bark(t))})
    acts['slam'] = slam4(H, L, 3., 36, 5, e(dict(crouch=sd(10), up=sd(-14, 14, 0, 26), down=sd(20, 6, 0, 14)))); acts['sweep'] = sweep4(H, 2.7, 5, 1, e(dict(wind=sd(6, 20, 0, 12, 0, -30), hit=sd(12, -34, 0, 30, -6, 46))), 1., 1.6); acts['enrage'] = roar4(H, 2.9, 5, e(dict(wind=sd(24, 0, 0, 0, 10), roar=sd(-26, 22, 0, 40, -10))), 10, 26); acts['hit'] = hits(H, 5, .55); acts['die'] = dies(H, .50 * H, 5, 2.8, 14, 34, .20, e({.2: sd(-20, 20, 0, 34), .5: sd(10, 6, 0, 10), .8: sd(6, 14, 0, 18), 1.: sd(46, 30, 16, 12, 14)}))
    ms, rg, acts = rescale3(ms, rg, acts, KK, 1 / KK); return ms, rg, acts
