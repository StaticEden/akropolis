class_name RowPick
extends PanelContainer
## Clickable list row with free content in `row`.

signal alt ## right click

var row: HBoxContainer
var enabled := true
var selected := false:
	set(v):
		selected = v
		_style()
var _box: SkinBox
var _hover := false
var _cb: Callable
var _cb2: Callable


func _init(sel: bool, cb: Callable, margin := Vector2(10, 5), double := Callable()) -> void:
	_cb = cb
	_cb2 = double
	mouse_filter = MOUSE_FILTER_PASS # wheel must reach the scroll container
	_box = Ui.box("row", margin.x, margin.y)
	add_theme_stylebox_override("panel", _box)
	row = Ui.hbox(10)
	add_child(row)
	selected = sel
	mouse_entered.connect(func() -> void: _hover = true; _style())
	mouse_exited.connect(func() -> void: _hover = false; _style())


func _style() -> void:
	if _box:
		_box.art = "row_sel" if selected else ("row_hover" if _hover else "row")
		queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			if enabled:
				Ui.sfx("ui_click")
				if e.double_click and _cb2.is_valid():
					_cb2.call_deferred()
				elif _cb.is_valid():
					_cb.call_deferred()
		elif e.button_index == MOUSE_BUTTON_RIGHT:
			accept_event()
			alt.emit()
