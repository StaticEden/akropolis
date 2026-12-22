@tool
class_name LacquerBox
extends StyleBox
## The one panel shape of the interface: a slanted, ink-outlined plate with hard two-tone colour, like a cut-out in a manga page.
## Drawn, not textured, so it stays crisp at any scale.

static var _halftone: Texture2D

var top := Color("2a2259", 0.95)
var bottom := Color("1a1538", 0.97)
var line := Color("e0a03c")
var line_width := 2.0
var cut := 10.0 ## chamfer
var diagonal := false ## cut only top-right and bottom-left (dynamic) instead of all four corners
var skew := 0.0 ## px the top edge leans to the right of the bottom edge
var cel := 0.0 ## 0 = smooth gradient, 0..1 = hard split between top and bottom colour at that height
var ink := 0.0 ## dark outline outside the coloured line
var inner := false
var shadow := 0.0 ## hard offset shadow, printed-page style
var grow := 0.0
var accent := Color.TRANSPARENT ## bar along the left edge
var accent_w := 6.0
var fade := 0.0 ## 0..1: fraction of the right side that fades out (strips over the 3D picture)
var dots := Color.TRANSPARENT ## halftone in the bottom right corner


func set_margins(h: float, v: float) -> void:
	content_margin_left = h
	content_margin_right = h
	content_margin_top = v
	content_margin_bottom = v


static func outline(r: Rect2, c: float) -> PackedVector2Array:
	c = minf(c, minf(r.size.x, r.size.y) * 0.5)
	var e := r.end
	return PackedVector2Array([
		Vector2(r.position.x + c, r.position.y), Vector2(e.x - c, r.position.y),
		Vector2(e.x, r.position.y + c), Vector2(e.x, e.y - c),
		Vector2(e.x - c, e.y), Vector2(r.position.x + c, e.y),
		Vector2(r.position.x, e.y - c), Vector2(r.position.x, r.position.y + c)])


## Parallelogram inside `r`: the top edge leans right by `s` (negative leans left).
static func slab(r: Rect2, s: float) -> PackedVector2Array:
	var a := maxf(s, 0.0)
	var b := maxf(-s, 0.0)
	var e := r.end
	return PackedVector2Array([Vector2(r.position.x + a, r.position.y), Vector2(e.x - b, r.position.y), Vector2(e.x - a, e.y), Vector2(r.position.x + b, e.y)])


static func closed(p: PackedVector2Array) -> PackedVector2Array:
	var q := p.duplicate()
	q.append(q[0])
	return q


func shape(r: Rect2) -> PackedVector2Array:
	if skew != 0.0:
		return slab(r, skew)
	if diagonal:
		var c := minf(cut, minf(r.size.x, r.size.y) * 0.5)
		var e := r.end
		return PackedVector2Array([r.position, Vector2(e.x - c, r.position.y), Vector2(e.x, r.position.y + c), e, Vector2(r.position.x + c, e.y), Vector2(r.position.x, e.y - c)])
	return outline(r, cut)


## Part of a shape below height y.
static func below(pts: PackedVector2Array, y: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in pts.size():
		var a := pts[i]
		var b := pts[(i + 1) % pts.size()]
		if a.y >= y:
			out.append(a)
		if (a.y < y) != (b.y < y):
			out.append(a.lerp(b, (y - a.y) / (b.y - a.y)))
	return out


func _draw(ci: RID, rect: Rect2) -> void:
	var r := rect.grow(grow)
	if r.size.x < 2.0 or r.size.y < 2.0:
		return
	var pts := shape(r)
	if shadow > 0.0:
		var sh := PackedVector2Array()
		for p in pts:
			sh.append(p + Vector2(shadow, shadow))
		RenderingServer.canvas_item_add_polygon(ci, sh, PackedColorArray([Color(0.04, 0.02, 0.12, 0.45)]))
	if ink > 0.0:
		RenderingServer.canvas_item_add_polyline(ci, closed(pts), PackedColorArray([Color("0d0820", maxf(top.a, 0.8))]), line_width + ink * 2.0, true)
	if top.a > 0.0 or bottom.a > 0.0:
		if fade > 0.0:
			var x := r.end.x - r.size.x * fade
			RenderingServer.canvas_item_add_polygon(ci, PackedVector2Array([pts[0], Vector2(x, r.position.y), Vector2(x, r.end.y), Vector2(r.position.x, r.end.y)]), PackedColorArray([top, top, bottom, bottom]))
			RenderingServer.canvas_item_add_polygon(ci, PackedVector2Array([Vector2(x, r.position.y), Vector2(r.end.x, r.position.y), r.end, Vector2(x, r.end.y)]), PackedColorArray([top, Color(top, 0), Color(bottom, 0), bottom]))
		elif cel > 0.0:
			RenderingServer.canvas_item_add_polygon(ci, pts, PackedColorArray([top]))
			var low := below(pts, r.position.y + r.size.y * cel)
			if low.size() > 2:
				RenderingServer.canvas_item_add_polygon(ci, low, PackedColorArray([bottom]))
		else:
			var cols := PackedColorArray()
			for p in pts:
				cols.append(top.lerp(bottom, clampf((p.y - r.position.y) / r.size.y, 0.0, 1.0)))
			RenderingServer.canvas_item_add_polygon(ci, pts, cols)
	if dots.a > 0.0:
		if _halftone == null:
			_halftone = load("res://assets/ui/halftone.png")
		var s := minf(r.size.x, r.size.y) * 0.9
		if _halftone:
			RenderingServer.canvas_item_add_texture_rect(ci, Rect2(r.end - Vector2(s, s) - Vector2(line_width, line_width), Vector2(s, s)), _halftone.get_rid(), false, dots)
	if accent.a > 0.0:
		var w := accent_w
		if skew != 0.0:
			RenderingServer.canvas_item_add_polygon(ci, PackedVector2Array([pts[0], pts[0] + Vector2(w, 0), pts[3] + Vector2(w, 0), pts[3]]), PackedColorArray([accent]))
		else:
			var o := 0.0 if diagonal else cut
			RenderingServer.canvas_item_add_rect(ci, Rect2(r.position + Vector2(0, o), Vector2(w, r.size.y - (cut if diagonal else cut * 2.0))), accent)
	if line.a > 0.0 and line_width > 0.0:
		RenderingServer.canvas_item_add_polyline(ci, closed(pts), PackedColorArray([line]), line_width, true)
	if inner:
		RenderingServer.canvas_item_add_polyline(ci, closed(shape(r.grow(-7.0))), PackedColorArray([Color(line, line.a * 0.25)]), 1.0, true)
