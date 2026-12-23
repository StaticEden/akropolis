"""python3 -m human.build_body : race_<race>_<sex>.glb (Head Torso Arms Hands Legs Feet Under Eyes Lashes Brows Teeth Extra) + skin textures"""
import sys, numpy as np, cv2, json
from . import body, glbw, mh, mesh
from .body import ID, NB, unit
ROOT = __file__.rsplit('/tools/', 1)[0]; OUT = ROOT + '/assets/models/characters/'; TEX = ROOT + '/assets/textures/skin/'
SYS = mh.MH + 'makehuman_system_assets/'
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def morphs(sex):
    """all shape targets as full vertex arrays in place, slim body joints kept"""
    P0 = body.place(sex, body.raw(sex)); o = {}
    W = body.weights()
    Vb = body.raw(sex, broad=True); Pb = body.place(sex, Vb); z0, s = body.frame(sex); j = lambda V, n: mh.cv(mh.joint(V, n) - np.array([0, z0, 0])) * s
    V0 = body.raw(sex); D = np.zeros((len(body.NAMES), 3))
    at = dict(hips='pelvis', spine='spine-3', chest='spine-2', neck='neck', head='head', shoulder='clavicle', upper_arm='shoulder', lower_arm='elbow', hand='hand', upper_leg='upper-leg', lower_leg='knee', foot='ankle', toe='foot-1', fingers='finger-3-1', fingers2='finger-3-2', ring='finger-4-1', ring2='finger-4-2', thumb='finger-1-1', thumb2='finger-1-2')
    for n, k in at.items():
        for sd, q in ((('', ''),) if n in ('hips', 'spine', 'chest', 'neck', 'head') else (('_L', 'l-'), ('_R', 'r-'))): D[ID[n + sd]] = j(V0, q + k) - j(Vb, q + k)
    o['build'] = Pb + W @ D
    for m in body.MORPHS[1:]: o[m] = body.place(sex, body.raw(sex, face=int(m[5:])) if m.startswith('face_') else body.raw(sex, expr=m))
    return P0, o
def part(P, mo, Fp, Ft, uv, W, use=(), col=None, N0=None):
    """one primitive; N0/F0 = normals from the closed surface"""
    pi, ti, F = body.weld(Fp, Ft); fn = lambda Q: body.normals(Q, N0)[pi]; n = fn(P); d = dict(p=P[pi], n=n, uv=uv[ti], f=F, w=W[pi], c=np.ones((len(pi), 4)) if col is None else col[pi], m={})
    for k in use: Q = mo[k]; d['m'][k] = (Q[pi] - P[pi], fn(Q) - n)
    return d
def clo(path, sex, P, mo, use, W=None, z=0.):
    """fitted asset (eyes, lashes, brows, teeth). Fits on raw coordinates so scale axes match"""
    c = mh.Clo(path); inv = lambda Q: np.stack([Q[:, 0], Q[:, 2], -Q[:, 1]], -1); f = lambda Q: mh.cv(c.fit(inv(Q)))
    Fp, Ft = body.tris(c.obj); p = f(P); m = {k: f(mo[k]) for k in use}
    if z:
        n = body.normals(p, Fp); p = p + n * z; m = {k: v + n * z for k, v in m.items()}
    w = c.follow(W) if W is not None else np.eye(len(body.NAMES))[[ID['head']] * len(p)]
    return part(p, m, Fp, Ft, c.obj.t, w, use, N0=Fp)
def build(sex):
    P, mo = morphs(sex); b = mh.base(); W = body.weights(); J = body.joints(sex); Fp, Ft = body.tris(b, b.groups['body']); fw = W[Fp].mean(1); g = lambda *n: fw[:, [ID[k] for k in n]].sum(1)
    LR = lambda *n: g(*[k + s for k in n for s in ('_L', '_R')]); c = P[Fp].mean(1)
    head = g('head', 'neck') > .5; arm = LR('upper_arm', 'lower_arm') > .5; hand = LR('hand', 'fingers', 'fingers2', 'ring', 'ring2', 'thumb', 'thumb2') > .5; foot = LR('foot', 'toe') > .5; leg = LR('upper_leg', 'lower_leg') > .5; torso = ~(head | arm | hand | foot | leg)
    # head vertex colour: R = scalp under the hair, G = lips, B = around the eyes (make-up, shade)
    C = np.zeros((len(P), 4)); C[:, 3] = 1; hh = body.H[sex] - J['jaw'][2]; q = (P - np.array([0, J['eye'][1], J['eye'][2]])) / hh; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    line = .275 + .10 * ss(.0, .25, x) * 0 - .42 * ss(.16, .60, y) - .10 * ss(.22, .34, x); C[:, 0] = ss(-.03, .05, z - line) * ss(.02, .16, y + .8 * np.clip(z - .28, 0, 1)) * (W[:, [ID['head'], ID['neck']]].sum(1) > .5) * ss(-.42, -.30, z + .1 * ss(.3, .7, y))
    from scipy.spatial import cKDTree
    li = np.unique([a for gr in ('helper-l-eyelashes-1', 'helper-l-eyelashes-2', 'helper-r-eyelashes-1', 'helper-r-eyelashes-2') for f in b.groups[gr] for a, _ in b.f[f]]); e = np.minimum(np.linalg.norm(P - J['eye'], axis=1), np.linalg.norm(P - J['eye'] * np.array([-1, 1, 1]), axis=1)); rim = cKDTree(P[li]).query(P)[0]; C[:, 2] = np.clip(1 - ss(.0025, .0075, rim) + .22 * (1 - ss(.014, .026, e)) * (P[:, 2] > J['eye'][2]), 0, 1)
    # SCALP: exactly where the hair grows
    from .hair import Head; hs = Head.__new__(Head); hs.cen = np.array([0, J['eye'][1] + .083, J['eye'][2] + .030]); hs.k = (body.H[sex] - J['jaw'][2]) / .226; C[:, 0] = ss(-.004, .008, hs.scalp(P)) * (W[:, [ID['head'], ID['neck']]].sum(1) > .5)
    # LIPS: what the 'fuller lips' shapes move is the lips
    import numpy as _n; V0 = _n.zeros((len(P), 3)); [mh.add(V0, 'mouth/mouth-%slip-volume-incr' % a, 1.) for a in ('upper', 'lower')]; lm = _n.linalg.norm(V0, axis=1); C[:, 1] = ss(.18, .55, lm / lm.max())
    out = {}; allm = body.MORPHS
    for n, k, mm in (('Head', head, allm), ('Torso', torso, ['build']), ('Arms', arm, ['build']), ('Hands', hand, ['build']), ('Legs', leg, ['build']), ('Feet', foot, ['build'])): out[n] = ('Skin', part(P, mo, Fp[k], Ft[k], b.t, W, mm, C, Fp), mm)
    # small clothes, cut along clean lines
    k = body.H[sex] / 1.8; hz = J['hip'][2]; q = mesh.skin(sex); x, y, z = q.p.T; arm_ = mesh.LR(q, 'upper_arm', 'lower_arm', 'hand', 'fingers', 'fingers2', 'ring', 'ring2', 'thumb', 'thumb2')
    def wear(r): r = r.smooth(1).offset(.0075); r.uv = r.uv * 1.2; r.c[:, 0] = .9; r = r.thick(.004, False); return r.prim()
    out['Under'] = ('Secondary.cloth', wear(q.cut(np.minimum(np.minimum(z - (hz - .10 * k + .10 * np.abs(x)), hz + .075 * k - z), (.3 - arm_) * .1))), ['build'])
    if sex == 'f': out['UnderTop'] = ('Secondary.cloth', wear(q.cut(np.minimum(np.minimum(z - (J['chest'][2] + .028 * k), J['shoulder'][2] - .045 * k + .5 * np.clip(y + .02, 0, .1) - z), J['shoulder'][0] * .93 - np.abs(x)))), ['build'])
    fm = [m for m in allm if m != 'build']
    out['Eyes'] = ('Eyes', clo(SYS + 'eyes/low-poly/low-poly.mhclo', sex, P, mo, fm), fm); out['Teeth'] = ('Teeth', clo(SYS + 'teeth/teeth_base/teeth_base.mhclo', sex, P, mo, fm), fm)
    out['Lashes'] = ('Lashes', clo(SYS + f'eyelashes/eyelashes02/eyelashes02.mhclo', sex, P, mo, fm), fm)
    br = dict(m='eyebrow004', f='eyebrow001')[sex]; out['Brows'] = ('Brows', clo(SYS + f'eyebrows/{br}/{br}.mhclo', sex, P, mo, fm, z=.0008), fm)
    g_ = glbw.Glb(); g_.skeleton(body.rest(sex))
    for n, (mt, d, mm) in out.items(): g_.mesh(n, [(mt, d)], mm)
    g_.save(f'{OUT}body_{sex}.glb'); print('body', sex, {n: len(d['f']) for n, (_, d, _) in out.items()})
def textures():
    import os; os.makedirs(TEX, exist_ok=True); S1 = mh.MH + 'skins0'
    for sex, f in dict(m=SYS + 'skins/young_caucasian_male2/young_lightskinned_male_diffuse2.png', f=S1 + '1/skins/onlytheghosts_young_eurasian_female/young_eurasian_female_diffuse.png').items():
        im = cv2.imread(f)[..., :3]; im = cv2.resize(im, (2048, 2048), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; l = im ** 2.2; m = np.median(l[600:1200, 700:1100].reshape(-1, 3), 0); r = np.clip(l / m, 0, 4); lo = cv2.GaussianBlur(r, (0, 0), 9); r = np.clip(1 + (lo - 1) * .72 + (r - lo) * .45, 0, 4)      # flawless skin: calmer blotches, softer pores
        cv2.imwrite(f'{TEX}skin_{sex}.jpg', np.clip((r * .2140) ** (1 / 2.2) * 255, 0, 255).astype(np.uint8), [1, 92])
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); h = g - cv2.GaussianBlur(g, (0, 0), 5); h = cv2.GaussianBlur(h, (0, 0), .7) * (3.5 if sex == 'm' else 5); n = np.dstack([np.ones_like(h), cv2.Sobel(h, 5, 0, 1, 3) * .5, -cv2.Sobel(h, 5, 1, 0, 3) * .5]).astype(np.float32)
        if sex == 'm': a = cv2.resize(cv2.imread(S1 + '2/skins/mindfront_aksel_skin/Aksel_Skin_NRM.png')[..., :3], (2048, 2048)).astype(np.float32) / 127.5 - 1; n[..., 1:] += a[..., 1:] * .45
        n /= np.linalg.norm(n, axis=2, keepdims=True); cv2.imwrite(f'{TEX}skin_{sex}_nrm.jpg', ((n * .5 + .5) * 255).astype(np.uint8), [1, 92])
    from PIL import Image
    for n, f in dict(brows_m='eyebrows/eyebrow004/eyebrow004', brows_f='eyebrows/eyebrow001/eyebrow001', lashes_m='eyelashes/eyelashes02/eyelashes02', lashes_f='eyelashes/eyelashes02/eyelashes02', eye='eyes/materials/grey_eye').items(): Image.open(SYS + f + '.png').save(f'{TEX}{n}.png')
if __name__ == '__main__':
    if 'tex' in sys.argv or len(sys.argv) < 2: textures()
    for s in 'mf': build(s)
