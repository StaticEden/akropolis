"""Pose maths for character animation: channels, IK, splines, cloth/tail follow. Set the body first with use('m' | 'f')."""
import numpy as np
from . import body
from .body import unit, mir as mx
A = np.asarray
def v3(*a): return np.array(a, float)
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
J, SEG, LEN = {}, {}, {}; HD = HF = HN = GRIP = None; KA = KL = 1.; AZ = AY = 0.
def use(sex):
    """everything below works on the joints of this body"""
    global J, SEG, LEN, HD, HF, HN, GRIP, KA, KL, AZ, AY
    J = dict(body.joints(sex)); body.bones(sex); GRIP = body.joints(sex)['grip']; SEG = {b[0]: (b[2], b[3]) for b in body.bones(sex)}; HD, HF, HN = body.handframe(J)
    LEN = {k: np.linalg.norm(J[b] - J[a]) for k, a, b in (('ua', 'shoulder', 'elbow'), ('la', 'elbow', 'wrist'), ('ul', 'hip', 'knee'), ('ll', 'knee', 'ankle'))}
    KA = (LEN['ua'] + LEN['la']) / .517; KL = J['hip'][2] / .955; AZ = J['ankle'][2] - .085; AY = J['ankle'][1] - .022
from scipy.interpolate import CubicSpline, PchipInterpolator, Akima1DInterpolator
def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def E(p, y=0, r=0): p, y, r = np.radians([p, y, r]); return Rz(y) @ Rx(p) @ Ry(r)
# conventions (degrees): pitch + = lean/look FORWARD-down, yaw + = turn to own LEFT, roll + = tilt to own LEFT
def rot(p, y=0, r=0): return E(p, y, r)
def align(a0, b0, a1, b1):
    """rotation taking frame (a0,b0) to (a1,b1)"""
    f = lambda a, b: (lambda x: np.stack([x[0], x[1], np.cross(x[0], x[1])], 1))((unit(a), unit(b - (b @ unit(a)) * unit(a)))); return f(a1, b1) @ f(a0, b0).T
def axang(d, a): d = unit(d); K = np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
# ---- channels and defaults. Hands are given in the CHEST frame relative to the shoulder joint, for the LEFT side (+x outwards); the right side is mirrored.
D0 = dict(hx=0, hy=0, hz=-.012, hp=0, hyaw=0, hr=0, sp=2, sy=0, sr=0, cp=2, cy=0, cr=0, np=0, ny=0, nr=0, dp=0, dy=0, dr=0)
for s in 'LR':
    D0.update({f'{s}x': .10, f'{s}y': -.05, f'{s}z': -.49, f'{s}ex': .55, f'{s}ey': .8, f'{s}ez': -.15, f'{s}t': 0, f'{s}b': 4, f'{s}d': 0, f'{s}f': 12, f'{s}sh': 0, f'{s}sf': 0, f'{s}w': 0, f'{s}wx': 0, f'{s}wy': -1, f'{s}wz': 0,
               f'{s}ax': .115, f'{s}ay': .022, f'{s}az': .085, f'{s}fp': 0, f'{s}fy': 12, f'{s}to': 0, f'{s}kn': 0})
D0.update(lock=0, lk=.12, t1=0, t2=0, t3=0, ty=0, cfx=0, cbx=0)
# {s}ax foot x is measured outwards from the midline; fp + = toes up; fy + = toes out; to + = toes bent up; kn + = knees pushed out; w=1 -> hand oriented so the weapon points along (wx outward, wy, wz) in WORLD axes
def ik(a, t, l1, l2, pole):
    v = t - a; d = np.linalg.norm(v); dm = min(max(d, abs(l1 - l2) + .01), (l1 + l2) * .9985); u = v / max(d, 1e-9); c = (l1 * l1 + dm * dm - l2 * l2) / (2 * l1 * dm); s = np.sqrt(max(0, 1 - c * c))
    p = pole - (pole @ u) * u; p = unit(p); m = a + u * l1 * c + p * l1 * s; return m, a + u * dm, p
def fingers(G, Gh, s, sg, hd, hf, hn, fa):
    """one curl value drives four finger groups and the thumb; the outer fingers curl a little more, a relaxed hand is never flat"""
    q = lambda a: axang(hf, a * -sg); r = max(fa, .10); g = np.clip((fa - .5) / .6, 0, 1)
    G['fingers_' + s] = Gh @ q(r * .92 - .06); G['fingers2_' + s] = G['fingers_' + s] @ q(r * 1.05 + .10); G['ring_' + s] = Gh @ q(r * 1.02 + .10); G['ring2_' + s] = G['ring_' + s] @ q(r * 1.0 + .14)
    G['thumb_' + s] = Gh @ axang(hd, (.10 + .55 * g) * sg) @ q(.12 * g); G['thumb2_' + s] = G['thumb_' + s] @ q(.10 + .55 * g)
def solve(c):
    """returns {bone: 3x3 armature-space delta rotation}, hips translation"""
    G = {'root': np.eye(3)}; H = {}; hips = v3(c['hx'], c['hy'], c['hz'] * KL)
    G['hips'] = rot(c['hp'], c['hyaw'], c['hr']); G['spine'] = G['hips'] @ rot(c['sp'], c['sy'], c['sr']); G['chest'] = G['spine'] @ rot(c['cp'], c['cy'], c['cr']); G['neck'] = G['chest'] @ rot(c['np'], c['ny'], c['nr']); G['head'] = G['neck'] @ rot(c['dp'], c['dy'], c['dr'])
    pos = {'hips': J['hips'] + hips}
    def tail(b, p, q): return pos[p] + G[p] @ (q - SEG[p][0])
    pos['spine'] = tail('spine', 'hips', J['spine']); pos['chest'] = tail('chest', 'spine', J['chest'])
    def arm(s, tgt=None, wd=None, hdref=None):
        sg = 1 if s == 'L' else -1; m = lambda v: A(v, float) * v3(sg, 1, 1); G['shoulder_' + s] = G['chest'] @ rot(0, -sg * c[s + 'sf'], -sg * c[s + 'sh']); pos['shoulder_' + s] = pos['chest'] + G['chest'] @ (m(J['clav']) - J['chest'])
        S = pos['shoulder_' + s] + G['shoulder_' + s] @ (m(J['shoulder']) - m(J['clav'])); T = S + G['chest'] @ m(v3(c[s + 'x'], c[s + 'y'], c[s + 'z'])) if tgt is None else tgt
        pole = G['chest'] @ m(v3(c[s + 'ex'], c[s + 'ey'], c[s + 'ez'])); el, wr, p = ik(S, T, LEN['ua'], LEN['la'], pole); d1 = unit(el - S); d2 = unit(wr - el)
        r1 = unit(m(J['elbow'] - J['shoulder'])); r2 = unit(m(J['wrist'] - J['elbow'])); hin0 = np.cross(r1, r2); hin1 = np.cross(d1, d2)
        if np.linalg.norm(hin1) < 1e-4: hin1 = -np.cross(d1, p)
        Gu = align(r1, hin0, d1, hin1); Gl = align(r2, hin0, d2, hin1); G['upper_arm_' + s] = Gu
        hd, hf, hn = m(HD), m(HF), m(HN)
        tw = np.radians(c[s + 't']); base = axang(d2, tw * -sg) @ Gl; ax = base @ hf; Gh = axang(ax, np.radians(c[s + 'b']) * -sg) @ base; Gh = axang(Gh @ hn, np.radians(c[s + 'd']) * -sg) @ Gh
        w = c[s + 'w']; wv = m(v3(c[s + 'wx'], c[s + 'wy'], c[s + 'wz'])) if wd is None else wd
        if w > .001 or wd is not None:
            wv = unit(wv); dref = d2; q = dref - (dref @ wv) * wv; Gw = align(hf, hd, wv, q) if np.linalg.norm(q) > .05 else Gh
            Gh = Gw if w > .999 or wd is not None else slerp(Gh, Gw, w)
        # share twist with the forearm
        dl = Gl.T @ Gh; hx = dl @ hf; f0 = hf - (hf @ r2) * r2; f1 = hx - (hx @ r2) * r2; an = np.arctan2(np.cross(f0, f1) @ r2, f0 @ f1) if np.linalg.norm(f1) > .15 else 0; G['lower_arm_' + s] = Gl @ axang(r2, an * .55)
        G['hand_' + s] = Gh; G['weapon_' + s] = Gh; fa = np.radians(c[s + 'f']); fingers(G, Gh, s, sg, hd, hf, hn, fa); return wr, Gh
    wrR, GhR = arm('R'); tgt = None
    if c['lock'] > .001:
        m = mx; wp = wrR + GhR @ (mx(GRIP) - mx(J['wrist'])); wy = GhR @ mx(HF); lp = wp + wy * -c['lk']; wrL0, Gh0 = arm('L'); # left hand holds the grip lk metres behind the right
        # hand orientation needs the forearm direction: iterate twice
        t = wrL0
        for _ in range(3):
            wr, Gh = arm('L', t, wy); t = lp - Gh @ (GRIP - J['wrist'])
        t = wrL0 * (1 - c['lock']) + t * c['lock']; arm('L', t, wy) if c['lock'] > .5 else arm('L', t)
    else: arm('L')
    for s in 'LR':
        sg = 1 if s == 'L' else -1; m = lambda v: A(v, float) * v3(sg, 1, 1); h = pos['hips'] + G['hips'] @ (m(J['hip']) - J['hips']); T = m(v3(c[s + 'ax'] * KL, c[s + 'ay'] * KL + AY, c[s + 'az'] + AZ)); fy = np.radians(c[s + 'fy'] + c[s + 'kn']) * sg
        pole = v3(np.sin(fy), -np.cos(fy), .15); kn, an, p = ik(h, T, LEN['ul'], LEN['ll'], pole); d1, d2 = unit(kn - h), unit(an - kn); r1, r2 = unit(m(J['knee'] - J['hip'])), unit(m(J['ankle'] - J['knee']))
        G['upper_leg_' + s] = align(r1, v3(0, -1, 0), d1, p); G['lower_leg_' + s] = align(r2, v3(0, -1, 0), d2, p); fz = np.radians(c[s + 'fy']) * sg; G['foot_' + s] = Rz(fz) @ Rx(-np.radians(c[s + 'fp'])) @ np.eye(3); G['toe_' + s] = G['foot_' + s] @ Rx(-np.radians(c[s + 'to']))
    # cloth panels follow the legs
    th = {s: np.degrees(np.arctan2(-(G['upper_leg_' + s] @ v3(0, 0, -1))[1], -(G['upper_leg_' + s] @ v3(0, 0, -1))[2])) for s in 'LR'}; sh = {s: np.degrees(np.arctan2(-(G['lower_leg_' + s] @ v3(0, 0, -1))[1], -(G['lower_leg_' + s] @ v3(0, 0, -1))[2])) for s in 'LR'}
    fw = max(th['L'], th['R'], 0); bw = min(th['L'], th['R'], 0); hs = min(sh.values()); fw = min(fw, 88); G['cloth_front_1'] = Rx(-np.radians(fw * .95 + c['cfx'] + 1)); fs = max(min(sh['L'], fw), min(sh['R'], fw), 0); fs = max(sh['L'] if th['L'] >= th['R'] else sh['R'], sh['R'] if th['L'] >= th['R'] else sh['L'], -5); G['cloth_front_2'] = Rx(-np.radians(np.clip(fs, 0, 80) * .8 + fw * .15 + c['cfx']))
    G['cloth_back_1'] = Rx(-np.radians(bw * .95 - c['cbx'] - 2)); G['cloth_back_2'] = Rx(-np.radians(np.clip(hs * .55, -60, 0) + bw * .2 - c['cbx'] * 1.4 - 3))
    for k in ('cloth_front_1', 'cloth_front_2', 'cloth_back_1', 'cloth_back_2'): G[k] = Rz(np.radians(c['hyaw'])) @ G[k]
    y = np.radians(c['ty']); G['tail_1'] = G['hips'] @ Rz(y) @ Rx(np.radians(c['t1'])); G['tail_2'] = G['tail_1'] @ Rz(y * 1.1) @ Rx(np.radians(c['t2'])); G['tail_3'] = G['tail_2'] @ Rz(y * 1.2) @ Rx(np.radians(c['t3'])); return G, hips
def slerp(a, b, t):
    d = a.T @ b; an = np.arccos(np.clip((np.trace(d) - 1) / 2, -1, 1)); x = np.array([d[2, 1] - d[1, 2], d[0, 2] - d[2, 0], d[1, 0] - d[0, 1]]); return a if np.linalg.norm(x) < 1e-6 else a @ axang(x, an * t)
def expand(p, base=None):
    """shorthand: 'x=..' for both hands via B prefix: Bx sets Lx and Rx"""
    c = dict(D0 if base is None else base)
    for k, v in p.items():
        if k[0] == 'B' and k[1:] and 'L' + k[1:] in c: c['L' + k[1:]] = v; c['R' + k[1:]] = v
        elif k == 'time': pass
        else: assert k in c, k; c[k] = v
    return c
def P(_b=None, **k): return expand(k, _b)
def swap(c):
    """mirror a pose"""
    o = dict(c)
    for k in c:
        if k[0] == 'L' and 'R' + k[1:] in c: o[k], o['R' + k[1:]] = c['R' + k[1:]], c[k]
    for k in ('hx', 'hyaw', 'hr', 'sy', 'sr', 'cy', 'cr', 'ny', 'nr', 'dy', 'dr', 'ty'): o[k] = -c[k]
    return o
def track(keys, dur, loop, fps=30, lin=()):
    """keys: [(t seconds, pose)] -> list of channel dicts per frame"""
    keys = sorted(keys, key=lambda k: k[0]); n = int(round(dur * fps)); T = np.arange(n + 1) / fps; ch = list(D0); t = np.array([k[0] for k in keys]); Y = np.array([[k[1][c] for c in ch] for k in keys], float)
    if loop:
        if t[-1] >= dur - 1e-6: t, Y = t[:-1], Y[:-1]
        tt = np.r_[t - dur, t, t + dur, ]; YY = np.r_[Y, Y, Y]; f = CubicSpline(tt, YY) if loop == 'smooth' else PchipInterpolator(tt, YY); V = f(T)
    else: f = PchipInterpolator(t, Y) if len(t) > 1 else (lambda x: np.repeat(Y, len(x), 0)); V = f(np.clip(T, t[0], t[-1]))
    return [dict(zip(ch, v)) for v in V]
def lag(fr, chs, frames_, loop, amp=1.0):
    """overlap: delay the named channels"""
    n = len(fr) - (1 if loop else 0); o = [dict(f) for f in fr]
    for i in range(len(fr)):
        for c in chs: j = (i - frames_) % n if loop else max(0, i - frames_); o[i][c] = fr[j][c]
    return o
A_ = {}; LOOPS = {}
def anim(name, dur, loop=False):
    def d(fn): A_[name] = (fn, dur, loop); return fn
    return d
