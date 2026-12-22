class_name StatusRow
extends Control
## Buff/debuff icons with remaining seconds. Good ones first; overflow is summed as "+n".

var unit: Object
var icon := 36.0
var max_icons := 12
var align_center := false

var _list: Array = []
var _tick := 0.0


func _init(px := 36.0) -> void:
	icon = px
	custom_minimum_size = Vector2(px, px + 20)
	mouse_filter = MOUSE_FILTER_PASS


func _process(dt: float) -> void:
	_tick -= dt
	if _tick > 0.0:
		return
	_tick = 0.1
	var l: Array = []
	if is_instance_valid(unit):
		var v: Variant = unit.get("statuses")
		if v is Array:
			l = (v as Array).filter(func(x: Dictionary) -> bool: return not bool(DB.STATUSES.get(x.get("id", ""), {}).get("hidden", false)))
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return bool(a.get("good", true)) and not bool(b.get("good", true)))
	if l.is_empty() and _list.is_empty():
		return
	_list = l
	mouse_filter = MOUSE_FILTER_IGNORE if l.is_empty() else MOUSE_FILTER_PASS
	queue_redraw()


func _fit() -> int:
	return maxi(1, mini(max_icons, int((size.x + 5.0) / (icon + 5.0))))


func _x(i: int) -> float:
	var n := mini(_list.size(), _fit())
	var x0 := (size.x - n * (icon + 5.0) + 5.0) * 0.5 if align_center else 0.0
	return x0 + i * (icon + 5.0)


func _draw() -> void:
	var n := _fit()
	var f := UIStyle.font(800)
	for i in mini(_list.size(), n):
		var s: Dictionary = _list[i]
		var r := Rect2(_x(i), 0, icon, icon)
		var good := bool(s.get("good", true))
		if i == n - 1 and _list.size() > n:
			draw_rect(r, Color(UIStyle.INK, 0.8))
			draw_rect(r, UIStyle.BRONZE, false, 1.5)
			_ctext(f, r.get_center() + Vector2(0, 7), "+%d" % (_list.size() - n + 1), 19, UIStyle.IVORY)
			break
		Icons.draw(self, String(s.get("icon", s.get("id", ""))), r)
		draw_rect(r, UIStyle.INK, false, 5.0)
		draw_rect(r, UIStyle.GOOD if good else UIStyle.BAD, false, 2.5)
		var stacks := int(s.get("stacks", 0))
		if stacks > 1:
			_ctext(f, Vector2(r.end.x - 7, r.position.y + 14), str(stacks), 18, UIStyle.IVORY)
		var t := float(s.get("time", 0.0))
		if t > 0.0 and t < 9000.0:
			var txt := "%dm" % int(t / 60.0) if t >= 90.0 else str(ceili(t))
			_ctext(f, Vector2(r.get_center().x, icon + 16), txt, 17, UIStyle.IVORY if t > 3.0 else UIStyle.BAD)


func _ctext(f: Font, p: Vector2, s: String, fs: int, c: Color) -> void:
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	draw_string_outline(f, p - Vector2(w * 0.5, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 8, UIStyle.INK)
	draw_string(f, p - Vector2(w * 0.5, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, c)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		var i := int((e.position.x - _x(0)) / (icon + 5.0))
		if e.position.x >= _x(0) and i < _list.size() and i < _fit() and e.position.y <= icon:
			UITip.show_status(self, _list[i])
		else:
			UITip.hide_for(self)
