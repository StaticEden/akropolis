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
def quad_field(S, trunk, neck, tailr, fu, fl, fm, hu, hl, hm, ks=(.10, .06), extra=None, foot=None, up0=(.10, .16)):
    """whole four-legged body: rows are half widths (side, front/top, back/bottom). fu fl fm = upper arm, forearm, pastern; hu hl hm = thigh, shin, hock. returns f and the UV lines"""
    a = lambda k: A(S[k], float); f0, f1, f2, f3, h0, h1, h2, h3 = [a(k) for k in ('f0', 'f1', 'f2', 'f3', 'h0', 'h1', 'h2', 'h3')]; F_ = (0, -1, 0); T_ = [Sweep([p for p, _ in trunk], [r for _, r in trunk]), Sweep([p for p, _ in neck], [r for _, r in neck])]; tl_ = Sweep([S['t'][0] + A([0, -.12, .0]) * np.linalg.norm(A(S['t'][1]) - S['t'][0]) * 4] + list(S['t']), [tailr[0] * 1.25] + list(tailr)) if tailr is not None else None
    z = f0[2]; up = Sweep([f0 * v3(.72, 1, 1) + [0, -.02 * z, up0[0] * z], f0 * .5 + f1 * .5 + [.02 * z, 0, 0], f1], fu, F_); lo = Sweep([f1, f1 * .5 + f2 * .5 + [0, -.012 * z, 0], f2], fl, F_); pa = Sweep([f2, f2 * .5 + f3 * .5, f3 + [0, 0, .02 * z]], fm, F_); th = Sweep([h0 * v3(.8, 1, 1) + [0, .0, up0[1] * z * .5], h0 * .5 + h1 * .5 + [.02 * z, 0, 0], h1], hu, F_); sh_ = Sweep([h1, h1 * .55 + h2 * .45 + [0, .015 * z, 0], h2], hl, F_); ho = Sweep([h2, h2 * .5 + h3 * .5, h3 + [0, 0, .02 * z]], hm, F_)
    def f(P):
        s = sym(P); t = smin(T_[0](P), T_[1](P), ks[0] * z); t = smin(t, tl_(P), ks[0] * z * .7) if tl_ else t; fo = smin(up(s), smin(lo(s), pa(s), ks[1] * z * .5), ks[1] * z * .7); hi = smin(th(s), smin(sh_(s), ho(s), ks[1] * z * .5), ks[1] * z * .7)
        if foot: a_, b_ = foot(s); fo = smin(fo, a_, ks[1] * z * .5); hi = smin(hi, b_, ks[1] * z * .5)
        d = smin(smin(t, fo, ks[0] * z), hi, ks[0] * z); return extra(P, s, d) if extra else d
    m = lambda p, q: A(p) * v3(q, 1, 1); ch = [([p for p, _ in neck][::-1] + [p for p, _ in trunk][::-1][1:] + (list(S['t'])[1:] if tailr is not None else []), UPZ)]
    for q in (1, -1): ch += [([m(f0 * .3 + f1 * .7, q), m(f1, q), m(f2, q), m(f3, q)], (q, 0, .05), 1.1), ([m(h0 * .35 + h1 * .65, q), m(h1, q), m(h2, q), m(h3, q)], (q, 0, .05), 1.1)]
    f.tail = tl_; f.trunk = T_[0]; f.neck = T_[1]; return f, ch
QB = ['body', 'chest', 'neck_1', 'neck_2', 'head']
def qbones(tail): return QB + [f'tail_{i + 1}' for i in range(tail)] + [a + b + c for a in ('fore', 'hind') for b in ('_up', '_lo', '_ft') for c in ('_L', '_R')] + [f'toe_{a}_{b}' for a in 'fh' for b in 'LR']
def paw(P, c, r, L, n=4, claw=0):
    """soft paw: pads in a row, on the ground"""
    x = np.linspace(-1, 1, n); return sm([ell(P, (c[0], c[1] + .15 * L, r * .95), (r * 1.35, L * .55, r * .95))] + [ell(P, (c[0] + a * r * 1.15, c[1] - L * (.62 - .16 * a * a), r * .62), (r * .50, L * .42, r * .62)) for a in x], r * .22)
def pawclaws(c, r, L, cl, n=4, mat='Claw', seg=7): return [horn([v3(c[0] + a * r * 1.18, c[1] - L * (.96 - .16 * a * a), r * .70), v3(c[0] + a * r * 1.25, c[1] - L * (.96 - .16 * a * a) - cl * .6, r * .62), v3(c[0] + a * r * 1.28, c[1] - L * (.96 - .16 * a * a) - cl, r * .10)], np.array([.26, .19, .02]) * r, mat, seg, 6, 1.2) for a in np.linspace(-1, 1, n)]
def hoof(P, c, r, h): """cloven hoof, closed"""; return smin(cone(P, (c[0] - r * .42, c[1] - r * .25, r * .30), (c[0] - r * .32, c[1] + r * .25, h), r * .62, r * .60), cone(P, (c[0] + r * .42, c[1] - r * .25, r * .30), (c[0] + r * .32, c[1] + r * .25, h), r * .62, r * .60), .004)
def canine(rg, o, Rm, k, bones=('head', 'jaw'), wide=1., muz=1., flews=0., skin='Coat', eye=0, er=.034, h=.021, teeth=1., brow=1., tone=1., jawopen=0., ears=None, dec=.5, nose=True, uvt=.8, eyein=0.):
    """dog, wolf, fox or worse. o = back of the skull, Rm = axes, k = length nose to nape. returns (parts, map head space -> world)"""
    W = wide; to = lambda p: A(p, float) @ Rm.T * k + o; fr_ = lambda P: (P - o) @ Rm / k; e0 = v3(.112 * W - eyein, -.40, .075); m = muz
    U = Sweep([(0, -.28, .02), (0, -.45, .015), (0, -.68, -.012), (0, -.93, -.03)], [(.165 * W, .15, .12), (.128 * W * m, .118, .095), (.092 * W * m, .080, .072), (.072 * W * m, .062, .055)]); JW = Sweep([(0, -.16, -.115), (0, -.42, -.135), (0, -.70, -.130), (0, -.87, -.118)], [(.135 * W, .05, .07), (.100 * W * m, .030, .055), (.066 * W * m, .024, .040), (.045 * W * m, .022, .030)])
    def hf(q):
        s = sym(q); f = sm([ell(q, (0, -.17, .055), (.185 * W, .25, .175)), U(q), ell(q, (0, -.02, -.02), (.17 * W, .16, .19))], .07); f = smin(f, cone(s, (.050, -.45, .115), (.150 * W, -.33, .150), .022 * brow, .040 * brow), .035); f = smin(f, ell(s, (.150 * W, -.27, -.02), (.050, .15, .062)), .05); f = smin(f, ell(s, (.10 * W, -.14, .16), (.07, .13, .06)), .05)
        f = ssub(f, cone(s, (0, -.52, .175), (0, -.40, .22), .028, .04), .05); f = ssub(f, sph(s, e0 + [.012, -.012, 0], er * 1.18), .012); f = smin(f, torus(s, e0 + [-.002, 0, .002], (.78, -.60, .08), er * 1.02, er * .22), .010); f = smin(f, ell(s, (.052 * W * m, -.86, -.055), (.032 * m, .085, .045)), .03)
        if flews: f = smin(f, ell(s, (.075 * W * m, -.62, -.10), (.030, .20, .075 * flews)), .04)
        f = smin(f, ell(q, (0, -.945, -.005), (.058 * m, .042, .046)), .02); f = ssub(f, ell(s, (.026 * m, -.985, -.006), (.013, .022, .012)), .006); f = ssub(f, cone(s, (0, -.99, -.012), (0, -.95, -.07), .004, .004), .008); return f + .0035 * fbm(q, 14, 3)
    lo, hi = to(np.array([(x, y, z) for x in (-.36, .36) for y in (-1.06, .22) for z in (-.30, .34)])).min(0), to(np.array([(x, y, z) for x in (-.36, .36) for y in (-1.06, .22) for z in (-.30, .34)])).max(0)
    g = sdf(lambda P: hf(fr_(P)) * k, lo, hi, h * k, dec, skin); g = uvflow(g, [([to((0, -1., -.02)), to((0, -.6, 0)), to((0, -.2, .02)), to((0, .15, 0))], Rm @ UPZ)], uvt); q = fr_(g.v); s = np.abs(q[:, :1]) * v3(1, 0, 0) + q * v3(0, 1, 1); dk = np.exp(-((s - e0) ** 2).sum(1) / (er * 1.6) ** 2); lip = np.exp(-((q[:, 2] + .075 + .05 * (q[:, 1] + .9)) / .025) ** 2) * (q[:, 1] < -.35); np_ = ssm(.055, .040, np.linalg.norm((q - v3(0, -.955, -.005)) / v3(1.3, 1, 1.05), axis=1)); g.c = g.c * (1 - .75 * dk[:, None]) * (1 - .55 * lip[:, None]) * tone; P = [g]
    if nose: a, b = g.split(ssm(.062, .045, np.linalg.norm((fr_(g.cen()) - v3(0, -.955, -.005)) / v3(1.3, 1, 1.05), axis=1)) > .5, 'Nose'); P = [a, b]
    j = sdf(lambda Q: (lambda q: ssub(JW(q), ell(q, (0, -.60, -.095), (.052 * W * m, .30, .020)), .008))(fr_(Q)) * k, lo, hi, h * k, dec, skin); j = uvflow(j, [([to((0, -.9, -.12)), to((0, -.5, -.13)), to((0, -.1, -.12))], Rm @ -UPZ)], uvt); j.c = j.c * tone; a, b = j.split((lambda c: (c[:, 2] > -.128 + 0 * c[:, 1]) & (np.abs(c[:, 0]) < .060 * W * m) & (c[:, 1] < -.30))(fr_(j.cen())), 'Gum')
    tg = gm(tube([(0, -.25, -.118), (0, -.45, -.102), (0, -.65, -.098), (0, -.80, -.104)], [.05 * W * m, .055 * W * m, .048 * W * m, .02], 'x', 8, 8, flat=.30), 'Gum'); pal = gm(ball((0, -.58, -.062), (.055 * W * m, .30, .018), 'x', 6, 10), 'Gum'); tg.xf(Rm * 1., o, k); pal.xf(Rm * 1., o, k); T_ = []; Tj = []
    if teeth:
        up_ = [(.050, -.905, .085, .017), (.022, -.945, .035, .010), (.062, -.80, .040, .013), (.068, -.72, .046, .015), (.074, -.63, .056, .018), (.080, -.53, .046, .017), (.084, -.45, .036, .015)]; lo_ = [(.036, -.860, .080, .016), (.014, -.885, .030, .009), (.050, -.76, .034, .012), (.058, -.67, .040, .014), (.066, -.57, .048, .016), (.074, -.47, .036, .014)]
        for q in (1, -1):
            for x, y, l, r in up_: x = x * W * m; b0 = to((q * x, y, -.080 - .0 * y)); T_.append(horn([b0, to((q * x * 1.03, y - .004, -.080 - l * .55 * teeth)), to((q * x * .98, y + .012, -.080 - l * teeth))], np.array([1, .72, .05]) * r * k, 'Tooth', 6, 5, 1.2, tile=.1 * k))
            for x, y, l, r in lo_: x = x * W * m; b0 = to((q * x, y, -.120)); Tj.append(horn([b0, to((q * x * 1.03, y - .002, -.120 + l * .55 * teeth)), to((q * x * .98, y + .010, -.120 + l * teeth))], np.array([1, .72, .05]) * r * k, 'Tooth', 6, 5, 1.2, tile=.1 * k))
    for x in P + [pal] + T_: rg.w1(x, bones[0])
    for x in [a, b, tg] + Tj: rg.w1(x, bones[1])
    P += [pal, a, b, tg] + T_ + Tj
    for q in (1, -1): P.append(rg.w1(eyeball(to(e0 * v3(q, 1, 1)), er * k, Rm @ v3(q * .80, -.60, .05), eye, up=Rm @ UPZ), bones[0]))
    return P, to, fr_
def ear(rg, base, tip, out, w, bone, mat='Coat', inner='Gum', cup=.35, k=1., notch=0., rgb=1., n=9):
    """cupped ear: base -> tip, opening faces out"""
    base, tip = A(base, float), A(tip, float); L = np.linalg.norm(tip - base); F_ = frame(tip - base, out); t = np.linspace(0, 1, n); x = np.linspace(-1, 1, 7); R_ = [[(w * a * (sin(pi * min(1, .18 + .82 * y) ** .85) ** .8 * (1 - .15 * y)), y * L - .10 * L * a * a * (1 - y), cup * w * (a * a) * (1 - .4 * y) + .10 * L * y * y) for a in x] for y in t]; g = gm(gridm(np.array(R_)), mat); g.uv = g.v[:, [0, 1]] * v3(1, -1, 1)[:2] / (.8 * k); g = g if (g.n[:, 2].mean() > 0) else G(g.v, g.f[:, ::-1], mat, uv=g.uv); i = G(g.v + [0, 0, .004 * k], g.f, inner, uv=g.uv); i.paint(lambda P, N: (.55 + .6 * np.abs(P[:, :1]) / w)); b = G(g.v - g.n * .10 * w * (1 - .7 * g.v[:, 1:2] / L), g.f[:, ::-1], mat, uv=g.uv); b.paint(rgb); o = [i, b]; [q.xf(F_, base) for q in o]; [rg.w1(q, bone) for q in o]; return o
def furmats(coat='#4a4038', nk=1.1, two=True):
    own('Coat', 'fur', coat, .95, nk=nk); own('CFur', 'furcard', '#ffffff', .85, cut=.38, two=True); own('Nose', 'skin', '#1c1918', .55); own('Gum', 'skin', '#5a2a28', .5)
def furcoat(g, s, L, W, flow, rgb, mask=None, cols=(0, 1, 2), seed=5, raise_=.16, bend=.10, ny=3, nx=1, jit=.16, lift=0., **k): return coat(g, s, L, W, flow, 'CFur', list(cols), 4, mask, rgb, np.random.RandomState(seed), jit, lift, raise_, bend, nx=nx, ny=ny, root=.40, **k)
def rescale3(gs, rg, acts, K_, uvk=1.):
    """design near human size, ship big. uvk: how much finer the surface gets"""
    for g in gs: g.v = g.v * K_; g.uv = g.uv * (K_ * uvk if g.mat not in ('Eye', 'Feather') and not g.card else 1.); g.base = None if g.base is None else g.base * K_
    _, rg, acts = K.rescale([], rg, acts, K_); return gs, rg, acts
# ------------------------------------------------------------------ skin wings (modelled spread, folded by the pose)
def wing_bones(W, root='chest'):
    """W: s e w (shoulder elbow wrist) and f = finger tips, first = leading edge"""
    o = []
    for s, q in (('L', 1), ('R', -1)):
        m = lambda p: A(p, float) * v3(q, 1, 1); o += [('wing_1_' + s, root, m(W['s']), m(W['e'])), ('wing_2_' + s, 'wing_1_' + s, m(W['e']), m(W['w']))]
        for i, t in enumerate(W['f']): o += [(f'fin_{i + 1}_{s}', 'wing_2_' + s, m(W['w']), m(A(W['w']) * .5 + A(t) * .5)), (f'fin_{i + 1}b_{s}', f'fin_{i + 1}_{s}', m(A(W['w']) * .5 + A(t) * .5), m(t))]
    return o
def wing_skin(rg, W, mat='Membrane', body=None, nu=10, nv=9, sag=.10, dark=1., over=1.10):
    """membrane panels between the fingers and from the last finger to the flank (body = attachment point). left side"""
    w, e, s = A(W['w'], float), A(W['e'], float), A(W['s'], float); T_ = [A(t, float) for t in W['f']]; up = unit(np.cross(T_[-1] - w, T_[0] - w)); up = up if up[2] > 0 else -up; out = []; q = W.get('bend', [0] * len(T_)); fin = lambda i, t: w + (T_[i] - w) * t[:, None] + up * (q[i] * 4 * t * (1 - t))[:, None]
    def wts(P, i, a, t): W_ = np.zeros((len(P), len(rg.names))); k = ssm(.35, .65, t); return W_, k
    for i in range(len(T_) - 1):
        a = np.linspace(0, 1, nu + 1); t = np.linspace(0, 1, nv + 1); A_, B_ = np.meshgrid(a, t, indexing='ij'); A_, B_ = A_.ravel(), B_.ravel(); P = fin(i, B_ * over) * (1 - A_)[:, None] + fin(i + 1, B_ * over) * A_[:, None] - up[None] * (sag * 4 * A_ * (1 - A_) * B_ * np.linalg.norm(T_[i] - T_[i + 1]) * .5)[:, None]; g = gm(gridm(P.reshape(nu + 1, nv + 1, 3)), mat); g.uv = np.stack([(i % 4 + .02 + .96 * A_) / 4, .02 + .97 * B_], 1); g.w = np.zeros((len(P), len(rg.names))); k = ssm(.35, .65, B_)
        for j, wt in ((i, 1 - A_), (i + 1, A_)): g.w[:, rg.id[f'fin_{j + 1}_L']] += wt * (1 - k); g.w[:, rg.id[f'fin_{j + 1}b_L']] += wt * k
        out.append(g)
    if body is not None:
        a = np.linspace(0, 1, nu * 2 + 1); t = np.linspace(0, 1, nv + 1); A_, B_ = np.meshgrid(a, t, indexing='ij'); A_, B_ = A_.ravel(), B_.ravel(); top = np.where((A_ < .5)[:, None], w + (e - w) * (A_ * 2)[:, None], e + (s - e) * (A_ * 2 - 1)[:, None]); bot = T_[-1] * (1 - A_)[:, None] + A(body) * A_[:, None]; P = top + (bot - top) * (B_ * over)[:, None] - up[None] * (sag * 3 * B_ * sin(pi * A_))[:, None]; g = gm(gridm(P.reshape(nu * 2 + 1, nv + 1, 3)), mat); g.uv = np.stack([((A_ * 2 * .98 + 2)) / 4, .02 + .97 * B_], 1); g.w = np.zeros((len(P), len(rg.names))); n = len(T_); kf = (1 - A_) * B_; k = ssm(.35, .65, B_); g.w[:, rg.id[f'fin_{n}_L']] += kf * (1 - k); g.w[:, rg.id[f'fin_{n}b_L']] += kf * k; r = 1 - kf; at = ssm(.35, .65, A_); bodyk = ssm(.6, 1., A_) * B_; g.w[:, rg.id['chest']] += r * bodyk; g.w[:, rg.id['wing_1_L']] += r * (1 - bodyk) * at; g.w[:, rg.id['wing_2_L']] += r * (1 - bodyk) * (1 - at); out.append(g)
    for g in out:
        if (g.n @ up).mean() < 0: g.f = g.f[:, ::-1]; g.renorm()
        g.card = True; g.base = g.v + g.n * .05; g.paint(dark)
    return out
def wing_arm(rg, W, r, mat, spur='Claw', seg=8, armour=None):
    """bones under the membrane, leading edge thick, hooked thumb"""
    w, e, s = [A(W[k], float) for k in 'wes']; T_ = [A(t, float) for t in W['f']]; o = []; up = unit(np.cross(T_[-1] - w, T_[0] - w)); up = up if up[2] > 0 else -up; q = W.get('bend', [0] * len(T_)); a = tubeg([s * 1.0, s * .55 + e * .45 + up * r * .4, e], np.array([1.5, 1.25, .8]) * r, mat, seg + 2, 9); b = tubeg([e, e * .6 + w * .4 + up * r * .2, w], np.array([.85, .95, .62]) * r, mat, seg + 1, 9); o += [rg.w1(a, 'wing_1_L'), rg.w1(b, 'wing_2_L')]
    for i, t in enumerate(T_):
        u = np.linspace(0, 1, 11); C = w + (t - w) * u[:, None] + up * (q[i] * 4 * u * (1 - u))[:, None]; rr = r * (.62 if i == 0 else .36) * (1 - .85 * u) + r * .22 * np.exp(-((u - .5) / .06) ** 2) * (1 if i else .4); g = tubeg(C, rr, mat, seg - (i > 0), up=up); k = ssm(.42, .58, ((g.v - w) @ unit(t - w)) / np.linalg.norm(t - w)); g.w = np.zeros((len(g.v), len(rg.names))); g.w[:, rg.id[f'fin_{i + 1}_L']] = 1 - k; g.w[:, rg.id[f'fin_{i + 1}b_L']] = k; o.append(g)
    d = unit(w - e); o.append(rg.w1(horn([w, w + d * r * 1.6 + up * r * 1.0, w + d * r * 3.4 + up * r * .6, w + d * r * 4.6 - up * r * 1.0], np.array([.55, .42, .25, .02]) * r, spur, 8, 9), 'wing_2_L')); return o
def wingpose(fold, flap=0., F=None, tw=0., curl=0.):
    """fold 0 spread .. 1 folded along the body; flap degrees up; curl: tips bend with the air"""
    F = F or dict(y1=58, y2=-112, fin=(128, 104, 82, 60), up=-28, p=-6, up2=0); o = {'wing_1_L': (F['p'] * fold + tw, F['y1'] * fold, -flap + F['up'] * fold), 'wing_2_L': (0, F['y2'] * fold, F['up2'] * fold - curl * .6)}
    for i, a in enumerate(F['fin']): o[f'fin_{i + 1}_L'] = (0, a * fold, -curl); o[f'fin_{i + 1}b_L'] = (0, 0, -curl * 1.4)
    return pose(o, {k[:-1] + 'R': (v[0], -v[1], -v[2]) for k, v in o.items()})
# ------------------------------------------------------------------ feathered wings (modelled folded along +Y in their own frame, laid on any body)
FW = [v3(0, 0, 0), v3(.40, 1.47, .20), v3(.44, -.20, -.20), v3(.40, 1.15, -.74)]
class FWing:
    """o = shoulder (left), R = axes (Y = where the folded tips point, X = outwards), k = size (1 = 3.7 m primaries)"""
    def __init__(s, o, R, k, root='chest', np_=6, ns=4): s.o, s.R, s.k, s.root, s.np, s.ns = A(o, float), A(R, float), k, root, np_, ns; s.t = lambda p: s.o + A(p, float) @ s.R.T * k
    def bones(s):
        B = []; W0, W1, W2, W3 = FW
        for sd, q in (('L', 1), ('R', -1)):
            m = lambda p: s.t(p) * v3(q, 1, 1); B += [('wing_0_' + sd, s.root, m(W0), m(W0) + [0, .1, 0]), ('wing_1_' + sd, 'wing_0_' + sd, m(W0), m(W1)), ('wing_2_' + sd, 'wing_1_' + sd, m(W1), m(W2)), ('wing_3_' + sd, 'wing_2_' + sd, m(W2), m(W3))]
            for i in range(s.np): p = W2 + (W3 - W2) * (.94 - .84 * i / max(1, s.np - 1)); B.append((f'pri_{i + 1}_{sd}', 'wing_3_' + sd, m(p), m(p + v3(0, 1.5, -.3))))
            for i in range(s.ns): p = W2 + (W1 - W2) * (.12 + .75 * i / max(1, s.ns - 1)); B.append((f'sec_{i + 1}_{sd}', 'wing_2_' + sd, m(p), m(p + v3(0, 1.2, -.3))))
        return B
    def pose(s, t, flap=0., tw=0., lift=0.):
        """0 folded .. 1 spread; angles are turned into the wing's frame"""
        q = lambda a: a * t; a1, a2, a3 = q(-58), q(70), q(-80); o = {'wing_0_L': (0, 0, -88 * t - flap), 'wing_1_L': (a1, 0, 0), 'wing_2_L': (a2 - a1, 0, 0), 'wing_3_L': (a3 - a2, 0, 0)}
        for i, a in enumerate(np.linspace(-82, -30, s.np)): o[f'pri_{i + 1}_L'] = (q(a) - a3 + tw * (i / s.np * 4 - 1), 0, 0)
        for i, a in enumerate(np.linspace(-20, 3, s.ns)): o[f'sec_{i + 1}_L'] = (q(a) - a2, 0, 0)
        from hum import euler
        o = {k: euler(s.R @ E(*v) @ s.R.T) for k, v in o.items()}; return pose(o, {k[:-1] + 'R': (v[0], -v[1], -v[2]) for k, v in o.items()})
    def build(s, rg, slate, grey, white, dens=1., arm='Skin', mat='Feather', bar=0.):
        W0, W1, W2, W3 = FW; k = s.k; out = s.R @ unit(v3(1, .02, .25)); wl = []; d_ = lambda *v: s.R @ v3(*v)
        for P, r, b in (((W0, W0 * .5 + W1 * .5 + [.05, 0, .05], W1), (.20, .16, .12), 'wing_1_L'), ((W1, W1 * .5 + W2 * .5, W2), (.12, .125, .10), 'wing_2_L'), ((W2, W2 * .5 + W3 * .5, W3), (.11, .085, .04), 'wing_3_L')):
            g = tubeg([s.t(p) for p in P], A(r) * k, arm, 8, 7, tile=.8 * max(k, .4)); rg.w1(g, b); wl += [g, coat(g, .17 * k / dens ** .5, .42 * k, .20 * k, d_(.10, 1, -.55), mat, [4, 5, 6], 8, None, lambda P, N: white * .92 + 0 * P, np.random.RandomState(21), .10, .0, .22, .08, nx=1, ny=3, root=.45)]
        def row(n, a, b, d0, d1, l0, l1, w, cols, c0, c1, bones, off, seed, bend=.05, tipc=1., raise_=.02, ny=5, jit=.02, side=0.):
            n = max(4, int(round(n * dens))); r = np.random.RandomState(seed); u = (np.arange(n) + .5) / n; p = np.array([s.t(a + (b - a) * x) for x in u]) + out * off * k + r.randn(n, 3) * .012 * k; d = (A(d0) + (A(d1) - A(d0)) * u[:, None] + r.randn(n, 3) * jit) @ s.R.T; g = cards(p, d, out + r.randn(n, 3) * .04, (l0 + (l1 - l0) * u) * k * (1 + .05 * r.randn(n)), w * k / dens ** .6, mat, r.choice(cols, n), bend=bend, cup=.12, rgb=(c0 + (c1 - c0) * u[:, None]) * (1 + .13 * r.randn(n, 1)), tipc=tipc, raise_=raise_, rs=r, ny=ny, root=.5, side=side, nmix=.4); bi = [rg.id[bones[min(len(bones) - 1, int(x * len(bones)))]] for x in u]; w_ = np.zeros((n, len(rg.names))); w_[np.arange(n), bi] = 1; g.w = np.repeat(w_, g.per, 0); wl.append(g)
        PR = [f'pri_{i + 1}_L' for i in range(s.np)]; SE = [f'sec_{i + 1}_L' for i in range(s.ns)]; F_, C_ = [0, 1, 2, 3], [4, 5, 6]
        row(12, W3 + v3(0, .02, 0), W2 + v3(0, .15, -.05), (.02, 1, -.30), (.03, 1, -.52), 3.7, 2.9, .46, F_, slate * .8, slate * 1.25, PR, .0, 1, .06, v3(.75, .75, .8), ny=6, side=-.03); row(12, W2 + v3(0, .05, 0), W1 + v3(0, 0, .02), (.03, 1, -.50), (-.02, 1, -.34), 2.6, 2.2, .44, F_, slate * 1.15, slate * 1.7, SE, .07, 2, .08, v3(1.5, 1.5, 1.45)); row(15, W2 + v3(0, 0, .05), W1 + v3(0, .1, .06), (.04, 1, -.50), (0, 1, -.30), 1.65, 1.4, .40, [4, 5, 3], slate * 1.9, grey * .62, SE, .13, 3, .10, v3(1.6, 1.6, 1.5), ny=4); row(12, W3 + v3(0, -.2, .02), W2 + v3(0, 0, .02), (.03, 1, -.42), (.04, 1, -.55), 1.5, 1.35, .38, [4, 5, 3], slate * 1.2, slate * 2., PR, .08, 4, .10, v3(1.4, 1.4, 1.35), ny=4)
        row(17, W2 + v3(0, -.06, .08), W1 + v3(0, .1, .11), (.05, 1, -.50), (0, 1, -.28), 1.05, .95, .32, C_, grey * .55, grey * .9, SE, .19, 5, .12, 1.3, .05, ny=3); row(20, W2 + v3(0, -.12, .10), W1 + v3(0, .05, .14), (.06, 1, -.42), (0, 1, -.2), .58, .60, .24, C_, grey * .9, white * .85, ['wing_2_L'], .22, 6, .14, 1., .10, ny=3, jit=.06); row(16, W2 + v3(.02, -.14, -.02), W3 + v3(0, -.3, .04), (.03, 1, -.62), (.05, 1, -.42), .62, .7, .25, C_, white * .8, grey, ['wing_3_L'], .14, 7, .14, 1., .08, ny=3, jit=.05); row(20, W0 + v3(-.05, -.25, .0), W1 + v3(-.15, .1, .06), (.13, 1, -.32), (.0, 1, -.32), .75, .95, .29, C_, white * .9, grey, ['wing_1_L'], .20, 8, .16, .85, .14, ny=3, jit=.09)
        return wl + [g.mirror(rg) for g in wl]
