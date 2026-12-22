class_name GameWindow
extends PanelContainer
## Draggable window: small-caps title, hairline, close stud. Several can be open; each remembers where it was left.
## Subclasses fill `body` in build() and update in refresh().

signal closed

var id := ""
var title := "":
	set(v):
		title = v
		if _head:
			_head.queue_redraw()
var body: VBoxContainer
var head_right: HBoxContainer
var home := Vector2(0.5, 0.42) ## where it opens the first time, as a share of the free space
var _head: Control
var _grab := false
var _dirty := true
var _settle := 0 ## frames left in which wrapped text may still change the height


func _init(win_id := "", caption := "", min_size := Vector2(400, 300), at := Vector2(0.5, 0.42)) -> void:
	id = win_id
	home = at
	theme = Ui.theme()
	add_theme_stylebox_override("panel", Ui.box("window", 20, 14))
	custom_minimum_size = min_size
	mouse_filter = MOUSE_FILTER_STOP
	mouse_force_pass_scroll_events = false # wheel over a window never zooms the camera
	visible = false
	var v := Ui.vbox(8)
	add_child(v)
	var h := Ui.hbox(8)
	h.mouse_filter = MOUSE_FILTER_PASS
	h.custom_minimum_size.y = 28
	_head = Control.new()
	_head.mouse_filter = MOUSE_FILTER_PASS
	_head.size_flags_horizontal = SIZE_EXPAND_FILL
	_head.custom_minimum_size = Vector2(120, 28)
	_head.draw.connect(func() -> void:
		var w := Ui.text(_head, Vector2(2, 20), title, 20, Ui.GOLD, 400, -1, true, 0.8)
		if _head.size.x > w + 26:
			_head.draw_texture_rect(Ui.tex("diamond"), Rect2(w + 12, 10, 9, 9), false)
			Ui.ray(_head, Vector2(w + 24, 14.5), Vector2(_head.size.x, 14.5), Color(Ui.BRONZE_HI, 0.8)))
	_head.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	h.add_child(_head)
	head_right = Ui.hbox(8)
	h.add_child(head_right)
	h.add_child(CloseX.new(close))
	v.add_child(h)
	body = Ui.vbox(10)
	body.size_flags_vertical = SIZE_EXPAND_FILL
	v.add_child(body)
	title = caption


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
	if not visible:
		return
	if _dirty:
		_dirty = false
		refresh()
	if _settle > 0:
		_settle -= 1
		reset_size()
		_place()


func open() -> void:
	move_to_front()
	if visible:
		return
	_dirty = false
	refresh()
	visible = true
	_settle = 3
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.12)
	Game.set_ui_open(id, true)
	Ui.sfx("ui_open")


func close() -> void:
	if not visible:
		return
	visible = false
	_grab = false
	Game.set_ui_open(id, false)
	Ui.sfx("ui_close")
	closed.emit()


func _place() -> void:
	var a := get_parent_area_size()
	var s := size
	var w: Variant = Game.settings.get("win", {})
	var p: Variant = w.get(id) if w is Dictionary else null
	var at: Vector2 = Vector2(p[0], p[1]) * (a - s) if p is Array and p.size() == 2 else (a - s) * home
	position = at.clamp(Vector2(-s.x + 160, 0), a - Vector2(160, 50)).round()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				move_to_front()
				_grab = e.position.y < 52.0
			elif _grab:
				_grab = false
				var room := (get_parent_area_size() - size).max(Vector2.ONE)
				if not (Game.settings.get("win") is Dictionary):
					Game.settings["win"] = {}
				Game.settings.win[id] = [snappedf(position.x / room.x, 0.0001), snappedf(position.y / room.y, 0.0001)]
				Game.save_settings()
		accept_event()
	elif e is InputEventMouseMotion and _grab:
		position = (position + e.relative).clamp(Vector2(-size.x + 160, 0), get_parent_area_size() - Vector2(160, 50))


## A window comes to the front wherever it is clicked, also on its buttons.
func _input(e: InputEvent) -> void:
	if visible and e is InputEventMouseButton and e.pressed and get_index() != get_parent().get_child_count() - 1 and get_global_rect().has_point(e.position):
		for i in range(get_index() + 1, get_parent().get_child_count()):
			var o := get_parent().get_child(i) as Control
			if o and o.visible and o.get_global_rect().has_point(e.position):
				return
		move_to_front.call_deferred()


class CloseX extends Control:
	var _cb: Callable
	var _h := false

	func _init(cb: Callable) -> void:
		_cb = cb
		custom_minimum_size = Vector2(26, 26)
		size_flags_vertical = SIZE_SHRINK_CENTER
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: _h = true; queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			_cb.call()

	func _draw() -> void:
		draw_texture_rect(Ui.tex("close"), Rect2(-1, -1, 28, 28), false, Color(1.35, 1.25, 1.1) if _h else Color(0.95, 0.95, 0.95))
