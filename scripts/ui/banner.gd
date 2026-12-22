class_name Banner
extends Control
## Announcements during play. Area names slide in at the left edge and leave the middle of the picture free.
## Level-ups and class changes get one short slash across the upper third.

var _q: Array = []
var _cur := {}
var _t := 0.0
var _area := {}
var _at := 0.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)


func push(kind: String, title: String, sub: String, col: Color, hold := 2.0) -> void:
	if kind == "zone":
		_area = {"title": title, "sub": sub, "col": col}
		_at = 0.0
		return
	_q.append({"kind": kind, "title": title, "sub": sub, "col": col, "hold": hold})


func clear() -> void:
	_q.clear()
	_cur = {}
	_area = {}
	queue_redraw()


func _process(dt: float) -> void:
	if not _area.is_empty():
		_at += dt
		if _at > 3.2:
			_area = {}
	if _cur.is_empty() and not _q.is_empty():
		_cur = _q.pop_front()
		_t = 0.0
	elif not _cur.is_empty():
		_t += dt
		if _t > float(_cur.hold) + 0.35:
			_cur = {}
	queue_redraw()


static func _out(x: float) -> float:
	return 1.0 - pow(1.0 - clampf(x, 0.0, 1.0), 4.0)


func _draw() -> void:
	if not _area.is_empty():
		_draw_area()
	if not _cur.is_empty():
		_draw_slash()


func _draw_area() -> void:
	var f := UIStyle.font(800, true)
	var fs := 46
	var title: String = _area.title
	while fs > 26 and f.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > 560.0:
		fs -= 2
	var tw := f.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var g := UIStyle.font(700)
	var sw := g.get_string_size(_area.sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
	var w := maxf(tw, sw) + 120.0
	var leave := pow(clampf((_at - 2.85) / 0.35, 0.0, 1.0), 2.0)
	var y := 176.0
	var x1 := -w - 60 + (w + 60) * _out(_at / 0.32) - leave * (w + 80)
	var x2 := -w - 60 + (w + 60) * _out((_at - 0.07) / 0.34) - leave * (w + 80)
	var col: Color = _area.col
	draw_colored_polygon(LacquerBox.slab(Rect2(x1 - 60, y + 14, w + 66, 82), 30), col)
	var p := LacquerBox.slab(Rect2(x2 - 60, y, w + 50, 84), 30)
	draw_colored_polygon(p, Color(UIStyle.LACQUER, 0.96))
	draw_polyline(PackedVector2Array([p[1], p[2]]), UIStyle.PAPER, 4.0, true)
	draw_string(f, Vector2(x2 + 34, y + (50 if _area.sub != "" else 60)), title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UIStyle.PAPER)
	draw_string(g, Vector2(x2 + 30, y + 74), _area.sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, col.lightened(0.25))


func _draw_slash() -> void:
	var hold: float = _cur.hold
	var a := clampf((hold + 0.35 - _t) / 0.3, 0.0, 1.0)
	var k := _out(_t / 0.26)
	var c := Vector2(size.x * 0.5, size.y * 0.235)
	var f := UIStyle.font(800, true)
	var fs := 68
	var col: Color = _cur.col
	var title: String = _cur.title
	while fs > 30 and f.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > size.x * 0.62:
		fs -= 3
	var tw := f.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var g := UIStyle.font(700)
	var sub: String = _cur.sub
	var ss := 23
	while ss > 16 and g.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, ss).x > size.x * 0.6:
		ss -= 1
	var sw := g.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, ss).x
	var half := (maxf(tw, sw) * 0.5 + 110.0) * k
	var hh := 58.0
	var close := 1.0 - (1.0 - a) * 0.9
	# coloured slab, ink slab on top, both leaning like a sword stroke
	draw_colored_polygon(_lean(c + Vector2(12, 10), half + 26, hh * close), Color(col, a))
	draw_colored_polygon(_lean(c, half, hh * close), Color(UIStyle.LACQUER, 0.95 * a))
	for i in 7: # sparks thrown off both ends
		var s := 1.0 if i % 2 == 0 else -1.0
		var u := clampf(_t * 1.6 - i * 0.05, 0.0, 1.0)
		var q := c + Vector2(s * (half + 30 + u * (70 + i * 16)), -44 + i * 15 - u * 20)
		HudParts.star(self, q, 16.0 * (1.0 - u) + 3.0, Color(col.lightened(0.5), a * (1.0 - u)), u * 2.0)
	var pop := 1.0 + 0.5 * pow(1.0 - clampf(_t / 0.2, 0.0, 1.0), 2.0)
	draw_set_transform(c, 0.0, Vector2(pop, pop))
	var by := 10.0 if sub != "" else 24.0
	draw_string_outline(f, Vector2(-tw * 0.5 + 4, by + 4), title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, Color(col, a))
	draw_string(f, Vector2(-tw * 0.5 + 4, by + 4), title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(col, a))
	draw_string(f, Vector2(-tw * 0.5, by), title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(UIStyle.PAPER, a))
	draw_set_transform(Vector2.ZERO)
	if sub != "":
		draw_string(g, Vector2(c.x - sw * 0.5, c.y + 42), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, ss, Color(col.lightened(0.55), a * clampf((_t - 0.12) / 0.15, 0.0, 1.0)))


static func _lean(c: Vector2, half: float, hh: float) -> PackedVector2Array:
	return PackedVector2Array([c + Vector2(-half + 24, -hh), c + Vector2(half + 24, -hh), c + Vector2(half - 24, hh), c + Vector2(-half - 24, hh)])
