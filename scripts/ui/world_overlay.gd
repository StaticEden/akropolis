class_name WorldOverlay
extends Control
## Everything pinned to the 3D world: nameplates, quest markers, floating numbers. One control, one draw pass.

const MONSTER_RANGE := 42.0
const NPC_RANGE := 46.0
const MARK_RANGE := 130.0
const MAX_NUMBERS := 48

var _numbers: Array[Dictionary] = []
var _vis := {} ## instance id -> {a: alpha, t: next ray, hit: bool}
var _t := 0.0
var _font: Font
var _bold: Font


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)
	_font = UIStyle.font(700)
	_bold = UIStyle.font(800, true)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func add_number(pos: Vector3, amount: int, kind: String) -> void:
	if not bool(SettingsPanel.get_value("damage_numbers")):
		return
	if _numbers.size() >= MAX_NUMBERS:
		_numbers.pop_front()
	var side := 1.0 if _numbers.size() % 2 == 0 else -1.0
	_numbers.append({"p": pos + Vector3(randf_range(-0.25, 0.25), randf_range(0.0, 0.3), randf_range(-0.25, 0.25)), "n": amount, "k": kind,
		"t": 0.0, "dx": side * randf_range(18.0, 58.0), "life": 1.4 if kind in ["crit", "perfect"] else 1.05})


func _process(dt: float) -> void:
	_t += dt
	var i := 0
	while i < _numbers.size():
		_numbers[i].t += dt
		if _numbers[i].t > _numbers[i].life:
			_numbers.remove_at(i)
		else:
			i += 1
	queue_redraw()


func _physics_process(_dt: float) -> void:
	# occlusion rays are spread out: each unit is tested about four times a second
	var cam := get_viewport().get_camera_3d()
	if cam == null or get_tree().paused:
		return
	var now := Time.get_ticks_msec()
	var space := cam.get_world_3d().direct_space_state
	var budget := 6
	for u: Node3D in get_tree().get_nodes_in_group("monster") + get_tree().get_nodes_in_group("npc"):
		if budget <= 0:
			break
		var d := u.global_position.distance_to(cam.global_position)
		if d > 60.0 or not u.visible:
			continue
		var v: Dictionary = _vis.get_or_add(u.get_instance_id(), {"a": 0.0, "t": 0, "hit": false})
		if now < int(v.t):
			continue
		budget -= 1
		v.t = now + 220 + randi() % 60
		var to := u.global_position + Vector3.UP * (float(u.get("height")) * 0.92)
		v.hit = not space.intersect_ray(PhysicsRayQueryParameters3D.create(cam.global_position, to, 1)).is_empty()


func _draw() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var pl: Node3D = Game.player
	var from := pl.global_position if is_instance_valid(pl) else cam.global_position
	var target: Object = pl.get("target") if is_instance_valid(pl) else null
	var plates := bool(SettingsPanel.get_value("nameplates"))
	var dt := get_process_delta_time()
	var todo: Array = []
	for m: Node3D in get_tree().get_nodes_in_group("monster"):
		if not is_instance_valid(m) or m.dead or not m.visible:
			continue
		var d := m.global_position.distance_to(from)
		var is_t := m == target
		if is_t or (plates and d < MONSTER_RANGE):
			todo.append([d, m, true, is_t])
	for n: Node3D in get_tree().get_nodes_in_group("npc"):
		if not is_instance_valid(n) or not n.visible:
			continue
		var d2 := n.global_position.distance_to(from)
		if d2 < MARK_RANGE:
			todo.append([d2, n, false, n == target])
	todo.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	for e in todo:
		var u: Node3D = e[1]
		var h := float(u.get("height")) if u.get("height") != null else 1.8
		var wp := u.global_position + Vector3.UP * (h + 0.35)
		if cam.is_position_behind(wp) or not cam.is_position_in_frustum(wp):
			continue
		var v: Dictionary = _vis.get(u.get_instance_id(), {})
		var goal := 0.0 if bool(v.get("hit", false)) and not e[3] else 1.0
		if not v.is_empty():
			v.a = move_toward(float(v.a), goal, dt * 5.0)
			goal = v.a
		var p := cam.unproject_position(wp).round()
		if e[2]:
			_monster_plate(p, u, float(e[0]), bool(e[3]), goal)
		else:
			_npc_plate(p, u, float(e[0]), goal, plates)
	_pickups(cam, from)
	_objective(cam, from)
	_draw_numbers(cam)
	if _vis.size() > 200:
		_vis.clear()


## Names over things that can be picked up, opened or entered.
func _pickups(cam: Camera3D, from: Vector3) -> void:
	for n: Node3D in get_tree().get_nodes_in_group("pickup"):
		if not n.visible:
			continue
		var d := n.global_position.distance_to(from)
		var far := 60.0 if n.get("kind") == "portal" else 16.0
		if d > far:
			continue
		if n.get("kind") == "chest" and n.get("id") in Game.char.get("chests", []):
			continue
		var wp := n.global_position + Vector3.UP * (4.2 if n.get("kind") == "portal" else 1.9)
		if not cam.is_position_behind(wp):
			_text(_font, cam.unproject_position(wp).round(), String(n.get("display_name")), 19, Color(Color("ffe7a0"), clampf((far - d) / 4.0, 0.0, 1.0)), 9)


var _goal := {}
var _goal_t := 0.0


## Diamond with distance over the current objective, for places and things that carry no marker of their own.
func _objective(cam: Camera3D, from: Vector3) -> void:
	_goal_t -= get_process_delta_time()
	if _goal_t <= 0.0:
		_goal_t = 0.5
		_goal = {}
		var q := QuestGuide.current()
		if q != "" and DB.QUESTS.has(q) and Game.quest_state(q) == "active":
			_goal = QuestGuide.goal(q)
	if _goal.is_empty():
		return
	var d := from.distance_to(_goal.pos)
	if d < 7.0:
		return
	var wp: Vector3 = _goal.pos + Vector3.UP * 3.2
	if cam.is_position_behind(wp):
		return
	var p := cam.unproject_position(wp)
	if not Rect2(Vector2.ZERO, size).grow(-30).has_point(p):
		return
	var y := sin(_t * 3.0) * 3.0
	var k := 13.0
	for w: Array in [[k + 5.0, UIStyle.INK], [k, UIStyle.GOLD], [k - 6.0, UIStyle.INK]]:
		draw_colored_polygon(PackedVector2Array([p + Vector2(0, y - w[0] * 1.2), p + Vector2(w[0], y), p + Vector2(0, y + w[0] * 1.2), p + Vector2(-w[0], y)]), w[1])
	_text(_font, p + Vector2(0, y + 36), String(_goal.get("note", "%d m" % int(d))), 17, Color("ffe9a8"), 8)


func _text(f: Font, c: Vector2, s: String, fs: int, col: Color, outline := 7) -> void:
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var p := c - Vector2(w * 0.5, 0)
	draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, outline, Color(UIStyle.INK, 0.85 * col.a))
	draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)


func _monster_plate(p: Vector2, m: Node3D, d: float, is_t: bool, vis: float) -> void:
	var a := vis * clampf((MONSTER_RANGE - d) / 8.0, 0.0, 1.0)
	if is_t:
		a = 1.0
	if a <= 0.02:
		return
	var hurt: bool = m.hp < m.max_hp - 0.5
	var y := p.y
	if hurt or is_t:
		var w := 132.0 if is_t else 100.0
		var r := Rect2(p.x - w * 0.5, y - 9, w, 9)
		var pl := LacquerBox.slab(r.grow(1.5), 5)
		draw_polyline(LacquerBox.closed(pl), Color(UIStyle.INK, a), 5.0, true)
		draw_colored_polygon(pl, Color(Color("2a1a3c"), a))
		var hw := (w - 3) * clampf(m.hp / m.max_hp, 0, 1)
		if hw > 4.0:
			draw_colored_polygon(LacquerBox.slab(Rect2(r.position + Vector2(0, 0), Vector2(hw + 3, 9)), 4), Color(UIStyle.FOE, a))
			draw_colored_polygon(LacquerBox.slab(Rect2(r.position + Vector2(2, 0), Vector2(hw, 3)), 1.5), Color(Color("ffb09a"), a))
		draw_polyline(LacquerBox.closed(pl), Color(UIStyle.PAPER if is_t else Color("cbbfe6"), a), 2.0 if is_t else 1.5, true)
		var c: Dictionary = m.casting
		if not c.is_empty():
			var cr := Rect2(p.x - w * 0.5, y + 3, w, 6)
			draw_rect(cr, Color(UIStyle.INK, 0.85 * a))
			draw_rect(Rect2(cr.position + Vector2(1, 1), Vector2((w - 2) * clampf(c.t / c.total, 0, 1), 4)), Color(UIStyle.CAST, a))
		y -= 15
	var agg: bool = float(m.data.get("aggro", 0.0)) > 0.0
	var col := Color("ffb09a") if agg or hurt else Color("f5e3b2")
	_text(_font, Vector2(p.x, y - 2), "Lv %d  %s" % [m.level, m.display_name], 20 if is_t else 18, Color(col, a))
	if is_t:
		var b := sin(_t * 5.0) * 4.0
		var q := Vector2(p.x, y - 30 + b)
		var tri := PackedVector2Array([q + Vector2(-13, -11), q + Vector2(13, -11), q + Vector2(0, 7)])
		draw_colored_polygon(tri, UIStyle.INK)
		draw_colored_polygon(PackedVector2Array([q + Vector2(-8.5, -8.5), q + Vector2(8.5, -8.5), q + Vector2(0, 3)]), Color("ff8f6b"))


func _npc_plate(p: Vector2, n: Node3D, d: float, vis: float, plates: bool) -> void:
	var a := vis * clampf((NPC_RANGE - d) / 8.0, 0.0, 1.0)
	var y := p.y
	if plates and a > 0.02:
		_text(_font, Vector2(p.x, y), "<%s>" % n.title if String(n.title) != "" else "", 17, Color("bfe6df", a))
		_text(_font, Vector2(p.x, y - 20), n.display_name, 20, Color("e4fff7", a))
		y -= 42
	var mk: String = Game.npc_marker(n.id)
	if mk != "":
		var bob := sin(_t * 2.6) * 4.0
		draw_marker(self, Vector2(p.x, y - 16 + bob), mk, 1.0 if d < 60 else 0.8, 0.45 + 0.55 * maxf(vis, 0.0))


## Original quest marker: a bronze-rimmed lozenge. Filled gold "!" = new, teal check = turn in, hollow = in progress.
static func draw_marker(ci: CanvasItem, c: Vector2, kind: String, s := 1.0, a := 1.0) -> void:
	var col: Color = {"available": Color("ffcf56"), "ready": Color("5fe0b4"), "active": Color("9d978c")}.get(kind, Color.WHITE)
	var k := 17.0 * s
	var dia := func(r: float) -> PackedVector2Array: return PackedVector2Array([c + Vector2(0, -r * 1.25), c + Vector2(r, 0), c + Vector2(0, r * 1.25), c + Vector2(-r, 0)])
	ci.draw_colored_polygon(dia.call(k + 4 * s), Color(UIStyle.INK, 0.8 * a))
	ci.draw_colored_polygon(dia.call(k), Color(col, a))
	ci.draw_colored_polygon(dia.call(k - 3.5 * s), Color(col.darkened(0.78), a))
	var g := Color(col.lightened(0.25), a)
	if kind == "ready":
		ci.draw_polyline(PackedVector2Array([c + Vector2(-6, 0) * s, c + Vector2(-1.5, 5.5) * s, c + Vector2(6.5, -6) * s]), g, 3.6 * s, true)
	elif kind == "available":
		ci.draw_colored_polygon(PackedVector2Array([c + Vector2(-3.4, -11) * s, c + Vector2(3.4, -11) * s, c + Vector2(1.7, 3) * s, c + Vector2(-1.7, 3) * s]), g)
		ci.draw_circle(c + Vector2(0, 7.5) * s, 2.6 * s, g, true, -1.0, true)
	else:
		for i in 3:
			ci.draw_circle(c + Vector2((i - 1) * 5.6, 0) * s, 2.1 * s, g, true, -1.0, true)


func _draw_numbers(cam: Camera3D) -> void:
	for n in _numbers:
		if cam.is_position_behind(n.p):
			continue
		var t: float = n.t
		var life: float = n.life
		var k: String = n.k
		var p := cam.unproject_position(n.p)
		var a := clampf((life - t) / 0.35, 0.0, 1.0)
		var pop := 1.0 + maxf(0.0, 1.0 - t / 0.13) * (0.9 if k == "crit" else 0.45)
		var rise := 78.0 * (1.0 - pow(1.0 - t / life, 2.2))
		var col := Color("fff6e0")
		var fs := 30
		var s := UIStyle.num(n.n)
		var off := Vector2(n.dx, -rise)
		match k:
			"crit":
				col = Color("ffd257"); fs = 44; s += "!"
			"hurt":
				col = Color("ff7d66"); fs = 32; off = Vector2(n.dx * 1.2, rise * 0.55)
			"heal":
				col = Color("8ff09a"); fs = 30; s = "+" + s; off.x *= 0.5
			"dot":
				col = Color("d9a2ff"); fs = 25
			"miss":
				col = Color("d5dbe6"); fs = 26; s = "Immune"
			"perfect":
				col = Color("7ff5e6"); fs = 42; s = "Perfect dodge!"; off.x = 0.0
		fs = int(fs * pop)
		if k == "crit": # comic impact star behind the number
			HudParts.star(self, p + off + Vector2(0, -fs * 0.35), fs * 1.45, Color("ff5a4a", a * 0.9), 0.2 + float(n.dx), 9, 0.62)
			HudParts.star(self, p + off + Vector2(0, -fs * 0.35), fs * 1.15, Color("fff3da", a * 0.95), 0.2 + float(n.dx), 9, 0.62)
			_text(_bold, p + off, s, fs, Color(Color("ff4a3a"), a), 6)
			continue
		_text(_bold, p + off, s, fs, Color(col, a), 9)
