class_name CastBar
extends Control
## Reads a unit's `casting` dictionary every frame. Flashes on success, reddens when interrupted.

var unit: Object
var compact := false
var color := UIStyle.CAST

var _name := ""
var _f := 0.0
var _total := 0.0
var _end := 0.0
var _ok := true
var _was := false


func _init(w := 420.0, h := 24.0) -> void:
	custom_minimum_size = Vector2(w, h)
	mouse_filter = MOUSE_FILTER_IGNORE


func finish(ok: bool) -> void:
	_ok = ok


func is_showing() -> bool:
	return _was or _end > 0.0


func _process(dt: float) -> void:
	var c := {}
	if is_instance_valid(unit):
		var v: Variant = unit.get("casting")
		if v is Dictionary:
			c = v
	if not c.is_empty() and float(c.get("total", 0.0)) > 0.0:
		if not _was:
			_ok = true
		_was = true
		_name = String(c.get("name", ""))
		_total = float(c.total)
		_f = clampf(float(c.get("t", 0.0)) / _total, 0.0, 1.0)
		_end = 0.4
		queue_redraw()
	elif _was:
		_was = false
		if _f < 0.9:
			_ok = false
		queue_redraw()
	elif _end > 0.0:
		_end -= dt
		queue_redraw()


func reset() -> void:
	_was = false
	_end = 0.0
	queue_redraw()


func _draw() -> void:
	if not is_showing():
		return
	var a := 1.0 if _was else clampf(_end / 0.4, 0.0, 1.0)
	var fs := 18 if compact else 20
	var bar_h := 10.0 if compact else 12.0
	var r := Rect2(0, size.y - bar_h, size.x, bar_h)
	draw_rect(r, Color(UIStyle.INK, 0.9 * a))
	var col := color
	var fill := _f
	if not _was:
		col = Color("fff0cf") if _ok else UIStyle.FOE
		fill = 1.0 if _ok else _f
	draw_rect(Rect2(r.position + Vector2(2, 2), Vector2((r.size.x - 4) * fill, bar_h - 4)), Color(col, a))
	if _was:
		var x := 2.0 + (r.size.x - 4) * fill
		draw_rect(Rect2(x - 2, r.position.y - 2, 3, bar_h + 4), Color(1, 0.97, 0.85, a))
	draw_rect(r, Color(UIStyle.BRONZE, a), false, 1.5)
	var f := UIStyle.font(700)
	var base := r.position.y - 6.0
	var right := "%.1f" % maxf(0.0, _total * (1.0 - _f)) if _was else ("" if _ok else "Interrupted")
	var rw := f.get_string_size(right, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var max_w := size.x - rw - 10.0
	draw_string_outline(f, Vector2(1, base), _name, HORIZONTAL_ALIGNMENT_LEFT, max_w, fs, 6, Color(UIStyle.INK, 0.85 * a))
	draw_string(f, Vector2(1, base), _name, HORIZONTAL_ALIGNMENT_LEFT, max_w, fs, Color(UIStyle.IVORY, a))
	draw_string_outline(f, Vector2(size.x - rw, base), right, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 6, Color(UIStyle.INK, 0.85 * a))
	draw_string(f, Vector2(size.x - rw, base), right, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(UIStyle.IVORY if _was else UIStyle.BAD, a))
