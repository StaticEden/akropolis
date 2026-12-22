"""python3 -m human.build_hair : hair styles fitted to both heads -> characters/hair_XX_<sex>.glb + textures/hair/*.png (grey strands + alpha)"""
import sys, os, numpy as np, cv2
from . import body, glbw, mh
from .build_body import morphs, ss
from .body import ID
ROOT = __file__.rsplit('/tools/', 1)[0]; OUT = ROOT + '/assets/models/characters/'; TEX = ROOT + '/assets/textures/hair/'; os.makedirs(TEX, exist_ok=True)
H1 = mh.MH + 'hair01/hair/'; SY = mh.MH + 'makehuman_system_assets/hair/'
MHSET = {1: (H1 + 'cortu_short_messy_hair/cortu_short_messy_hair.mhclo', 'short_messy_diff.png', {}), 2: (H1 + 'cortu_shaggy_green_hair', '', {}), 3: (SY + 'ponytail01/ponytail01.mhclo', '', {}), 4: (SY + 'short02/short02.mhclo', '', {}), 5: (H1 + 'o4saken_long01', '', {}), 6: (H1 + 'faydaen_hair_1', '', {}), 7: (SY + 'braid01/braid01.mhclo', '', {}), 8: (SY + 'short04/short04.mhclo', '', {}), 9: (SY + 'afro01/afro01.mhclo', '', {}), 10: (H1 + 'sonntag78_junglebook', '', {}), 11: (SY + 'bob01/bob01.mhclo', '', {}), 12: (H1 + 'cortu_strawberry', '', {})}
def find(p):
    import glob
    if p.endswith('.mhclo'): return p
    g = glob.glob(p + '*/*.mhclo') + glob.glob(p + '/*.mhclo'); return g[0]
def tex(src, name):
    im = cv2.imread(src, -1); 
    if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    if max(im.shape[:2]) > 1024: im = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)
    a = im[..., 3].astype(np.float32) / 255; g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; m = (g * a).sum() / a.sum().clip(1); g = np.clip(.5 + (g / m - 1) * .42, .04, 1)
    # fill the colour under transparent pixels
    k = (a > .4).astype(np.float32); f = cv2.GaussianBlur(g * k, (0, 0), 6) / np.maximum(cv2.GaussianBlur(k, (0, 0), 6), 1e-3); g = np.where(k > 0, g, np.clip(f, .05, 1)); q = (g * 255).astype(np.uint8); cv2.imwrite(TEX + name + '.png', np.dstack([q, q, q, (a * 255).astype(np.uint8)]))
def fit(path, sex, P, W):
    c = mh.Clo(path); inv = np.stack([P[:, 0], P[:, 2], -P[:, 1]], -1); p = mh.cv(c.fit(inv)); Fp, Ft = body.tris(c.obj); return c, p, Fp, Ft
def save(i, sex, prims):
    g = glbw.Glb(); g.skeleton(body.rest(sex)); g.mesh('Hair', prims); g.save(f'{OUT}hair_{i:02d}_{sex}.glb')
def hairw(p, sex, soft=1.):
    J = body.joints(sex); W = np.zeros((len(p), len(body.NAMES))); b = {q[0]: q for q in body.bones(sex)}; z0, z1 = b['hair_1'][2][2], b['hair_2'][2][2]; k = ss(z0 + .02, z0 - .10, p[:, 2]) * soft; k2 = ss(z1 + .04, z1 - .12, p[:, 2]); W[:, ID['head']] = 1 - k; W[:, ID['hair_1']] = k * (1 - k2); W[:, ID['hair_2']] = k * k2; return W
def main():
    import glob
    for sex in 'mf':
        P = body.place(sex, body.raw(sex)); W = body.weights(); J = body.joints(sex); cen = np.array([0, J['eye'][1] + .10, J['eye'][2] + .03])
        for i, (path, t, o) in MHSET.items():
            path = find(path); c, p, Fp, Ft = fit(path, sex, P, W); d = os.path.dirname(path); n = f'mh{i:02d}'
            if sex == 'm':
                s = d + '/' + t if t else max([f for f in glob.glob(d + '/*.png') if not any(k in f.lower() for k in ('norm', 'spec', 'bump', 'nrm', 'ao'))], key=os.path.getsize); tex(s, n)
            r = np.linalg.norm((p - cen) * np.array([1, .85, .8]), axis=1); lo = np.percentile(r, 3); ao = ss(lo, lo + .035, r) * .75 + .25; tip = np.clip((cen[2] + .10 - p[:, 2]) / max(.16, cen[2] + .10 - p[:, 2].min()), 0, 1); C = np.stack([ao, tip, tip * 0, tip * 0 + 1], 1)
            pi, ti, F = body.weld(Fp, Ft); N = body.normals(p, Fp)[pi]; out = p[pi] - cen; out /= np.linalg.norm(out, axis=1, keepdims=True); N = np.where((N * out).sum(1, keepdims=True) < 0, -N, N); N = N * .6 + out * .4; N /= np.linalg.norm(N, axis=1, keepdims=True)
            save(i, sex, [('Hair.' + n, dict(p=p[pi], n=N, uv=c.obj.t[ti], f=F, w=hairw(p, sex)[pi], c=C[pi]))]); print(i, sex, os.path.basename(path), len(F))
if __name__ == '__main__': main()
