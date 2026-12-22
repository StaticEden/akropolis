"""Printed-page textures for the interface: halftone corner, soft dot, brush slash. Usage: python make_textures.py <out dir>"""
import cairo, math, random, sys
out = sys.argv[1]


def surf(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


# halftone: 45 degree dot screen that swells towards the bottom right corner
s, c = surf(512, 512)
c.set_source_rgb(1, 1, 1)
p = 17
for j in range(-2, 34):
    for i in range(-2, 34):
        x = i * p + (p / 2 if j % 2 else 0); y = j * p
        k = max(0.0, (x / 512 + y / 512) / 2 * 1.75 - 0.75)
        r = p * 0.66 * k
        if r > 0.5:
            c.arc(x, y, r, 0, math.tau); c.fill()
s.write_to_png(out + '/halftone.png')

# even dot screen, tileable
s, c = surf(64, 64)
c.set_source_rgb(1, 1, 1)
for j in range(5):
    for i in range(5):
        c.arc(i * 16 + (8 if j % 2 else 0), j * 16, 3.6, 0, math.tau); c.fill()
s.write_to_png(out + '/dots.png')

# dry brush slash, horizontal
s, c = surf(1024, 256)
rnd = random.Random(4)
for i in range(90):
    y = 128 + (i - 45) * 2.1 + rnd.uniform(-2, 2)
    e = abs(i - 45) / 45
    x0 = 10 + e ** 2 * 190 + rnd.uniform(0, 60); x1 = 1015 - e ** 2 * 260 - rnd.uniform(0, 170) * (0.3 + e)
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.05, 1, 1, 1, 1); g.add_color_stop_rgba(0.75, 1, 1, 1, 1); g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    c.set_source(g); c.set_line_width(rnd.uniform(2.0, 4.6))
    c.move_to(x0, y + 5); c.curve_to(340, y - 7, 700, y - 5, x1, y + 6); c.stroke()
s.write_to_png(out + '/brush.png')
