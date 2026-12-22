class_name Gauge
extends Control
## Bar with an eased fill, a trailing "just lost" segment and optional text.

var value := 0.0
var maximum := 1.0
var color := UIStyle.HP
var low_color := Color.TRANSPARENT ## used (and pulsed) under 25 %
var ghost_color := Color("fff3da")
var left_text := ""
var right_text := ""
var font_size := 18
var segments := 0
var slant := 12.0

var _shown := -1.0
var _ghost := 0.0
var _ghost_wait := 0.0
var _t := 0.0
var _sig := ""


func _init(h := 22.0, col := UIStyle.HP) -> void:
	custom_minimum_size = Vector2(60, h)
	color = col
	mouse_filter = MOUSE_FILTER_IGNORE


func set_values(v: float, m: float) -> void:
	maximum = maxf(m, 0.0001)
	value = clampf(v, 0.0, maximum)


func snap() -> void:
	_shown = value / maximum
	_ghost = _shown
	queue_redraw()


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	var f := value / maximum
	if _shown < 0.0:
		_shown = f
		_ghost = f
	if f < _shown - 0.002:
		_ghost_wait = 0.35
	_shown = lerpf(_shown, f, 1.0 - exp(-dt * 18.0))
	if absf(_shown - f) < 0.0006:
		_shown = f
	_ghost_wait -= dt
	if _ghost_wait <= 0.0:
		_ghost = move_toward(_ghost, _shown, dt * 0.9)
	_ghost = maxf(_ghost, _shown)
	var low := low_color.a > 0.0 and f < 0.25 and f > 0.0
	if low:
		_t += dt
	var sig := "%.4f|%.4f|%s|%s|%s|%s" % [_shown, _ghost, left_text, right_text, color, snappedf(_t, 0.05) if low else 0.0]
	if sig != _sig:
		_sig = sig
		queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		queue_redraw()


func _quad(x0: float, x1: float, inset := 0.0) -> PackedVector2Array:
	var h := size.y
	var s := minf(slant, h * 0.5)
	var k := s / h
	var y0 := inset
	var y1 := h - inset
	return PackedVector2Array([Vector2(x0 + k * (h - y0), y0), Vector2(x1 + k * (h - y0), y0), Vector2(x1 + k * (h - y1), y1), Vector2(x0 + k * (h - y1), y1)])


func _draw() -> void:
	var w := size.x - minf(slant, size.y * 0.5)
	var h := size.y
	var o := _quad(0, w)
	draw_polyline(LacquerBox.closed(o), UIStyle.INK, 6.0, true)
	draw_colored_polygon(o, Color("1d1640"))
	var i := 2.0
	var full := w - i * 2.0
	if _ghost > _shown + 0.003:
		draw_colored_polygon(_quad(i, i + full * _ghost, i), ghost_color)
	if _shown > 0.002:
		var c := color
		if low_color.a > 0.0 and value / maximum < 0.25:
			c = low_color.lerp(Color("ffd0a8"), 0.25 + 0.25 * sin(_t * 9.0))
		var q := _quad(i, i + full * _shown, i)
		draw_colored_polygon(q, c)
		if h > 8.0: # hard cel bands: light on top, coloured shadow below
			var low := LacquerBox.below(q, h * 0.62)
			if low.size() > 2:
				draw_colored_polygon(low, Color.from_hsv(fposmod(c.h + (0.03 if c.h > 0.3 else -0.03), 1.0), minf(1.0, c.s * 1.08), c.v * 0.78))
			var y := h * 0.26
			var k := minf(slant, h * 0.5) / h
			if full * _shown > 16.0:
				draw_line(Vector2(i + 5 + k * (h - y), y), Vector2(i + full * _shown - 5 + k * (h - y), y), Color(1, 1, 1, 0.55), maxf(2.0, h * 0.12), true)
	if segments > 1:
		for s in range(1, segments):
			var x := i + full * s / segments
			var k2 := minf(slant, h * 0.5)
			draw_line(Vector2(x + k2, 0), Vector2(x, h), Color(UIStyle.INK, 0.7), 2.0)
	draw_polyline(LacquerBox.closed(o), UIStyle.PAPER, 2.0, true)
	var f := UIStyle.font(800)
	var base := h * 0.5 + font_size * 0.36
	var rw := 0.0
	if right_text != "":
		rw = f.get_string_size(right_text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x + 12.0
		_txt(f, Vector2(size.x - rw - 2.0, base), right_text, -1)
	if left_text != "":
		_txt(f, Vector2(16, base), left_text, size.x - rw - 30.0)


func _txt(f: Font, p: Vector2, s: String, max_w: float) -> void:
	if max_w > 0.0 and f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > max_w:
		while s.length() > 1 and f.get_string_size(s + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > max_w:
			s = s.left(-1)
		s = s.strip_edges() + "…"
	draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 7, UIStyle.INK)
	draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, UIStyle.IVORY)
