"""cd tools && python3 -m gear3.build [set | set_slot ...] [m|f] [-j N] : builds the wardrobe. Nothing given = everything."""
import sys, time, traceback, multiprocessing as mp
def one(job):
    s, sl, x = job; from . import sets; from .core import ctx; t = time.time()
    try: import numpy as np; np.random.seed(7); P = sets.SETS[s][sl](ctx(x)); n = P.finish(f'{s}_{sl}', budget=dict(body=15000, legs=7000, hands=6000, feet=5500, head=6000)[sl]); return f'{s}_{sl}_{x}: {n} tris (from {P.raw}), {time.time() - t:.1f} s', True
    except Exception: return f'{s}_{sl}_{x} FAILED\n' + traceback.format_exc(limit=-4), False
def main(a):
    from . import sets; j = 1
    if '-j' in a: i = a.index('-j'); j = int(a[i + 1]); del a[i:i + 2]
    sx = [x for x in a if x in ('m', 'f')] or ['m', 'f']; a = [x for x in a if x not in ('m', 'f')]; J = [(s, sl, x) for s in sets.SETS for sl in sets.SETS[s] for x in sx if not a or s in a or f'{s}_{sl}' in a]; ok = True
    it = map(one, J) if j < 2 else mp.Pool(j).imap(one, J)
    for r, k in it: print(r, flush=True); ok &= k
    return 0 if ok else 1
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
