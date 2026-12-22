class_name RoundMap
extends Control
## Top right: clock line, round map in its meander ring, weather seal, zoom studs, coordinates. North is always up.

const R := 72.0
const W := 330.0
const SPANS := [38.0, 62.0, 100.0, 165.0]

signal pressed

var zoom := 1
var _disc: ColorRect
var _mat: ShaderMaterial
var _marks: Control
var _ring: Control
var _info: Control
var _c := Vector2(W - 104, 142)
var _goal := {}
var _t := 0.0
var _slow := 0.0
var _last := Vector3.INF
var _last_yaw := 99.0
var _sig := ""
var _coord := ""
var _weather := "clear"
var _hour := 12.0
var _local := ""


func _init() -> void:
	theme = Ui.theme()
	custom_minimum_size = Vector2(W, 262)
	size = custom_minimum_size
	mouse_filter = MOUSE_FILTER_IGNORE
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/ui_minimap.gdshader")
	_disc = ColorRect.new()
	_disc.material = _mat
	_disc.position = _c - Vector2(R, R)
	_disc.size = Vector2(R, R) * 2.0
	_disc.mouse_filter = MOUSE_FILTER_PASS
	_disc.gui_input.connect(_disc_input)
	add_child(_disc)
	_marks = _layer(_draw_marks)
	_ring = _layer(_draw_ring)
	_info = _layer(_draw_info)
	for i in 2:
		var b := RoundButton.new("plus" if i == 0 else "minus", 25, "", "", "")
		b.position = _c + Vector2(79, -14 + i * 25)
		b.pressed.connect(func() -> void: zoom = clampi(zoom + (-1 if i == 0 else 1), 0, SPANS.size() - 1); _last = Vector3.INF)
		add_child(b)


func _layer(f: Callable) -> Control:
	var c := Control.new()
	c.mouse_filter = MOUSE_FILTER_IGNORE
	c.size = size
	c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	c.draw.connect(f)
	add_child(c)
	return c


func _disc_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		_disc.accept_event()
		pressed.emit()


func _process(dt: float) -> void:
	var p: Node3D = Game.player
	if not is_instance_valid(p) or not is_visible_in_tree():
		return
	var o := p.global_position
	var yaw := float(p.cam_yaw)
	_t -= dt
	_slow -= dt
	if _slow <= 0.0:
		_slow = 0.5
		_read()
	if _last.distance_squared_to(o) > 0.004 or absf(yaw - _last_yaw) > 0.004:
		_last = o
		_last_yaw = yaw
		_mat.set_shader_parameter("map", MapBaker.texture)
		_mat.set_shader_parameter("centre", MapBaker.to_uv(o))
		_mat.set_shader_parameter("span", Vector2(SPANS[zoom] / MapBaker.rect.size.x, SPANS[zoom] / MapBaker.rect.size.y))
		_mat.set_shader_parameter("yaw", yaw)
		_t = minf(_t, 0.03)
	if _t <= 0.0:
		_t = 0.2
		_marks.queue_redraw()


func _read() -> void:
	var q := QuestGuide.current()
	_goal = QuestGuide.goal(q) if q != "" else {}
	_mat.set_shader_parameter("map", MapBaker.texture)
	var w: Object = Game.world
	if is_instance_valid(w):
		if w.get("time_of_day") != null:
			_hour = float(w.get("time_of_day"))
		var k: Variant = w.call("weather") if w.has_method("weather") else w.get("weather")
		_weather = {"fair": "clear", "gold": "clear", "overcast": "cloudy", "mist": "fog"}.get(k, k) if k is String and k != "" else "clear"
	var night := clampf(1.0 - sin((_hour - 6.0) / 12.0 * PI) * 3.0, 0.0, 1.0) if _hour > 6.0 and _hour < 18.0 else 1.0
	_mat.set_shader_parameter("night", night * 0.7)
	var t := Time.get_time_dict_from_system()
	_local = "%d:%02d" % [t.hour, t.minute]
	var p: Node3D = Game.player
	_coord = "X: %.1f   Y: %.1f   Z: %.1f" % [21.0 + p.global_position.x / 40.0, 21.0 + p.global_position.z / 40.0, p.global_position.y / 10.0]
	var s := "%s%s%s%s%s" % [Ui.clock(_hour), _local, _coord, _weather, Game.zone]
	if s != _sig:
		_sig = s
		_info.queue_redraw()


func _draw_ring() -> void:
	_ring.draw_texture_rect(Ui.tex("ring"), Rect2(_c - Vector2(95, 95), Vector2(190, 190)), false)
	for k: Array in [["N", Vector2(0, -1)], ["E", Vector2(1, 0)], ["S", Vector2(0, 1)], ["W", Vector2(-1, 0)]]:
		var q := _c + (k[1] as Vector2) * 80.0
		var n: bool = k[0] == "N"
		if k[0] != "E":
			_ring.draw_texture_rect(Ui.tex("soft"), Rect2(q - Vector2(15, 15), Vector2(30, 30)), false, Color(0.04, 0.05, 0.06, 0.95))
			Ui.text(_ring, q + Vector2(0, 7 if n else 6), k[0], 20 if n else 16, Color("ea7a5a") if n else Ui.BRONZE_HI, 400, 0, true, 1.3)


func _draw_info() -> void:
	# clock line, right aligned: place, time in the world, time at your desk
	var x := W - 12.0
	var y := 21.0
	x -= Ui.text(_info, Vector2(x, y), _local, 16, Ui.GOLD, 500, 1) + 6
	x = _chip(x, y, "Local")
	x -= Ui.text(_info, Vector2(x - 12, y), Ui.clock(_hour), 16, Ui.GOLD, 500, 1) + 18
	x = _chip(x, y, "World")
	Ui.text(_info, Vector2(x - 12, y), String(Game.ZONE_NAMES.get(Game.zone, "")), 16, Ui.GOLD, 500, 1)
	Ui.text(_info, Vector2(_c.x, _c.y + 108), _coord, 14, Ui.IVORY, 500, 0)
	var s := _c + Vector2(64, -66)
	_info.draw_texture_rect(Ui.tex("round_btn"), Rect2(s - Vector2(19, 19), Vector2(38, 38)), false)
	Icons.draw(_info, "weather_" + (("night" if _hour < 5.5 or _hour > 19.5 else "clear") if _weather == "clear" else _weather), Rect2(s - Vector2(12, 12), Vector2(24, 24)))


func _chip(x: float, y: float, s: String) -> float:
	var w := Ui.width(s, 11, 600) + 9
	var r := Rect2(x - w, y - 12, w, 14)
	_info.draw_rect(r.grow(1.5), Color(Ui.INK, 0.5))
	_info.draw_rect(r, Color(Ui.GOLD, 0.92))
	_info.draw_string(Ui.font(600), Vector2(r.position.x + 4.5, y - 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color("221d14"))
	return x - w


# --- markers -----------------------------------------------------------------

func _at(p: Vector3) -> Vector2:
	var k: float = R / SPANS[zoom]
	return Vector2(p.x - _last.x, p.z - _last.z) * k


func _draw_marks() -> void:
	var p: Node3D = Game.player
	if not is_instance_valid(p):
		return
	var t := get_tree()
	var most := R - 7.0
	for s: Node3D in t.get_nodes_in_group("aetherstone"):
		_pin(_at(s.global_position), "aetherstone", 24.0, most)
	var fight: bool = p.in_combat() if p.has_method("in_combat") else false
	for m: Node3D in t.get_nodes_in_group("monster"):
		if not m.dead and m.visible:
			var q := _at(m.global_position)
			if q.length() < most:
				_dot(q, 3.0 if fight or m == p.target else 2.2, Ui.HUNT if m.get("hunt") == true else Color("e2604a"))
	var mine := {}
	for m: Dictionary in Soc.party():
		if is_instance_valid(m.get("node")):
			mine[m.node] = true
	for a: Node3D in t.get_nodes_in_group("adventurer"):
		if a.visible and not mine.has(a):
			var q := _at(a.global_position)
			if q.length() < most:
				_dot(q, 2.2, Color("8fbde8"))
	for n: Node3D in t.get_nodes_in_group("npc"):
		if not n.visible or n.get("id") == null:
			continue
		var q := _at(n.global_position)
		var mk: String = Game.npc_marker(n.id)
		if mk == "":
			if q.length() < most:
				_dot(q, 2.4, Color("b9cf7e"))
		elif q.length() < most:
			Plates.marker(_marks, _c + q, mk, 0.55)
	for m in mine:
		if m != p:
			var q := _at((m as Node3D).global_position)
			var edge := q.length() > most
			_diamond(q.limit_length(most), 5.0, Color("7fe0f2"), 0.6 if edge else 1.0)
	if not _goal.is_empty():
		var q := _at(_goal.pos)
		if q.length() > most:
			var d := q.normalized()
			var n := d.orthogonal()
			var tip := _c + d * (R - 3.0)
			_marks.draw_colored_polygon(PackedVector2Array([tip + d * 2, tip - d * 14 + n * 8.5, tip - d * 9, tip - d * 14 - n * 8.5]), Color(Ui.INK, 0.85))
			_marks.draw_colored_polygon(PackedVector2Array([tip, tip - d * 12 + n * 6, tip - d * 8.5, tip - d * 12 - n * 6]), Color("f2cf74"))
		else:
			_marks.draw_arc(_c + q, 11, 0, TAU, 28, Color("f2cf74", 0.9), 1.6, true)
	# you: a small pale arrowhead that turns with the body
	var f := float(p.facing)
	var fd := Vector2(sin(f), cos(f))
	var fn := fd.orthogonal()
	_marks.draw_colored_polygon(PackedVector2Array([_c + fd * 10, _c - fd * 7 + fn * 7, _c - fd * 3, _c - fd * 7 - fn * 7]), Color(Ui.INK, 0.9))
	_marks.draw_colored_polygon(PackedVector2Array([_c + fd * 7.6, _c - fd * 5 + fn * 4.8, _c - fd * 2, _c - fd * 5 - fn * 4.8]), Color("9be8ff"))


func _pin(q: Vector2, icon: String, px: float, most: float) -> void:
	if q.length() < most:
		Icons.draw(_marks, icon, Rect2(_c + q - Vector2(px, px) * 0.5, Vector2(px, px)))


func _dot(q: Vector2, r: float, col: Color) -> void:
	_marks.draw_circle(_c + q, r + 1.2, Color(Ui.INK, 0.8), true, -1.0, true)
	_marks.draw_circle(_c + q, r, col, true, -1.0, true)


func _diamond(q: Vector2, r: float, col: Color, a: float) -> void:
	for k: Array in [[r + 1.6, Color(Ui.INK, 0.85 * a)], [r, Color(col, a)]]:
		_marks.draw_colored_polygon(PackedVector2Array([_c + q + Vector2(0, -k[0]), _c + q + Vector2(k[0], 0), _c + q + Vector2(0, k[0]), _c + q + Vector2(-k[0], 0)]), k[1])
