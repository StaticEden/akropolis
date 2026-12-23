"""Puts the photographs from shoot_items on a dark painted ground with a contact shadow and a rim of light.
Usage: python frame_items.py <dir with pngs> <assets/icons> [name ...]"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *

TONE = {'ragged': '6a5236', 'ronin': '6a2c2c', 'tweaker': '56662e', 'hype': '2c6070', 'shadow': '46327c', 'hoplite': '74502c', 'grove': '4c5c30', 'frost': '35607a', 'kolossus': '7a6234', 'intern': '7a4664', 'grill': '74402c',
        'skylander': '44688a', 'eclipse': '54452c', 'katana': '5a3434', 'staff': '4a3a5c', 'wand': '5c4060', 'pipe': '4c5c34', 'bat': '5c4a30', 'boombox': '2c5a6c', 'mic': '2c5a6c', 'tome': '46327c', 'spatula': '6c4026', 'fork': '6c4026'}


def main():
    src, dst = sys.argv[1:3]; names = sys.argv[3:] or [os.path.basename(f)[:-4] for f in glob.glob(src + '/*.png')]
    done = []
    for n in sorted(names):
        im = Image.open('%s/%s.png' % (src, n)).convert('RGBA'); a = np.asarray(im).astype(np.float32) / 255
        if a[..., 3].max() < .1: print('empty', n); continue
        if not n.startswith('cos_hair'):       # trim and centre
            ys, xs = np.where(a[..., 3] > .08); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            s = max(x1 - x0, y1 - y0) * 1.10; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; pm = a.copy(); pm[..., :3] *= pm[..., 3:]
            box = (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2)
        else:
            pm = a.copy(); pm[..., :3] *= pm[..., 3:]; box = (0, 0, im.width, im.height)
        key = n.replace('cos_', '').split('_')[0]; tone = TONE.get(key, '5a5044')
        L = canvas('0d0c0c', tone, 46, 40, 80, sum(map(ord, n)) % 50, .95, .8)
        ch = [np.asarray(Image.fromarray(pm[..., k], 'F').transform((L.pw, L.ph), Image.EXTENT, box, Image.BICUBIC)) for k in range(4)]
        A = np.clip(ch[3], 0, 1); C = np.stack([np.clip(ch[k] / np.maximum(A, 1e-3), 0, 1) for k in range(3)], -1)
        C = C ** 2.2
        lum = C.mean(-1); m = (lum * A).sum() / max(A.sum(), 1)      # every object gets a similar key
        C = np.clip(C * (np.clip(.16 / max(m, .01), .75, 2.6) if not n.startswith('cos_h') else np.clip(.15 / max(m, .01), .4, 1.2)), 0, 2.2)
        L.shade(A, .75, (1.6, 3.2), 3.2); L.shade(A, .5, (0, 0), 1.2)
        e = np.clip(blur(1 - A, .8 * L.ss) * A * 2.2, 0, 1); gy, gx = np.gradient(blur(A, 1.6 * L.ss)); g = np.hypot(gx, gy) + 1e-6
        rim = e * np.clip((gx * -.6 + gy * .8) / g, 0, 1)
        L.over(C, A); L.add += lin('dfe8f6') * (rim * .5)[..., None]
        save(L).save('%s/%s.png' % (dst, n), optimize=True); done.append(n)
    W = 12; sh = Image.new('RGB', (W * 122 + 10, ((len(done) + W - 1) // W) * 122 + 10), (52, 60, 66))
    for i, n in enumerate(done):
        sh.paste(Image.open('%s/%s.png' % (dst, n)).convert('RGB').resize((112, 112), Image.LANCZOS), (10 + i % W * 122, 10 + i // W * 122))
    sh.save('/tmp/items.png'); print(len(done), 'framed')


main()
