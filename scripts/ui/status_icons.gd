class_name StatusIcons
extends Control
## Row of small status plates with the seconds underneath. Blessings first, then curses with a red rim.

var unit: Object
var px := 26.0
var most := 10
var right := false ## grows to the left

var _list: Array = []
var _sig := ""
var _tick := 0.0


func _init(size_px := 26.0, n := 10) -> void:
	px = size_px
	most = n
	custom_minimum_size = Vector2(px, px + 14)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func any() -> bool:
	return not _list.is_empty()


func _process(dt: float) -> void:
	_tick -= dt
	if _tick > 0.0:
		return
	_tick = 0.15
	var l: Array = []
	if is_instance_valid(unit) and unit.get("statuses") is Array:
		for s: Dictionary in unit.statuses:
			if not DB.STATUSES.get(s.get("id", ""), {}).get("hidden", false):
				l.append(s)
	if l.is_empty() and _list.is_empty():
		return
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return bool(a.get("good", true)) and not bool(b.get("good", true)))
	var sig := ""
	for s: Dictionary in l:
		sig += "%s%d," % [s.get("id", ""), ceili(float(s.get("time", 0.0)))]
	_list = l
	if sig != _sig:
		_sig = sig
		mouse_filter = MOUSE_FILTER_IGNORE if l.is_empty() else MOUSE_FILTER_PASS
		queue_redraw()


func _x(i: int) -> float:
	return size.x - (i + 1) * (px + 3.0) if right else i * (px + 3.0)


func _draw() -> void:
	for i in mini(_list.size(), most):
		var s: Dictionary = _list[i]
		var r := Rect2(_x(i), 0, px, px)
		var good := bool(s.get("good", true))
		draw_rect(r.grow(1.0), Color(Ui.INK, 0.7))
		Icons.draw(self, String(s.get("icon", s.get("id", ""))), r)
		Ui.patch(self, "slot_rim", r, Color("a9c9a0") if good else Ui.HP_LOW)
		var t := float(s.get("time", 0.0))
		if t > 0.0 and t < 9000.0:
			Ui.text(self, Vector2(r.get_center().x, px + 12), "%dm" % int(t / 60.0) if t >= 90.0 else str(ceili(t)), 13, Ui.IVORY if t > 3.0 else Ui.BAD, 500, 0)
	if _list.size() > most:
		Ui.text(self, Vector2(_x(most) + 2, px * 0.5 + 5), "+%d" % (_list.size() - most), 13, Ui.MUTED)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		var hit := -1
		for i in mini(_list.size(), most):
			if Rect2(_x(i), 0, px, px).has_point(e.position):
				hit = i
		if hit >= 0:
			UITip.show_status(self, _list[hit])
		else:
			UITip.hide_for(self)


func _notification(what: int) -> void:
	if what == NOTIFICATION_MOUSE_EXIT:
		UITip.hide_for(self)
