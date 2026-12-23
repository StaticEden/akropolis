"""Fast CPU look at finished .glb gear (no Godot): python3 -m gear3.preview name sheet set[:slots][+set2] ... Poses, dyes, textures, wear and shadows like the game shader. For shapes and surfaces while working; the game renderer decides."""
import json, struct, sys, os, re, functools, ctypes as C, numpy as np, cv2
from .clib import L, Tree, ptr, f8, i4
from .core import unit, ss
ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..'); OUTD = ROOT + '/shots/armourer'; SL = ('head', 'body', 'hands', 'legs', 'feet'); H = dict(m=1.82, f=1.70)
DT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
class G:
    def __init__(s, p):
        b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]
    def a(s, i): a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; n = NC[a['type']]; x = np.frombuffer(s.b, DT[a['componentType']], a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)); x = x.reshape(-1, n) if n > 1 else x; return x / 255. if a.get('normalized') else x
def qm(q): x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3)) if hasattr(q, 'shape') else qm(np.array(q))
@functools.lru_cache(None)
def anims(sex): return G(f'{ROOT}/assets/models/characters/anims_{sex}.glb')
def pose(sex, name, t):
    g = anims(sex); N = g.j['nodes']; R = {i: (np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float)) for i, n in enumerate(N)}; A = next((a for a in g.j['animations'] if a['name'] == name), None)
    for ch in (A['channels'] if A else []):
        s = A['samplers'][ch['sampler']]; T = g.a(s['input']); V = g.a(s['output']); k = np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2); w = np.clip((t - T[k]) / (T[k + 1] - T[k]), 0, 1); v = V[k] * (1 - w) + V[k + 1] * w; i = ch['target']['node']; R[i] = (v, R[i][1]) if ch['target']['path'] == 'translation' else (R[i][0], v / np.linalg.norm(v))
    M = {}
    def go(i, P): m = np.eye(4); m[:3, :3] = qm(R[i][1]); m[:3, 3] = R[i][0]; M[N[i]['name']] = P @ m; [go(c, M[N[i]['name']]) for c in N[i].get('children', [])]
    go(0, np.eye(4)); return M
def glb(path, M, build):
    """[(material, p, n, uv, c, f)] posed, Godot axes"""
    g = G(path); o = []; sk = g.j['skins'][0]; ib = g.a(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); B = np.stack([M[g.j['nodes'][j]['name']] for j in sk['joints']]) @ ib
    for m in g.j['meshes']:
        nm = (m.get('extras') or {}).get('targetNames', [])
        for q in m['primitives']:
            a = q['attributes']; p = g.a(a['POSITION']).astype(float); n = g.a(a['NORMAL']).astype(float)
            if 'build' in nm: t = q['targets'][nm.index('build')]; p = p + g.a(t['POSITION']) * build; n = n + g.a(t['NORMAL']) * build if 'NORMAL' in t else n
            X = (B[g.a(a['JOINTS_0']).astype(int)] * g.a(a['WEIGHTS_0'])[..., None, None]).sum(1); p = (X[:, :3, :3] @ p[..., None])[..., 0] + X[:, :3, 3]; n = unit((X[:, :3, :3] @ n[..., None])[..., 0]); o.append((m['name'], g.j['materials'][q['material']]['name'], p, n, g.a(a['TEXCOORD_0']).astype(float), g.a(a['COLOR_0']) if 'COLOR_0' in a else np.ones((len(p), 4)), g.a(q['indices']).reshape(-1, 3).astype(int)))
    return o
@functools.lru_cache(None)
def surf():
    s = open(ROOT + '/scripts/actors/mats.gd').read(); s = s[s.index('const SURF'):s.index('const DEFAULT')]; o = {}
    for m in re.finditer(r'^\t"(\w+)": \{(.*)\},?$', s, re.M): d = {k: float(v) for k, v in re.findall(r'"(\w+)": ([\d.]+)', m[2])}; d.update({k: np.array([float(x) for x in v.split(',')][:3]) for k, v in re.findall(r'"(\w+)": Color\(([^)]*)\)', m[2])}); t = re.search(r'"tex": "(\w*)"', m[2]); d['tex'] = t[1] if t else dict(fur='felt').get(m[1], m[1]); o[m[1]] = d
    return o
lin = lambda c: np.where(np.asarray(c) < .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4)
@functools.lru_cache(None)
def tex(n):
    im = cv2.imread(f'{ROOT}/assets/textures/{n}'); im = np.ones((4, 4, 3), np.uint8) * 128 if im is None else im; im = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255; P = [im]
    while P[-1].shape[0] > 4: P.append(cv2.resize(P[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    return P
def samp(n, uv, lod):
    P = tex(n); k = np.clip(np.round(lod), 0, len(P) - 1).astype(int); o = np.zeros((len(uv), 3), np.float32)
    for l in np.unique(k): m = k == l; s = P[l].shape[0]; x = uv[m] % 1 * s - .5; i = np.floor(x).astype(int); f = x - i; g = lambda a, b: P[l][(i[:, 1] + b) % s, (i[:, 0] + a) % s]; o[m] = (g(0, 0) * ((1 - f[:, :1]) * (1 - f[:, 1:])) + g(1, 0) * (f[:, :1] * (1 - f[:, 1:])) + g(0, 1) * ((1 - f[:, :1]) * f[:, 1:]) + g(1, 1) * f[:, :1] * f[:, 1:])
    return o
@functools.lru_cache(None)
def env():
    im = cv2.imread(f'{ROOT}/assets/textures/env/studio.hdr', cv2.IMREAD_UNCHANGED)[..., ::-1]; im = cv2.resize(im, (256, 128), interpolation=cv2.INTER_AREA); im = np.minimum(im, 40.); P = []
    for s in (.7, 2.5, 6, 13, 26): b = np.concatenate([im, im, im], 1); b = cv2.GaussianBlur(b, (0, 0), s); P.append(b[:, 256:512])
    return P
def envs(d, r): P = env(); u = ((np.arctan2(d[:, 0], -d[:, 2]) / (2 * np.pi) + .5) * 256).astype(int) % 256; v = np.clip(np.arccos(np.clip(d[:, 1], -1, 1)) / np.pi * 128, 0, 127).astype(int); k = np.clip(r * 4.4, 0, 4); i = np.minimum(k.astype(int), 3); f = (k - i)[:, None]; S = np.stack(P); return S[i, v, u] * (1 - f) + S[i + 1, v, u] * f
def agx(x): x = np.clip(x, 0, None) * 1.25; y = x * (2.2 * x + .04) / (x * (2.1 * x + .62) + .16); return np.clip(y, 0, 1) ** (1 / 2.2)
def render(objs, cam, at, fov, W, Hh, ssaa=2, key=2.6, amb=.42):
    """objs: [(name, material, p, n, uv, c, f, dye)]"""
    W2, H2 = W * ssaa, Hh * ssaa; cam, at = np.array(cam, float), np.array(at, float); f = unit(at - cam); r = unit(np.cross(f, [0, 1, 0])); u = np.cross(r, f); S = (H2 / 2) / np.tan(np.radians(fov / 2)); P, N, U, Cc, F, Mi = [], [], [], [], [], []; o = 0
    for i, ob in enumerate(objs): P.append(ob[2]); N.append(ob[3]); U.append(ob[4]); Cc.append(ob[5]); F.append(ob[6] + o); Mi.append(np.full(len(ob[6]), i)); o += len(ob[2])
    P, N, U, Cc, F, Mi = map(np.concatenate, (P, N, U, Cc, F, Mi)); d = P - cam; z = d @ f; sx = W2 / 2 + S * (d @ r) / z; sy = H2 / 2 - S * (d @ u) / z; s = f8(np.stack([sx, sy, 1 / z], 1)[F].reshape(-1, 9)); id_ = np.full(W2 * H2, -1, np.int32); bc = np.zeros((W2 * H2, 2), np.float32); zb = np.zeros(W2 * H2, np.float32); cull = np.array([0 if ob[1].startswith('Hair') else 1 for ob in objs], np.uint8)[Mi]; cull = np.ascontiguousarray(cull)
    L.raster(len(F), ptr(s), ptr(cull), W2, H2, ptr(id_), ptr(bc), ptr(zb)); k = np.nonzero(id_ >= 0)[0]; t = id_[k]; b = np.c_[1 - bc[k].sum(1), bc[k]]; g = lambda a: (a[F[t]] * b[..., None]).sum(1); p, n, uv, c = g(P), unit(g(N)), g(U), g(Cc); V = unit(cam - p); e1, e2 = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]; w1, w2 = U[F[:, 1]] - U[F[:, 0]], U[F[:, 2]] - U[F[:, 0]]; det = w1[:, 0] * w2[:, 1] - w1[:, 1] * w2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); Tn = unit((e1 * w2[:, 1:] - e2 * w1[:, 1:]) / det[:, None])[t]; Tn = unit(Tn - (Tn * n).sum(1, keepdims=True) * n); Bn = np.cross(n, Tn) * -np.sign(det[t])[:, None]
    dens = np.sqrt(np.abs(det) / np.linalg.norm(np.cross(e1, e2), axis=1).clip(1e-12))[t]; px = np.linalg.norm(p - cam, axis=1) / S; alb = np.zeros((len(k), 3)); ro = np.full(len(k), .5); me = np.zeros(len(k)); ao = np.ones(len(k)); em = np.zeros((len(k), 3)); mi = Mi[t]
    for i in np.unique(mi):
        m = mi == i; nm, mat = objs[i][0], objs[i][1]; dye = objs[i][7]; slot, _, sf = mat.partition('.')
        if slot == 'Skin' or nm in ('Head',): x = samp(f'skin/skin_{objs[i][8]}.jpg', uv[m], np.log2(np.maximum(px[m] * dens[m] * 1024, 1))); alb[m] = lin(x) * 4.673 * lin(np.array([.85, .647, .514])); ro[m] = .48; continue
        if nm in ('Eyes', 'Lashes', 'Brows', 'Teeth'): alb[m] = .03 if nm != 'Eyes' else .35; continue
        q = surf().get(sf) or surf()['cloth']; s_ = q['uv']; tn = q['tex']; tone = lin(q['base']) if slot not in dye else lin(dye[slot]); lod = np.log2(np.maximum(px[m] * dens[m] * s_ * 1024, 1)) - .5
        if tn: x = lin(samp(f'pbr/{tn}_col.jpg', uv[m] * s_, lod)) * 4.673; or_ = samp(f'pbr/{tn}_orm.jpg', uv[m] * s_, lod); nt = samp(f'pbr/{tn}_nrm.jpg', uv[m] * s_, lod) * 2 - 1
        else: x = np.ones((m.sum(), 3)); or_ = np.ones((m.sum(), 3)); nt = np.tile([0, 0, 1.], (m.sum(), 1))
        cc = c[m]; tl = x.mean(1); wr = q['wear']; w = ss(.35, .85, cc[:, 1] + (or_[:, 1] - .5) * .35 + (tl - .5) * .25) * (cc[:, 1] > .02); a = tone * x * (.35 + .65 * ss(0, .85, cc[:, 0]))[:, None]; rr = np.clip(or_[:, 1] * q['rough'] + q.get('radd', 0), .05, 1); lo = np.clip(rr + .18, 0, 1); h = ss(.2, .9, cc[:, 0]); rr = lo * (1 - h) + rr * h; a = a * (1 - w * .8)[:, None] + lin(wr) * (.7 + .5 * tl)[:, None] * (w * .8)[:, None]; mm = q.get('metal', 0.); mm = mm + (max(mm, q.get('wm', 0)) - mm) * w; rr = rr * (1 - .2 * w); a = a * (1 - cc[:, 2:3] * .6 * (1 - np.array([.62, .55, .46]))); rr = rr + (.9 - rr) * cc[:, 2] * .5
        alb[m], ro[m], me[m], ao[m] = a, rr, mm, cc[:, 0] * (.2 + .8 * or_[:, 0]); bu = q['bump']; n[m] = unit(Tn[m] * nt[:, :1] * bu + Bn[m] * nt[:, 1:2] * bu + n[m] * nt[:, 2:]) 
        if slot == 'Glow': em[m] = (lin(dye['Glow']) if 'Glow' in dye else tone) * 2.2
    tr = Tree(P, F); nv = np.clip((n * V).sum(1), .02, 1); R_ = 2 * nv[:, None] * n - V; f0 = .036 * (1 - me)[:, None] + alb * me[:, None]; df = alb * (1 - me)[:, None]; fr = f0 + (np.maximum(1 - ro[:, None], f0) - f0) * (1 - nv[:, None]) ** 5; r4 = np.array([-1, -.0275, -.572, .022]) * ro[:, None] + np.array([1, .0425, 1.04, -.04]); a4 = np.minimum(r4[:, 0] ** 2, 2 ** (-9.28 * nv)) * r4[:, 0] + r4[:, 1]; AB = np.stack([-1.04 * a4 + r4[:, 2], 1.04 * a4 + r4[:, 3]], 1); col = envs(n, np.ones(len(n))) * df * (amb * ao)[:, None] + envs(R_, ro) * (f0 * AB[:, :1] + AB[:, 1:]) * (amb * 1.5 * np.clip(ao + (nv + ao) ** 2 - 1, 0, 1) if False else amb * 1.5 * ao)[:, None]
    for Ld, Lc, sh in ((unit(np.array([-.51, .559, .653])), np.array([1., .80, .59]) * key, 1), (unit(np.array([.40, .342, -.85])), np.array([.35, .48, .75]) * key * .75, 0)):
        nl = np.clip((n * Ld).sum(1), 0, 1); 
        if sh: q = np.nonzero(nl > 0)[0]; tt, kk, _ = tr.rays(p[q] + n[q] * .003, Ld[None], 3.); nl[q] *= kk < 0
        hv = unit(Ld + V); nh = np.clip((n * hv).sum(1), 0, 1); a2 = np.maximum(ro, .08) ** 4; D = a2 / (np.pi * (nh * nh * (a2 - 1) + 1) ** 2); kk = (ro + 1) ** 2 / 8; G_ = 1 / ((nl * (1 - kk) + kk) * (nv * (1 - kk) + kk)) / 4; F_ = f0 + (1 - f0) * (1 - np.clip((hv * V).sum(1), 0, 1))[:, None] ** 5; col += (df / np.pi + (D * G_)[:, None] * F_) * nl[:, None] * Lc * (.75 + .25 * ao)[:, None]
    im = np.tile(np.array([.018, .02, .025]), (W2 * H2, 1)); im[k] = col + em; im = agx(im).reshape(H2, W2, 3); return (cv2.resize(im.astype(np.float32), (W, Hh), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)
def dyes(st): from .sets import META; d = META.get(st, {}).get('dye', []); h = lambda x: np.array([int(x[i:i + 2], 16) for i in (0, 2, 4)]) / 255; o = {s: h(x) for s, x in zip(('Primary', 'Secondary'), d)}; g = META.get(st, {}).get('glow'); return {**o, **({'Glow': h(g)} if g else {})}
HIDE = dict(body=('Torso', 'Arms', 'UnderTop'), hands=('Hands',), legs=('Legs', 'Under'), feet=('Feet',), head=())
def person(sex, sets, anim='idle', t=.3, build=.2, yaw=0., x=0., bare=False):
    M = pose(sex, anim, t); o = []; hid = set()
    for s in sets.split('+'):
        s, _, only = s.partition(':')
        for sl in only.split(',') if only else SL:
            f = f'{ROOT}/assets/models/gear/{s}_{sl}_{sex}.glb'
            if os.path.exists(f): hid |= set(HIDE[sl]); o += [q + (dyes(s), sex) for q in glb(f, M, build)]
    o += [q + ({'Secondary': np.array([.13, .125, .13])}, sex) for q in glb(f'{ROOT}/assets/models/characters/body_{sex}.glb', M, build) if q[0] not in hid and q[0] != 'Teeth']; a = np.radians(yaw); Rm = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); return [(q[0], q[1], q[2] @ Rm.T + [x, 0, 0], q[3] @ Rm.T) + q[4:] for q in o]
POSES = [('run', .15, 60), ('run', .45, 20), ('run', .45, 150), ('combat_idle', .5, 10), ('sit', .5, 25), ('attack_2', .42, 10)]
def view(sheet, sex, st):
    h = H[sex]; P = lambda **k: person(sex, st, **k)
    if sheet in ('front', 'back', 'side', 'q', 'b2'): return render(P(yaw=dict(front=18, back=195, side=95, q=-35, b2=150)[sheet]), (0, 1.15, 5.2), (0, .92, 0), 22.5, 480, 960)
    if sheet == 'face': return render(P(yaw=22 if sex == 'm' else -22), (0, h * .92, 1.9), (0, h * .885, 0), 22, 640, 720)
    if sheet == 'bust': return render(P(yaw=15 if sex == 'm' else -20), (0, h * .80, 2.6), (0, h * .745, 0), 22, 720, 900)
    if sheet == 'anim': return np.concatenate([render(P(anim=a, t=t, yaw=y), (0, 1.05, 6.6), (0, .85, 0), 19, 330, 620) for a, t, y in POSES], 1)
    if sheet == 'build': return np.concatenate([render(P(build=b, yaw=15), (0, 1.15, 5.2), (0, .92, 0), 22.5, 400, 800) for b in (0, 1)], 1)
    if sheet.startswith('z'): v = [float(a) for a in sheet[1:].split(',')]; return render(P(yaw=v[4]), (v[0], v[1] * h / 1.82, v[3]), (v[0], v[1] * h / 1.82, v[2]), 22, 900, 900)
def main(name, sheets, sets, sx='mf'):
    def cat(L, ax): n = max(a.shape[1 - ax] for a in L); return np.concatenate([np.pad(a, ((0, n - a.shape[0]), (0, 0), (0, 0)) if ax else ((0, 0), (0, n - a.shape[1]), (0, 0))) for a in L], ax)
    rows = [cat([view(sh, x, s) for sh in sheets.split('/') for x in sx], 0 if 'anim' in sheets else 1) for s in sets]; im = cat(rows, 0); os.makedirs(OUTD, exist_ok=True); cv2.imwrite(f'{OUTD}/{name}.jpg', im[..., ::-1], [1, 90]); print(f'{OUTD}/{name}.jpg', im.shape)
def mini(name, sets, per=2, sheet='std'):
    """contact sheet: every set as man front, woman back, woman front, both busts (or anim poses), several sets per picture"""
    T = []
    for s in sets:
        h = lambda x: H[x]; P = person
        if sheet == 'std': L_ = [render(P('m', s, yaw=20), (0, 1.12, 5.2), (0, .93, 0), 22, 300, 640), render(P('f', s, yaw=-25), (0, 1.05, 5.2), (0, .88, 0), 21, 300, 640), render(P('f', s, yaw=165), (0, 1.05, 5.2), (0, .88, 0), 21, 300, 640)] + [render(P(x, s, yaw=y), (0, h(x) * .82, 2.6), (0, h(x) * .77, 0), 19, 430, 640) for x, y in (('m', 18), ('f', -18))]
        else: L_ = [render(P(x, s, anim=a, t=t, yaw=y), (0, 1.0, 6.2), (0, .80, 0), 18, 280, 480) for x, a, t, y in (('m', 'run', .15, 60), ('f', 'run', .45, 20), ('m', 'run', .45, 150), ('f', 'combat_idle', .5, 10), ('m', 'sit', .5, 25), ('f', 'attack_2', .42, 10))]
        im = np.ascontiguousarray(np.concatenate(L_, 1)); cv2.putText(im, s, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 1); T.append(im)
    while len(T) % per: T.append(np.zeros_like(T[0]))
    im = np.concatenate([np.concatenate(T[i:i + per], 1) for i in range(0, len(T), per)], 0); cv2.imwrite(f'{OUTD}/{name}.jpg', im[..., ::-1], [1, 90]); print(f'{OUTD}/{name}.jpg', im.shape)
if __name__ == '__main__' and sys.argv[2].startswith('mini'): mini(sys.argv[1], sys.argv[3:], 1 if sys.argv[2].endswith('1') else 2, 'anim' if 'anim' in sys.argv[2] else 'std')
elif __name__ == '__main__': a = [x for x in sys.argv[3:] if x not in ('m', 'f')]; main(sys.argv[1], sys.argv[2], a, ''.join(x for x in sys.argv[3:] if x in ('m', 'f')) or 'mf')
