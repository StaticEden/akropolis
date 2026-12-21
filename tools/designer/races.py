import sys, os; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from ak.races import *
want = sys.argv[sys.argv.index('--') + 1:] or list(RACES)
for r in want:
    reset(); parts = build_race(r); rig = make_rig()
    for k, m in parts.items(): skinned(k, m, rig); print(r, k, m.tris())
    export(f'characters/race_{r}.glb')
