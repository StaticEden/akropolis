"""run.sh hair.py [1..12 ...] : characters/hair_XX.glb"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from ak.hairstyles import *
from ak import core
core.SMOOTH = True; core.MORPHN = False
for i in [int(x) for x in sys.argv[sys.argv.index('--') + 1:]] or range(1, 13):
    reset(); parts = build_hair(i); rig = make_rig()
    for k, m in parts.items(): to_obj(k, m, rig, m.V.copy()); print(i, k, m.tris())
    export(f'characters/hair_{i:02d}.glb')
