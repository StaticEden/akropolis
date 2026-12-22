class_name RowButton
extends PanelContainer
## Clickable list row with free content in `row`.

var row: HBoxContainer
var selected := false:
	set(v):
		selected = v
		_style()
var enabled := true
var _box: LacquerBox
var _hover := false
var _cb: Callable


func _init(sel: bool, cb: Callable, margin := Vector2(12, 7)) -> void:
	_cb = cb
	mouse_filter = MOUSE_FILTER_PASS # wheel must reach the scroll container
	_box = UIStyle.box("row")
	_box.set_margins(margin.x, margin.y)
	add_theme_stylebox_override("panel", _box)
	row = UIStyle.hbox(12)
	add_child(row)
	selected = sel
	mouse_entered.connect(func() -> void: _hover = true; _style())
	mouse_exited.connect(func() -> void: _hover = false; _style())


func _style() -> void:
	if _box == null:
		return
	_box.line = UIStyle.PAPER if selected else (UIStyle.BRONZE_HI if _hover else Color("6a58ad", 0.6))
	_box.line_width = 2.5 if selected else (2.0 if _hover else 1.5)
	_box.top = Color("ff6a5e", 0.62) if selected else (Color("6a57c9", 0.55) if _hover else Color(1, 1, 1, 0.06))
	_box.bottom = Color("e0457a", 0.46) if selected else (Color("4b3c9c", 0.5) if _hover else Color(1, 1, 1, 0.035))
	_box.accent = UIStyle.BRONZE_HI if selected else Color.TRANSPARENT
	queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if enabled and _cb.is_valid():
			UIStyle.sfx("ui_click")
			_cb.call_deferred()
