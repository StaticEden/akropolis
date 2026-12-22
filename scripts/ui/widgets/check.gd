class_name Check
extends Control

var on := false
var _s := ""
var _h := false
var _cb: Callable


func _init(s: String, cb: Callable, v := false) -> void:
	_s = s
	_cb = cb
	on = v
	custom_minimum_size = Vector2(Ui.width(s, Ui.S_BODY, 400) + 32, 26)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	size_flags_vertical = SIZE_SHRINK_CENTER
	mouse_entered.connect(func() -> void: _h = true; queue_redraw())
	mouse_exited.connect(func() -> void: _h = false; queue_redraw())


func put(v: bool) -> void:
	on = v
	queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		Ui.sfx("ui_click")
		on = not on
		queue_redraw()
		_cb.call(on)


func _draw() -> void:
	draw_texture_rect(Ui.tex("check_on" if on else "check_off"), Rect2(0, 1, 24, 24), false, Color(1.2, 1.15, 1.05) if _h else Color.WHITE)
	Ui.text(self, Vector2(30, 19), _s, Ui.S_BODY, Ui.IVORY, 400, -1, false, 0.0)
