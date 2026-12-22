"""Four-legged animals: skeleton, gaits, weighty actions, feet. Shared by boar, ram, fox, hounds, stag, dragons, cat."""
from k3 import *
def bez(*p): return [A(x, float) for x in p]
def beast_rig(S, tail=5, extra=(), springs=None, ears=True):
    """S: hip mid sh nk1 nk nose (points), t = [t0..tn], f0..f3 / h0..h3 = shoulder elbow wrist toe (left side), jaw0 jaw1, e0 e1, rib (centre). Bones: root body chest ribs neck_1 neck_2 head jaw tail_i fore_up/lo/ft_S toe_f_S hind_... ear_S"""
    B = [('root', None, (0, 0, 0), (0, 0, .1)), ('body', 'root', S['hip'], S['mid']), ('chest', 'body', S['mid'], S['sh']), ('ribs', 'chest', S['rib'], A(S['rib']) + [0, 0, .1]), ('neck_1', 'chest', S['sh'], S['nk1']), ('neck_2', 'neck_1', S['nk1'], S['nk']), ('head', 'neck_2', S['nk'], S['nose']), ('jaw', 'head', S['jaw0'], S['jaw1'])]; ch = {}
    for i in range(tail): B.append((f'tail_{i + 1}', 'body' if i == 0 else f'tail_{i}', S['t'][i], S['t'][i + 1]))
    for s, q in (('L', 1), ('R', -1)):
        m = lambda p: A(p, float) * v3(q, 1, 1)
        for a, k in (('fore', 'f'), ('hind', 'h')):
            e = m(S[k + '3']); B += [(f'{a}_up_{s}', 'chest' if k == 'f' else 'body', m(S[k + '0']), m(S[k + '1'])), (f'{a}_lo_{s}', f'{a}_up_{s}', m(S[k + '1']), m(S[k + '2'])), (f'{a}_ft_{s}', f'{a}_lo_{s}', m(S[k + '2']), e), (f'toe_{k}_{s}', f'{a}_ft_{s}', e, e + v3(0, -.12 * S['f0'][2] , 0))]; ch[k + s] = (f'{a}_up_{s}', f'{a}_lo_{s}', f'{a}_ft_{s}', (0, S.get('pole_' + k, 1 if k == 'f' else -1), S.get('polez_' + k, 0)))
        if ears: B.append(('ear_' + s, 'head', m(S['e0']), m(S['e1'])))
    return Rig3(B + list(extra), ch, springs, paws=('fL', 'fR', 'hL', 'hR'))
BODY = ('body', 'chest', 'neck_1', 'neck_2', 'head')
def ribs(rg, g, c, r, k=.8):
    """move part of the trunk weight to the breathing bone"""
    q = np.exp(-(((g.v - A(c)) / A(r)) ** 2).sum(1) * 1.2) * k; i = rg.id['ribs']; t = g.w[:, [rg.id['body'], rg.id['chest']]]; g.w[:, rg.id['body']] *= 1 - q; g.w[:, rg.id['chest']] *= 1 - q; g.w[:, i] += t.sum(1) * q; return g
F4 = feet((0, 0, 0, 0))
def pose(*d):
    o = {}
    for x in d: o = plus(o, x)
    return o
def tl(n, p=0., y=0., r=0., fall=0.): return {f'tail_{i + 1}': (p * (1 + fall * i), y * (1 + fall * i), r) for i in range(n)}
def fr(k, *v): return {'>' + k: v + (0,) * (4 - len(v))}
def idle4(H, D=4.5, tail=5, amp=1., look=9., extra=None, sway=6.):
    def f(t):
        a = 2 * pi * t; b = sin(2 * a); o = {**F4, '@body': (.010 * H * sin(a) * amp, .004 * H * sin(2 * a + 1), .008 * H * b * amp), 'body': (.5 * b, 0, .9 * sin(a) * amp), 'chest': (-.9 * b * amp, .8 * sin(a), -.7 * sin(a)), '*ribs': (.035 * b, .02 * b, .03 * b), 'neck_1': (1.6 * sin(2 * a - .5) * amp, look * .35 * sin(a - .3), 0), 'neck_2': (1.4 * sin(2 * a - .9) * amp, look * .35 * sin(a - .5), 0), 'head': (2 * sin(2 * a - 1.3) + 2 * sin(a), look * .5 * sin(a - .7) + 3 * sin(3 * a), 2.5 * sin(a - .4)), 'jaw': (2 + 1.5 * sin(2 * a), 0, 0)}
        e = 14 * pulse(t, .20, .27, .03) + 12 * pulse(t, .62, .67, .02); o['ear_L'] = (0, 0, e); o['ear_R'] = (0, 0, -12 * pulse(t, .40, .46, .03))
        for i in range(tail): o[f'tail_{i + 1}'] = (1.5 * sin(2 * a - .6 * i), sway * sin(a - .55 * i), 0)
        return pose(o, extra(t)) if extra else o
    return loop(D, f)
GAITS = {'walk': (dict(hL=0., fL=.25, hR=.5, fR=.75), .64), 'trot': (dict(hL=0., fR=.03, hR=.5, fL=.53), .46), 'gallop': (dict(hL=0., hR=.12, fL=.48, fR=.62), .30)}
def walk4(H, T, stride, gait='walk', lift=.10, tail=5, bob=1., nod=1., extra=None, toe=38, sway=1., flex=0.):
    ph, du = GAITS[gait]
    def f(t):
        a = 2 * pi * t; o = {}; two = 2 if gait != 'gallop' else 1; p0 = {'walk': .8, 'trot': -.5, 'gallop': 2.2}[gait]; z = sin(two * a + p0)
        o['@body'] = (.014 * H * sin(a + .6) * sway, 0, (.016 * H * z - .012 * H) * bob); o['body'] = (1.4 * bob * sin(two * a + .3) + flex * sin(a + 1.2), 3.2 * sin(a + .3) * sway, 2.6 * sin(a) * sway); o['chest'] = (-1.6 * bob * sin(two * a + .3) - flex * 1.6 * sin(a + .9), -5 * sin(a + .3) * sway, -3.4 * sin(a + .5) * sway)
        o['neck_1'] = (2.6 * nod * sin(two * a - .4) + flex * .6 * sin(a - .2), 1.6 * sin(a), 0); o['neck_2'] = (2. * nod * sin(two * a - .8), 1.6 * sin(a - .3), 0); o['head'] = (-3.4 * nod * sin(two * a - .9) - flex * .3 * sin(a), 1.4 * sin(a - .4), 1.5 * sin(a) * sway); o['jaw'] = (3 + 2 * sin(two * a), 0, 0); o['ear_L'] = (0, 0, 5 * sin(two * a)); o['ear_R'] = (0, 0, -5 * sin(two * a)); o['*ribs'] = (.02 * sin(two * a),) * 3
        for c, q in ph.items():
            p = (t + q) % 1; x = list(step(p, stride, lift * H, du, toe)); u = p / du
            if p < du: x[3] = -16 * ssm(.72, 1., u) + 10 * (1 - ssm(0, .12, u)) * 0
            else: x[3] = -16 * (1 - ssm(0, .2, (p - du) / (1 - du))) - toe * sin(pi * (p - du) / (1 - du)) ** 1.0
            o['>' + c] = tuple(x)
        for i in range(tail): o[f'tail_{i + 1}'] = (2 * sin(two * a - .6 * i), 5 * sin(a - .55 * i) * sway, 0)
        return pose(o, extra(t)) if extra else o
    return loop(T, f)
def rear(H, L, a, up=.55, spread=.0, reach=0., jit=0.):
    """body pitched up by a degrees about the hips; fore feet lifted"""
    z = L * sin(rad(a)); return {'body': (-a, 0, 0), '@body': (0, .05 * H, -.04 * H + jit), **{'>f' + s: (q * spread * H, .10 * H - reach * H, z * up + .22 * H, -55) for s, q in (('L', 1), ('R', -1))}}
def bites(H, tail=5, lunge=.22, dn=1., T=1.15, side=1, wind=1., extra=(), claw=0.):
    """snap: gather, hit at 0.35 s, drag, settle"""
    e = dict(extra); g = lambda k: e.get(k, {}); s = side; c0 = {'>fR': (0, .04 * H, .34 * H * claw, -40 * claw)} if claw else {}; c1 = {'>fR': (.10 * H, -.55 * H * claw, .22 * H * claw, 25 * claw)} if claw else {}; c2 = {'>fR': (.18 * H, -.10 * H * claw, 0, 0)} if claw else {}
    return keys([(0, F4), (.17, pose(F4, {'@body': (0, .13 * H * wind, -.06 * H), 'body': (3, 0, 0), 'chest': (2, 5 * s, 3 * s), 'neck_1': (-16 * wind, 8 * s, 0), 'neck_2': (-14 * wind, 8 * s, 0), 'head': (12, 4 * s, 8 * s), 'jaw': (10, 0, 0), 'ear_L': (0, 0, -20), 'ear_R': (0, 0, 20)}, tl(tail, -3, -4 * s), c0, g('wind'))),
        (.29, pose(F4, {'@body': (0, -.08 * H, -.03 * H), 'body': (2, 0, 0), 'neck_1': (2, 0, 0), 'neck_2': (-6, 0, 0), 'head': (-10, 0, -4 * s), 'jaw': (30, 0, 0)}, c0, g('open'))),
        (.36, pose(F4, {'@body': (0, -lunge * H, -.07 * H), 'body': (5, -2 * s, 0), 'chest': (7, -5 * s, -4 * s), 'neck_1': (17 * dn, -5 * s, 0), 'neck_2': (13 * dn, -5 * s, 0), 'head': (-9, -4 * s, -10 * s), 'jaw': (2, 0, 0), 'ear_L': (0, 0, -14), 'ear_R': (0, 0, 14)}, tl(tail, 3, 5 * s), c1, g('hit'))),
        (.52, pose(F4, {'@body': (0, -lunge * .8 * H, -.08 * H), 'body': (4, -3 * s, 0), 'chest': (6, -8 * s, -5 * s), 'neck_1': (14 * dn, -10 * s, 0), 'neck_2': (10 * dn, -12 * s, 0), 'head': (2, -10 * s, -16 * s)}, tl(tail, 2, 7 * s), c1, g('hit'))),
        (T * .78, pose(F4, {'@body': (0, .02 * H, -.02 * H), 'neck_1': (-5, 2 * s, 0), 'neck_2': (-3, 2 * s, 0), 'head': (3, 0, 0)}, tl(tail, -1, -2 * s), c2)), (T, F4)])
def hits(H, tail=5, T=.5): return keys([(0, F4), (.08, pose(F4, {'@body': (.03 * H, .10 * H, -.05 * H), 'body': (-4, 3, 6), 'chest': (-5, 7, 5), 'neck_1': (-12, 10, 0), 'neck_2': (-10, 9, 0), 'head': (-14, 8, 14), 'jaw': (18, 0, 0), 'ear_L': (0, 0, -26), 'ear_R': (0, 0, 26)}, tl(tail, 4, -5))), (.24, pose(F4, {'@body': (0, .05 * H, -.05 * H), 'chest': (3, 0, 0), 'neck_1': (8, 2, 0), 'head': (8, 0, 0)}, tl(tail, -2, 3))), (T, F4)])
def dies(H, drop, tail=5, T=2.2, roll=16, neck=26, out=.22, extra=None, fwd=.0, head=(0, 0, 0)):
    """stagger, fore legs give way, chest hits, hindquarters follow, head falls last. drop = how far the trunk sinks"""
    ex = extra or (lambda k: {}); L_ = lambda o, y, yh: {'>fL': (o * H, -y * H, 0, 0), '>fR': (-o * H * .7, -y * .6 * H, 0, 0), '>hL': (o * .8 * H, -yh * H, 0, 0), '>hR': (-o * .8 * H, -yh * .7 * H, 0, 0)}
    a = {'neck_1': (neck * .9, 6, 0), 'neck_2': (neck * .55, 7, 0), 'head': (-neck * .5 + head[0], 8 + head[1], 22 + head[2]), 'jaw': (14, 0, 0), 'ear_L': (0, 0, 24), 'ear_R': (0, 0, -24)}
    return keys([(0, F4), (.22, pose(F4, {'@body': (.05 * H, .08 * H, -.02 * H), 'body': (-7, 0, 5), 'chest': (-7, 0, 5), 'neck_1': (-18, 6, 0), 'neck_2': (-18, 6, 0), 'head': (-20, 5, 12), 'jaw': (30, 0, 0)}, tl(tail, -5, 4), ex(.2))), (.62, pose(L_(out * .3, .05, -.02), {'@body': (.02 * H, .02 * H, -.12 * H), 'body': (4, 0, -5), 'chest': (6, 0, -4), 'neck_1': (6, -6, 0), 'neck_2': (4, -4, 0), 'head': (4, 0, -8), 'jaw': (12, 0, 0)}, ex(.5))),
        (.98, pose(L_(out, .24, .02), {'@body': (.04 * H, -.05 * H, -drop * .62), 'body': (9, 0, 4), 'chest': (5, 0, 4), 'neck_1': (neck * .2, 5, 0), 'neck_2': (0, 5, 0), 'head': (-8, 0, 6), 'jaw': (18, 0, 0)}, tl(tail, 3, 2), ex(.8))), (1.26, pose(L_(out * 1.2, .30, .16), {'@body': (.07 * H, -(.06 + fwd) * H, -drop), 'body': (1, 0, roll * .8), 'chest': (2, 0, roll * .3), **{k: tuple(.75 * x for x in v) for k, v in a.items()}}, tl(tail, 1, 4), ex(1.))),
        (1.40, pose(L_(out * 1.2, .30, .17), {'@body': (.07 * H, -(.06 + fwd) * H, -drop * .965), 'body': (0, 0, roll * .95), 'chest': (2, 0, roll * .4), **a}, tl(tail, 1, 4), ex(1.))), (1.60, pose(L_(out * 1.2, .30, .17), {'@body': (.07 * H, -(.06 + fwd) * H, -drop), 'body': (0, 0, roll), 'chest': (2, 0, roll * .4), **{**a, 'jaw': (8, 0, 0)}}, tl(tail, 1, 4), ex(1.))), (T, pose(L_(out * 1.2, .30, .17), {'@body': (.07 * H, -(.06 + fwd) * H, -drop), 'body': (0, 0, roll), 'chest': (2, 0, roll * .4), **{**a, 'jaw': (6, 0, 0)}}, tl(tail, 1, 4), ex(1.)))])
def shake(t, f=17., a=1.): return a * math.sin(t * f * 2 * pi / 1.) * (1 + .5 * math.sin(t * 7.3))
def slam4(H, L, T=2.8, ang=34, tail=5, extra=None):
    """rear up, hang, come down with both fore feet at 86 %"""
    ex = extra or (lambda k: {}); h = T * .86; return keys([(0, F4), (T * .16, pose(F4, {'@body': (0, .12 * H, -.12 * H), 'body': (5, 0, 0), 'chest': (4, 0, 0), 'neck_1': (10, 0, 0), 'neck_2': (6, 0, 0), 'head': (6, 0, 0)}, tl(tail, -4), ex('crouch'))), (T * .42, pose(F4, rear(H, L, ang * .92, .6, .06), {'neck_1': (8, 0, 0), 'neck_2': (10, 0, 0), 'head': (14, 0, 0), 'jaw': (26, 0, 0)}, tl(tail, 9), ex('up'))), (T * .66, pose(F4, rear(H, L, ang, .7, .10), {'chest': (-6, 0, 0), 'neck_1': (-6, 0, 0), 'neck_2': (-4, 0, 0), 'head': (4, 4, 0), 'jaw': (30, 0, 0)}, tl(tail, 9), ex('up'))), (T * .77, pose(F4, rear(H, L, ang * 1.05, .8, .10), {'chest': (-9, 0, 0), 'neck_1': (-12, 0, 0), 'neck_2': (-8, 0, 0), 'head': (4, 0, 0), 'jaw': (34, 0, 0)}, tl(tail, 9), ex('up'))),
        (h, pose({**F4, '>fL': (.08 * H, -.22 * H, 0, 0), '>fR': (-.08 * H, -.22 * H, 0, 0)}, {'@body': (0, -.12 * H, -.20 * H), 'body': (9, 0, 0), 'chest': (10, 0, 0), 'neck_1': (18, 0, 0), 'neck_2': (10, 0, 0), 'head': (-10, 0, 0), 'jaw': (16, 0, 0)}, tl(tail, -9), ex('down'))), (h + .12, pose({**F4, '>fL': (.08 * H, -.22 * H, 0, 0), '>fR': (-.08 * H, -.22 * H, 0, 0)}, {'@body': (0, -.11 * H, -.15 * H), 'body': (6, 0, 0), 'chest': (7, 0, 0), 'neck_1': (12, 0, 0), 'neck_2': (6, 0, 0), 'head': (-4, 0, 0)}, tl(tail, -4), ex('down'))), (max(T, h + .4), pose(F4, {'@body': (0, 0, -.03 * H)}))], over=lambda t: {'body': (0, 0, .5 * shake(t, 9) * pulse(t, T * .45, T * .78, .1)), 'head': (0, 1.4 * shake(t, 11) * pulse(t, T * .45, T * .78, .1), 0)})
def sweep4(H, T=2.5, tail=5, s=1, extra=None, neck=1., tk=1.):
    """coil to one side, whip head and tail through the front at 86 %"""
    ex = extra or (lambda k: {}); h = T * .86; w = {'@body': (.10 * s * H, .10 * H, -.12 * H), 'body': (2, 10 * s, 4 * s), 'chest': (2, 18 * s, 6 * s), 'neck_1': (4, 22 * s * neck, 0), 'neck_2': (4, 22 * s * neck, 0), 'head': (4, 14 * s, 12 * s), 'jaw': (14, 0, 0), '>f' + ('L' if s > 0 else 'R'): (.10 * s * H, .06 * H, 0, 0)}; e = {'@body': (-.10 * s * H, -.14 * H, -.10 * H), 'body': (2, -12 * s, -4 * s), 'chest': (4, -18 * s, -8 * s), 'neck_1': (10, -20 * s * neck, 0), 'neck_2': (8, -22 * s * neck, 0), 'head': (-4, -14 * s, -16 * s), 'jaw': (22, 0, 0), '>f' + ('R' if s > 0 else 'L'): (-.14 * s * H, -.16 * H, 0, 0)}
    return keys([(0, F4), (T * .35, pose(F4, w, tl(tail, 1, 8 * s * tk), ex('wind'))), (T * .68, pose(F4, plus(w, {'chest': (0, 5 * s, 0), 'neck_1': (-3, 5 * s, 0)}), tl(tail, 1, 11 * s * tk), ex('wind'))), (h - .10, pose(F4, {'@body': (0, 0, -.13 * H), 'neck_1': (8, 4 * s, 0), 'neck_2': (6, 8 * s, 0), 'head': (0, 6 * s, 0), 'jaw': (26, 0, 0)}, tl(tail, 0, 0), ex('hit'))), (h, pose(F4, {k: (tuple(.8 * x for x in v)) for k, v in e.items()}, tl(tail, 0, -8 * s * tk), ex('hit'))), (h + .14, pose(F4, e, tl(tail, 0, -13 * s * tk), ex('hit'))), (max(T, h + .45), F4)])
def roar4(H, T=2.6, tail=5, extra=None, dn=10, up=26):
    ex = extra or (lambda k: {}); return keys([(0, F4), (T * .20, pose(F4, {'@body': (0, .10 * H, -.14 * H), 'body': (4, 0, 0), 'chest': (6, 0, 0), 'neck_1': (dn * 1.6, 0, 0), 'neck_2': (dn, 0, 0), 'head': (dn, 0, 0), '*ribs': (.10, .06, .08)}, tl(tail, -4), ex('wind'))), (T * .38, pose(F4, {'@body': (0, -.05 * H, .02 * H), 'body': (-6, 0, 0), 'chest': (-6, 0, 0), 'neck_1': (-up * .7, 0, 0), 'neck_2': (-up * .4, 0, 0), 'head': (-up * .3, 0, 0), 'jaw': (38, 0, 0), '*ribs': (.02, .0, .0), 'ear_L': (0, 0, -20), 'ear_R': (0, 0, 20)}, tl(tail, 8), ex('roar'))), (T * .80, pose(F4, {'@body': (0, -.05 * H, .0), 'body': (-5, 0, 0), 'chest': (-5, 0, 0), 'neck_1': (-up * .6, 0, 0), 'neck_2': (-up * .4, 0, 0), 'head': (-up * .2, 0, 0), 'jaw': (34, 0, 0), '*ribs': (-.05, -.03, -.04)}, tl(tail, 8), ex('roar'))), (T, F4)], over=lambda t: {k: tuple(x * pulse(t, T * .36, T * .82, .12) for x in v) for k, v in {'head': (1.6 * shake(t, 13), 5 * math.sin(t * 5), 2.5 * shake(t, 10)), 'neck_2': (0, 5 * math.sin(t * 5 + .5), 0), 'jaw': (2.5 * shake(t, 15), 0, 0), '@body': (0, 0, .006 * H * shake(t, 14))}.items()})
def toes(P, c, z, r, L, ang=(-30, 0, 30), back=None, pad=.55, yaw=0.):
    """field of a clawed foot: toes fan out from c (ball of the foot, on the ground at height z)"""
    D = []
    for a in ang: d = A([math.sin(rad(a + yaw)), -math.cos(rad(a + yaw)), 0]); c0 = A([c[0], c[1], z + r * 1.5]); D.append(chain(P, [c0, c0 + d * L * .45 + [0, 0, -r * .2], c0 + d * L * .80 + [0, 0, -r * .75], c0 + d * L], [r * 1.05, r * .92, r * .72, r * .55], r * .35)); D.append(ell(P, c0 + d * L * .78 + [0, 0, -r * .95], A([.62, .62, .5]) * r * 1.0))
    if back: d = A([math.sin(rad(yaw)), math.cos(rad(yaw)), 0]); c0 = A([c[0], c[1], z + r * 1.5]); D.append(chain(P, [c0, c0 + d * back * .5, c0 + d * back + [0, 0, -r * .6]], [r, r * .7, r * .5], r * .3))
    return sm(D, r * .35)
def claws(c, z, r, L, cl, ang=(-30, 0, 30), back=None, yaw=0., mat='Claw', seg=8, n=9, up=1.):
    o = []
    for a, l0, k in [(q, L, 1.) for q in ang] + ([(180, back, .8)] if back else []):
        d = A([math.sin(rad(a + yaw)), -math.cos(rad(a + yaw)), 0]); b = A([c[0], c[1], z + r * .85]) + d * l0 * .93; o.append(horn([b, b + d * cl * .5 * k + [0, 0, r * .42 * up], b + d * cl * k + [0, 0, -r * .15], b + d * cl * 1.18 * k + [0, 0, -r * .80]], np.array([.62, .55, .34, .05]) * r, mat, seg, n, 1.15, UPZ, .25))
    return o
def scale_proto(mat, tip=.30, w=.52, dome=.16, thick=.07, keel=.05, nx=4, ny=4, dark=.42, uvk=.55):
    """one cheap overlapping plate: root at 0, along +y, facing +z, unit length"""
    u = np.linspace(-1, 1, nx + 1); t = np.linspace(0, 1, ny + 1); R_ = []
    for y in t: q = w * (.80 + .20 * math.sin(pi * min(1, y * 1.1))) * math.sqrt(max(0, 1 - max(0, (y - (1 - tip * 1.6)) / (tip * 1.6)) ** 2.4)) + .02; R_.append([(x * q, y, dome * (1 - x * x) * (.4 + .6 * y) + keel * math.exp(-(x * 3.2) ** 2) * y) for x in u])
    P = np.array(R_); g = gm(gridm(P), mat); n = nx + 1; g = g if g.n[:, 2].mean() > 0 else G(g.v, g.f[:, ::-1], mat); rim = [i * n for i in range(ny + 1)] + [ny * n + i for i in range(1, n)] + [i * n + nx for i in range(ny - 1, -1, -1)]; a = g.v[rim]; b = a - [0, .02, thick]; k = len(rim); V = np.r_[a, b]; F = [f for i in range(k - 1) for f in ([i, i + 1, k + i + 1], [i, k + i + 1, k + i])]; r = G(V, F, mat); c = r.v.mean(0); fn = np.cross(r.v[r.f[:, 1]] - r.v[r.f[:, 0]], r.v[r.f[:, 2]] - r.v[r.f[:, 0]])
    if (fn * (r.cen() - c)).sum() < 0: r = G(V, r.f[:, ::-1], mat)
    r.paint(.55); g.uv = g.v[:, [1, 0]] * uvk; r.uv = r.v[:, [1, 0]] * uvk; g.paint(lambda P, N: (dark + (1 - dark) * ssm(.10, .65, P[:, 1]))[:, None]); return cat([g, r])
def surf_rows(f, ax, z0, z1, size, half, wd, far=3., ov=.80, rs=None):
    """overlapping rows on a trunk facing -Y: ax(z) = y of the axis, size(z), half(z) degrees either side, wd(z) = half width in metres"""
    P, Sz = [], []; z = z0; r = 0
    while z > z1: h = float(size(z)); H_ = float(half(z)); n = max(2, int(round(2 * float(wd(z)) * rad(H_) / 1.2 / h))); u = ((np.arange(n) + .5 * (r % 2) + .25) / n * 2 - 1) * rad(H_); P += [(float(ax(z)), z, x) for x in u]; Sz += [h] * n; z -= h * ov; r += 1
    Q = np.array([v3(far * sin(x), y - far * cos(x), z) for y, z, x in P]); D = np.array([v3(-sin(x), cos(x), 0) for _, _, x in P]); Q = march(f, Q, D, 60); k = np.abs(f(Q)) < .03; return Q[k], unit(grad(f, Q[k], .02)), np.array(Sz)[k]
