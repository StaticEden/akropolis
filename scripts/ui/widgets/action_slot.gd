class_name ActionSlot
extends Control
## One square of the action bars: ability, item, or a fixed action such as dodge. Redraws only what changed.

signal activated(slot: ActionSlot)

static var _sweep_mat: ShaderMaterial
static var _ants_mat: ShaderMaterial

var px := 44.0
var key := ""            ## "1", "Q"
var shift := false       ## key is pressed with Shift
var kind := ""           ## "", "ability", "item", "action"
var id := ""
var data := {}           ## ability or item dictionary, or {name, desc, icon}

var _icon := ""
var _hover := false
var _look := -1          ## 0 ready, 1 not usable, 2 locked
var _secs := 0
var _corner := ""
var _corner_col := Ui.IVORY
var _count := ""
var _was := false
var _fill := -1.0        ## 0..1 draws a rising fill (limit break)
var _top: Control
var _sweep: ColorRect
var _ants: ColorRect
var _flash: ColorRect


func _init(size_px := 44.0, k := "", with_shift := false) -> void:
	px = size_px
	key = k
	shift = with_shift
	custom_minimum_size = Vector2(px, px)
	size = custom_minimum_size
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mouse_filter = MOUSE_FILTER_PASS # only left clicks are taken; right-drag and wheel still reach the camera
	if _sweep_mat == null:
		_sweep_mat = ShaderMaterial.new()
		_sweep_mat.shader = load("res://shaders/ui_sweep.gdshader")
		_ants_mat = ShaderMaterial.new()
		_ants_mat.shader = load("res://shaders/ui_ants.gdshader")
	_sweep = _layer(_sweep_mat, 2.0)
	_flash = _layer(null, 2.5)
	_flash.color = Color(1, 0.97, 0.88, 0.0)
	_top = Control.new()
	_top.mouse_filter = MOUSE_FILTER_IGNORE
	_top.size = size
	_top.draw.connect(_draw_top)
	add_child(_top)
	_ants = _layer(_ants_mat, -4.0)
	mouse_entered.connect(func() -> void:
		_hover = true
		_top.queue_redraw()
		_tip())
	mouse_exited.connect(func() -> void:
		_hover = false
		_top.queue_redraw()
		UITip.hide_for(self))


func _layer(m: ShaderMaterial, inset: float) -> ColorRect:
	var c := ColorRect.new()
	c.material = m
	c.mouse_filter = MOUSE_FILTER_IGNORE
	c.position = Vector2(inset, inset)
	c.size = Vector2(px - inset * 2.0, px - inset * 2.0)
	c.visible = false
	add_child(c)
	return c


func _tip() -> void:
	if kind == "ability":
		UITip.show_ability(self, data)
	elif kind == "item":
		UITip.show_item(self, data, "Click to use")
	elif kind == "action":
		UITip.show_text(self, String(data.get("name", "")), String(data.get("desc", "")), ("Shift + " if shift else "") + key)


func put(k: String, i: String, d: Dictionary) -> void:
	if k == kind and i == id:
		data = d
		return
	kind = k
	id = i
	data = d
	_icon = String(d.get("icon", i)) if k != "" else ""
	_was = false
	_look = -1
	_secs = 0
	_corner = ""
	_count = ""
	_fill = -1.0
	_sweep.visible = false
	_ants.visible = false
	queue_redraw()
	_top.queue_redraw()


## Everything that can change while playing. sweep 0..1 = share of the wait that is left.
func tick(usable: bool, locked := false, glow := false, sweep := 0.0, secs := 0.0, corner := "", corner_col := Ui.IVORY, count := "") -> void:
	var look := 2 if locked else (0 if usable or sweep > 0.0 else 1)
	if look != _look:
		_look = look
		queue_redraw()
		_top.queue_redraw()
	var on := sweep > 0.0
	if on:
		_sweep.set_instance_shader_parameter("f", sweep)
	if _sweep.visible != on:
		_sweep.visible = on
	if _was and not on and usable:
		_blink(0.55)
	_was = on
	if _ants.visible != glow:
		_ants.visible = glow
	var s := ceili(secs) if secs > 0.05 else 0
	if s != _secs or corner != _corner or count != _count or corner_col != _corner_col:
		_secs = s
		_corner = corner
		_corner_col = corner_col
		_count = count
		_top.queue_redraw()


func fill(v: float) -> void:
	v = snappedf(v, 0.01)
	if v != _fill:
		_fill = v
		queue_redraw()


func press() -> void:
	if kind != "":
		_blink(0.35)


func _blink(a: float) -> void:
	_flash.visible = true
	_flash.color.a = a
	var t := create_tween()
	t.tween_property(_flash, "color:a", 0.0, 0.22)
	t.tween_callback(_flash.hide)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if e.pressed and kind != "":
			press()
			activated.emit(self)


func _draw() -> void:
	var r := Rect2(0, 0, px, px)
	if kind == "":
		Ui.patch(self, "slot_empty", r)
		return
	draw_rect(r.grow(-1), Color(0.02, 0.025, 0.03, 0.85))
	var m := Color.WHITE
	if _look == 2:
		m = Color(0.30, 0.31, 0.34)
	elif _look == 1:
		m = Color(0.50, 0.50, 0.53)
	var t := Icons.tex(_icon)
	if t:
		if _fill >= 0.0 and _fill < 1.0: # charge: grey until the light has climbed up
			draw_texture_rect(t, r.grow(-1.5), false, Color(0.32, 0.33, 0.37))
			var h := (px - 3.0) * _fill
			var s := Vector2(t.get_size())
			draw_texture_rect_region(t, Rect2(1.5, px - 1.5 - h, px - 3.0, h), Rect2(0, s.y * (1.0 - _fill), s.x, s.y * _fill), Color(0.85, 0.82, 0.76))
			draw_rect(Rect2(3, px - 1.5 - h, px - 6, 1.0), Color(1, 0.9, 0.65, 0.8))
		else:
			draw_texture_rect(t, r.grow(-1.5), false, m)


func _draw_top() -> void:
	var r := Rect2(0, 0, px, px)
	if kind != "":
		Ui.patch(_top, "slot_hover" if _hover else "slot_over", r)
	if key != "":
		var col := Ui.IVORY if kind != "" else Color(Ui.IVORY, 0.55)
		var x := 3.0
		if shift:
			var a := Vector2(4.5, 2.0)
			_top.draw_polyline(PackedVector2Array([a + Vector2(-3, 4), a + Vector2(0, 0), a + Vector2(3, 4)]), Color(Ui.INK, 0.8), 3.4, true)
			_top.draw_polyline(PackedVector2Array([a + Vector2(-3, 4), a + Vector2(0, 0), a + Vector2(3, 4)]), col, 1.3, true)
			x = 9.5
		Ui.text(_top, Vector2(x, 9.0), key, 13, col, 600)
	if kind == "":
		return
	if _look == 2:
		Ui.text(_top, Vector2(px * 0.5, px * 0.5 + 6), "Lv%d" % int(data.get("level", 1)), 13, Ui.MUTED, 500, 0)
		return
	if _secs > 0:
		Ui.text(_top, Vector2(px * 0.5, px * 0.5 + 8), str(_secs) if _secs < 100 else "%dm" % ceili(_secs / 60.0), 22, Color.WHITE, 500, 0, true, 1.4)
	if _corner != "":
		Ui.text(_top, Vector2(2.0, px + 1.0), _corner, 12, _corner_col, 600)
	if _count != "":
		Ui.text(_top, Vector2(px - 1.0, px + 1.0), _count, 15, Color("ffd9a0"), 700, 1)
