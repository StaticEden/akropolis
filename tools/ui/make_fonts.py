"""Convert @fontsource woff2 files to ttf. Lining tabular figures become the default digits, so numbers line up
even with a text server that has no OpenType feature support.
Usage: python make_fonts.py <dir with unpacked @fontsource packages> <out dir>   (needs fonttools + brotli)"""
import glob, sys
from fontTools.ttLib import TTFont

JOBS = (('cinzel', 'Cinzel', (500, 700)), ('alegreya-sans', 'AlegreyaSans', (400, 500, 700, 800)))


def subst(font, tag):
    out = {}
    gs = font['GSUB'].table
    for fr in gs.FeatureList.FeatureRecord:
        if fr.FeatureTag == tag:
            for li in fr.Feature.LookupListIndex:
                for st in gs.LookupList.Lookup[li].SubTable:
                    st = getattr(st, 'ExtSubTable', st)
                    out.update(getattr(st, 'mapping', {}))
    return out


for pkg, name, weights in JOBS:
    for w in weights:
        for part in ('', '-ext'):
            src = glob.glob('%s/**/%s-latin%s-%d-normal.woff2' % (sys.argv[1], pkg, part, w), recursive=True)
            if not src:
                continue
            f = TTFont(src[0])
            f.flavor = None
            if name == 'AlegreyaSans' and not part:
                lnum, tnum = subst(f, 'lnum'), subst(f, 'tnum')
                for t in f['cmap'].tables:
                    for ch in range(0x30, 0x3A):
                        g = t.cmap.get(ch)
                        if g:
                            g = lnum.get(g, g)
                            t.cmap[ch] = tnum.get(g, g)
                print(w, [f.getBestCmap()[c] for c in range(0x30, 0x33)])
            f.save('%s/%s-%d%s.ttf' % (sys.argv[2], name, w, part))
