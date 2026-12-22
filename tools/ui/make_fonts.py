"""Convert @fontsource woff2 files (SIL Open Font License) to ttf and tighten their line height for UI use.
Usage: python make_fonts.py <dir with unpacked @fontsource packages> <out dir>   (needs fonttools + brotli)
Commissioner is the humanist text face, Marcellus SC the roman face for headings and big numerals. Subsets become Godot fallback fonts."""
import glob, shutil, sys
from fontTools.ttLib import TTFont

JOBS = (('commissioner', 'Commissioner', (400, 500, 600, 700), ('latin', 'latin-ext', 'greek', 'cyrillic'), 0.96, 0.25),
        ('marcellus-sc', 'MarcellusSC', (400,), ('latin', 'latin-ext'), 0.94, 0.25))

for pkg, name, weights, parts, asc, desc in JOBS:
    for w in weights:
        for part in parts:
            src = glob.glob('%s/%s/**/%s-%s-%d-normal.woff2' % (sys.argv[1], pkg, pkg, part, w), recursive=True)
            if not src:
                print('missing', pkg, part, w); continue
            f = TTFont(src[0]); f.flavor = None
            u = f['head'].unitsPerEm
            f['hhea'].ascent = f['OS/2'].sTypoAscender = f['OS/2'].usWinAscent = int(u * asc)
            f['hhea'].descent = f['OS/2'].sTypoDescender = -int(u * desc)
            f['OS/2'].usWinDescent = int(u * desc)
            f['hhea'].lineGap = f['OS/2'].sTypoLineGap = 0
            f.save('%s/%s-%d%s.ttf' % (sys.argv[2], name, w, '' if part == 'latin' else '-' + part))
            if part == 'latin' and 'GSUB' in f:
                print(name, w, sorted({r.FeatureTag for r in f['GSUB'].table.FeatureList.FeatureRecord}))
    lic = glob.glob('%s/%s/**/LICENSE' % (sys.argv[1], pkg), recursive=True)
    if lic:
        shutil.copy(lic[0], '%s/OFL-%s.txt' % (sys.argv[2], name))
