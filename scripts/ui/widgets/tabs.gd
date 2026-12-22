class_name Tabs
extends HBoxContainer
## Row of folder tabs.

signal picked(id: String)
var current := ""
var _l := {}


func _init(items: Array, first := "") -> void:
	add_theme_constant_override("separation", 2)
	mouse_filter = MOUSE_FILTER_IGNORE
	for i: Array in items:
		var t := Tab.new(i[1], func() -> void: pick(i[0]))
		_l[i[0]] = t
		add_child(t)
	pick(first if first != "" else String(items[0][0]), true)


func pick(id: String, quiet := false) -> void:
	current = id
	for k in _l:
		_l[k].on = k == id
	if not quiet:
		picked.emit(id)


func name_tab(id: String, s: String) -> void:
	_l[id].put(s)


func show_tab(id: String, v: bool) -> void:
	_l[id].visible = v


class Tab extends Control:
	var on := false:
		set(v):
			on = v
			queue_redraw()
	var _s := ""
	var _h := false
	var _cb: Callable

	func _init(s: String, cb: Callable) -> void:
		_cb = cb
		put(s)
		mouse_entered.connect(func() -> void: _h = true; queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func put(s: String) -> void:
		_s = s
		custom_minimum_size = Vector2(Ui.width(s, 15) + 30, 28)
		queue_redraw()

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			Ui.sfx("ui_click")
			_cb.call()

	func _draw() -> void:
		Ui.patch(self, "tab_on" if on else ("tab_hover" if _h else "tab"), Rect2(Vector2.ZERO, size))
		Ui.text(self, Vector2(size.x * 0.5, 20), _s, 15, Ui.GOLD if on else (Ui.IVORY if _h else Ui.MUTED), 500, 0, false, 0.6)
