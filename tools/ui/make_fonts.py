"""Convert @fontsource woff2 files (SIL Open Font License) to ttf and tighten their line height for UI use.
Usage: python make_fonts.py <dir with unpacked @fontsource packages> <out dir>   (needs fonttools + brotli)
Kanit italic is the loud display face, M PLUS Rounded 1c the text face. Subsets become Godot fallback fonts."""
import glob, os, shutil, sys
from fontTools.ttLib import TTFont

JOBS = (('kanit', 'Kanit', (700, 800), 'italic', ('latin', 'latin-ext'), 0.98, 0.26),
        ('m-plus-rounded-1c', 'MPlus', (400, 500, 700, 800), 'normal', ('latin', 'latin-ext', 'greek', 'cyrillic'), 0.94, 0.26))

for pkg, name, weights, style, parts, asc, desc in JOBS:
    for w in weights:
        for part in parts:
            src = glob.glob('%s/**/%s-%s-%d-%s.woff2' % (sys.argv[1], pkg, part, w, style), recursive=True)
            if not src:
                print('missing', pkg, part, w); continue
            f = TTFont(src[0]); f.flavor = None
            u = f['head'].unitsPerEm
            f['hhea'].ascent = f['OS/2'].sTypoAscender = f['OS/2'].usWinAscent = int(u * asc)
            f['hhea'].descent = f['OS/2'].sTypoDescender = -int(u * desc)
            f['OS/2'].usWinDescent = int(u * desc)
            f['hhea'].lineGap = f['OS/2'].sTypoLineGap = 0
            cm = f.getBestCmap(); hm = f['hmtx']
            if part == 'latin':
                print(name, w, 'digit widths', {hm[cm[c]][0] for c in range(48, 58)})
            f.save('%s/%s-%d%s.ttf' % (sys.argv[2], name, w, '' if part == 'latin' else '-' + part))
    lic = glob.glob('%s/**/*%s*/package/LICENSE' % (sys.argv[1], pkg), recursive=True)
    if lic:
        shutil.copy(lic[0], '%s/OFL-%s.txt' % (sys.argv[2], name))
