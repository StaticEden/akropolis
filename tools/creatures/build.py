"""blender -b --python-exit-code 1 --python tools/creatures/build.py -- <name|folder> ..."""
import sys, os, glob, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
for f in sorted(glob.glob(os.path.join(kit.HERE, 'c_*.py'))): importlib.import_module(os.path.basename(f)[:-3])
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not a: print('\n'.join(kit.REG))
kit.build(a)
