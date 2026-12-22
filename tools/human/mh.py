"""MakeHuman base mesh (CC0) in plain numpy: shapes, garments, weights. Space: metres, Blender axes (Z up, faces -Y, character's left = +X)."""
import numpy as np, gzip, glob, os, json, functools
MH = '/home/claude/src/mh/'; D = MH + 'mpfb2-master/src/mpfb/data/'; S = .1
def cv(p): p = np.asarray(p, float); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
class Obj:
    def __init__(s, path):
        v, t, f, g = [], [], [], 'x'; s.groups = {}
        for l in open(path, errors='ignore'):
            if l.startswith('v '): v.append([float(a) for a in l.split()[1:4]])
            elif l.startswith('vt '): t.append([float(a) for a in l.split()[1:3]])
            elif l.startswith('g '): g = l[2:].strip()
            elif l.startswith('f '):
                q = [(a.split('/') + ['', ''])[:2] for a in l.split()[1:]]; s.groups.setdefault(g, []).append(len(f)); f.append([(int(a) - 1, int(b) - 1 if b else 0) for a, b in q])
        s.v = np.array(v); s.t = np.array(t) if t else np.zeros((1, 2)); s.f = f
@functools.lru_cache(None)
def base(): return Obj(D + '3dobjs/base.obj')
@functools.lru_cache(None)
def target(path):
    fs = glob.glob(D + 'targets/' + path + '.target.gz') or glob.glob(path)
    if not fs: raise KeyError(path)
    a = [l.split() for l in gzip.open(fs[0], 'rt') if l.strip() and l[0] not in '#"']; a = np.array([[float(x) for x in r[:4]] for r in a if len(r) >= 4]).reshape(-1, 4); return a[:, 0].astype(int), a[:, 1:]
def add(V, path, w):
    if abs(w) > 1e-5: i, d = target(path); V[i] += d * w
def local(V, t):
    """t: {'nose/nose-hump': -.4, 'eyes/*-eye-scale': .3}. Signed names pick incr/decr (or up/down, in/out, forward/backward); '*' does both sides."""
    PAIR = [('incr', 'decr'), ('up', 'down'), ('in', 'out'), ('forward', 'backward'), ('convex', 'concave'), ('compress', 'uncompress')]
    for k, w in t.items():
        for side in (['l', 'r'] if '*' in k else ['']):
            n = k.replace('*', side)
            if os.path.exists(D + 'targets/' + n + '.target.gz'): add(V, n, w); continue
            for a, b in PAIR:
                if os.path.exists(f'{D}targets/{n}-{a}.target.gz') and os.path.exists(f'{D}targets/{n}-{b}.target.gz'): add(V, f'{n}-{a if w > 0 else b}', abs(w)); break
            else: raise KeyError(n)
def macro(sex, muscle, weight, prop=1., height=0., race=dict(caucasian=1.)):
    """raw base coordinates (decimetres, Y up)"""
    V = base().v.copy(); sx = 'male' if sex == 'm' else 'female'
    for r, w in race.items(): add(V, f'macrodetails/{r}-{sx}-young', w)
    def sp(x, n): return [(f'min{n}', max(0, 1 - 2 * x)), (f'average{n}', 1 - abs(2 * x - 1)), (f'max{n}', max(0, 2 * x - 1))]
    for m, a in sp(muscle, 'muscle'):
        for w, b in sp(weight, 'weight'):
            c = a * b
            if c < 1e-4: continue
            add(V, f'macrodetails/universal-{sx}-young-{m}-{w}', c)
            for tag, k, pth in (('idealproportions' if prop > 0 else 'uncommonproportions', abs(prop), 'proportions'), ('maxheight' if height > 0 else 'minheight', abs(height), 'height')):
                p = f'macrodetails/{pth}/{sx}-young-{m}-{w}-{tag}'
                if k > 0 and os.path.exists(f'{D}targets/{p}.target.gz'): add(V, p, c * k)
    return V
def joint(V, name): i = np.unique([a for f in base().groups['joint-' + name] for a, _ in base().f[f]]); return V[i].mean(0)

class Clo:
    """a garment, hair, eye... that follows any body"""
    def __init__(s, path):
        s.path = path; s.idx = []; s.w = []; s.off = []; s.scale = {}; s.dele = []; mode = ''; s.mat = None; d = os.path.dirname(path)
        for l in open(path, errors='ignore'):
            l = l.strip()
            if not l or l[0] == '#': continue
            k = l.split()
            if k[0].endswith('_scale') and len(k) == 4: s.scale[k[0][0]] = (int(k[1]), int(k[2]), float(k[3]))
            elif k[0] == 'obj_file': s.obj = Obj(os.path.join(d, l.split(None, 1)[1]))
            elif k[0] == 'material': s.mat = os.path.join(d, l.split(None, 1)[1])
            elif k[0] == 'verts': mode = 'v'
            elif k[0] == 'delete_verts': mode = 'd'
            elif mode == 'd':
                q = l.replace('-', ' - ').split(); i = 0
                while i < len(q):
                    if i + 2 < len(q) and q[i + 1] == '-': s.dele += range(int(q[i]), int(q[i + 2]) + 1); i += 3
                    else: s.dele.append(int(q[i])) if q[i].isdigit() else None; i += 1
            elif mode == 'v' and (k[0].lstrip('-').isdigit()):
                if len(k) == 1: s.idx.append([int(k[0])] * 3); s.w.append([1, 0, 0]); s.off.append([0, 0, 0])
                else: s.idx.append([int(a) for a in k[:3]]); s.w.append([float(a) for a in k[3:6]]); s.off.append([float(a) for a in k[6:9]] if len(k) >= 9 else [0, 0, 0])
        s.idx, s.w, s.off = np.array(s.idx), np.array(s.w), np.array(s.off)
    def fit(s, V):
        sc = np.ones(3)
        for a, (i, j, dd) in s.scale.items(): ax = 'xyz'.index(a); sc[ax] = abs(V[i, ax] - V[j, ax]) / dd
        return (V[s.idx] * s.w[..., None]).sum(1) + s.off * sc
    def follow(s, X):
        """carry per-vertex data (weights) from the body to the garment"""
        w = np.clip(s.w, 0, None); w = w / w.sum(1, keepdims=True).clip(1e-6); return (X[s.idx] * w[..., None]).sum(1)
