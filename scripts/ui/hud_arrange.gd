class_name HudArrange
extends Control
## Arrange mode: every piece of the interface shows its outline. Drag to move, wheel to scale, right click to put one back.

var _hud: HUD
var _drag := ""
var _hover := ""
var _bar: PanelContainer


func _init(h: HUD) -> void:
	_hud = h
	set_anchors_preset(PRESET_FULL_RECT)
	theme = Ui.theme()
	visible = false
	_bar = Ui.panel("tip", 18, 12)
	var v := Ui.vbox(8)
	_bar.add_child(v)
	v.add_child(Ui.label("Arrange interface", 20, Ui.GOLD, 400, true))
	v.add_child(Ui.label("Drag to move.  Wheel to scale.  Right click puts a piece back.", Ui.S_SMALL, Ui.MUTED))
	var b := Ui.hbox(8)
	b.alignment = BoxContainer.ALIGNMENT_CENTER
	b.add_child(Ui.button("Reset all", func() -> void:
		Game.settings["hud"] = {}
		_hud.relayout()
		queue_redraw(), 130))
	b.add_child(Ui.button("Done", done, 130))
	v.add_child(b)
	add_child(_bar)


func start() -> void:
	visible = true
	Game.set_ui_open("arrange", true)
	_bar.reset_size()
	_bar.position = ((size - _bar.get_combined_minimum_size()) * Vector2(0.5, 0.42)).round()
	queue_redraw()


func done() -> void:
	visible = false
	_drag = ""
	Game.set_ui_open("arrange", false)
	Game.save_settings()


func _rect(id: String) -> Rect2:
	var c: Control = _hud.pieces[id].node
	return Rect2(c.position + c.pivot_offset * (Vector2.ONE - c.scale), c.size * c.scale)


func _at(p: Vector2) -> String:
	var best := ""
	var area := INF
	for id in _hud.pieces:
		var r := _rect(id)
		if r.has_point(p) and r.get_area() < area:
			best = id
			area = r.get_area()
	return best


func _save(id: String, u: Array) -> void:
	if not (Game.settings.get("hud") is Dictionary):
		Game.settings["hud"] = {}
	Game.settings.hud[id] = u
	_hud.relayout()
	queue_redraw()


func _gui_input(e: InputEvent) -> void:
	accept_event()
	if e is InputEventMouseButton:
		var id := _at(e.position)
		if e.button_index == MOUSE_BUTTON_LEFT:
			_drag = id if e.pressed else ""
		elif e.pressed and id != "":
			var u := _hud.user(id).duplicate()
			if e.button_index == MOUSE_BUTTON_RIGHT:
				_save(id, [0.0, 0.0, 1.0])
			elif e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
				u[2] = clampf(snappedf(float(u[2]) + (0.05 if e.button_index == MOUSE_BUTTON_WHEEL_UP else -0.05), 0.05), 0.6, 1.6)
				_save(id, u)
	elif e is InputEventMouseMotion:
		if _drag != "":
			var u := _hud.user(_drag).duplicate()
			u[0] = float(u[0]) + e.relative.x
			u[1] = float(u[1]) + e.relative.y
			_save(_drag, u)
		var h := _at(e.position)
		if h != _hover:
			_hover = h
			queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.03, 0.04, 0.45))
	for id in _hud.pieces:
		var r := _rect(id)
		var on: bool = id == _hover or id == _drag
		draw_rect(r, Color(Ui.BRONZE, 0.22 if on else 0.08))
		draw_rect(r, Color(Ui.BRONZE_HI, 1.0 if on else 0.5), false, 1.0)
		Ui.text(self, r.position + Vector2(6, 16), "%s  %d%%" % [_hud.pieces[id].name, roundi(float(_hud.user(id)[2]) * 100.0)], 14, Ui.GOLD if on else Ui.MUTED)
