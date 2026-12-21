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
	_box.line = UIStyle.BRONZE_HI if selected else (UIStyle.BRONZE if _hover else Color(UIStyle.BRONZE_LO, 0.6))
	_box.line_width = 2.0 if selected else 1.5
	_box.top = Color(UIStyle.BRONZE, 0.26 if selected else (0.14 if _hover else 0.05))
	_box.bottom = Color(UIStyle.BRONZE, 0.12 if selected else (0.07 if _hover else 0.02))
	queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if enabled and _cb.is_valid():
			UIStyle.sfx("ui_click")
			_cb.call_deferred()
