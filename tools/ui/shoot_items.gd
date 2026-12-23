extends Node
## Photographs items for their icons: gear, weapons, hair, things worn, companions, mounts, each from the model the game really shows.
## gl res://tools/ui/shoot_items.tscn -- out=/some/dir [only=gear,weapon,hair,cos,pet,mount] [match=ronin]
## Then: python3 tools/ui/frame_items.py /some/dir assets/icons

const PX := 320
const SHOTS := {"head": 0.55, "body": 0.45, "hands": 0.75, "legs": 0.40, "feet": 0.85} ## which way each piece is turned
var out := "/tmp/items"
var only: PackedStringArray = []
var match_ := ""
var vp: SubViewport
var cam: Camera3D
var piv: Node3D
var count := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("out="): out = a.substr(4)
		elif a.begins_with("only="): only = a.substr(5).split(",")
		elif a.begins_with("match="): match_ = a.substr(6)
	DirAccess.make_dir_recursive_absolute(out)
	vp = SubViewport.new()
	vp.own_world_3d = true
	vp.size = Vector2i(PX, PX)
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var mv := ModelView.new() # borrow its studio
	add_child(mv)
	for c in mv._vp.get_children():
		if c is WorldEnvironment or c is DirectionalLight3D:
			c.reparent(vp)
	mv.queue_free()
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	vp.add_child(cam)
	piv = Node3D.new()
	vp.add_child(piv)
	await _all()
	print("SHOT all ", count)
	get_tree().quit()


func _want(k: String, id: String) -> bool:
	if FileAccess.file_exists("%s/%s.png" % [out, id]): # already taken: a stopped run goes on where it was
		return false
	return (only.is_empty() or only.has(k)) and (match_ == "" or match_ in id)


func _all() -> void:
	var look := {"race": "akropolitan", "sex": "m", "build": 0.45, "height": 1.0, "hair": 0, "skin": Color("c99a72"), "hair_color": Color("3a2a1e"), "eye_color": Color("6b4a28"), "accent": Color("a5865a")}
	var done := {}
	for id in DB.ITEMS:
		var it: Dictionary = DB.ITEMS[id]
		if it.slot in SHOTS and not done.has(it.icon) and _want("gear", it.icon):
			done[it.icon] = true
			if not ResourceLoader.exists("res://assets/models/gear/%s_m.glb" % it.model) and not ResourceLoader.exists("res://assets/models/gear/%s.glb" % it.model):
				continue
			await _gear(it.icon, look, {it.slot: it}, it.slot)
	for id in DB.COSMETICS:
		var c: Dictionary = DB.COSMETICS[id]
		if c.kind == "outfit" and _want("cos", c.icon):
			var eq := {}
			for s in ["head", "body", "hands", "legs", "feet"]:
				var m := "%s_%s" % [c.model, s]
				eq[s] = DB.ITEMS[m] if DB.ITEMS.has(m) else Game._piece(m, s, Game.COS_DYES.get(c.model, ["ffffff", "ffffff"]).map(func(x: String) -> Color: return Color(x)))
			await _person(c.icon, look, eq, 0.95, 1.86, 0.4)
		elif c.kind in ["head", "back"] and c.model != "" and _want("cos", c.icon):
			await _thing(c.icon, "res://assets/models/cosmetics/%s.glb" % c.model, 0.5 if c.kind == "head" else 2.7, 0.0)
		elif c.kind == "haircolor" and _want("hair", c.icon):
			var l := look.duplicate()
			l.hair = 8
			l.hair_color = Color(c.color)
			await _person(c.icon, l, {}, 1.68, 0.40, 2.3)
		elif c.kind == "pet" and _want("pet", c.icon):
			await _thing(c.icon, "res://assets/models/pets/%s.glb" % c.model, 0.55, 0.0)
		elif c.kind == "mount" and _want("mount", c.icon):
			await _thing(c.icon, "res://assets/models/mounts/%s.glb" % c.model, 0.75, 0.0)
	for w in DB.WEAPONS:
		var m: String = DB.WEAPONS[w][4]
		if not done.has(m) and _want("weapon", m):
			done[m] = true
			await _thing(m, "res://assets/models/weapons/%s.glb" % m, 0.35, -0.72)
	for i in CharacterModel.HAIR_COUNT:
		if _want("hair", "cos_hair_%02d" % (i + 1)):
			var l := look.duplicate()
			l.hair = i + 1
			await _person("cos_hair_%02d" % (i + 1), l, {}, 1.66, 0.44, 0.55)


func _clear() -> void:
	for c in piv.get_children():
		piv.remove_child(c)
		c.queue_free()
	piv.rotation = Vector3.ZERO


func _snap(id: String) -> void:
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png("%s/%s.png" % [out, id])
	count += 1


func _look(y: float, s: float) -> void:
	cam.size = s
	cam.look_at_from_position(Vector3(0, y + 0.35, 4.0), Vector3(0, y, 0))


func _person(id: String, look: Dictionary, eq: Dictionary, y: float, s: float, yaw: float) -> CharacterModel:
	_clear()
	var m := CharacterModel.new()
	piv.add_child(m)
	m.setup(look)
	m.set_equipment(eq)
	piv.rotation.y = yaw
	_look(y, s)
	await _snap(id)
	return m


## Only the piece itself, on an invisible wearer.
func _gear(id: String, look: Dictionary, eq: Dictionary, slot: String) -> void:
	_clear()
	var m := CharacterModel.new()
	piv.add_child(m)
	m.setup(look)
	m.set_equipment(eq)
	await get_tree().process_frame
	var keep: Array = m.gear_nodes.get(slot, [])
	for n: Node in m.find_children("*", "MeshInstance3D", true, false):
		n.visible = keep.any(func(k: Node) -> bool: return k == n or k.is_ancestor_of(n))
	piv.rotation.y = SHOTS[slot]
	_look(0.95, 2.2)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := vp.get_texture().get_image()
	var r := im.get_used_rect()
	if r.size.x < 2:
		print("ERROR nothing to see: ", id)
		return
	if slot == "hands": # one glove fills the frame better than two far apart
		var x := r.position.x
		while x < r.end.x and im.get_region(Rect2i(x, r.position.y, 1, r.size.y)).get_used_rect().size.x > 0:
			x += 1
		r = Rect2i(r.position.x, r.position.y, maxi(x - r.position.x, 4), r.size.y)
	var k := 2.2 / PX
	var c := (Vector2(r.position) + Vector2(r.size) * 0.5 - Vector2.ONE * PX * 0.5) * k
	cam.global_position += cam.global_basis.x * c.x - cam.global_basis.y * c.y
	cam.size = maxf(r.size.x, r.size.y) * k * 1.1
	await _snap(id)


func _thing(id: String, path: String, yaw: float, roll: float) -> void:
	if not ResourceLoader.exists(path):
		return
	_clear()
	var n: Node3D = (load(path) as PackedScene).instantiate()
	piv.add_child(n)
	ModelView.dress(n)
	var ap := n.find_children("*", "AnimationPlayer", true, false)
	if not ap.is_empty() and ap[0].has_animation("idle"):
		ap[0].play("idle")
	piv.rotation.y = yaw
	piv.rotation.z = roll
	await get_tree().process_frame
	var box := AABB()
	var first := true
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var b := m.global_transform * m.get_aabb()
		box = b if first else box.merge(b)
		first = false
	var c := box.get_center()
	cam.size = maxf(box.size.x, box.size.y) * (1.06 if roll == 0.0 else 1.0)
	cam.look_at_from_position(c + Vector3(0, 0.3 if roll == 0.0 else 0.0, 1) .normalized() * maxf(6.0, box.size.length() * 2.0), c)
	await _snap(id)
