"""python3 tools/creatures/tex3.py [name ...] : textures shared by the creatures -> assets/models/monsters/tex/<name>_{col,nrm,orm}.
Painted here in numpy, or made from CC0 Poly Haven scans (see ph_get.py). Colour maps are bright greys / near neutrals, the creature multiplies its own colours in."""
import numpy as np, cv2, os, sys
from scipy.ndimage import gaussian_filter as gf, gaussian_filter1d as gf1
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'models', 'monsters', 'tex') + '/'; PH = '/home/claude/src/creatures/ph/'
R = np.random.RandomState(5)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def n1(n, f, rs=R, wrap=False):
    """smooth 1D noise in 0..1 with about f bumps"""
    x = gf1(rs.rand(n), n / f / 3., mode='wrap'); return (x - x.min()) / max(np.ptp(x), 1e-9)
def n2(h, w, f, rs=R, o=4, ax=(1, 1)):
    """tiling 2D noise 0..1"""
    s = 0
    for k in range(o): x = gf(rs.rand(h, w), (h / f / 2 ** k / 3 * ax[0], w / f / 2 ** k / 3 * ax[1]), mode='wrap'); x = (x - x.mean()) / x.std(); s = s + x * .5 ** k
    s = (s - s.min()) / np.ptp(s); return s
def nrm(h, k):
    """normal map (OpenGL, Y up) of a height field in pixels"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k; n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
def u8(a): return np.clip(a * 255 + .5, 0, 255).astype(np.uint8)
def save(name, col=None, n=None, orm=None, a=None, emi=None, q=90, p8=False):
    if col is not None:
        c = np.dstack([col] * 3) if col.ndim == 2 else col[..., ::-1]
        if a is not None: cv2.imwrite(OUT + name + '_col.webp', np.dstack([u8(c), u8(a)]), [cv2.IMWRITE_WEBP_QUALITY, 92])
        else: cv2.imwrite(OUT + name + '_col.jpg', u8(c), [1, q])
    if n is not None: cv2.imwrite(OUT + name + '_nrm.jpg', u8(n[..., ::-1]), [1, q])
    if orm is not None: cv2.imwrite(OUT + name + '_orm.jpg', u8(np.dstack(np.broadcast_arrays(*orm[::-1]))), [1, q])
    if emi is not None: cv2.imwrite(OUT + name + '_emi.jpg', u8(emi[..., ::-1]), [1, q])
def feather():
    """8 feathers side by side, root at the top of the picture (v = 0). 0-3 flight feathers, 4-5 broad coverts, 6 ragged covert, 7 down tuft"""
    W, H = 256, 1024; C, A, HG = [], [], []; t = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]
    for i in range(8):
        rs = np.random.RandomState(40 + i); fl = i < 4; dn = i == 7; asy = (.62 + .06 * i) if fl else .92
        prof = ss(0, .10, t) * (1 - ss(.80 if fl else .55, 1.0, t) ** (1.6 if fl else 1.2)) * (.80 + .20 * np.sin(np.pi * t)); wr = .90 * prof; wl = wr * asy; xc = (.12 * (1 - asy) + (.10 * (t - .4) ** 2 - .02) * (1 if i % 2 else -1)); dx = x - xc; ad = np.abs(dx); w = np.where(dx > 0, wr, wl) + 1e-6
        k = (.36 if fl else .55) * (.6 if dn else 1); t0 = np.clip(t - k * ad * .5 * (1 - .4 * ad), 0, 1); ix = (t0 * (H - 1)).astype(int); s = 0
        for f, am in ((26, .30), (75, .40), (190, .55)): s = s + am * np.where(dx > 0, n1(H, f, rs)[ix], n1(H, f, rs)[ix])
        s = (s - s.mean()) / s.std(); cut = np.where(dx > 0, n1(H, 60, rs)[ix], n1(H, 60, rs)[ix]); rag = .06 if fl else (.10 if i < 6 else .24 if i == 6 else .42); u = ad / w; edge = 1 - rag * cut ** 2
        for side in (1, -1):
            for _ in range(2 + rs.randint(4) + (6 if i == 6 else 0)): p = .25 + .7 * rs.rand(); wd = .004 + .010 * rs.rand(); dp = .25 + .55 * rs.rand(); edge = np.where((np.sign(dx) == side) & (np.abs(t0 - p) < wd * np.clip((u - dp) / (1 - dp) + .1, 0, 1)), dp, edge)
        a = ss(1.03, .97, u / edge); rw = .030 * (1 - t) ** .6 + .006; ra = ss(rw * 1.3, rw * .7, ad) * (t < .985); fluff = ss(.17, .05, t) * (n2(H, W, 90, rs, 2, (3, .4)) > .52) * (ad < .5 * ss(0, .1, t) + .06); a = np.maximum(a, np.maximum(ra * (t > .004), fluff * .9 * (t > .01)))
        c = .58 + .105 * s + .08 * ss(.1, .9, u) - .10 * ss(.30, 0, u) * (1 - ra) - .08 * ss(.5, 1, t); c = c * (.72 + .28 * ss(.0, .30, t)); c = np.where(ra > .5, .80 - .25 * t, c); c = c * (1 - .34 * ss(.80, 1.0, u / edge) * (1 - ra))
        h = s * 1.1 + ra * 9 * (1 - .6 * t) + 10 * np.sqrt(np.clip(1 - (u * .92) ** 2, 0, 1)); C.append(np.broadcast_to(c, (H, W))); A.append(np.broadcast_to(a, (H, W)).copy()); HG.append(np.broadcast_to(h, (H, W)))
    for a in A: a[:, :2] = 0; a[:, -2:] = 0; a[-2:] = 0
    col, a, h = np.hstack(C), np.hstack(A), np.hstack(HG); m = (a > .5).astype(float); b = gf(col * m, 5) / np.maximum(gf(m, 5), 1e-3); col = np.where(a > .4, col, np.where(b > .1, b, .5)); n = nrm(h, .55); n = np.where(m[..., None] > 0, n, [.5, .5, 1.]); save('feather', col, n, None, a); 
def strands(W, H, N, rs, clump=5, spread=.86, wild=.05, thick=2.2, curl=.0):
    """fur lock: strands from the top edge running to a few points at the bottom. grey, alpha, height"""
    S = 2; g = np.zeros((H * S, W * S), np.float32); a = np.zeros_like(g); hh = np.zeros_like(g); cx = np.sort(rs.rand(clump)) * spread + (1 - spread) / 2; cl = .60 + .38 * rs.rand(clump)
    for i in range(N):
        d = i / N; r = (rs.rand() - .5) * spread + .5; j = np.argmin(np.abs(cx - r) + rs.rand(clump) * .10); L = cl[j] * (.62 + .38 * rs.rand()) * (1 - .1 * d); t = np.linspace(0, 1, 14); pull = ss(.15, 1, t) * (.55 + .4 * rs.rand()); xx = r * (1 - pull) + cx[j] * pull + wild * (rs.rand() - .5) * t + curl * np.sin(t * 5 + j) * t * .2; yy = t * L; b = np.clip(.34 + .34 * d + .16 * rs.randn(), .12, 1)
        for q in range(13): p0 = (int(xx[q] * W * S * 16), int(yy[q] * H * S * 16)); p1 = (int(xx[q + 1] * W * S * 16), int(yy[q + 1] * H * S * 16)); th = max(1, int(round(thick * S * (1 - t[q]) ** .7 * (.6 + .6 * rs.rand())))); v = b * (.62 + .5 * t[q]); cv2.line(g, p0, p1, float(v), th, cv2.LINE_AA, 4); cv2.line(a, p0, p1, 1., th, cv2.LINE_AA, 4); cv2.line(hh, p0, p1, float(d + .25 * rs.rand()), th, cv2.LINE_AA, 4)
    f = lambda z: cv2.resize(z, (W, H), interpolation=cv2.INTER_AREA); return f(g), f(a), f(hh)
def furcard():
    """4 locks: 0 short dense, 1 long, 2 wispy, 3 mane"""
    P = [strands(256, 512, 330, np.random.RandomState(1), 6, .80, .05, 2.4), strands(256, 512, 260, np.random.RandomState(2), 4, .74, .08, 2.6), strands(256, 512, 120, np.random.RandomState(3), 7, .84, .16, 1.8), strands(256, 512, 420, np.random.RandomState(4), 3, .70, .10, 2.8, .5)]
    col, a, h = [np.hstack([p[k] for p in P]) for k in range(3)]; m = (a > .3).astype(float); b = gf(col, 4) / np.maximum(gf(a, 4), 1e-2); col = np.where(a > .25, col / np.maximum(a, .3), b); a[:, ::256] = 0; a[:, 255::256] = 0; col = np.clip(col * .62 / col[a > .4].mean(), 0, 1); n = nrm(gf(h, .7), 3.2); n = np.where((a > .3)[..., None], n, [.5, .5, 1]); save('furcard', col, n, None, np.clip(a * 1.25, 0, 1))
def furtile():
    """short coat, 1024 = about 0.5 m, hair runs down the picture"""
    N = 1024; g = np.full((N, N), .35, np.float32); h = np.zeros((N, N), np.float32); rs = np.random.RandomState(9); drift = (n2(N, N, 5, rs, 2) - .5) * 1.3; tone = n2(N, N, 9, rs, 3)
    for i in range(26000):
        x, y = rs.rand(2) * N; L = 34 + 46 * rs.rand(); d = drift[int(y), int(x)] + .16 * rs.randn(); x1, y1 = x + np.sin(d) * L, y + np.cos(d) * L; mx, my = (x + x1) / 2 + 4 * rs.randn(), (y + y1) / 2; b = float(np.clip(.28 + .34 * i / 26000 + .12 * rs.randn() + .25 * (tone[int(y), int(x)] - .5), .1, 1)); hh = float(i / 26000 + .3 * rs.rand()); th = 1 + (rs.rand() < .55) + (rs.rand() < .15)
        for ox in (0, -N, N) if (min(x, x1) < 8 or max(x, x1) > N - 8) else (0,):
            for oy in (0, -N) if y1 > N - 2 else (0,): pts = np.array([[x + ox, y + oy], [mx + ox, my + oy], [x1 + ox, y1 + oy]]) * 16; cv2.polylines(g, [pts.astype(np.int32)], False, b, th, cv2.LINE_AA, 4); cv2.polylines(h, [pts.astype(np.int32)], False, hh, th, cv2.LINE_AA, 4)
    g = g / g.mean() * .55; hs = gf(h, .8, mode='wrap'); save('fur', np.clip(g, 0, 1), nrm(hs, 2.6), (np.clip(.45 + .7 * gf(h, 2, mode='wrap'), 0, 1), .62 + .2 * (1 - hs), 0 * h))
def scales(name='scales', n=14, asp=1.15, keel=1., rnd=2., seed=3, rough=.42, N=1024):
    """overlapping scales, tips point down the picture"""
    rs = np.random.RandomState(seed); cw = N / n; m = int(round(n / asp / .62 / 2)) * 2; ch = N / m; hgt = np.full((N, N), -9.); idv = np.zeros((N, N)); edge = np.zeros((N, N)); yy, xx = np.mgrid[0:N, 0:N].astype(float); L = ch * 1.9
    for r in range(-2, m + 2):
        for c in range(-1, n + 1):
            cx = (c + .5 + .5 * (r % 2)) * cw + rs.randn() * 0; cy = r * ch; rr = np.random.RandomState(((r % m) * 97 + (c % n) * 13 + seed)); jx, js, jt = rr.randn() * .035 * cw, 1 + .07 * rr.randn(), rr.randn(); x0, x1 = int(max(0, cx - cw * .7)), int(min(N, cx + cw * .7)); y0, y1 = int(max(0, cy)), int(min(N, cy + L * 1.1))
            if x0 >= x1 or y0 >= y1: continue
            X = (xx[y0:y1, x0:x1] - cx - jx) / (cw * .60 * js); Y = (yy[y0:y1, x0:x1] - cy) / (L * js); wd = np.sqrt(np.clip(1 - np.clip((Y - .40) / .60, 0, 1) ** rnd, 0, 1)); q = np.abs(X) / np.maximum(wd, 1e-3); ins = (q < 1) & (Y < 1) & (Y >= 0); z = Y * 1.5 + .55 * np.sqrt(np.clip(1 - q ** 2, 0, 1)) * (1 - .5 * Y) + keel * .28 * np.exp(-(X / .10) ** 2) * ss(.1, .5, Y) * ss(1, .75, Y) + .04 * jt; s = hgt[y0:y1, x0:x1]; k = ins & (z > s); s[k] = z[k]; idv[y0:y1, x0:x1][k] = jt; edge[y0:y1, x0:x1][k] = np.minimum(1 - q, (1 - Y) * 1.4)[k]
    h = gf(hgt, .9, mode='wrap'); dirt = n2(N, N, 7, rs, 4); cav = np.clip((h - gf(h, 9, mode='wrap')) * 2.2 + .5, 0, 1); fine = n2(N, N, 120, rs, 2); c = .54 + .055 * idv + .22 * (cav - .5) + .12 * (dirt - .5) + .07 * (fine - .5) + .10 * ss(.16, .04, edge) * (cav > .5); save(name, np.clip(c, .05, 1), nrm(h + fine * .10, cw * .16), (np.clip(.35 + .9 * cav, 0, 1), np.clip(rough + .22 * (1 - cav) + .12 * (dirt - .5) - .05 * idv, .1, 1), 0 * h))
def load(i, k, fl=1): return cv2.imread(PH + i + '/' + k + '.jpg', fl).astype(float)[..., ::-1 if fl else slice(None)] / 255 if fl else cv2.imread(PH + i + '/' + k + '.jpg', 0).astype(float) / 255
def vcrack(N, n, rs, width=1.6, keep=.5, warp=26):
    """broken stone: warped Voronoi edges, faded out over large areas, tiling. 1 = in the crack"""
    from scipy.spatial import cKDTree
    p = rs.rand(n, 2) * N; q = np.concatenate([p + [i * N, j * N] for i in (-1, 0, 1) for j in (-1, 0, 1)]); y, x = np.mgrid[0:N, 0:N].astype(float); x = x + (n2(N, N, 9, rs, 4) - .5) * warp * 2; y = y + (n2(N, N, 9, rs, 4) - .5) * warp * 2
    d, i = cKDTree(q).query(np.stack([x.ravel(), y.ravel()], 1), k=2); e = q[i[:, 0]] - q[i[:, 1]]; w = ((d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(e, axis=1).clip(1e-6))).reshape(N, N); m = n2(N, N, 5, rs, 2); w = w / np.clip((m - (1 - keep)) * 5, .02, 1.3); return np.clip(1.2 - w / width, 0, 1), (i[:, 0] % n).reshape(N, N)
def marble():
    """weathered statue marble, 1024 = 1 m: soft grey veins, pits, breaks, water stains, a little lichen"""
    N = 1024; rs = np.random.RandomState(12); cr, idc = vcrack(N, 16, rs, 1.7, .52); fine, _ = vcrack(N, 70, rs, 1.0, .40, 18); pit = np.clip((n2(N, N, 90, rs, 3) - .68) * 7, 0, 1); big = n2(N, N, 4, rs, 5); mid = n2(N, N, 22, rs, 4); st = n2(N, N, 14, rs, 4, (6, .30)); chip = np.clip((n2(N, N, 26, rs, 4) - .60) * 6, 0, 1); v = 1 - np.abs(n2(N, N, 3, rs, 6) - .5) * 2; vein = ss(.90, 1., v) * .8 + ss(.6, 1, v) * .2; lv = rs.randn(16)[idc]
    h = -gf(cr, .9, mode='wrap') * 5 - gf(fine, .7, mode='wrap') * 1.4 - gf(pit, 1, mode='wrap') * 2.0 + mid * 3.2 + big * 6 - chip * 2.2 + n2(N, N, 160, rs, 2) * .6 + gf(lv, 2, mode='wrap') * .6 * (gf(cr, 12, mode='wrap') > .02); soft = gf(cr, 6, mode='wrap')
    g = (.66 * (.86 + .26 * big) * (1 - .12 * mid) * (1 - .16 * vein) * (1 - .62 * gf(cr, .7, mode='wrap')) * (1 - .25 * gf(fine, .7, mode='wrap')) * (1 - .25 * pit) * (1 - .8 * np.clip(soft, 0, .4)) * (1 + .06 * chip))[..., None] * np.array([.985, 1., .995])
    lich = np.clip((n2(N, N, 11, rs, 5) - .60) * 5, 0, 1)[..., None]; stn = np.clip((st - .5) * 2.4, 0, 1)[..., None]; g = g * (1 - stn * .24 * np.array([.80, .95, 1.12])); g = g * (1 - lich * .34) + lich * .34 * np.array([.40, .39, .31]) * (.7 + .6 * mid[..., None]); save('marble', np.clip(g, 0, 1), nrm(h, .85), (np.clip(1 - gf(cr, 1.5, mode='wrap') * .7 - .3 * pit, 0, 1), np.clip(.50 + .25 * mid - .12 * big + .2 * lich[..., 0] + .2 * pit, .2, 1), 0 * h))
def broken():
    """fresh break in stone, 1024 = 0.6 m: sugary crystals, conchoidal ledges"""
    N = 1024; rs = np.random.RandomState(14); a, i = vcrack(N, 60, rs, 3., .9, 30); b, j = vcrack(N, 300, rs, 2., .8, 14); led = rs.randn(60)[i] * 5 + rs.randn(300)[j] * 2.2; led = gf(led, 1.6, mode='wrap'); g = n2(N, N, 12, rs, 5); f = n2(N, N, 170, rs, 3); h = led + g * 16 + f * 3.2; cav = np.clip((h - gf(h, 14, mode='wrap')) * .10 + .5, 0, 1); c = (.60 * (.70 + .5 * cav) * (.86 + .28 * f))[..., None] * np.array([1.02, 1., .95]); save('broken', np.clip(c, 0, 1), nrm(h, .8), (.4 + .6 * cav, .62 + .25 * f, 0 * h))
def patina():
    """old bronze: brown metal worn bright on high spots, verdigris in the hollows"""
    N = 1024; rs = np.random.RandomState(15); a = n2(N, N, 6, rs, 6); b = n2(N, N, 40, rs, 3); st = n2(N, N, 18, rs, 4, (5, .35)); v = np.clip((a * .7 + st * .35 + b * .15 - .60) * 6, 0, 1); d = n2(N, N, 110, rs, 2); br = np.array([.50, .335, .19]); gr = np.array([.27, .43, .36]); c = br * (.62 + .55 * n2(N, N, 24, rs, 4))[..., None] * (1 - v[..., None]) + gr * (.65 + .6 * d)[..., None] * v[..., None]; h = v * (2.5 + 2.5 * d) + b * 4 + n2(N, N, 14, rs, 3) * 8; pit = np.clip((n2(N, N, 70, rs, 2) - .70) * 8, 0, 1); save('patina', np.clip(c * (1 - .4 * pit[..., None]), 0, 1), nrm(gf(h - pit * 3, .7, mode='wrap'), .7), (1 - .5 * pit, np.clip(.34 + .5 * v + .15 * b, 0, 1), 1 - v))
def molten():
    """liquid gold under a broken crust, 1024 = 1 m. The emission map carries the light"""
    N = 1024; rs = np.random.RandomState(16); a, i = vcrack(N, 90, rs, 7., 1., 40); b, _ = vcrack(N, 260, rs, 3., .8, 20); g = n2(N, N, 7, rs, 5); f = n2(N, N, 40, rs, 4); hot = np.clip(gf(a, 2.5, mode='wrap') * .9 + gf(b, 1.5, mode='wrap') * .4 + np.clip(g - .52, 0, 1) * 2.4, 0, 1); hot = hot ** 1.3; e = np.stack([hot, hot ** 1.9 * .62, hot ** 3.6 * .22], -1); crust = (.20 + .25 * f)[..., None] * np.array([.75, .52, .32]); save('molten', np.clip(crust * (1 - hot[..., None]) + e * .8, 0, 1), nrm(-hot * 10 + f * 9, .7), (1 - 0 * f, .55 + .3 * f - .3 * hot, 0 * f), emi=np.clip(e, 0, 1))
def membrane():
    """torn wing skin, 4 panels side by side; v 0 at the bone .. 1 at the trailing edge. Light sits in the thin outer half and in the veins (emission map)"""
    W, H = 256, 512; C, A, E_, HG = [], [], [], []; t = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]
    for i in range(4):
        rs = np.random.RandomState(70 + i); big = np.zeros((H, W)); a, _ = vcrack(1024, 60, rs, 5., 1.2, 60); b, _ = vcrack(1024, 420, rs, 3., 1.2, 26); f = lambda z: cv2.resize(z[:, :512], (W, H), interpolation=cv2.INTER_AREA); vein = np.clip(f(a) * 1.1 + f(b) * .55 * ss(.15, .7, t), 0, 1); n = cv2.resize(n2(512, 512, 7, rs, 5), (W, H)); fine = cv2.resize(n2(512, 512, 60, rs, 3), (W, H)); rg = n1(W, 9, rs)[None] * .55 + n1(W, 34, rs)[None] * .30 + n1(W, 90, rs)[None] * .15; sc = .80 + .17 * x ** 2; edge = sc - .16 * rg - .05 * (rs.rand() - .5); a_ = ss(.004, -.004, t - edge)
        for _ in range(3): hx, hy, hr = rs.rand() * 1.4 - .7, .45 + .3 * rs.rand(), .03 + .05 * rs.rand(); a_ = a_ * ss(hr * .9, hr * 1.1, np.hypot((x - hx) * .55, (t - hy)) + .05 * (n - .5))
        g = np.clip((t - .26) / .60 + .55 * (n - .5), 0, 1) ** 1.5; em = np.clip(g * (.32 + .95 * vein) + .10 * vein * ss(.05, .4, t), 0, 1); rim = ss(.10, .0, edge - t) * .5; em = np.clip(em * (.75 + .5 * fine) + rim * g, 0, 1); C.append(.20 + .20 * n + .12 * vein - .10 * t); A.append(np.broadcast_to(a_, (H, W))); E_.append(em); HG.append(vein * 3 + fine * 2 + n * 4)
    c, a, e = np.hstack(C), np.hstack(A).copy(), np.hstack(E_); a[0] = 1; col = np.clip(c[..., None] * np.array([.62, .55, .78]), 0, 1); emi = np.stack([e ** 1.15 * .66 + e ** 4 * .30, e ** 2.0 * .30 + e ** 5 * .35, e ** .95], -1); save('membrane', col, nrm(np.hstack(HG), .8), None, a, emi=np.clip(emi, 0, 1))
def jar():
    """black-figure pottery wrapped once round a jar (u round, v foot at the bottom .. mouth at the top)"""
    N = 1024; rs = np.random.RandomState(18); S = 2; m = np.zeros((N * S, N * S), np.uint8); P = lambda *q: np.array([[int(x * N * S), int(y * N * S)] for x, y in q], np.int32)
    def band(a, b, v=255): cv2.rectangle(m, (0, int(a * N * S)), (N * S, int(b * N * S)), v, -1)
    band(0, .10); band(.115, .122); band(.245, .252); band(.262, .272); band(.60, .612); band(.622, .630); band(.735, .75); band(.90, 1.)
    n = 16; h = .085; y0 = .142                                  # meander
    for i in range(n): x = i / n; w = 1 / n; t = .010; L = [(x, y0 + h), (x, y0), (x + w * .8, y0), (x + w * .8, y0 + h * .72), (x + w * .36, y0 + h * .72), (x + w * .36, y0 + h * .36), (x + w * .58, y0 + h * .36)]; cv2.polylines(m, [P(*L)], False, 255, int(t * N * S)); cv2.line(m, tuple(P((x, y0 + h))[0]), tuple(P((x + w, y0 + h))[0]), 255, int(t * N * S))
    for i in range(12):                                           # running waves
        x = (i + .5) / 12; a = np.linspace(0, 4.6, 40); q = np.stack([x + .030 * (1 - a / 6) * np.cos(a + 2.6), .69 + .030 * (1 - a / 6) * np.sin(a + 2.6)], 1); cv2.polylines(m, [P(*q)], False, 255, int(.011 * N * S), cv2.LINE_AA); cv2.fillPoly(m, [P((x - .042, .722), (x + .042, .722), (x - .02, .690))], 255)
    for i in range(24): x = i / 24; cv2.fillPoly(m, [P((x, .90), (x + 1 / 24, .90), (x + .5 / 24, .775))], 255)      # rays at the foot
    for k, cx in enumerate((.14, .40, .66, .90)):                 # sea creatures: fish and octopus silhouettes with incised lines
        cy = .43 + .02 * (k % 2)
        if k % 2: 
            a = np.linspace(0, 2 * np.pi, 40); cv2.fillPoly(m, [P(*np.stack([cx + .098 * np.cos(a), cy + .042 * np.sin(a) * (1 - .45 * np.cos(a))], 1))], 255); cv2.fillPoly(m, [P((cx + .075, cy), (cx + .135, cy - .060), (cx + .118, cy), (cx + .135, cy + .060))], 255); cv2.fillPoly(m, [P((cx - .03, cy - .03), (cx + .02, cy - .085), (cx + .05, cy - .02))], 255); cv2.circle(m, tuple(P((cx - .066, cy - .008))[0]), int(.0085 * N * S), 0, -1); [cv2.polylines(m, [P(*np.stack([cx - .035 + j * .026 + .008 * np.cos(np.linspace(-1.2, 1.2, 9)), cy + .034 * np.linspace(-1, 1, 9)], 1))], False, 0, int(.004 * N * S)) for j in range(4)]
        else:
            cv2.ellipse(m, tuple(P((cx, cy - .045))[0]), (int(.040 * N * S), int(.055 * N * S)), 0, 0, 360, 255, -1); [cv2.circle(m, tuple(P((cx + q * .017, cy - .040))[0]), int(.010 * N * S), 0, -1) for q in (1, -1)]
            for j in range(8): sg = (j - 3.5) / 3.5; t = np.linspace(0, 1, 30); q = np.stack([cx + sg * (.02 + .085 * t) + .020 * np.sin(t * 7 + j) * t, cy + .0 + (.115 - .06 * abs(sg)) * t * (1 - .5 * abs(sg) * t) + .014 * np.cos(t * 6 + j) * t], 1); [cv2.line(m, tuple(P(q[i])[0]), tuple(P(q[i + 1])[0]), 255, max(2, int(.017 * N * S * (1 - .85 * t[i]))), cv2.LINE_AA) for i in range(29)]
    m = cv2.resize(m, (N, N), interpolation=cv2.INTER_AREA).astype(float) / 255; w = n2(N, N, 34, rs, 5); big = n2(N, N, 5, rs, 5); worn = np.clip((w * .7 + big * .5 - .66) * 7, 0, 1); m = m * (1 - worn * .85); rings = np.repeat(n1(N, 120, rs)[:, None], N, 1); clay = np.array([.62, .30, .15]) * (.78 + .30 * big + .10 * rings)[..., None]; ink = np.array([.040, .034, .032]) * (1 + 1.2 * w)[..., None]; c = clay * (1 - m[..., None]) + ink * m[..., None]; lime = np.clip((n2(N, N, 12, rs, 5) - .60) * 6, 0, 1)[..., None]; c = c * (1 - lime * .55) + lime * .55 * np.array([.55, .53, .46]); cr, _ = vcrack(N, 22, rs, 1.6, .55); c = c * (1 - .7 * cr[..., None])
    save('jar', np.clip(c, 0, 1), nrm(-cr * 5 + rings * 3 + w * 1.5 + m * .8 + lime[..., 0] * 3, .8), (1 - .6 * cr, np.clip(.62 - .22 * m + .25 * lime[..., 0] + .1 * w, 0, 1), 0 * m))
def chitin():
    """crab and beetle shell: pits, bumps, pale speckles, algae"""
    N = 1024; rs = np.random.RandomState(19); a, i = vcrack(N, 1500, rs, 5., 1.6, 8); bump = gf(1 - a, 1.6, mode='wrap'); sz = rs.rand(1500)[i]; big = n2(N, N, 5, rs, 5); mid = n2(N, N, 26, rs, 4); sp = np.clip((n2(N, N, 80, rs, 2) - .62) * 7, 0, 1); alg = np.clip((n2(N, N, 9, rs, 5) - .58) * 5, 0, 1)[..., None]; c = (.46 * (.55 + .5 * bump) * (.7 + .6 * big) * (.85 + .3 * sz))[..., None] * np.array([1.08, .98, .90]) + sp[..., None] * .16; c = c * (1 - .45 * alg) + .45 * alg * np.array([.26, .30, .17]); save('chitin', np.clip(c, 0, 1), nrm(gf(bump * (3 + 5 * sz), 1, mode='wrap') + mid * 5, .8), (.4 + .6 * bump, np.clip(.36 + .25 * mid + .25 * alg[..., 0], 0, 1), 0 * mid))
def glasswing():
    """insect wing: root on the left edge, veins are metal wire, panes of smoky glass (alpha .3)"""
    W, H = 1024, 512; rs = np.random.RandomState(20); y, x = np.mgrid[0:H, 0:W].astype(float); X, Y = x / W, y / H; top = .06 + .10 * (1 - X) ** 3; prof = np.sin(np.pi * np.clip(X * .93 + .04, 0, 1)) ** .55; bot = .10 + .86 * prof; ins = (Y > top) & (Y < bot) & (X > .005) & (X < .992); from scipy.spatial import cKDTree
    p = np.stack([(rs.rand(90) ** .9) * 1.0, rs.rand(90)], 1); d, i = cKDTree(p * [1.6, 1]).query(np.stack([X.ravel() * 1.6, Y.ravel()], 1), k=2); cell = ((d[:, 1] - d[:, 0])).reshape(H, W); v = np.clip(1.25 - cell / .0065, 0, 1) * (X > .22)
    m = np.zeros((H, W), np.float32)
    for j in range(7): t = np.linspace(0, 1, 40); q = np.stack([t * W * (.98 - .03 * j), (.12 + (.10 + .13 * j) * np.minimum(1, t * 2.4) ** .8 - .02 * np.sin(t * 3)) * H], 1); [cv2.line(m, tuple(int(a * 16) for a in q[k]), tuple(int(a * 16) for a in q[k + 1]), 1., max(1, int(round(9 * (1 - .75 * t[k]) * (1.5 if j == 0 else 1)))), cv2.LINE_AA, 4) for k in range(39)]
    rim = np.clip(1.4 - np.minimum(Y - top, bot - Y) / .010, 0, 1) * ins; ve = np.clip(np.maximum(np.maximum(v, m), rim), 0, 1) * ins; g = n2(H, W, 6, rs, 4); a = np.where(ins, .20 + .14 * g + .10 * (1 - X), 0) * (1 - ve) + ve; pane = np.array([.46, .34, .18]) * (.5 + .9 * g)[..., None]; c = pane * (1 - ve[..., None]) + np.array([.34, .23, .12]) * ve[..., None]; broken_ = (np.hypot((X - .80) * 1.6, Y - .80) < .10 + .06 * g) | (np.hypot((X - .55) * 1.6, Y - .88) < .07 + .05 * g); a = np.where(broken_ & (ve < .5), 0, a); save('glasswing', np.clip(c, 0, 1), nrm(gf(ve, 1.2) * 5 + g * 3, .8), None, a)
def volt():
    """light in thin forked lines on black, for storm things"""
    N = 512; rs = np.random.RandomState(23); a, _ = vcrack(1024, 40, rs, 3.2, 1.1, 70); b, _ = vcrack(1024, 160, rs, 2.0, .6, 40); f = lambda z: cv2.resize(z, (N, N), interpolation=cv2.INTER_AREA); l = np.clip(f(a) + f(b) * .5, 0, 1); g = np.clip(gf(f(a), 7, mode='wrap') * 1.5, 0, 1); e = np.clip(l + g * .35, 0, 1); save('volt', .10 + .3 * l, None, (1 + 0 * l, .4 + 0 * l, 0 * l), emi=np.stack([e ** 1.8 * .75, e ** 1.3 * .86, e ** .9], -1))
def bloom():
    """twigs with small leaves and pale five-petalled blossoms, 4 sprigs, root at the top (v = 0)"""
    W, H = 256, 512; S = 3; C, A = [], []
    for i in range(4):
        rs = np.random.RandomState(60 + i); c = np.zeros((H * S, W * S, 3), np.float32); a = np.zeros((H * S, W * S), np.float32); L = lambda p, q, col, t: (cv2.line(c, p, q, col, t, cv2.LINE_AA), cv2.line(a, p, q, 1., t, cv2.LINE_AA)); pt = lambda x, y: (int(x * W * S), int(y * H * S)); nd = []
        for b in range(5):
            x, y, an = .5, .02 + .10 * b, (rs.rand() - .5) * 1.5 * (b > 0); w = 7 - b
            for k in range(9 - b): x2, y2 = x + .055 * np.sin(an), y + .085 * np.cos(an); L(pt(x, y), pt(x2, y2), (.10, .08, .065), max(2, int(w))); x, y = x2, y2; an += rs.randn() * .28; w *= .85; nd += [(x, y, an)] * 2
        for x, y, an in nd:
            if rs.rand() < .75: t = an + rs.choice([-1, 1]) * (.6 + .6 * rs.rand()); l = .075 + .04 * rs.rand(); q = np.linspace(0, 1, 9); d = np.array([np.sin(t), np.cos(t)]); n = np.array([d[1], -d[0]]); wd = .20 * np.sin(np.pi * q) ** .8 * l; P = np.r_[[(x + d[0] * l * 1.6 * k + n[0] * v * 1.6, y + d[1] * l * .8 * k + n[1] * v * .8) for k, v in zip(q, wd)], [(x + d[0] * l * 1.6 * k - n[0] * v * 1.6, y + d[1] * l * .8 * k - n[1] * v * .8) for k, v in zip(q[::-1], wd[::-1])]]; g = .6 + .5 * rs.rand(); col = (.17 * g, .20 * g, .09 * g); P = np.array([pt(*z) for z in P], np.int32); cv2.fillPoly(c, [P], col, cv2.LINE_AA); cv2.fillPoly(a, [P], 1., cv2.LINE_AA); cv2.line(c, pt(x, y), pt(x + d[0] * l * 1.5, y + d[1] * l * .75), (.26 * g, .28 * g, .15 * g), 2, cv2.LINE_AA)
        for _ in range(17):
            x, y, _a = nd[rs.randint(len(nd))]; x += rs.randn() * .05; y += rs.randn() * .02; r = .036 + .014 * rs.rand(); t0 = rs.rand() * 6; br = .75 + .25 * rs.rand()
            for k in range(5): t = t0 + k * 1.2566; cx, cy = x + np.sin(t) * r * .95, y + np.cos(t) * r * .475; cv2.ellipse(c, pt(cx, cy), (int(r * .60 * W * S), int(r * .46 * W * S)), 90 - np.degrees(t), 0, 360, (.80 * br * (.9 + .1 * (k % 2)), .74 * br, .72 * br), -1, cv2.LINE_AA); cv2.ellipse(a, pt(cx, cy), (int(r * .60 * W * S), int(r * .46 * W * S)), 90 - np.degrees(t), 0, 360, 1., -1, cv2.LINE_AA)
            cv2.circle(c, pt(x, y), int(r * .30 * W * S), (.46, .30, .20), -1, cv2.LINE_AA)
        C.append(cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA)); A.append(cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA))
    c, a = np.hstack(C), np.hstack(A); a = np.clip(a, 0, 1); f = np.stack([gf(c[..., k], 4) / np.maximum(gf(a, 4), 1e-2) for k in range(3)], -1); c = np.where(a[..., None] > .3, c / np.maximum(a, .3)[..., None], f); save('bloom', np.clip(c, 0, 1), nrm(gf(c.sum(2), 1) * 6, .8), None, a)
def mothwing():
    """left: fore wing, right: hind wing of a big night moth (root top left), with eye spots; emission in the spots"""
    N = 512; O = []
    for i in range(2):
        rs = np.random.RandomState(80 + i); y, x = np.mgrid[0:N, 0:N] / N; r = np.hypot(x, y * 1.0); th = np.arctan2(y, x) / (np.pi / 2); R0 = (.95 - .30 * th + .06 * np.sin(th * 9)) if i == 0 else (.72 + .10 * np.sin(th * 3) + .05 * np.sin(th * 22)); a = ss(.004, -.004, r - R0) * ss(.0, .02, th + .02); u = r / R0; n = n2(N, N, 30, rs, 4); st = n1(720, 60, rs)[np.clip((th * 719), 0, 719).astype(int)]; c = np.array([.30, .24, .20]) * (.55 + .5 * n + .3 * st)[..., None]
        for k, (p, w, col) in enumerate(((.38, .025, (.62, .54, .44)), (.62, .035, (.10, .08, .08)), (.70, .018, (.66, .56, .42)), (.93, .03, (.55, .46, .36)))): m = np.exp(-((u + .03 * np.sin(th * 26 + k) - p) / w) ** 2)[..., None]; c = c * (1 - m * .85) + np.array(col) * m * .85
        d = np.hypot(x - (.44 if i == 0 else .34), y - (.24 if i == 0 else .30)); e = np.zeros((N, N))
        for rr, col, em in ((.092, (.62, .52, .38), 0), (.080, (.05, .04, .05), 0), (.054, (.95, .62, .22), 1), (.026, (.04, .03, .04), -1)): m = ss(rr + .006, rr - .006, d); c = c * (1 - m[..., None]) + np.array(col) * m[..., None]; e = np.clip(e + em * m, 0, 1)
        O.append((c, a, e, st * 2 + n * 3))
    c, a, e, h = [np.concatenate([o[k] for o in O], 1) for k in range(4)]; a = a.copy(); a[:, N - 2:N + 1] = 0; save('mothwing', np.clip(c, 0, 1), nrm(h, .8), None, a, emi=np.stack([e, e * .55, e * .16], -1))
def paint():
    """painted sheet metal, light grey so it can take any colour: chips, scratches, rain streaks"""
    N = 1024; rs = np.random.RandomState(24); big = n2(N, N, 4, rs, 5); mid = n2(N, N, 18, rs, 4); st = n2(N, N, 16, rs, 4, (7, .3)); chip = np.clip((n2(N, N, 24, rs, 5) - .68) * 14, 0, 1); sc = np.zeros((N, N), np.float32)
    for _ in range(170): x, y = rs.rand(2) * N; a = rs.randn() * .5 + (rs.rand() < .4) * 1.5; l = 20 + 90 * rs.rand(); cv2.line(sc, (int(x), int(y)), (int(x + np.cos(a) * l), int(y + np.sin(a) * l)), float(.3 + .7 * rs.rand()), 1, cv2.LINE_AA)
    g = .66 * (.84 + .26 * big) * (1 - .22 * np.clip((st - .5) * 2.4, 0, 1)) * (.93 + .14 * mid) * (1 + .14 * sc); c = g[..., None] * (1 - chip[..., None]) + np.array([.20, .16, .13]) * (.6 + .8 * mid)[..., None] * chip[..., None]; save('paint', np.clip(c, 0, 1), nrm(-chip * 3 - sc * .8 + mid * 5, .7), (1 - .3 * chip, np.clip(.38 + .22 * mid + .3 * chip + .12 * st, 0, 1), chip))
def parchment():
    """old vellum covered in a crabbed hand"""
    N = 1024; rs = np.random.RandomState(25); f = n2(N, N, 5, rs, 5); m = n2(N, N, 40, rs, 4); ink = np.zeros((N, N), np.float32)
    for r in range(30):
        y = 18 + r * 34; x = 26 + rs.randint(40)
        while x < N - 40:
            w = rs.randint(24, 80); q = np.arange(0, w, 3); h = 7 * np.abs(np.sin(q * .55 + rs.rand() * 6)) * (rs.rand(len(q)) * .6 + .5) + 9 * (rs.rand(len(q)) < .10); pts = np.stack([x + q + rs.randn(len(q)), y - h + rs.randn(len(q)) * .6], 1); cv2.polylines(ink, [(pts * 16).astype(np.int32)], False, 1., 2, cv2.LINE_AA, 4); x += w + rs.randint(10, 22)
    ink = ink * np.clip(1.3 - f, .35, 1); edge = np.clip((f - .62) * 4, 0, 1); c = np.array([.66, .56, .40]) * (.72 + .34 * f + .16 * m)[..., None] * (1 - .5 * edge[..., None]); c = c * (1 - .86 * ink[..., None]) + np.array([.06, .045, .04]) * .86 * ink[..., None]; save('parchment', np.clip(c, 0, 1), nrm(f * 26 + m * 5, .7), (1 + 0 * f, .72 + .15 * m, 0 * f))
def scan(name, src, sat=.6, gain=.55, k=1., size=1024, fn=None):
    """a CC0 scan, colour evened out to a mean brightness"""
    c = cv2.resize(load(src, 'Diffuse'), (size, size), interpolation=cv2.INTER_AREA); l = c.mean(2, keepdims=True); c = l + (c - l) * sat; c = np.clip(c / c.mean() * gain, 0, 1); n = cv2.resize(load(src, 'nor_gl'), (size, size), interpolation=cv2.INTER_AREA); n = (n - .5) * [k, k, 1] + .5; r = cv2.resize(load(src, 'Rough', 0), (size, size)); ao = cv2.resize(load(src, 'AO', 0), (size, size)) if os.path.exists(PH + src + '/AO.jpg') else np.ones((size, size)); c = fn(c) if fn else c; save(name, c, n, (ao, r, 0 * r))
def bark(): scan('bark', 'pine_bark', .8, .50, 1.1)
def moss(): scan('moss', 'moss_wood', 1.1, .42, 1.)
def skin():
    """wrinkled animal hide: scanned leather plus folds, 1024 = 0.6 m"""
    N = 1024; rs = np.random.RandomState(21); c = cv2.resize(load('brown_leather', 'Diffuse'), (N, N), interpolation=cv2.INTER_AREA).mean(2); c = c / gf(c, 60, mode='wrap'); n0 = cv2.resize(load('brown_leather', 'nor_gl'), (N, N), interpolation=cv2.INTER_AREA); w = n2(N, N, 26, rs, 3, (.55, 1.9)); f = np.abs(w - .5) * 2; f2 = np.abs(n2(N, N, 60, rs, 2, (.6, 1.6)) - .5) * 2; h = np.clip(f, 0, .35) * 14 + np.clip(f2, 0, .4) * 5; big = n2(N, N, 5, rs, 4); cav = ss(0, .3, f); g = .56 * c ** .8 * (.72 + .28 * cav) * (.80 + .4 * big); n = nrm(gf(h, 1.1, mode='wrap'), .9); n[..., :2] = np.clip(n[..., :2] + (n0[..., :2] - .5) * .9, 0, 1); save('skin', np.clip(g, 0, 1), n, (.5 + .5 * cav, np.clip(.55 + .2 * (1 - cav) + .15 * (big - .5), 0, 1), 0 * g))
def horn():
    """growth rings and long fibres; v runs along the horn, 1024 = 0.5 m"""
    N = 1024; rs = np.random.RandomState(31); ring = n1(N, 34, rs, True)[:, None]; wob = ((n2(N, N, 5, rs, 2) - .5) * 40).astype(int); ix = (np.arange(N)[:, None] + wob) % N; r = ring[ix, 0]; fib = n2(N, N, 60, rs, 3, (9, .25)); big = n2(N, N, 6, rs, 4); ck = ss(.60, .75, n2(N, N, 40, rs, 3, (6, .3))) * .5; h = np.abs(r - .5) * 12 + fib * 3 - ck * 3; g = .55 * (.75 + .35 * np.abs(r - .5) * 2 + .22 * (fib - .5) + .25 * (big - .5)) * (1 - .4 * ck); save('horn', np.clip(g, 0, 1), nrm(gf(h, .8, mode='wrap'), .8), (.8 + .2 * r, np.clip(.38 + .25 * fib + .1 * big, 0, 1), 0 * g))
def eyes():
    """4 irises in a row (amber round, pale slit, dark brown horizontal, ember), unit eyeballs seen from the front, 256 px each"""
    N = 256; y, x = np.mgrid[-1:1:N * 1j, -1:1:N * 1j]; r = np.hypot(x, y); th = np.arctan2(y, x); P = []
    for i, (ci, co, cw, R_, pr) in enumerate((((.95, .62, .12), (.30, .12, .02), (.14, .09, .06), .62, (1, 1)), ((.44, .56, .62), (.10, .17, .22), (.05, .05, .055), .66, (.24, 1.5)), ((.30, .16, .07), (.10, .05, .02), (.06, .04, .03), .80, (1.7, .8)), ((1., .42, .08), (.35, .05, .01), (.07, .04, .03), .66, (.26, 1.5)))):
        rs = np.random.RandomState(i); fib = n1(720, 90, rs, True)[((th + np.pi) / (2 * np.pi) * 719).astype(int)]; q = np.clip(r / R_, 0, 1.5); c = np.array(ci) * (1 - ss(.35, 1, q))[..., None] + np.array(co) * ss(.35, 1, q)[..., None]; c = c * (.6 + .7 * fib)[..., None]; pu = ss(.42, .36, np.hypot(x / pr[0], y / pr[1]) / R_); c = c * (1 - pu)[..., None]; lim = ss(.88, 1.02, q)[..., None]; P.append(c * (1 - lim) + np.array(cw) * lim * (1.1 - .3 * r)[..., None])
    save('eyes', np.clip(np.hstack(P), 0, 1) ** (1 / 1.6))
def imports():
    """import settings: mipmaps, VRAM compression, alpha coverage for the cards (Godot fills in the rest)"""
    import glob
    for f in glob.glob(OUT + '*.jpg') + glob.glob(OUT + '*.webp'):
        if os.path.exists(f + '.import') and 'mipmaps/generate=true' in open(f + '.import').read(): continue
        open(f + '.import', 'w').write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\ncompress/normal_map=%d\nmipmaps/generate=true\nmipmaps/preserve_alpha_test_coverage=%s\nmipmaps/alpha_test_threshold=0.4\ndetect_3d/compress_to=0\n' % (1 if f.endswith('_nrm.jpg') else 2, 'true' if f.endswith('webp') else 'false'))
ALL = [paint, parchment, bloom, mothwing, volt, jar, chitin, glasswing, membrane, molten, broken, patina, feather, furcard, furtile, scales, marble, bark, moss, skin, horn, eyes]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f(); print(f.__name__, flush=True)
    imports()
