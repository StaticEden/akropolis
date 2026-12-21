class_name HotbarSlot
extends Control
## One action button: icon, keybind, radial GCD/cooldown sweep, combo glow, press feedback.

signal activated(index: int)

const PX := 66.0

var index := 0
var ability_id := ""
var ability: Dictionary = {}
var state: Dictionary = {}

var _press := 0.0
var _flash := 0.0
var _t := 0.0
var _sweep := 0.0
var _left := 0.0
var _own := 0.0
var _stock := -1
var _hover := false
var _was_cd := false
var _sig := ""


func _init(i := 0) -> void:
	index = i
	custom_minimum_size = Vector2(PX, PX)
	# PASS: only left clicks are consumed, right-drag and wheel still reach the camera.
	mouse_filter = MOUSE_FILTER_PASS
	mouse_entered.connect(func() -> void:
		_hover = true
		if not ability.is_empty():
			UITip.show_ability(self, ability))
	mouse_exited.connect(func() -> void: _hover = false; UITip.hide_for(self))


func set_ability(id: String, d: Dictionary) -> void:
	if id == ability_id and not ability.is_empty():
		return
	ability_id = id
	ability = d
	_was_cd = false
	queue_redraw()


func press() -> void:
	_press = 1.0


## `own_cd` is the ability's own recast (0 when only the global cooldown is running).
func update_state(s: Dictionary, own_cd: float, stock := -1) -> void:
	state = s
	_left = float(s.get("cd_left", 0.0))
	var total := float(s.get("cd_total", 0.0))
	_own = own_cd
	_stock = stock
	_sweep = clampf(_left / total, 0.0, 1.0) if total > 0.0 and _left > 0.0 else 0.0
	if _was_cd and _sweep <= 0.0:
		_flash = 1.0
	_was_cd = _sweep > 0.0


func _process(dt: float) -> void:
	_press = move_toward(_press, 0.0, dt * 6.0)
	_flash = move_toward(_flash, 0.0, dt * 4.0)
	var glow := bool(state.get("glow", false))
	if glow:
		_t += dt
	var sig := "%s|%.3f|%.2f|%.2f|%.2f|%s|%s|%s|%d" % [ability_id, _sweep, _press, _flash, _t if glow else 0.0, _hover, state.get("usable", true), state.get("locked", false), ceili(_own) * 100 + _stock]
	if sig != _sig:
		_sig = sig
		queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if e.pressed and ability_id != "":
			activated.emit(index)


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	var pad := 3.0 + 3.0 * _press
	var ir := r.grow(-pad)
	draw_rect(r, Color(UIStyle.INK, 0.82))
	var glow := bool(state.get("glow", false))
	var usable := bool(state.get("usable", true))
	var locked := bool(state.get("locked", false))
	if ability_id != "":
		var m := Color.WHITE
		if locked:
			m = Color(0.28, 0.28, 0.32)
		elif not usable and _sweep <= 0.0:
			m = Color(0.42, 0.42, 0.47)
		elif _hover:
			m = Color(1.15, 1.13, 1.08)
		Icons.draw(self, String(ability.get("icon", ability_id)), ir, m)
		if _sweep > 0.0:
			_draw_sweep(ir, _sweep)
		if _flash > 0.0 and _sweep <= 0.0:
			draw_rect(ir, Color(1, 0.96, 0.8, _flash * 0.5))
	else:
		draw_rect(ir, Color(UIStyle.LACQUER, 0.6))
	var edge := UIStyle.BRONZE if ability_id != "" else UIStyle.BRONZE_LO
	if _hover or _press > 0.0:
		edge = UIStyle.BRONZE_HI
	draw_rect(r.grow(-0.75), edge, false, 1.5 + _press * 1.5)
	if glow and not locked:
		_draw_glow(r)
	var f := UIStyle.font(800)
	# keybind
	var key := str((index + 1) % 10)
	draw_string_outline(f, Vector2(5, 18), key, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, 6, Color(UIStyle.INK, 0.95))
	draw_string(f, Vector2(5, 18), key, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, UIStyle.IVORY if ability_id != "" else UIStyle.FAINT)
	if ability_id == "":
		return
	if locked:
		var s := "Lv %d" % int(ability.get("level", 1))
		_ctext(f, Vector2(size.x * 0.5, size.y * 0.5 + 7), s, 19, UIStyle.MUTED)
		return
	if _own > 0.05:
		_ctext(f, Vector2(size.x * 0.5, size.y * 0.5 + 10), str(ceili(_own)), 28, UIStyle.IVORY)
	var corner := ""
	var cc := Color("b7ccff")
	if _stock >= 0:
		corner = "x%d" % _stock
		cc = UIStyle.IVORY if _stock > 0 else UIStyle.BAD
	elif int(ability.get("mp", 0)) > 0:
		corner = str(int(ability.mp))
	elif int(ability.get("res", 0)) < 0:
		corner = str(-int(ability.res))
		cc = UIStyle.BRONZE_HI
	if corner != "":
		var w := f.get_string_size(corner, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
		draw_string_outline(f, Vector2(size.x - w - 5, size.y - 6), corner, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 6, Color(UIStyle.INK, 0.95))
		draw_string(f, Vector2(size.x - w - 5, size.y - 6), corner, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, cc)


func _ctext(f: Font, p: Vector2, s: String, fs: int, c: Color) -> void:
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	draw_string_outline(f, p - Vector2(w * 0.5, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 8, Color(UIStyle.INK, 0.95))
	draw_string(f, p - Vector2(w * 0.5, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, c)


static func _edge_point(r: Rect2, a: float) -> Vector2:
	var d := Vector2(sin(a), -cos(a))
	var k := (r.size.x * 0.5) / maxf(absf(d.x), absf(d.y))
	return r.get_center() + d * k


## Dark wedge covering the part of the cooldown that is still left, clockwise from the top.
func _draw_sweep(r: Rect2, f: float) -> void:
	var from := TAU * (1.0 - f)
	var pts := PackedVector2Array([r.get_center(), _edge_point(r, from)])
	for c: float in [PI * 0.25, PI * 0.75, PI * 1.25, PI * 1.75]:
		if c > from + 0.001:
			pts.append(_edge_point(r, c))
	pts.append(_edge_point(r, TAU))
	if f > 0.998:
		draw_rect(r, Color(UIStyle.INK, 0.72))
	else:
		draw_colored_polygon(pts, Color(UIStyle.INK, 0.72))
	draw_line(r.get_center(), _edge_point(r, from), Color(1, 0.93, 0.75, 0.8), 2.0, true)


func _draw_glow(r: Rect2) -> void:
	var k := 0.65 + 0.35 * sin(_t * 6.0)
	for i in 4:
		draw_rect(r.grow(1.5 + i * 2.0), Color(1.0, 0.82, 0.4, k * (0.55 - i * 0.13)), false, 2.0)
	draw_rect(r.grow(-1.5), Color(1.0, 0.9, 0.6, 0.9), false, 2.5)
	# two sparks chasing each other around the frame
	for o in 2:
		var a := fmod(_t * 2.6 + o * PI, TAU)
		for j in 5:
			var p := _edge_point(r, a - j * 0.09)
			draw_circle(p, 4.0 - j * 0.6, Color(1, 0.97, 0.85, 0.9 - j * 0.17))
