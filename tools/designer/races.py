import sys, os; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from ak.races import *
from ak import core
core.SMOOTH = True; core.MORPHN = False
want = sys.argv[sys.argv.index('--') + 1:] or list(RACES)
for r in want:
    reset(); parts = build_race(r); rig = make_rig()
    for k, m in parts.items():
        if k == 'Face': to_obj(k, m, rig, m.V.copy())
        elif k == 'Ears': to_obj(k, m, rig, m.V.copy(), keys={x: ear_pose(m.V, x) for x in ('droop', 'perk')})
        else: skinned(k, m, rig)
        print(r, k, m.tris())
    export(f'characters/race_{r}.glb')
