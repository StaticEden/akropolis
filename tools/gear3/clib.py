"""ctypes wrapper: Tree (rays, nearest surface point, ambient occlusion) and cloth()."""
import ctypes as C, numpy as np, os, subprocess
D = os.path.dirname(__file__); SO = '/tmp/gear3_%d.so' % int(os.path.getmtime(D + '/clib.c'))
if not os.path.exists(SO): t = SO + str(os.getpid()); subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-w', '-o', t, D + '/clib.c', '-lm']); os.replace(t, SO)
L = C.CDLL(SO); L.bvh_new.restype = C.c_void_p; V = C.c_void_p
f8 = lambda a: np.ascontiguousarray(a, np.float64); i4 = lambda a: np.ascontiguousarray(a, np.int32); ptr = lambda a: a.ctypes.data_as(V)
class Tree:
    def __init__(s, p, f): s.p, s.f = f8(p), i4(f); assert len(s.f), 'empty mesh'; s.h = V(L.bvh_new(ptr(s.p), ptr(s.f), len(s.f)))
    def __del__(s): L.bvh_free(s.h)
    def rays(s, o, d, tmax=10.):
        o, d = np.broadcast_arrays(np.atleast_2d(f8(o)), np.atleast_2d(f8(d))); o, d = f8(o), f8(d); n = len(o); t = np.zeros(n); k = np.zeros(n, np.int32); uv = np.zeros((n, 2)); L.rays(s.h, n, ptr(o), ptr(d), C.c_double(tmax), ptr(t), ptr(k), ptr(uv)); return t, k, uv
    def near(s, p):
        """triangle index and the three corner weights"""
        p = f8(p); k = np.zeros(len(p), np.int32); uv = np.zeros((len(p), 2)); L.nearpt(s.h, len(p), ptr(p), ptr(k), ptr(uv)); return k, np.c_[1 - uv.sum(1), uv]
    def ao(s, p, n, nd=80, eps=.0012, dist=.16):
        i = np.arange(nd) + .5; r = np.sqrt(i / nd); a = i * 2.399963; d = f8(np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1)); p, n = f8(p), f8(n); o = np.zeros(len(p)); L.ao(s.h, len(p), ptr(p), ptr(n), nd, ptr(d), C.c_double(eps), C.c_double(dist), ptr(o)); return o
def cloth(p, im, e, rest, be, br, tree, cn, off, tg, pk, g=(0, 0, -.0006), ks=.9, kb=.1, steps=160, iters=8, refresh=5, damp=.9, fric=.25):
    p = f8(p).copy(); im, rest, br, off, tg, pk, g, cn = map(f8, (im, rest, br, off, tg, pk, g, cn)); e, be = i4(e), i4(be); d = C.c_double
    L.cloth(len(p), ptr(p), ptr(im), len(e), ptr(e), ptr(rest), d(ks), len(be), ptr(be), ptr(br), d(kb), tree.h, ptr(tree.p), ptr(tree.f), ptr(cn), ptr(off), ptr(tg), ptr(pk), ptr(g), steps, iters, refresh, d(damp), d(fric)); return p
def decimate(p, f, fv, lock, at, target, maxe=1e9):
    f, fv = i4(f).copy(), i4(fv).copy(); p, at = f8(p), f8(at); lock = np.ascontiguousarray(lock, np.uint8); n = L.decimate(len(p), ptr(p), len(f), ptr(f), ptr(fv), ptr(lock), ptr(at), int(target), C.c_double(maxe)); return fv[:n]
