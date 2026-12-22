"""Shared humanoid skeleton (Blender space: Z up, faces -Y, character's left = +X), weight field and build deformation."""
import numpy as np
from .sdf import v3, unit, sstep, A
S45 = np.sqrt(.5); ADIR = v3(S45, 0, -S45)
J = dict(hips=v3(0, .0, .97), spine=v3(0, .005, 1.07), chest=v3(0, .005, 1.22), neck=v3(0, .022, 1.475), head=v3(0, .008, 1.575), crown=v3(0, .0, 1.80),
         clav=v3(.02, .0, 1.44), shoulder=v3(.178, .012, 1.452))
J['elbow'] = J['shoulder'] + ADIR * .275 + v3(0, .018, 0); J['wrist'] = J['elbow'] + unit(v3(S45, -.13, -S45)) * .25
HD = unit(v3(S45, -.10, -S45)); HF = unit(v3(0, -1, 0) - (v3(0, -1, 0) @ HD) * HD); HN = np.cross(HF, HD)   # hand dir, thumb-side, palm normal (left hand)
if HN[0] > 0: HN = -HN
J['knuckle'] = J['wrist'] + HD * .088; J['ftip'] = J['wrist'] + HD * .172
J['hip'] = v3(.095, .0, .93); J['knee'] = v3(.105, -.012, .50); J['ankle'] = v3(.108, .022, .085); J['ball'] = v3(.115, -.115, .022); J['toe'] = v3(.118, -.19, .018)
GRIP = J['wrist'] + HD * .083 + HN * .024
def mx(p): return A(p, float) * v3(-1, 1, 1)
BONES = [  # name, parent, head, tail, z-axis hint
 ('root', None, v3(0, 0, 0), v3(0, 0, .15), v3(0, -1, 0)), ('hips', 'root', J['hips'], J['spine'], v3(0, -1, 0)), ('spine', 'hips', J['spine'], J['chest'], v3(0, -1, 0)),
 ('chest', 'spine', J['chest'], J['neck'], v3(0, -1, 0)), ('neck', 'chest', J['neck'], J['head'], v3(0, -1, 0)), ('head', 'neck', J['head'], J['crown'], v3(0, -1, 0))]
for s, m in (('L', lambda p: A(p, float)), ('R', mx)):
    BONES += [('shoulder_' + s, 'chest', m(J['clav']), m(J['shoulder']), v3(0, -1, 0)), ('upper_arm_' + s, 'shoulder_' + s, m(J['shoulder']), m(J['elbow']), v3(0, -1, 0)),
      ('lower_arm_' + s, 'upper_arm_' + s, m(J['elbow']), m(J['wrist']), v3(0, -1, 0)), ('hand_' + s, 'lower_arm_' + s, m(J['wrist']), m(J['knuckle']), v3(0, -1, 0)),
      ('fingers_' + s, 'hand_' + s, m(J['knuckle']), m(J['ftip']), v3(0, -1, 0)), ('weapon_' + s, 'hand_' + s, m(GRIP), m(GRIP + HF * .12), m(HD)),
      ('upper_leg_' + s, 'hips', m(J['hip']), m(J['knee']), v3(0, -1, 0)), ('lower_leg_' + s, 'upper_leg_' + s, m(J['knee']), m(J['ankle']), v3(0, -1, 0)),
      ('foot_' + s, 'lower_leg_' + s, m(J['ankle']), m(J['ball']), v3(0, 0, 1)), ('toe_' + s, 'foot_' + s, m(J['ball']), m(J['toe']), v3(0, 0, 1))]
BONES += [('cloth_front_1', 'hips', v3(0, -.10, .96), v3(0, -.13, .64), v3(0, -1, 0)), ('cloth_front_2', 'cloth_front_1', v3(0, -.13, .64), v3(0, -.145, .30), v3(0, -1, 0)),
 ('cloth_back_1', 'hips', v3(0, .10, .96), v3(0, .13, .64), v3(0, -1, 0)), ('cloth_back_2', 'cloth_back_1', v3(0, .13, .64), v3(0, .145, .30), v3(0, -1, 0)),
 ('tail_1', 'hips', v3(0, .095, .96), v3(0, .21, .90), v3(0, 0, 1)), ('tail_2', 'tail_1', v3(0, .21, .90), v3(0, .35, .80), v3(0, 0, 1)), ('tail_3', 'tail_2', v3(0, .35, .80), v3(0, .52, .74), v3(0, 0, 1))]
NAMES = [b[0] for b in BONES]; ID = {n: i for i, n in enumerate(NAMES)}
SEG = {b[0]: (b[2], b[3]) for b in BONES}

def hand_local(P, side):
    q = A(P, float) * v3(side, 1, 1) - J['wrist']; return np.stack([q @ HD, q @ HF, q @ HN], 1)
AP = v3(.165, 0, 1.335); SEPN = unit(v3(.927, 0, .375))
def arm_mask(P, side, soft=1.0):
    q = A(P, float) * v3(side, 1, 1); d1 = (q - J['shoulder']) @ ADIR; d2 = (q - AP) @ SEPN
    return np.minimum(sstep(-.06 * soft, .05 * soft, d1), sstep(-.022, .025, d2))
def weights(P, mode='body'):
    """mode: body | skirt (robe panels follow the cloth bones) | trunk (never arms) | arms (never trunk)"""
    P = A(P, float); n = len(P); W = np.zeros((n, len(NAMES))); x, y, z = P.T; ax = np.abs(x)
    armL, armR = (np.zeros(n), np.zeros(n)) if mode == 'trunk' else (arm_mask(P, 1), arm_mask(P, -1))
    if mode == 'arms': armL = np.where(x > 0, 1., 0); armR = 1 - armL
    tr = 1 - armL - armR
    # spine chain
    h = sstep(-.03, .035, z - (1.575 + y * .55)); nk = sstep(1.44, 1.505, z) * (1 - sstep(.06, .105, ax)); h = h * (ax < .2)
    ch = sstep(1.15, 1.29, z); sp = sstep(1.02, 1.12, z)
    nk = np.maximum(nk, h)
    c = {'head': h * nk, 'neck': nk * (1 - h), 'chest': ch * (1 - nk), 'spine': sp * (1 - ch), 'hips': (1 - sp)}
    sh = sstep(.03, .13, ax) * sstep(1.30, 1.43, z) * .75 * c['chest']; c['chest'] = c['chest'] - sh
    for k, v in c.items(): W[:, ID[k]] += tr * v
    W[:, ID['shoulder_L']] += tr * sh * (x > 0); W[:, ID['shoulder_R']] += tr * sh * (x <= 0)
    # arms
    for s, m, sd in (('L', armL, 1), ('R', armR, -1)):
        q = P * v3(sd, 1, 1); e = sstep(-.04, .04, (q - J['elbow']) @ unit(ADIR + unit(J['wrist'] - J['elbow']))); H = hand_local(P, sd)
        w = sstep(-.025, .02, H[:, 0]); th = np.maximum(sstep(.040, .050, H[:, 1]), sstep(.030, .045, H[:, 2]) * (H[:, 0] < .10) * (H[:, 1] > .015))
        f = sstep(.078, .100, H[:, 0]) * (1 - th)
        for k, v in (('upper_arm_', 1 - e), ('lower_arm_', e * (1 - w)), ('hand_', e * w * (1 - f)), ('fingers_', e * w * f)): W[:, ID[k + s]] += m * v
    # legs take over from hips
    hp = W[:, ID['hips']].copy(); leg = sstep(-.06, .05, (.895 + ax * .55) - z) * hp; W[:, ID['hips']] -= leg; L = sstep(-.018, .018, x)
    kn = sstep(-.055, .055, .50 - z); an = sstep(-.028, .025, .088 - z - (y - .02) * .35 ); to = sstep(-.02, .02, -.112 - y) * (z < .16)
    if mode == 'skirt':
        r = np.hypot(ax * .8, y) + 1e-6; cs = -y / r; wf = sstep(.25, .95, cs); wb = sstep(.25, .95, -cs); wl = 1 - wf - wb; lo = sstep(.72, .55, z); lo = 1 - sstep(.55, .72, z)
        for k, v in (('cloth_front', wf), ('cloth_back', wb)): W[:, ID[k + '_1']] += leg * v * (1 - lo); W[:, ID[k + '_2']] += leg * v * lo
        for s, m in (('L', L), ('R', 1 - L)): W[:, ID['upper_leg_' + s]] += leg * wl * m * (1 - .45 * kn); W[:, ID['lower_leg_' + s]] += leg * wl * m * .45 * kn
    else:
        for s, m in (('L', L), ('R', 1 - L)):
            for k, v in (('upper_leg_', 1 - kn), ('lower_leg_', kn * (1 - an)), ('foot_', kn * an * (1 - to)), ('toe_', kn * an * to)): W[:, ID[k + s]] += leg * m * v
    return W
def norm4(W):
    W = np.where(W < .008, 0, W); W[W.sum(1) < 1e-6, ID['hips']] = 1; k = np.argsort(-W, 1)[:, :4]; o = np.zeros_like(W); r = np.arange(len(W))[:, None]; o[r, k] = W[r, k]
    return o / o.sum(1, keepdims=True).clip(1e-9)
_B = dict(hips=(1.15, 1.14), spine=(1.24, 1.20), chest=(1.17, 1.15), neck=(1.12, 1.12), head=(1, 1))
_L = dict(upper_arm=1.27, lower_arm=1.20, hand=1.05, fingers=1.04, upper_leg=1.17, lower_leg=1.15, foot=1.05, toe=1.05, shoulder=1.0)
def build_deform(P, W=None):
    """position of points on the broad build"""
    P = A(P, float); W = weights(P) if W is None else W; o = np.zeros_like(P); ax = np.abs(P[:, 0])
    def rad(q, s, cap):
        l = np.linalg.norm(q, axis=1, keepdims=True); return q * (np.minimum(l, cap) / np.maximum(l, 1e-9)) * (s - 1)
    for b, (sx, sy) in _B.items():
        q = P * v3(1, 1, 0); r = rad(q, sx, .17); r[:, 1] *= (sy - 1) / max(sx - 1, 1e-9) if sx > 1 else 0; o += W[:, [ID[b]]] * r
    for k in ('cloth_front_1', 'cloth_front_2', 'cloth_back_1', 'cloth_back_2'): o += W[:, [ID[k]]] * rad(P * v3(1, 1, 0), 1.14, .17)
    for s in 'LR':
        sg = 1 if s == 'L' else -1; o += W[:, [ID['shoulder_' + s]]] * rad(P * v3(1, 1, 0), 1.13, .17) + W[:, [ID['shoulder_' + s]]] * v3(0, 0, .008)
        for b, sc in _L.items():
            if b == 'shoulder': continue
            a, e = SEG[b + '_' + s]; d = unit(e - a); q = P - a; q = q - (q @ d)[:, None] * d; o += W[:, [ID[b + '_' + s]]] * rad(q, sc, .10)
    return P + o

# ---------------------------------------------------------------- anime proportions
# Everything (body, gear, hair, skeleton) is modelled on the classic figure above and then moved to longer legs, slimmer limbs and smaller hands by one shared
# bone-wise deformation at export time, so no garment has to know about it.    name: (length, thickness)
PROP = dict(hips=(1., .97), spine=(.97, .95), chest=(.97, .945), neck=(1., .92), head=(1., 1.), shoulder=(.93, .95), upper_arm=(.97, .90), lower_arm=(.96, .90), hand=(.90, .90), fingers=(.92, .92), weapon=(1., 1.), upper_leg=(1.10, .95), lower_leg=(1.12, .93), foot=(1., .95), toe=(1., .95),
            cloth_front_1=(1.10, 1.), cloth_front_2=(1.12, 1.), cloth_back_1=(1.10, 1.), cloth_back_2=(1.12, 1.), tail_1=(1., 1.), tail_2=(1., 1.), tail_3=(1., 1.), root=(1., 1.))
def _prop():
    T = {}; new = {}
    for n, p, h, t, z in BONES:
        k = n if n in PROP else n[:-2]; l, r = PROP[k]; a = unit(A(t, float) - h); M_ = np.eye(3) * r + np.outer(a, a) * (l - r); o = A(h, float); q = o if p in (None, 'root') else T[p][2] + T[p][0] @ (o - T[p][1]); T[n] = (M_, o, q)
    dz = -(T['foot_L'][2][2] - J['ankle'][2]); D_ = v3(0, 0, dz)
    for n in T:
        if n != 'root': T[n] = (T[n][0], T[n][1], T[n][2] + D_)
    return T
PT = _prop()
def pbone(n, P): M_, o, q = PT[n]; return q + (A(P, float) - o) @ M_.T
def prop(P, W):
    """move points (n,3) with weights (n, bones) to the anime figure"""
    P = A(P, float); o = np.zeros_like(P); W = A(W, float).copy(); z0 = W.sum(1) < 1e-6; W[z0, ID['hips']] = 1; s = W.sum(1, keepdims=True)
    for i, n in enumerate(NAMES):
        k = W[:, i] > 0
        if k.any(): o[k] += (W[k, i:i + 1] / s[k]) * pbone(n, P[k])
    return o
BONES_P = [(n, p, PT[n][2], pbone(n, t) if n != 'root' else t, z) for n, p, h, t, z in BONES]
JP = dict(hips=PT['hips'][2], spine=PT['spine'][2], chest=PT['chest'][2], neck=PT['neck'][2], head=PT['head'][2], crown=pbone('head', J['crown']), clav=PT['shoulder_L'][2], shoulder=PT['upper_arm_L'][2], elbow=PT['lower_arm_L'][2], wrist=PT['hand_L'][2], knuckle=PT['fingers_L'][2], ftip=pbone('fingers_L', J['ftip']),
          hip=PT['upper_leg_L'][2], knee=PT['lower_leg_L'][2], ankle=PT['foot_L'][2], ball=PT['toe_L'][2], toe=pbone('toe_L', J['toe']))
GRIP_P = PT['weapon_L'][2]; HZ = JP['hips'][2] / J['hips'][2]
