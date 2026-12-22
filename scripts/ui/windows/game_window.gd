class_name GameWindow
extends PanelContainer
## Draggable window with title, meander rule and close button. Subclasses fill `body` in build() and update in refresh().

signal closed

var id := ""
var body: VBoxContainer
var head_right: HBoxContainer
var _title: TitleTab
var _drag := false
var _dirty := true
var _placed := false
var _settle := 0 ## frames left in which wrapped text may still change the height
var _moved := false


func _init(win_id := "", title := "", min_size := Vector2(600, 400)) -> void:
	id = win_id
	theme = UIStyle.theme()
	add_theme_stylebox_override("panel", UIStyle.box("window"))
	custom_minimum_size = min_size
	mouse_filter = MOUSE_FILTER_STOP
	mouse_force_pass_scroll_events = false # wheel over a window never zooms the camera
	visible = false
	var v := UIStyle.vbox(14)
	add_child(v)
	var h := UIStyle.hbox(14)
	h.mouse_filter = MOUSE_FILTER_PASS
	_title = TitleTab.new(title)
	h.add_child(_title)
	var m := MeanderRule.new()
	m.size_flags_horizontal = SIZE_EXPAND_FILL
	m.size_flags_vertical = SIZE_SHRINK_CENTER
	m.color = Color(UIStyle.BRONZE_LO, 0.8)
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
	if visible and _settle > 0:
		_settle -= 1
		reset_size()
		if not _moved:
			_center()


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
	scale = Vector2(0.94, 0.94)
	var t := create_tween().set_parallel().set_ease(Tween.EASE_OUT)
	t.tween_property(self, "modulate:a", 1.0, 0.10)
	t.tween_property(self, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK)
	_title.pop()
	_settle = 4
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
		_moved = true
		_clamp()


## Window title: ink on a gold slab with a coral slab behind it, sticking out over the window's corner.
class TitleTab extends Control:
	var text := "":
		set(v):
			text = v
			var f := UIStyle.font(800, true)
			custom_minimum_size = Vector2(f.get_string_size(v, HORIZONTAL_ALIGNMENT_LEFT, -1, UIStyle.S_HEAD).x + 62, 46)
			update_minimum_size()
			queue_redraw()
	var _k := 1.0:
		set(v):
			_k = v
			queue_redraw()

	func _init(t: String) -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		text = t

	func pop() -> void:
		_k = 0.0
		create_tween().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC).tween_property(self, "_k", 1.0, 0.28)

	func _draw() -> void:
		var w := size.x
		var o := (1.0 - _k) * 60.0
		var r := Rect2(-46 - o, -6, w + 30, 48)
		var back := LacquerBox.slab(Rect2(r.position + Vector2(10 + o * 2.0, 8), r.size), 18)
		draw_colored_polygon(back, UIStyle.CORAL)
		var pts := LacquerBox.slab(r, 18)
		draw_polyline(LacquerBox.closed(pts), UIStyle.INK, 7.0, true)
		draw_colored_polygon(pts, Color("ffdc7c"))
		draw_colored_polygon(LacquerBox.below(pts, r.position.y + r.size.y * 0.6), Color("ffc247"))
		draw_string(UIStyle.font(800, true), Vector2(-8 - o, 30), text, HORIZONTAL_ALIGNMENT_LEFT, -1, UIStyle.S_HEAD, UIStyle.INK)


class CloseX extends Control:
	var _cb: Callable
	var _h := false

	func _init(cb: Callable) -> void:
		_cb = cb
		custom_minimum_size = Vector2(44, 36)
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
		var r := Rect2(Vector2(-4, 1), size + Vector2(4, -2))
		var pts := LacquerBox.slab(r, 10)
		draw_polyline(LacquerBox.closed(pts), UIStyle.INK, 6.0, true)
		draw_colored_polygon(pts, UIStyle.PAPER if _h else UIStyle.CORAL)
		var col := UIStyle.CORAL if _h else UIStyle.PAPER
		draw_line(c - Vector2(7, 7), c + Vector2(7, 7), col, 4.0, true)
		draw_line(c + Vector2(-7, 7), c + Vector2(7, -7), col, 4.0, true)
