class_name Pickup
extends Node3D
## Quest objects, star shards, treasure chests, portals. Interacted with through the player's F key.

var kind := "object"   # object, chest, portal
var id := ""
var tier := 0
var entry := ""
var display_name := ""
var _t := randf() * 9.0
var _body: Node3D
var _gone := 0.0

static func make(k: String, i: String, at: Vector3, parent: Node, extra := {}) -> Pickup:
	var p := Pickup.new()
	p.kind = k; p.id = i; p.tier = extra.get("tier", 0); p.entry = extra.get("entry", "")
	parent.add_child(p)
	p.global_position = at
	p.rotation.y = extra.get("yaw", 0.0)
	return p

func _ready() -> void:
	add_to_group("interact")
	add_to_group("pickup")
	match kind:
		"object":
			var o: Dictionary = DB.OBJECTS[id]
			display_name = o["name"]
			_body = _model(id, Color(o["color"]))
		"chest":
			display_name = ["Treasure Chest", "Fine Treasure Chest", "Magnificent Treasure Chest"][tier]
			_body = _chest()
			if id in Game.char["chests"]: _open_lid(true)
		"portal":
			display_name = {"skylands": "The Hesperid Skylands", "eclipse_palace": "The Eclipse Palace", "akropolis": "Akropolis"}.get(id, id)
			_body = Node3D.new()
	add_child(_body)

func _mat(c: Color, glow := 0.0) -> Material:
	var m := StandardMaterial3D.new(); m.albedo_color = c
	if glow > 0.0: m.emission_enabled = true; m.emission = c
	return Toon.material(m, "Glow" if glow > 0.0 else "Primary", c, c if glow > 0.0 else Color.BLACK)

func _part(parent: Node3D, mesh: Mesh, mat: Material, pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = mat; m.position = pos; m.rotation_degrees = rot; m.scale = scl
	parent.add_child(m)
	return m

func _model(i: String, c: Color) -> Node3D:
	var r := Node3D.new()
	var path := "res://assets/models/world/obj_%s.glb" % i
	if ResourceLoader.exists(path):
		var g := (load(path) as PackedScene).instantiate(); Toon.toonify(g); r.add_child(g)
	else:
		match i:
			"star_shard":
				var pm := PrismMesh.new(); pm.size = Vector3(0.34, 0.5, 0.16)
				_part(r, pm, _mat(c, 1.0), Vector3(0, 1.0, 0)); _part(r, pm, _mat(c, 1.0), Vector3(0, 0.86, 0), Vector3(180, 0, 0))
			"wine_jar":
				var s := SphereMesh.new(); s.radius = 0.3; s.height = 0.75
				_part(r, s, _mat(Color("c8643c")), Vector3(0, 0.38, 0))
				var n := CylinderMesh.new(); n.top_radius = 0.14; n.bottom_radius = 0.09; n.height = 0.22; _part(r, n, _mat(Color("e8c89a")), Vector3(0, 0.82, 0))
			"wind_bell":
				var n := CylinderMesh.new(); n.top_radius = 0.1; n.bottom_radius = 0.34; n.height = 0.5; _part(r, n, _mat(Color("e0a93a")), Vector3(0, 1.7, 0))
				var q := CylinderMesh.new(); q.top_radius = 0.07; q.bottom_radius = 0.09; q.height = 2.4
				_part(r, q, _mat(Color("b8443c")), Vector3(-0.7, 1.2, 0)); _part(r, q, _mat(Color("b8443c")), Vector3(0.7, 1.2, 0)); _part(r, q, _mat(Color("b8443c")), Vector3(0, 2.2, 0), Vector3(0, 0, 90), Vector3(1, 0.8, 1))
			_:
				var b := BoxMesh.new(); b.size = Vector3(0.5, 0.3, 0.36) if i != "lost_poster" else Vector3(0.6, 0.85, 0.03)
				_part(r, b, _mat(c), Vector3(0, 0.2 if i != "lost_poster" else 1.4, 0))
	var l := OmniLight3D.new(); l.light_color = c; l.light_energy = 1.2; l.omni_range = 3.0; l.position.y = 1.0; l.distance_fade_enabled = true; l.distance_fade_begin = 25.0
	r.add_child(l)
	return r

var _lid: Node3D
func _chest() -> Node3D:
	var r := Node3D.new()
	var main := [Color("9a5a34"), Color("3a6fae"), Color("6a3fa8")][tier] as Color
	var trim := [Color("d8a24a"), Color("e8edf5"), Color("ffcf4d")][tier] as Color
	var b := BoxMesh.new(); b.size = Vector3(1.1, 0.5, 0.7)
	_part(r, b, _mat(main), Vector3(0, 0.3, 0))
	for x in [-0.42, 0.42]: var bb := BoxMesh.new(); bb.size = Vector3(0.12, 0.54, 0.74); _part(r, bb, _mat(trim), Vector3(x, 0.3, 0))
	_lid = Node3D.new(); _lid.position = Vector3(0, 0.55, -0.35); r.add_child(_lid)
	var c := CylinderMesh.new(); c.top_radius = 0.35; c.bottom_radius = 0.35; c.height = 1.1; c.radial_segments = 20
	_part(_lid, c, _mat(main), Vector3(0, 0, 0.35), Vector3(0, 0, 90), Vector3(0.75, 1, 1))
	for x in [-0.42, 0.42]: var cc := CylinderMesh.new(); cc.top_radius = 0.37; cc.bottom_radius = 0.37; cc.height = 0.12; _part(_lid, cc, _mat(trim), Vector3(x, 0, 0.35), Vector3(0, 0, 90), Vector3(0.75, 1, 1))
	var k := BoxMesh.new(); k.size = Vector3(0.2, 0.24, 0.08); _part(_lid, k, _mat(trim, 0.0), Vector3(0, -0.02, 0.72))
	return r

func _open_lid(now := false) -> void:
	if now: _lid.rotation_degrees.x = -105
	else: create_tween().tween_property(_lid, "rotation_degrees:x", -105.0, 0.5).set_trans(Tween.TRANS_BACK)

func _process(dt: float) -> void:
	_t += dt
	if Engine.get_process_frames() % 10 == 0:
		match kind:
			"object":
				if _gone > 0.0: _gone -= dt * 10.0
				visible = _gone <= 0.0 and (DB.OBJECTS[id].get("free", false) or Game.wants("collect", id))
			"chest": pass
			"portal": pass
	if kind == "object" and visible and id in ["star_shard", "ink_seal"]:
		_body.rotation.y = _t * 1.4
		_body.position.y = sin(_t * 2.0) * 0.12

func hint() -> String:
	match kind:
		"object": return "%s: %s" % [DB.OBJECTS[id]["verb"], display_name]
		"chest": return "" if id in Game.char["chests"] else "Open " + display_name
	return "Enter " + display_name if Game.portal_open(id) else "The gate is asleep"

func interact() -> void:
	match kind:
		"object":
			if _gone > 0.0 or not visible: return
			_gone = 240.0 if DB.OBJECTS[id].get("free", false) else 90.0
			visible = false
			Fx.sparkle(global_position + Vector3.UP, Color(DB.OBJECTS[id]["color"]))
			Sfx.play("bell" if id == "wind_bell" else "coin")
			Game.collect(id)
		"chest":
			if id in Game.char["chests"]: return
			_open_lid()
			Fx.sparkle(global_position + Vector3.UP * 0.8, Color("ffd76a"), true)
			Game.open_chest(id, tier)
		"portal":
			if not Game.portal_open(id): Game.log_line.emit("The gate hums, unfinished.", "error"); return
			Sfx.play("teleport")
			Game.travel(id, entry)
