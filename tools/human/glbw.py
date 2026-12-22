"""Small glTF binary writer: skinned meshes with morph targets, vertex colours, skeleton, animations. Input in Blender axes, output Y up (facing +Z)."""
import numpy as np, json, struct
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)     # blender -> gltf
def up(p): return np.asarray(p, float) @ C.T
def quat(M):
    M = np.asarray(M, float); K = np.zeros(M.shape[:-2] + (4, 4)); m = lambda i, j: M[..., i, j]
    K[..., 0, 0] = m(0, 0) - m(1, 1) - m(2, 2); K[..., 1, 1] = m(1, 1) - m(0, 0) - m(2, 2); K[..., 2, 2] = m(2, 2) - m(0, 0) - m(1, 1); K[..., 3, 3] = m(0, 0) + m(1, 1) + m(2, 2)
    for i, j, a in ((0, 1, m(0, 1) + m(1, 0)), (0, 2, m(0, 2) + m(2, 0)), (1, 2, m(1, 2) + m(2, 1)), (0, 3, m(2, 1) - m(1, 2)), (1, 3, m(0, 2) - m(2, 0)), (2, 3, m(1, 0) - m(0, 1))): K[..., i, j] = K[..., j, i] = a
    w, v = np.linalg.eigh(K); q = v[..., -1]; return q * np.where(q[..., 3:] < 0, -1, 1)
class Glb:
    def __init__(s): s.b = bytearray(); s.j = dict(asset=dict(version='2.0', generator='akropolis human'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Root', children=[])], buffers=[{}], bufferViews=[], accessors=[], meshes=[], materials=[]); s.mats = {}; s.bones = None
    def acc(s, a, typ, comp=5126, tgt=None, mm=False, norm=False):
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[comp]; a = np.ascontiguousarray(a, dt); 
        while len(s.b) % 4: s.b.append(0)
        v = dict(buffer=0, byteOffset=len(s.b), byteLength=a.nbytes); 
        if tgt: v['target'] = tgt
        s.b += a.tobytes(); s.j['bufferViews'].append(v); o = dict(bufferView=len(s.j['bufferViews']) - 1, componentType=comp, count=len(a), type=typ)
        if norm: o['normalized'] = True
        if mm: a2 = a.reshape(len(a), -1); o['min'] = [float(x) for x in a2.min(0)]; o['max'] = [float(x) for x in a2.max(0)]
        s.j['accessors'].append(o); return len(s.j['accessors']) - 1
    def mat(s, n):
        if n not in s.mats: s.mats[n] = len(s.j['materials']); s.j['materials'].append(dict(name=n, doubleSided=n.endswith('2s') or n.startswith('Hair'), pbrMetallicRoughness=dict(baseColorFactor=[.7, .7, .7, 1], metallicFactor=0, roughnessFactor=.6)))
        return s.mats[n]
    def skeleton(s, bones):
        """bones: [(name, parent, head, basis 3x3 columns)] in blender space, name 'Rig' node holds them"""
        N = s.j['nodes']; rig = len(N); N.append(dict(name='Rig', children=[])); N[0]['children'].append(rig); s.bones = {}; ibm = []
        W = {}
        for n, p, h, B in bones:
            M = np.eye(4); M[:3, :3] = C @ B; M[:3, 3] = up(h); W[n] = M; L = np.linalg.inv(W[p]) @ M if p else M; i = len(N); s.bones[n] = i
            N.append(dict(name=n, translation=[float(x) for x in L[:3, 3]], rotation=[float(x) for x in quat(L[:3, :3])])); N[s.bones[p] if p else rig].setdefault('children', []).append(i); ibm.append(np.linalg.inv(M).T)
        s.j['skins'] = [dict(joints=list(s.bones.values()), skeleton=s.bones[bones[0][0]], inverseBindMatrices=s.acc(np.array(ibm).reshape(-1, 16), 'MAT4'))]; s.B = bones; s.W = W
    def mesh(s, name, prims, morphs=(), bone=None):
        """prims: [(material, dict(p,n,uv,c,j,w,f, m={morph:(dp,dn)}))]"""
        P = []
        for mt, d in prims:
            a = dict(POSITION=s.acc(up(d['p']), 'VEC3', tgt=34962, mm=True), NORMAL=s.acc(up(d['n']), 'VEC3', tgt=34962))
            if 'uv' in d: a['TEXCOORD_0'] = s.acc(np.c_[d['uv'][:, 0], 1 - d['uv'][:, 1]], 'VEC2', tgt=34962)
            if 'uv2' in d: a['TEXCOORD_1'] = s.acc(d['uv2'], 'VEC2', tgt=34962)
            if 'c' in d: a['COLOR_0'] = s.acc(np.clip(np.round(d['c'] * 255), 0, 255), 'VEC4', 5121, tgt=34962, norm=True)
            if 'w' in d:
                k = np.argsort(-d['w'], 1)[:, :4]; w = np.take_along_axis(d['w'], k, 1); w = np.where(w < .004, 0, w); w /= w.sum(1, keepdims=True).clip(1e-9); a['JOINTS_0'] = s.acc(np.where(w > 0, k, 0), 'VEC4', 5123, tgt=34962); a['WEIGHTS_0'] = s.acc(w, 'VEC4', tgt=34962)
            q = dict(attributes=a, indices=s.acc(d['f'].reshape(-1), 'SCALAR', 5125, tgt=34963), material=s.mat(mt))
            if morphs: q['targets'] = [dict(POSITION=s.acc(up(d['m'][m][0]), 'VEC3', tgt=34962, mm=True), NORMAL=s.acc(up(d['m'][m][1]), 'VEC3', tgt=34962)) for m in morphs]
            P.append(q)
        M = dict(name=name, primitives=P)
        if morphs: M['weights'] = [0.] * len(morphs); M['extras'] = dict(targetNames=list(morphs))
        s.j['meshes'].append(M); nd = dict(name=name, mesh=len(s.j['meshes']) - 1)
        if s.bones and 'w' in prims[0][1]: nd['skin'] = 0
        s.j['nodes'].append(nd); i = len(s.j['nodes']) - 1; s.j['nodes'][0]['children'].append(i); return i
    def anim(s, name, fps, rots, hips=None):
        """rots {bone: (n,3,3) armature-space DELTA rotations from rest}, hips (n,3) hip offset"""
        n = len(next(iter(rots.values()))); t = s.acc(np.arange(n) / fps, 'SCALAR', mm=True); a = dict(name=name, channels=[], samplers=[]); G = {}; I = np.repeat(np.eye(3)[None], n, 0)
        for b, p, h, B in s.B:
            R = rots.get(b); R = (G[p] if p else I) if R is None else R; G[b] = R; X = R @ B; Y = (G[p] @ next(q[3] for q in s.B if q[0] == p)) if p else np.repeat(C.T[None], n, 0) @ np.eye(3)
            L = np.swapaxes(Y, 1, 2) @ X if p else C @ X
            if p and b not in rots: continue
            q = quat(L)
            for i in range(1, n):
                if q[i] @ q[i - 1] < 0: q[i] = -q[i]
            a['samplers'].append(dict(input=t, output=s.acc(q, 'VEC4'))); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=s.bones[b], path='rotation')))
            if b == 'hips' and hips is not None:
                hp = next(q for q in s.B if q[0] == p); T = (h - hp[2] + hips) @ hp[3] if p else up(h + hips); a['samplers'].append(dict(input=t, output=s.acc(T, 'VEC3'))); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=s.bones[b], path='translation')))
        s.j.setdefault('animations', []).append(a)
    def save(s, path):
        while len(s.b) % 4: s.b.append(0)
        s.j['buffers'][0]['byteLength'] = len(s.b); j = json.dumps({k: v for k, v in s.j.items() if v != []}).encode(); j += b' ' * (-len(j) % 4)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.b), 0x004E4942) + bytes(s.b))
