"""The two bodies (m, f): shape, faces, expressions, skeleton and weights. Everything else (hair, gear) is fitted onto these."""
import numpy as np, json, functools
from . import mh
NB = 13380      # body vertices, the rest are helpers
H = dict(m=1.82, f=1.70)
MACRO = dict(m=dict(muscle=.53, weight=.27, prop=1., race=dict(caucasian=.45, asian=.55)), f=dict(muscle=.47, weight=.34, prop=1., race=dict(caucasian=.45, asian=.55)))
BROAD = dict(m=dict(muscle=.90, weight=.46, prop=.9), f=dict(muscle=.80, weight=.48, prop=.9))
# shared idealised features: narrow V jaw, small fine nose, large calm almond eyes, defined lips. Signed local shapes, see mh.local
FACE = dict(
 m={'head/head-oval': .45, 'head/head-invertedtriangular': .35, 'head/head-fat': -.30, 'head/head-scale-horiz': -.20, 'head/head-scale-vert': -.10, 'chin/chin-width': -.62, 'chin/chin-triangle': .55, 'chin/chin-height': -.22, 'chin/chin-prominent': .10, 'chin/chin-bones': -.40, 'cheek/*-cheek-bones': .30, 'cheek/*-cheek-volume': -.32, 'cheek/*-cheek-inner': -.18,
    'nose/nose-scale-horiz': -.50, 'nose/nose-volume': -.55, 'nose/nose-width1': -.30, 'nose/nose-width2': -.45, 'nose/nose-width3': -.50, 'nose/nose-point-width': -.50, 'nose/nose-flaring': -.45, 'nose/nose-hump': -.35, 'nose/nose-scale-vert': -.20, 'nose/nose-point': .22, 'nose/nose-scale-depth': -.12,
    'eyes/*-eye-scale': .62, 'eyes/*-eye-corner2': .34, 'eyes/*-eye-corner1': -.14, 'eyes/*-eye-height2': -.16, 'eyes/*-eye-height1': -.06, 'eyes/*-eye-height3': -.06, 'eyes/*-eye-bag': -.80, 'eyes/*-eye-trans-in': -.06, 'mouth/mouth-scale-horiz': -.20, 'mouth/mouth-lowerlip-volume': .22, 'mouth/mouth-upperlip-volume': .14, 'mouth/mouth-cupidsbow': .15, 'mouth/mouth-trans-up': .06, 'forehead/forehead-temple': .10, 'forehead/forehead-scale-vert': -.06, 'eyebrows/eyebrows-trans-down': -.10, 'eyebrows/eyebrows-angle-up': .55,
    'neck/neck-scale-horiz': -.22, 'neck/neck-scale-vert': .25, 'neck/neck-double': -.3, 'ears/*-ear-scale': -.25, 'ears/*-ear-wing': -.40},
 f={'head/head-oval': .45, 'head/head-invertedtriangular': .30, 'head/head-fat': -.05, 'head/head-scale-horiz': -.10, 'head/head-scale-vert': -.14, 'chin/chin-width': -.65, 'chin/chin-triangle': .55, 'chin/chin-height': -.34, 'chin/chin-bones': -.60, 'cheek/*-cheek-bones': .18, 'cheek/*-cheek-volume': .16, 'cheek/*-cheek-inner': .0,
    'nose/nose-scale-horiz': -.52, 'nose/nose-volume': -.60, 'nose/nose-width1': -.30, 'nose/nose-width2': -.45, 'nose/nose-width3': -.50, 'nose/nose-point-width': -.50, 'nose/nose-flaring': -.50, 'nose/nose-hump': -.30, 'nose/nose-scale-vert': -.30, 'nose/nose-point': .34, 'nose/nose-scale-depth': -.26,
    'eyes/*-eye-scale': .92, 'eyes/*-eye-corner2': .36, 'eyes/*-eye-corner1': -.10, 'eyes/*-eye-height2': .06, 'eyes/*-eye-height3': .02, 'eyes/*-eye-bag': -.80, 'eyebrows/eyebrows-trans-down': -.45, 'eyebrows/eyebrows-angle-up': .75, 'mouth/mouth-scale-horiz': -.20, 'mouth/mouth-lowerlip-volume': .62, 'mouth/mouth-upperlip-volume': .58, 'mouth/mouth-cupidsbow': .32, 'mouth/mouth-trans-up': .08, 'neck/neck-scale-horiz': -.24, 'neck/neck-scale-vert': .22, 'neck/neck-double': -.3, 'ears/*-ear-scale': -.35, 'ears/*-ear-wing': -.40,
    'hands/*-hand-scale': -.10})
BODY = dict(m={'torso/torso-vshape': .16, 'torso/measure-shoulder-dist': -.30, 'torso/torso-scale-horiz': -.26, 'hip/hip-scale-horiz': -.16, 'torso/measure-waist-circ': -.30, 'arms/measure-upperarm-circ': -.20, 'legs/measure-thigh-circ': -.15, 'legs/upperlegs-height': .32, 'legs/lowerlegs-height': .42},
            f={'torso/torso-vshape': .06, 'torso/torso-scale-horiz': -.18, 'torso/measure-waist-circ': -.62, 'hip/hip-scale-horiz': .12, 'arms/measure-upperarm-circ': -.32, 'legs/measure-thigh-circ': -.12, 'legs/upperlegs-height': .30, 'legs/lowerlegs-height': .42, 'torso/measure-shoulder-dist': -.30})
# presets on top of the shared face (1 = none)
PRESET = {
 2: {'head/head-rectangular': .35, 'chin/chin-width': .45, 'chin/chin-bones': .35, 'chin/chin-cleft': .3, 'nose/nose-hump': .30, 'nose/nose-scale-vert': .12, 'eyes/*-eye-scale': -.15, 'mouth/mouth-scale-horiz': .15, 'cheek/*-cheek-bones': .2},          # rugged
 3: {'head/head-diamond': .4, 'cheek/*-cheek-bones': .4, 'eyes/*-eye-corner2': .40, 'eyes/*-eye-height2': -.22, 'eyes/*-eye-epicanthus': .4, 'nose/nose-scale-depth': -.2, 'chin/chin-height': .12},      # sharp
 4: {'head/head-round': .35, 'head/head-fat': .25, 'cheek/*-cheek-volume': .35, 'eyes/*-eye-scale': .22, 'eyes/*-eye-height2': .2, 'nose/nose-scale-vert': -.2, 'nose/nose-point': .2, 'chin/chin-height': -.2},                  # youthful adult, soft
 5: {'head/head-invertedtriangular': .3, 'nose/nose-greek': .7, 'nose/nose-scale-vert': .22, 'nose/nose-scale-depth': .2, 'forehead/forehead-scale-vert': .2, 'mouth/mouth-lowerlip-volume': .15, 'eyes/*-eye-corner2': -.18, 'chin/chin-prominent': .25},    # noble
 6: {'nose/nose-width3': .5, 'nose/nose-flaring': .35, 'nose/nose-volume': .25, 'mouth/mouth-upperlip-volume': .45, 'mouth/mouth-lowerlip-volume': .4, 'mouth/mouth-scale-horiz': .2, 'cheek/*-cheek-bones': .3, 'head/head-oval': .3, 'eyes/*-eye-corner2': .12}}
U = 'expression/units/caucasian/'
def eu(**k): return {U + a.replace('__', '-').replace('_', '-'): v for a, v in k.items()}
def both(n, v): return {U + n.replace('*', s): v for s in ('left', 'right')}
EXPR = dict(
 blink=both('eye-*-closure', 1.), squint=both('eye-*-slit', .8), wide=both('eye-*-opened-up', .8), browdown={**both('eyebrows-*-down', .8), U + 'nose-compression': .1}, browup=both('eyebrows-*-up', .8), browsad=both('eyebrows-*-inner-up', .9),
 smile={U + 'mouth-corner-puller': .55, U + 'mouth-part-later': .0}, frown={U + 'mouth-depression': .55}, open={U + 'mouth-open': .55}, talk={U + 'mouth-open': .28, U + 'mouth-protusion': .15}, snarl={U + 'mouth-upward-retraction': .5, U + 'nose-left-elevation': .3, U + 'nose-right-elevation': .3}, press={U + 'mouth-compression': .5})
MORPHS = ['build'] + [f'face_{i}' for i in PRESET] + list(EXPR)

def raw(sex, broad=False, face=1, expr=None):
    k = dict(MACRO[sex]); 
    if broad: k.update(BROAD[sex])
    V = mh.macro(sex, **k); mh.local(V, FACE[sex]); mh.local(V, BODY[sex])
    if face > 1: mh.local(V, PRESET[face])
    if expr:
        for t, w in EXPR[expr].items(): mh.add(V, t, w)
    return V
@functools.lru_cache(None)
def frame(sex):
    V = raw(sex); z0 = V[:NB, 1].min(); s = H[sex] / (V[:NB, 1].max() - z0); return z0, s
def place(sex, V, broad=False):
    """raw -> metres in Blender axes, feet on the floor. The broad shape keeps the slim body's joints so one skeleton fits both."""
    z0, s = frame(sex); P = V.copy(); P[:, 1] -= z0; P = mh.cv(P) * s
    return P
R3 = lambda s, n: 'joint-' + s + n
@functools.lru_cache(None)
def joints(sex):
    V = raw(sex); z0, s = frame(sex); j = lambda n: mh.cv((mh.joint(V, n) - np.array([0, z0, 0]))) * s; m = lambda a, b, t=.5: a * (1 - t) + b * t
    P = place(sex, V); J = dict(hips=j('pelvis'), spine=j('spine-3'), chest=j('spine-2'), neck=j('neck'), head=j('head'), crown=np.array([0, j('head-2')[1], H[sex]]), clav=j('l-clavicle'), shoulder=j('l-shoulder'), elbow=j('l-elbow'), wrist=j('l-hand'), hip=j('l-upper-leg'), knee=j('l-knee'), ankle=j('l-ankle'), ball=j('l-foot-1'))
    J['toe'] = j('l-toe-2-3') if 'joint-l-toe-2-3' in mh.base().groups else J['ball'] + np.array([0, -.07, 0])
    F = {f: [j(f'l-finger-{f}-{k}') for k in (1, 2, 3, 4)] for f in range(1, 6)}; J['F'] = F
    J['knuckle'] = m(F[2][0], F[3][0]); J['ftip'] = m(F[2][3], F[3][3]); J['pip'] = m(F[2][1], F[3][1]); J['rknuckle'] = m(F[4][0], F[5][0]); J['rpip'] = m(F[4][1], F[5][1]); J['rtip'] = m(F[4][3], F[5][3]); J['th1'], J['th2'], J['th3'] = F[1][0], F[1][1], F[1][3]
    J['eye'] = j('l-eye'); J['jaw'] = j('jaw')
    return J
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def handframe(J):
    """hand direction, thumb side, palm normal (left hand)"""
    HD = unit((J['F'][3][0] + J['F'][4][0]) / 2 - J['wrist']); HF = J['F'][2][0] - J['F'][5][0]; HF = unit(HF - (HF @ HD) * HD); HN = np.cross(HF, HD); t = J['F'][3][3] - J['F'][3][0]; HN = HN if HN @ t > 0 else -HN; return HD, HF, HN
mir = lambda p: np.asarray(p, float) * np.array([-1, 1, 1])
@functools.lru_cache(None)
def bones(sex):
    """[(name, parent, head, tail, z hint)]"""
    J = joints(sex); v = lambda *a: np.array(a, float); f = v(0, -1, 0); k = J['hips'][2] / .97; HD, HF, HN = handframe(J); hp = J['hips']
    grip = J['wrist'] + HD * np.linalg.norm(J['knuckle'] - J['wrist']) * .92 + HN * .030 - HF * .004; J['grip'] = grip
    B = [('root', None, v(0, 0, 0), v(0, 0, .15), f), ('hips', 'root', hp, J['spine'], f), ('spine', 'hips', J['spine'], J['chest'], f), ('chest', 'spine', J['chest'], J['neck'], f), ('neck', 'chest', J['neck'], J['head'], f), ('head', 'neck', J['head'], J['crown'], f)]
    for s, m in (('L', lambda p: np.asarray(p, float)), ('R', mir)):
        a = lambda n, p, h, t, z=f: B.append((n + '_' + s, p if p in ('chest', 'hips', 'head') else p + '_' + s, m(h), m(t), m(z) if z is not f else f))
        a('shoulder', 'chest', J['clav'], J['shoulder']); a('upper_arm', 'shoulder', J['shoulder'], J['elbow']); a('lower_arm', 'upper_arm', J['elbow'], J['wrist']); a('hand', 'lower_arm', J['wrist'], J['knuckle'])
        a('fingers', 'hand', J['knuckle'], J['pip']); a('fingers2', 'fingers', J['pip'], J['ftip']); a('ring', 'hand', J['rknuckle'], J['rpip']); a('ring2', 'ring', J['rpip'], J['rtip']); a('thumb', 'hand', J['th1'], J['th2']); a('thumb2', 'thumb', J['th2'], J['th3'])
        a('weapon', 'hand', grip, grip + HF * .12, HD)
        a('upper_leg', 'hips', J['hip'], J['knee']); a('lower_leg', 'upper_leg', J['knee'], J['ankle']); a('foot', 'lower_leg', J['ankle'], J['ball'], v(0, 0, 1)); a('toe', 'foot', J['ball'], J['toe'], v(0, 0, 1))
        a('ear', 'head', J['head'] + v(.055, .01, .155) * k, J['head'] + v(.085, .02, .24) * k)
    z = lambda x: x * k
    B += [('cloth_front_1', 'hips', v(0, -.12, z(.96)), v(0, -.15, z(.62)), f), ('cloth_front_2', 'cloth_front_1', v(0, -.15, z(.62)), v(0, -.165, z(.26)), f), ('cloth_back_1', 'hips', v(0, .11, z(.96)), v(0, .15, z(.62)), f), ('cloth_back_2', 'cloth_back_1', v(0, .15, z(.62)), v(0, .175, z(.26)), f),
          ('tail_1', 'hips', v(0, .10, z(.97)), v(0, .22, z(.90)), v(0, 0, 1)), ('tail_2', 'tail_1', v(0, .22, z(.90)), v(0, .34, z(.76)), v(0, 0, 1)), ('tail_3', 'tail_2', v(0, .34, z(.76)), v(0, .46, z(.60)), v(0, 0, 1)),
          ('hair_1', 'head', J['head'] + v(0, .085, .06), J['head'] + v(0, .105, -.12), f), ('hair_2', 'hair_1', J['head'] + v(0, .105, -.12), J['head'] + v(0, .11, -.32), f)]
    return B
NAMES = [b[0] for b in bones('m')]; ID = {n: i for i, n in enumerate(NAMES)}
def basis(b):
    y = unit(b[3] - b[2]); z = b[4] - (b[4] @ y) * y; z = unit(z); return np.stack([np.cross(y, z), y, z], 1)
def rest(sex): return [(b[0], b[1], b[2], basis(b)) for b in bones(sex)]
MAP = {'Root': 'hips', 'pelvis': 'hips', 'spine_01': 'spine', 'spine_02': 'chest', 'spine_03': 'chest', 'neck_01': 'neck', 'head': 'head', 'clavicle': 'shoulder', 'upperarm': 'upper_arm', 'lowerarm': 'lower_arm', 'hand': 'hand', 'thigh': 'upper_leg', 'calf': 'lower_leg', 'foot': 'foot', 'ball': 'toe',
       'thumb_01': 'thumb', 'thumb_02': 'thumb2', 'thumb_03': 'thumb2', 'index_01': 'fingers', 'index_02': 'fingers2', 'index_03': 'fingers2', 'middle_01': 'fingers', 'middle_02': 'fingers2', 'middle_03': 'fingers2', 'ring_01': 'ring', 'ring_02': 'ring2', 'ring_03': 'ring2', 'pinky_01': 'ring', 'pinky_02': 'ring2', 'pinky_03': 'ring2'}
@functools.lru_cache(None)
def weights():
    W = np.zeros((len(mh.base().v), len(NAMES)))
    for n, l in json.load(open(mh.D + 'rigs/standard/weights.game_engine.json'))['weights'].items():
        s = '_L' if n.endswith('_l') else '_R' if n.endswith('_r') else ''; b = MAP[n[:-2] if s else n] + s
        if l: a = np.array(l); W[a[:, 0].astype(int), ID[b]] += a[:, 1]
    z = W.sum(1) < 1e-6; W[z, ID['hips']] = 1; return W / W.sum(1, keepdims=True)
def normals(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, F[:, i], n)
    return N / np.linalg.norm(N, axis=1, keepdims=True).clip(1e-12)
def tris(o, faces=None):
    """triangulated (position index, uv index)"""
    t = []
    for q in (o.f if faces is None else [o.f[i] for i in faces]):
        for i in range(1, len(q) - 1): t.append((q[0], q[i], q[i + 1]))
    t = np.array(t); return t[..., 0], t[..., 1]
def weld(Fp, Ft):
    """unique (position, uv) corners -> (pos idx, uv idx, faces)"""
    k = Fp.reshape(-1).astype(np.int64) * 1000003 + Ft.reshape(-1); u, i, inv = np.unique(k, return_index=True, return_inverse=True); return Fp.reshape(-1)[i], Ft.reshape(-1)[i], inv.reshape(-1, 3)
