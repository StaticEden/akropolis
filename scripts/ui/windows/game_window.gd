class_name GameWindow
extends PanelContainer
## Draggable window with title, meander rule and close button. Subclasses fill `body` in build() and update in refresh().

signal closed

var id := ""
var body: VBoxContainer
var head_right: HBoxContainer
var _title: Label
var _drag := false
var _dirty := true
var _placed := false


func _init(win_id := "", title := "", min_size := Vector2(600, 400)) -> void:
	id = win_id
	theme = UIStyle.theme()
	add_theme_stylebox_override("panel", UIStyle.box("window"))
	custom_minimum_size = min_size
	mouse_filter = MOUSE_FILTER_STOP
	mouse_force_pass_scroll_events = false # wheel over a window never zooms the camera
	visible = false
	var v := UIStyle.vbox(12)
	add_child(v)
	var h := UIStyle.hbox(14)
	h.mouse_filter = MOUSE_FILTER_PASS
	_title = UIStyle.label(title, UIStyle.S_HEAD, UIStyle.BRONZE_HI, 700, true)
	h.add_child(_title)
	var m := MeanderRule.new()
	m.size_flags_horizontal = SIZE_EXPAND_FILL
	m.color = Color(UIStyle.BRONZE, 0.7)
	h.add_child(m)
	head_right = UIStyle.hbox(10)
	h.add_child(head_right)
	h.add_child(CloseX.new(close))
	v.add_child(h)
	body = UIStyle.vbox(12)
	body.size_flags_vertical = SIZE_EXPAND_FILL
	v.add_child(body)


func _ready() -> void:
	build()


func build() -> void:
	pass


func refresh() -> void:
	pass


## Data changed: redraw now when visible, otherwise at next open.
func mark_dirty() -> void:
	_dirty = true


func _process(_dt: float) -> void:
	if visible and _dirty:
		_dirty = false
		refresh()


func open() -> void:
	if visible:
		move_to_front()
		return
	_dirty = false
	refresh()
	visible = true
	move_to_front()
	reset_size()
	if not _placed:
		_placed = true
		_center.call_deferred()
	else:
		_clamp.call_deferred()
	pivot_offset = size * 0.5
	modulate.a = 0.0
	scale = Vector2(0.975, 0.975)
	var t := create_tween().set_parallel().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	t.tween_property(self, "modulate:a", 1.0, 0.14)
	t.tween_property(self, "scale", Vector2.ONE, 0.16)
	Game.set_ui_open(id, true)
	UIStyle.sfx("ui_open")


func close() -> void:
	if not visible:
		return
	visible = false
	_drag = false
	Game.set_ui_open(id, false)
	UIStyle.sfx("ui_close")
	closed.emit()


func _center() -> void:
	var a := get_parent_area_size()
	position = ((a - size) * 0.5 - Vector2(0, a.y * 0.03)).max(Vector2.ZERO).round()
	pivot_offset = size * 0.5


func _clamp() -> void:
	var a := get_parent_area_size()
	position = position.clamp(Vector2(-size.x + 160, 0), a - Vector2(160, 60)).round()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			_drag = e.pressed and e.position.y < 70.0
			if e.pressed:
				move_to_front()
	elif e is InputEventMouseMotion and _drag:
		position += e.relative
		_clamp()


class CloseX extends Control:
	var _cb: Callable
	var _h := false

	func _init(cb: Callable) -> void:
		_cb = cb
		custom_minimum_size = Vector2(36, 36)
		mouse_filter = MOUSE_FILTER_STOP
		size_flags_vertical = SIZE_SHRINK_CENTER
		mouse_entered.connect(func() -> void: _h = true; queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			_cb.call()

	func _draw() -> void:
		var c := size * 0.5
		var col := UIStyle.IVORY if _h else UIStyle.BRONZE_HI
		var pts := LacquerBox.outline(Rect2(Vector2.ONE, size - Vector2.ONE * 2), 7)
		if _h:
			draw_colored_polygon(pts, Color("5a2c2a"))
		pts.append(pts[0])
		draw_polyline(pts, UIStyle.BRONZE, 1.5, true)
		draw_line(c - Vector2(7, 7), c + Vector2(7, 7), col, 2.5, true)
		draw_line(c + Vector2(-7, 7), c + Vector2(7, -7), col, 2.5, true)
