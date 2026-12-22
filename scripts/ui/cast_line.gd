class_name CastLine
extends Control
## Cast bar without a box: name left, seconds right, one thin line of light. Follows a unit's `casting`.

var unit: Object
var small := false
var col := Ui.CAST

var _name := ""
var _f := 0.0
var _total := 0.0
var _end := 0.0
var _ok := true
var _was := false
var _dec := -1


func _init(w := 300.0, tiny := false) -> void:
	small = tiny
	custom_minimum_size = Vector2(w, 26 if tiny else 34)
	mouse_filter = MOUSE_FILTER_IGNORE


func finish(ok: bool) -> void:
	_ok = ok


func showing() -> bool:
	return _was or _end > 0.0


func reset() -> void:
	_was = false
	_end = 0.0
	queue_redraw()


func _process(dt: float) -> void:
	var c := {}
	if is_instance_valid(unit) and unit.get("casting") is Dictionary:
		c = unit.casting
	if not c.is_empty() and float(c.get("total", 0.0)) > 0.0:
		if not _was:
			_ok = true
		_was = true
		_name = String(c.get("name", ""))
		_total = float(c.total)
		_f = clampf(float(c.get("t", 0.0)) / _total, 0.0, 1.0)
		_end = 0.45
		queue_redraw()
	elif _was:
		_was = false
		if _f < 0.9:
			_ok = false
		queue_redraw()
	elif _end > 0.0:
		_end -= dt
		queue_redraw()


func _draw() -> void:
	if not showing():
		return
	var a := 1.0 if _was else clampf(_end / 0.45, 0.0, 1.0)
	var fs := 14 if small else 16
	var h := 4.0 if small else 6.0
	var r := Rect2(0, size.y - h - 3, size.x, h)
	var c := col
	var fill := _f
	if not _was:
		c = Color("fff4d8") if _ok else Ui.HP_LOW
		fill = 1.0 if _ok else _f
	Ui.bar(self, r, fill, c, 0.0, a)
	if _was and _f > 0.01:
		var x := r.size.x * _f
		draw_texture_rect(Ui.tex("soft"), Rect2(x - 11, r.get_center().y - 8, 22, 16), false, Color(c.lightened(0.4), 0.7))
	var y := r.position.y - 6
	var s := "%.1f" % maxf(0.0, _total * (1.0 - _f)) if _was else ("" if _ok else "Interrupted")
	var w := Ui.text(self, Vector2(size.x, y), s, fs, Color(Ui.IVORY if _was else Ui.BAD, a), 500, 1)
	Ui.text(self, Vector2(0, y), _name, fs, Color(Ui.IVORY, a), 500, -1, false, 1.0, size.x - w - 8)
