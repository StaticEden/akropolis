"""run.sh gear.py [set or set_slot ...]"""
import sys, os, importlib, glob; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from ak.gearlib import *
from ak import core
core.SMOOTH = True; core.MORPHN = False
for f in sorted(glob.glob(os.path.join(HERE, 'ak', 'set_*.py'))): importlib.import_module('ak.' + os.path.basename(f)[:-3])
want = sys.argv[sys.argv.index('--') + 1:] or list(SETS)
for st, d in SETS.items():
    for slot in d:
        if st in want or f'{st}_{slot}' in want:
            reset(); gear_mats(st); m = build_piece(st, slot); rig = make_rig(); skinned(f'{st}_{slot}', m, rig); export(f'gear/{st}_{slot}.glb')
