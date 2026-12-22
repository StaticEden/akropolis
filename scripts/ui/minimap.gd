class_name Minimap
extends Control
## Round, camera-aligned minimap with compass letters, zone name and an edge arrow to the current quest.

const R := 104.0
const SPAN := 62.0 ## metres from centre to rim

var _goal := {}
var _goal_t := 0.0
var _zone: Label
var _dist: Label


func _init() -> void:
	custom_minimum_size = Vector2(R * 2 + 24, R * 2 + 66)
	mouse_filter = MOUSE_FILTER_IGNORE
	_zone = UIStyle.world_label("", UIStyle.S_BODY, UIStyle.IVORY, 700, true)
	_zone.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_zone.position = Vector2(-60, R * 2 + 26)
	_zone.size = Vector2(R * 2 + 144, 28)
	add_child(_zone)


func _process(dt: float) -> void:
	_goal_t -= dt
	if _goal_t <= 0.0:
		_goal_t = 0.4
		var q := QuestGuide.current()
		_goal = QuestGuide.goal(q) if q != "" else {}
	_zone.text = Game.ZONE_NAMES.get(Game.zone, "")
	queue_redraw()


func _draw() -> void:
	var c := Vector2(size.x * 0.5, R + 12)
	draw_circle(c, R + 9, UIStyle.INK, true, -1.0, true)
	var pl: Node3D = Game.player
	if not is_instance_valid(pl):
		return
	var yaw := float(pl.get("cam_yaw")) if pl.get("cam_yaw") != null else 0.0
	var o := pl.global_position
	# terrain disc, rotated through its UVs
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	for i in 48:
		var d := Vector2.from_angle(TAU * i / 48.0)
		pts.append(c + d * R)
		var w := (d * SPAN).rotated(-yaw)
		uvs.append(MapBaker.to_uv(o + Vector3(w.x, 0, w.y)))
	if MapBaker.texture:
		draw_colored_polygon(pts, Color.WHITE, uvs, MapBaker.texture)
	else:
		draw_colored_polygon(pts, Color("3a4a4c"))
	for s: Node3D in get_tree().get_nodes_in_group("aetherstone"):
		_blip(c, o, yaw, s.global_position, "stone")
	for m: Node3D in get_tree().get_nodes_in_group("monster"):
		if not m.dead and m.visible and m.global_position.distance_squared_to(o) < SPAN * SPAN:
			_blip(c, o, yaw, m.global_position, "target" if m == pl.get("target") else "monster")
	for n: Node3D in get_tree().get_nodes_in_group("npc"):
		var mk: String = Game.npc_marker(n.id)
		if n.global_position.distance_squared_to(o) < SPAN * SPAN:
			_blip(c, o, yaw, n.global_position, "npc" if mk == "" else mk)
	for u: Node3D in get_tree().get_nodes_in_group("pickup"):
		if u.visible and u.get("kind") == "object" and u.global_position.distance_squared_to(o) < SPAN * SPAN:
			_blip(c, o, yaw, u.global_position, "pickup")
	# rim
	draw_arc(c, R + 3.0, 0, TAU, 72, UIStyle.BRONZE_HI, 6.0, true)
	draw_arc(c, R - 1.0, 0, TAU, 72, UIStyle.INK, 2.0, true)
	for i in 24: # ticks turn with the camera
		var td := Vector2.from_angle(TAU * i / 24.0 + yaw)
		draw_line(c + td * (R + 1.0), c + td * (R + 5.0), UIStyle.INK, 2.0, true)
	var f := UIStyle.font(700, true)
	for k: Array in [["N", Vector2(0, -1)], ["E", Vector2(1, 0)], ["S", Vector2(0, 1)], ["W", Vector2(-1, 0)]]:
		var dir := (k[1] as Vector2).rotated(yaw)
		var p := c + dir * (R + 2)
		draw_circle(p, 14, UIStyle.INK, true, -1.0, true)
		draw_circle(p, 11.5, UIStyle.CORAL if k[0] == "N" else UIStyle.LACQUER_HI, true, -1.0, true)
		var w2 := f.get_string_size(k[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		draw_string(f, p + Vector2(-w2 * 0.5, 6), k[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIStyle.PAPER)
	# quest arrow
	if not _goal.is_empty():
		var v := Vector2(_goal.pos.x - o.x, _goal.pos.z - o.z)
		if v.length() > SPAN * 0.92:
			var d2 := v.normalized().rotated(yaw)
			var tip := c + d2 * (R - 6)
			var n2 := d2.orthogonal()
			draw_colored_polygon(PackedVector2Array([tip + d2 * 2, tip - d2 * 22 + n2 * 13, tip - d2 * 16, tip - d2 * 22 - n2 * 13]), UIStyle.INK)
			draw_colored_polygon(PackedVector2Array([tip - d2 * 2, tip - d2 * 19 + n2 * 9, tip - d2 * 15, tip - d2 * 19 - n2 * 9]), Color("ffcf56"))
		else:
			var gp := c + v.rotated(yaw) / SPAN * R
			draw_arc(gp, 13 + sin(Time.get_ticks_msec() * 0.005) * 2.0, 0, TAU, 28, Color("ffcf56"), 2.0, true)
	# player: a wedge that shows where the character faces
	var face := float(pl.get("facing")) if pl.get("facing") != null else 0.0
	var fd := Vector2(sin(face), cos(face)).rotated(yaw)
	var fn := fd.orthogonal()
	draw_colored_polygon(PackedVector2Array([c + fd * 13, c - fd * 9 + fn * 9, c - fd * 4, c - fd * 9 - fn * 9]), UIStyle.INK)
	draw_colored_polygon(PackedVector2Array([c + fd * 9.5, c - fd * 6.5 + fn * 6, c - fd * 2.5, c - fd * 6.5 - fn * 6]), Color("fff7e2"))


func _blip(c: Vector2, o: Vector3, yaw: float, p: Vector3, kind: String) -> void:
	var v := Vector2(p.x - o.x, p.z - o.z)
	if v.length() > SPAN * 0.94:
		return
	var q := c + v.rotated(yaw) / SPAN * R
	match kind:
		"monster": _dot(q, 4.0, UIStyle.FOE)
		"target": _dot(q, 6.0, Color("ff9a6b"))
		"npc": _dot(q, 4.5, Color("a9efd8"))
		"pickup": HudParts.star(self, q, 9.0, UIStyle.INK); HudParts.star(self, q, 6.0, Color("ffe27a"))
		"stone": Icons.draw(self, "aetherstone", Rect2(q - Vector2(12, 12), Vector2(24, 24)))
		_: WorldOverlay.draw_marker(self, q, kind, 0.62)


func _dot(q: Vector2, r: float, col: Color) -> void:
	draw_circle(q, r + 1.8, UIStyle.INK, true, -1.0, true)
	draw_circle(q, r, col, true, -1.0, true)
