"""Draws every UI icon. Usage: python make_icons.py <out dir> [name ...]   (needs pycairo + pillow)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iconkit import Icon
import icons_abilities, icons_items, icons_new, icons_cos

ALL = {**icons_abilities.R, **icons_items.R, **icons_new.R, **icons_cos.R}


def main():
    out = sys.argv[1]
    names = sys.argv[2:] or sorted(ALL)
    os.makedirs(out, exist_ok=True)
    for n in names:
        back, fn = ALL[n]
        i = Icon(back, 'icon' if back else None)
        fn(i)
        i.save(os.path.join(out, n + '.png'))
    print(len(names), 'icons')


main()
