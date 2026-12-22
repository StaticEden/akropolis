"""SETS[set][slot] = function(ctx) -> Piece, META[set] = dict(dye=[primary, secondary], keep=hair stays visible under the head piece)"""
import importlib, os
SETS, META = {}, {}
def wear(st, sl):
    def d(fn): SETS.setdefault(st, {})[sl] = fn; return fn
    return d
def meta(st, *dye, keep=False, **k): META[st] = dict(dye=list(dye), keep=keep, **k)
for f in sorted(os.listdir(os.path.dirname(__file__))):
    if f.endswith('.py') and f[0] != '_': importlib.import_module('.' + f[:-3], __name__)
