"""Draws every interface icon. Usage: python make_icons.py <out dir> [name or prefix* ...]   (needs pycairo, numpy, scipy, pillow)"""
import fnmatch, importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ALL = {}
for m in ('icons_ui', 'icons_items', 'icons_abilities', 'icons_cos'):
    try:
        ALL.update(importlib.import_module(m).R)
    except ImportError as e:
        print('skip', m, e)

if __name__ == '__main__':
    out = sys.argv[1]; pats = sys.argv[2:] or ['*']
    names = [n for n in sorted(ALL) if any(fnmatch.fnmatch(n, p) for p in pats)]
    os.makedirs(out, exist_ok=True)
    for n in names:
        ALL[n]().save(os.path.join(out, n + '.png'), optimize=True)
    from PIL import Image
    W = 12; sh = Image.new('RGB', (W * 122 + 10, ((len(names) + W - 1) // W) * 122 + 10), (52, 60, 66))
    for i, n in enumerate(names):
        im = Image.open(os.path.join(out, n + '.png')).resize((112, 112), Image.LANCZOS); sh.paste(im, (10 + i % W * 122, 10 + i // W * 122), im)
    sh.save('/tmp/icons.png'); print(len(names), 'icons')
