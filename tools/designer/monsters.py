import sys, os, importlib, glob; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from ak.mon import *
for f in sorted(glob.glob(os.path.join(HERE, 'ak', 'mon_*.py'))): importlib.import_module('ak.' + os.path.basename(f)[:-3])
for n in (sys.argv[sys.argv.index('--') + 1:] or list(MON)): build_monster(n)
