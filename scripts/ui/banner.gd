class_name Banner
extends Control
## Large centred announcements, queued: zone names, level ups, class change.

var _q: Array = []
var _cur := {}
var _t := 0.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)


func push(kind: String, title: String, sub: String, col: Color, hold := 2.6) -> void:
	if kind == "zone": # only the newest zone matters
		_q = _q.filter(func(b: Dictionary) -> bool: return b.kind != "zone")
		if _cur.get("kind", "") == "zone":
			_cur = {}
	_q.append({"kind": kind, "title": title, "sub": sub, "col": col, "hold": hold})


func _process(dt: float) -> void:
	if _cur.is_empty():
		if _q.is_empty():
			return
		_cur = _q.pop_front()
		_t = 0.0
	_t += dt
	if _t > float(_cur.hold) + 0.5:
		_cur = {}
	queue_redraw()


func _draw() -> void:
	if _cur.is_empty():
		return
	var hold: float = _cur.hold
	var a := clampf(_t / 0.22, 0, 1) * clampf((hold + 0.5 - _t) / 0.5, 0, 1)
	var ease_in := 1.0 - pow(1.0 - clampf(_t / 0.25, 0, 1), 3)
	var big: bool = _cur.kind != "zone"
	var c := Vector2(size.x * 0.5, size.y * (0.29 if big else 0.25))
	var f := UIStyle.font(700, true)
	var fs := 64 if big else 56
	var col: Color = _cur.col
	var tw := f.get_string_size(_cur.title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	while tw > size.x * 0.8 and fs > 28:
		fs -= 4
		tw = f.get_string_size(_cur.title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var half := maxf(tw * 0.5 + 60.0, 330.0) * ease_in
	# soft lacquer band that fades to the sides
	var hh := 78.0
	for s: float in [-1.0, 1.0]:
		var x1 := c.x + s * (half + 220.0)
		draw_polygon(PackedVector2Array([Vector2(c.x, c.y - hh), Vector2(x1, c.y - hh), Vector2(x1, c.y + hh), Vector2(c.x, c.y + hh)]),
			PackedColorArray([Color(UIStyle.INK, 0.62 * a), Color(UIStyle.INK, 0), Color(UIStyle.INK, 0), Color(UIStyle.INK, 0.62 * a)]))
	for y: float in [-hh, hh]:
		draw_polyline_colors(PackedVector2Array([Vector2(c.x - half - 120, c.y + y), Vector2(c.x - half * 0.4, c.y + y), Vector2(c.x + half * 0.4, c.y + y), Vector2(c.x + half + 120, c.y + y)]),
			PackedColorArray([Color(col, 0), Color(col, a), Color(col, a), Color(col, 0)]), 2.0, true)
		var d := Vector2(c.x, c.y + y)
		draw_colored_polygon(PackedVector2Array([d + Vector2(0, -8), d + Vector2(8, 0), d + Vector2(0, 8), d + Vector2(-8, 0)]), Color(col, a))
	var has_sub: bool = _cur.sub != ""
	var by := c.y + (6 if has_sub else 20)
	var p := Vector2(c.x - tw * 0.5, by)
	draw_string_outline(f, p, _cur.title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 10, Color(UIStyle.INK, 0.8 * a))
	draw_string(f, p, _cur.title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(UIStyle.IVORY, a))
	if has_sub:
		var g := UIStyle.font(700)
		var sw := g.get_string_size(_cur.sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
		var sp := Vector2(c.x - sw * 0.5, c.y + 48)
		draw_string_outline(g, sp, _cur.sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 8, Color(UIStyle.INK, 0.8 * a))
		draw_string(g, sp, _cur.sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color(col.lightened(0.25), a))
