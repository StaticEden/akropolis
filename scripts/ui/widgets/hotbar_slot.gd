class_name HotbarSlot
extends Control
## One action button: icon, keybind, radial GCD/cooldown sweep, combo glow, press feedback.

signal activated(index: int)

const PX := 64.0
const LEAN := 0.16 ## slant of every slot, as a share of its height

var index := 0
var px := PX
var shifted := false ## second row, pressed with Shift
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


func _init(i := 0, p := PX, second := false) -> void:
	index = i
	px = p
	shifted = second
	custom_minimum_size = Vector2(px + px * LEAN, px)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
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


## Slots interlock like brush strokes: only the slanted plate reacts, not its bounding box.
func _has_point(p: Vector2) -> bool:
	var x := p.x - px * LEAN * (1.0 - p.y / px)
	return p.y >= 0.0 and p.y <= px and x >= 0.0 and x <= px


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if e.pressed and ability_id != "":
			activated.emit(index)


func _plate(grow: float) -> PackedVector2Array:
	var r := Rect2(Vector2.ZERO, Vector2(px + px * LEAN, px)).grow(grow)
	return LacquerBox.slab(r, r.size.y * LEAN)


func _draw() -> void:
	var pad := -3.0 - 3.0 * _press
	var body := _plate(0.0)
	var face := _plate(pad)
	var glow := bool(state.get("glow", false))
	var usable := bool(state.get("usable", true))
	var locked := bool(state.get("locked", false))
	var accent: Color = ability.get("color", UIStyle.BRONZE_HI) if ability_id != "" else UIStyle.BRONZE_LO
	if glow and not locked:
		_draw_glow()
	draw_polyline(LacquerBox.closed(body), Color(UIStyle.INK, 0.95 if ability_id != "" else 0.6), 5.0, true)
	if ability_id != "":
		draw_colored_polygon(body, UIStyle.INK)
		var m := Color.WHITE
		if locked:
			m = Color(0.34, 0.32, 0.46)
		elif not usable and _sweep <= 0.0:
			m = Color(0.48, 0.46, 0.60)
		elif _hover:
			m = Color(1.18, 1.16, 1.1)
		var t := Icons.tex(String(ability.get("icon", ability_id)))
		if t: # crop, never shear: uv follows the plate
			var uv := PackedVector2Array()
			var w := px * (1.0 + LEAN)
			for p in face:
				uv.append(Vector2((p.x - px * LEAN * 0.5) / px, p.y / px) if w > 0.0 else Vector2.ZERO)
			draw_colored_polygon(face, m, uv, t)
		if _sweep > 0.0:
			_draw_sweep(face, _sweep)
		if _flash > 0.0 and _sweep <= 0.0:
			draw_colored_polygon(face, Color(1, 0.97, 0.85, _flash * 0.75))
	else:
		draw_colored_polygon(body, Color(UIStyle.LACQUER, 0.5))
	var edge := UIStyle.PAPER if ability_id != "" else Color(UIStyle.BRONZE_LO, 0.7)
	if ability_id != "" and (locked or not usable):
		edge = Color("8d82b8")
	if _hover or _press > 0.0 or glow and not locked:
		edge = UIStyle.BRONZE_HI
	draw_polyline(LacquerBox.closed(_plate(-1.0)), edge, 2.0 + _press * 2.0, true)
	if ability_id != "" and not locked: # colour tab on the lower edge
		draw_line(Vector2(5, px - 3.5), Vector2(px - 2, px - 3.5), accent, 4.0)
	var f := UIStyle.font(800)
	var small := px < 56.0
	# keybind on a little ink flag
	var key := str((index + 1) % 10)
	var kx := px * LEAN + 2.0
	var kw := 17.0 if not shifted else 25.0
	if ability_id != "":
		draw_colored_polygon(LacquerBox.slab(Rect2(kx - 4, 1, kw + 6, 19), 3), UIStyle.INK)
	if shifted:
		var a := Vector2(kx + 5, 6)
		draw_colored_polygon(PackedVector2Array([a, a + Vector2(5, 6), a + Vector2(2, 6), a + Vector2(2, 10), a + Vector2(-2, 10), a + Vector2(-2, 6), a + Vector2(-5, 6)]), UIStyle.BRONZE_HI)
	draw_string(f, Vector2(kx + (11 if shifted else 2), 16), key, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIStyle.PAPER if ability_id != "" else UIStyle.FAINT)
	if ability_id == "":
		return
	var c := Vector2(px * (1.0 + LEAN) * 0.5, px * 0.5)
	if locked:
		_ctext(UIStyle.font(700, true), c + Vector2(0, 9), "Lv %d" % int(ability.get("level", 1)), 16 if small else 19, UIStyle.PAPER)
		return
	if _own > 0.05:
		_ctext(UIStyle.font(800, true), c + Vector2(0, 11), str(ceili(_own)), 26 if small else 32, UIStyle.PAPER)
	var corner := ""
	var cc := Color("a8ccff")
	if _stock >= 0:
		corner = "x%d" % _stock
		cc = UIStyle.PAPER if _stock > 0 else UIStyle.BAD
	elif int(ability.get("res", 0)) < 0:
		corner = str(-int(ability.res))
		cc = UIStyle.BRONZE_HI
	elif int(ability.get("mp", 0)) > 0:
		corner = str(int(ability.mp))
	if corner != "":
		var fs := 14 if small else 16
		var w := f.get_string_size(corner, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string_outline(f, Vector2(px - w - 1, px - 9), corner, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 7, UIStyle.INK)
		draw_string(f, Vector2(px - w - 1, px - 9), corner, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, cc)


func _ctext(f: Font, p: Vector2, s: String, fs: int, c: Color) -> void:
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	draw_string_outline(f, p - Vector2(w * 0.5, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 10, UIStyle.INK)
	draw_string(f, p - Vector2(w * 0.5, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, c)


## Dark wedge covering the part of the cooldown that is still left, clockwise from the top, clipped to the plate.
func _draw_sweep(face: PackedVector2Array, f: float) -> void:
	var c := Vector2(px * (1.0 + LEAN) * 0.5, px * 0.5)
	var shade := Color(0.05, 0.03, 0.16, 0.74)
	if f > 0.998:
		draw_colored_polygon(face, shade)
		return
	var from := TAU * (1.0 - f)
	var fan := PackedVector2Array([c])
	var n := maxi(2, ceili(f * 14.0))
	for i in n + 1:
		var a := lerpf(from, TAU, float(i) / n)
		fan.append(c + Vector2(sin(a), -cos(a)) * px * 1.1)
	for p in Geometry2D.intersect_polygons(fan, face):
		if p.size() > 2:
			draw_colored_polygon(p, shade)
	var d := Vector2(sin(from), -cos(from))
	var k := (px * 0.5 - 4.0) / maxf(absf(d.x), absf(d.y))
	draw_line(c, c + d * k, Color(1, 0.95, 0.8, 0.9), 2.5, true)


func _draw_glow() -> void:
	var k := 0.6 + 0.4 * sin(_t * 8.0)
	for i in 3:
		draw_polyline(LacquerBox.closed(_plate(3.0 + i * 3.0)), Color(1.0, 0.80, 0.32, k * (0.7 - i * 0.2)), 4.0, true)
	# spark running around the frame
	var ring := LacquerBox.closed(_plate(4.0))
	for o in 2:
		var u := fmod(_t * 0.7 + o * 0.5, 1.0) * 4.0
		var i := int(u)
		var p := ring[i].lerp(ring[i + 1], u - i)
		var s := 9.0
		draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s), p + Vector2(2.5, -2.5), p + Vector2(s, 0), p + Vector2(2.5, 2.5), p + Vector2(0, s), p + Vector2(-2.5, 2.5), p + Vector2(-s, 0), p + Vector2(-2.5, -2.5)]), Color("fffbe6"))
