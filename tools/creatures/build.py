"""blender -b --python-exit-code 1 --python tools/creatures/build.py -- <name|folder> ...   (v3 creatures in b_*.py, cosmetics in c_cosmetics.py)"""
import sys, os, glob, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, k3
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for f in sorted(glob.glob(os.path.join(kit.HERE, 'b_*.py'))): importlib.import_module(os.path.basename(f)[:-3])
if any(n not in k3.REG3 and n.split('/')[-1] not in [p.split('/')[-1] for p in k3.REG3] and n not in ('monsters', 'pets', 'mounts') for n in a): import c_cosmetics; kit.build(a)
if not a: print('\n'.join(k3.REG3))
k3.build(a)
