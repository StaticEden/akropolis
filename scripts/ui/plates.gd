class_name Plates
extends Control
## Everything that hangs over people and things in the world: names, titles, guild tags, life lines, quest marks.
## Each plate is a node that is drawn once and then only moved, so a full plaza costs next to nothing.
## Closest first, a limited number, pushed apart when they would cover each other, none through walls.

const RANGE := {"player": 34.0, "party": 60.0, "npc": 40.0, "foe": 44.0, "hunt": 90.0, "pet": 9.0, "self": 60.0}
const MAX := 26
const MARK_RANGE := 130.0

var _pool: Array[Plate] = []
var _use := {}      ## instance id -> Plate
var _seen := {}     ## instance id -> [blocked, next check ms]
var _todo: Array = []
var _scan := 0.0
var _marks: Control
var _goal := {}
var _goal_t := 0.0
var _sig := ""


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)
	_marks = Control.new()
	_marks.mouse_filter = MOUSE_FILTER_IGNORE
	_marks.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_marks.draw.connect(_draw_goal)
	add_child(_marks)


func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	var pl: Node3D = Game.player
	if cam == null or not is_instance_valid(pl):
		return
	_scan -= dt
	if _scan <= 0.0:
		_scan = 0.25
		_collect(cam, pl)
	var rects: Array[Rect2] = []
	for e: Array in _todo:
		if not is_instance_valid(e[1]):
			continue
		var u: Node3D = e[1]
		var p: Plate = _use.get(u.get_instance_id())
		if p == null:
			continue
		var wp: Vector3 = u.global_position + Vector3.UP * (e[2] as float)
		var on: bool = u.is_visible_in_tree() and not cam.is_position_behind(wp) and cam.is_position_in_frustum(wp)
		var seen: Array = _seen.get(u.get_instance_id(), [false, 0])
		var is_t: bool = u == pl.target
		var goal := 0.0 if not on or seen[0] and not is_t else p.want
		if is_t and on:
			goal = 1.0
		if p.modulate.a != goal:
			p.modulate.a = move_toward(p.modulate.a, goal, dt * 5.0)
		p.visible = on and p.modulate.a > 0.02
		if not p.visible:
			continue
		p.refresh(is_t)
		var at := cam.unproject_position(wp)
		# push up until it touches nothing that is closer
		var r := Rect2(at + p.box.position, p.box.size)
		var lift := 0.0
		for o in rects:
			if r.intersects(o):
				var up := r.end.y - o.position.y + 1.0
				lift += up
				r.position.y -= up
		rects.append(r)
		p.lift = lerpf(p.lift, lift, 1.0 - exp(-dt * 10.0)) if absf(lift - p.lift) > 0.5 else lift
		p.position = (at - Vector2(0, p.lift)).round()
	_place_goal(cam, pl, dt)


func _collect(cam: Camera3D, pl: Node3D) -> void:
	var on := bool(SettingsPanel.get_value("nameplates"))
	var from := pl.global_position
	var t := get_tree()
	var l: Array = []
	var party := {}
	var own := bool(SettingsPanel.get_value("own_plate"))
	for m: Dictionary in Soc.party():
		if is_instance_valid(m.get("node")):
			party[m.node] = true
	for g: Array in [["monster", "foe"], ["adventurer", "player"], ["npc", "npc"], ["pet", "pet"], ["player", "self"]]:
		for n: Node in t.get_nodes_in_group(g[0]):
			if not (n is Node3D) or not (n as Node3D).visible or n.get("dead") == true or n.get("display_name") == null:
				continue
			var rel: String = g[1]
			if rel == "self" and not own:
				continue
			if rel == "foe":
				rel = Soc.relation(n)
			elif party.has(n) and rel != "self":
				rel = "party"
			var d: float = (n as Node3D).global_position.distance_to(from)
			var mark := ""
			if rel == "npc" and d < MARK_RANGE and n.get("id") != null:
				mark = Game.npc_marker(n.id)
			var is_t: bool = n == pl.target
			var far: float = RANGE[rel]
			if (d > far or not on) and mark == "" and not is_t:
				continue
			var h: float = (float(n.get("height")) if n.get("height") != null else 1.8) + 0.32
			if n.get("mounted") == true:
				h += 0.9
			var rank := d - (1000.0 if is_t else 0.0) - (200.0 if rel == "hunt" else (100.0 if rel == "party" else (30.0 if mark != "" else 0.0)))
			l.append([rank, n, h, rel, d, mark, far])
	for n: Node3D in t.get_nodes_in_group("pickup"):
		var portal: bool = n.get("kind") == "portal"
		var d := n.global_position.distance_to(from)
		if not n.visible or d > (60.0 if portal else 14.0) or n.get("kind") == "chest" and n.get("id") in Game.char.get("chests", []):
			continue
		l.append([d, n, 4.2 if portal else 1.5, "thing", d, "", 60.0 if portal else 14.0])
	l.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	if l.size() > MAX:
		l.resize(MAX)
	# free plates of whoever left, hand them to whoever came
	var ids := {}
	for e: Array in l:
		ids[e[1].get_instance_id()] = true
	for k in _use.keys():
		if not ids.has(k):
			var p: Plate = _use[k]
			p.visible = false
			p.unit = null
			_pool.append(p)
			_use.erase(k)
			_seen.erase(k)
	var space := cam.get_world_3d().direct_space_state
	var now := Time.get_ticks_msec()
	for e: Array in l:
		var k: int = e[1].get_instance_id()
		var p: Plate = _use.get(k)
		if p == null:
			p = _pool.pop_back() if not _pool.is_empty() else Plate.new()
			if p.get_parent() == null:
				add_child(p)
			p.modulate.a = 0.0
			p.lift = 0.0
			p.sig = ""
			_use[k] = p
		p.unit = e[1]
		p.rel = e[3]
		if e[3] == "self":
			p.own_title = Game.title()
			p.own_tag = String(Soc.guild().get("tag", ""))
		p.mark = e[5]
		p.near = e[4] < 24.0
		p.want = clampf((float(e[6]) - float(e[4])) / 7.0, 0.0, 1.0) if e[5] == "" else 1.0
		p.names = e[4] < e[6] and on or e[1] == pl.target
	_todo = l
	_seen_check(space, cam, now)


func _seen_check(space: PhysicsDirectSpaceState3D, cam: Camera3D, now: int) -> void:
	if not Engine.is_in_physics_frame(): # rays belong to the physics step; ask for one
		if not get_tree().physics_frame.is_connected(_rays):
			get_tree().physics_frame.connect(_rays, CONNECT_ONE_SHOT)
		return


func _rays() -> void:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	if cam == null:
		return
	var space := cam.get_world_3d().direct_space_state
	var now := Time.get_ticks_msec()
	var left := 8
	for e: Array in _todo:
		if left <= 0:
			break
		if not is_instance_valid(e[1]):
			continue
		var k: int = e[1].get_instance_id()
		var s: Array = _seen.get_or_add(k, [false, 0])
		if now < s[1]:
			continue
		left -= 1
		s[1] = now + 350 + randi() % 120
		var to: Vector3 = e[1].global_position + Vector3.UP * (e[2] as float - 0.4)
		var q := PhysicsRayQueryParameters3D.create(cam.global_position, to, 1)
		if e[1] is CollisionObject3D:
			q.exclude = [(e[1] as CollisionObject3D).get_rid()]
		s[0] = not space.intersect_ray(q).is_empty()


# --- where the story wants you --------------------------------------------------

func _place_goal(cam: Camera3D, pl: Node3D, dt: float) -> void:
	_goal_t -= dt
	if _goal_t <= 0.0:
		_goal_t = 0.5
		_goal = {}
		var q := QuestGuide.current()
		if q != "" and DB.QUESTS.has(q) and Game.quest_state(q) == "active":
			_goal = QuestGuide.goal(q)
	if _goal.is_empty():
		_marks.visible = false
		return
	var d := pl.global_position.distance_to(_goal.pos)
	var wp: Vector3 = _goal.pos + Vector3.UP * 3.0
	var at := cam.unproject_position(wp)
	_marks.visible = d > 7.0 and not cam.is_position_behind(wp) and Rect2(Vector2.ZERO, size).grow(-30).has_point(at)
	if _marks.visible:
		_marks.position = at.round()
		var s := String(_goal.get("note", "%d m" % int(d)))
		if s != _sig:
			_sig = s
			_marks.queue_redraw()


func _draw_goal() -> void:
	for k: Array in [[13.0, Color(Ui.INK, 0.75)], [10.5, Color("f0cd78")], [8.0, Color(Ui.INK, 0.85)], [3.4, Color("f0cd78")]]:
		_marks.draw_colored_polygon(PackedVector2Array([Vector2(0, -k[0]), Vector2(k[0], 0), Vector2(0, k[0]), Vector2(-k[0], 0)]), k[1])
	Ui.text(_marks, Vector2(0, 29), _sig, 14, Ui.GOLD, 500, 0)


## Quest mark: a small engraved seal. available = column of light, ready = tick, active = three dots, hunt = crossed lines.
static func marker(ci: CanvasItem, c: Vector2, kind: String, s := 1.0, a := 1.0, main := false) -> void:
	var t := Icons.tex("mark_" + ("main" if main and kind == "available" else kind)) if Icons.has("mark_" + kind) else null
	if t:
		var k := 34.0 * s
		ci.draw_texture_rect(t, Rect2(c - Vector2(k, k) * 0.5, Vector2(k, k)), false, Color(1, 1, 1, a))
		return
	var col: Color = {"available": Color("ecc868"), "ready": Color("9fd68a"), "active": Color("a9a69c"), "hunt": Ui.HUNT}.get(kind, Color.WHITE)
	ci.draw_circle(c, 13 * s, Color(Ui.INK, 0.8 * a), true, -1, true)
	ci.draw_arc(c, 11.5 * s, 0, TAU, 30, Color(col, a), 2.2 * s, true)


class Plate extends Control:
	var unit: Node3D
	var rel := "npc"
	var mark := ""
	var near := true
	var names := true
	var want := 1.0
	var lift := 0.0
	var sig := ""
	var box := Rect2(-60, -40, 120, 40)
	var own_title := ""
	var own_tag := ""
	var _t := false

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func refresh(is_t: bool) -> void:
		var hp := -1
		if (rel == "foe" or rel == "hunt") and unit.get("max_hp") != null and (is_t or unit.hp < unit.max_hp - 0.5):
			hp = ceili(100.0 * unit.hp / maxf(unit.max_hp, 1.0))
		var ct := 0
		if hp >= 0 and not (unit.casting as Dictionary).is_empty():
			ct = int(60.0 * float(unit.casting.t) / maxf(0.01, float(unit.casting.total)))
		var s := "%s|%s|%s|%d|%d|%s|%s|%s|%s" % [unit.display_name, rel, mark, hp, ct, is_t, near, names, own_title + own_tag if rel == "self" else unit.get("status_icon")]
		if s == sig:
			return
		sig = s
		_t = is_t
		# measure once
		var w := 40.0
		var h := 0.0
		if names:
			w = Ui.width(_name(), 16) + 12
			h = 19.0
			var tl := _title()
			if tl != "":
				w = maxf(w, Ui.width(tl, 15) + 8)
				h += 18.0
			if hp >= 0:
				h += 8.0
		if mark != "":
			h += 34.0
		box = Rect2(-w * 0.5, -h, w, h)
		queue_redraw()

	func _name() -> String:
		var n := String(unit.display_name)
		if (rel == "foe" or rel == "hunt") and unit.get("level") != null:
			return "Lv%d  %s" % [int(unit.level), n]
		var tag: Variant = own_tag if rel == "self" else unit.get("tag")
		return n + (" «%s»" % tag if tag is String and tag != "" else "")

	func _title() -> String:
		if rel in ["foe", "hunt", "thing"] or not near and rel != "party" and rel != "self":
			return ""
		var t: Variant = own_title if rel == "self" else unit.get("title")
		if rel == "pet":
			t = unit.get("owner_name")
		return "‹%s›" % t if t is String and t != "" else ""

	func _draw() -> void:
		if not is_instance_valid(unit):
			return
		var y := -3.0
		if names:
			var col := Color("ecdcae") if rel == "thing" else Soc.color(rel)
			if rel == "foe" and unit.get("data") is Dictionary and float(unit.data.get("aggro", 1.0)) <= 0.0 and unit.hp >= unit.max_hp:
				col = Color("ecd9a4") # minds its own business until hit
			if _t:
				col = col.lightened(0.25)
			var hp: bool = (rel == "foe" or rel == "hunt") and unit.get("max_hp") != null and (_t or unit.hp < unit.max_hp - 0.5)
			if hp:
				var w := 118.0 if _t else 88.0
				var c: Dictionary = unit.casting
				if not c.is_empty():
					Ui.bar(self, Rect2(-w * 0.5, y + 3, w, 2), clampf(float(c.t) / maxf(0.01, float(c.total)), 0, 1), Ui.CAST)
				Ui.bar(self, Rect2(-w * 0.5, y - 4, w, 4), clampf(unit.hp / maxf(unit.max_hp, 1.0), 0, 1), col)
				y -= 10.0
			var tl := _title()
			var nm := _name()
			if tl != "":
				Ui.text(self, Vector2(0, y), tl, 15, col, 500, 0, false, 1.1)
				y -= 18.0
			var wn := Ui.width(nm, 16)
			Ui.text(self, Vector2(0, y), nm, 16, col, 500, 0, false, 1.15)
			var si: Variant = unit.get("status_icon")
			if si is String and si != "":
				var id: String = si if Icons.has(si) else "stat_" + si
				Icons.draw(self, id, Rect2(-wn * 0.5 - 19, y - 14, 17, 17))
			y -= 18.0
		if mark != "":
			Plates.marker(self, Vector2(0, y - 15), mark, 1.0)
