"""Contact sheet for reviewing icons: python sheet.py <icon dir> <out.png> [px]"""
import glob, os, sys
from PIL import Image, ImageDraw
fs = sorted(glob.glob(sys.argv[1] + '/*.png')); px = int(sys.argv[3]) if len(sys.argv) > 3 else 84
W = 12; H = (len(fs) + W - 1) // W
im = Image.new('RGB', (W * (px + 14), H * (px + 26)), (30, 27, 40)); d = ImageDraw.Draw(im)
for k, f in enumerate(fs):
    a = Image.open(f).convert('RGBA').resize((px, px), Image.LANCZOS); x, y = k % W * (px + 14) + 7, k // W * (px + 26) + 6
    im.paste(a, (x, y), a); d.text((x, y + px + 2), os.path.basename(f)[:-4][:15], fill=(230, 220, 200))
im.save(sys.argv[2])
