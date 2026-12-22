class_name ModelView
extends SubViewportContainer
## A CharacterModel (or a pet, mount, monster) in its own small lit world. Drag to rotate, wheel to zoom.
## `bust()` turns it into a living portrait; set `fps` to redraw it at a hand-drawn rate instead of every frame.

var model: CharacterModel
var prop: Node3D ## pet / mount / monster shown instead of or beside the character
var spin := true
var fps := 0.0 ## 0 = every frame
var _vp: SubViewport
var _pivot: Node3D
var _cam: Camera3D
var _sun: DirectionalLight3D
var _drag := false
var _yaw := 0.35
var _zoom := 1.0
var _idle := 0.0
var _tick := 0.0
var _fixed := false
var _face := ""


func _init(px := Vector2(360, 520)) -> void:
	custom_minimum_size = px
	stretch = true
	mouse_filter = MOUSE_FILTER_STOP
	_vp = SubViewport.new()
	_vp.own_world_3d = true
	_vp.transparent_bg = true
	_vp.msaa_3d = Viewport.MSAA_4X
	_vp.handle_input_locally = false
	_vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	add_child(_vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.09, 0.08, 0.12, 0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("9a94d4")
	env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	_vp.add_child(we)
	_sun = DirectionalLight3D.new()
	_sun.rotation_degrees = Vector3(-34, 34, 0)
	_sun.light_color = Color("fff3dc")
	_sun.light_energy = 1.4
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 12
	_vp.add_child(_sun)
	var rim := DirectionalLight3D.new()
	rim.rotation_degrees = Vector3(-16, -152, 0)
	rim.light_color = Color("9fd0ff")
	rim.light_energy = 0.5
	_vp.add_child(rim)
	_pivot = Node3D.new()
	_vp.add_child(_pivot)
	_cam = Camera3D.new()
	_cam.fov = 26
	_vp.add_child(_cam)


func _ready() -> void:
	if not _fixed:
		_frame()


func set_zoom(z: float) -> void:
	_zoom = z
	_frame()


func set_yaw(y: float, snap := false) -> void:
	_yaw = y
	_idle = 0.0
	if snap:
		_pivot.rotation.y = y


func _frame() -> void:
	var d := 5.0 / _zoom
	var y := lerpf(0.93, 1.5, clampf((_zoom - 1.0) / 1.4, 0.0, 1.0))
	_cam.look_at_from_position(Vector3(0, y + 0.12, d), Vector3(0, y, 0))


## Fixed framing: `mid` is the height looked at, `dist` the camera distance, `side` shifts the figure in frame.
func bust(mid := 1.5, dist := 2.1, fov := 22.0, yaw := 0.3, side := 0.0) -> void:
	_fixed = true
	spin = false
	mouse_filter = MOUSE_FILTER_IGNORE
	_yaw = yaw
	_pivot.rotation.y = yaw
	_cam.fov = fov
	var k := model.scale.y if model else 1.0
	_cam.look_at_from_position(Vector3(0, mid * k + 0.03, dist), Vector3(0, mid * k, 0))
	_cam.h_offset = side


## Tight framing on head and shoulders.
func portrait() -> void:
	bust(1.55, 2.1, 20.0, 0.3)


func show_character(look: Dictionary, items: Dictionary, cos := {}) -> void:
	if model == null:
		model = CharacterModel.new()
		_pivot.add_child(model)
	model.setup(look)
	model.set_equipment(items)
	if model.has_method("set_cosmetics") and not cos.is_empty():
		model.call("set_cosmetics", cos)
	model.play("idle")
	if _face != "":
		face(_face)


## `a` is what Game.appearance() / Game.cos_try() return.
func show_look(a: Dictionary) -> void:
	show_character(a.get("look", {}), a.get("equipment", {}), a.get("cosmetics", {}))


## The player as they look right now.
func show_player() -> void:
	show_look(player_look())


static func player_look(over := {}) -> Dictionary:
	if Game.has_method("appearance") and Game.char.has("cos"):
		return Game.call("appearance", over)
	return {"look": Game.char, "equipment": InventoryWindow.equipped(), "cosmetics": {}}


## An npc as the world shows them. Unknown ids (or "player") fall back to the hero.
func show_npc(id: String) -> void:
	var n: Dictionary = DB.NPCS.get(id, {})
	if n.is_empty() or (n.get("look", {}) as Dictionary).is_empty():
		show_player()
		return
	var eq := {}
	for s in ["head", "body", "hands", "legs", "feet"]:
		if s == "head" and n.get("no_head", false):
			continue
		var m := "%s_%s" % [n.get("gear", ""), s]
		var it: Dictionary = DB.ITEMS.get(m, {}).duplicate()
		if it.is_empty() and ResourceLoader.exists("res://assets/models/gear/%s.glb" % m) and Game.has_method("_piece"):
			var dy: Array = Game.COS_DYES.get(n.gear, ["ffffff", "ffffff"])
			it = Game.call("_piece", m, s, dy.map(func(x: String) -> Color: return Color(x)))
		if it.is_empty():
			continue
		if n.has("dye"):
			it.dye = n.dye
		eq[s] = it
	show_character(n.look, eq)


func face(f: String) -> void:
	_face = f
	if model and model.has_method("set_face"):
		model.call("set_face", f)


## Pets, mounts, monsters. Scaled so the longest side fills the view.
func show_prop(path: String, anim := "idle") -> bool:
	clear_prop()
	if model:
		model.visible = false
	if not ResourceLoader.exists(path):
		return false
	prop = (load(path) as PackedScene).instantiate()
	Toon.toonify(prop)
	_pivot.add_child(prop)
	var box := AABB()
	var first := true
	for m: MeshInstance3D in prop.find_children("*", "MeshInstance3D", true, false):
		var b := _to_root(m) * m.get_aabb()
		box = b if first else box.merge(b)
		first = false
	var s := maxf(box.size.y, maxf(box.size.x, box.size.z) * 0.72)
	if s > 0.001:
		prop.scale = Vector3.ONE * (1.75 / s)
		prop.position = Vector3(0, 0.95, 0) - box.get_center() * (1.75 / s)
	var ap: AnimationPlayer = CharacterModel.find_type(prop, "AnimationPlayer")
	if ap:
		for a in ap.get_animation_list():
			if String(a).get_file() == anim:
				ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
				ap.play(a)
	return true


func _to_root(n: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var c: Node = n
	while c != prop and c is Node3D:
		t = (c as Node3D).transform * t
		c = c.get_parent()
	return t


func clear_prop() -> void:
	if prop:
		prop.queue_free()
		prop = null
	if model:
		model.visible = true


func set_items(items: Dictionary) -> void:
	if model:
		model.set_equipment(items)
		model.play("idle")


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	if fps > 0.0:
		_tick -= dt
		if _tick <= 0.0:
			_tick = 1.0 / fps
			_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	_idle += dt
	if _fixed and not _drag:
		_pivot.rotation.y = lerp_angle(_pivot.rotation.y, _yaw, 1.0 - exp(-8.0 * dt))
		return
	if spin and not _drag and _idle > 6.0:
		_yaw += dt * 0.25
	_pivot.rotation.y = lerp_angle(_pivot.rotation.y, _yaw, 1.0 - exp(-14.0 * dt))


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			_drag = e.pressed
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			_zoom = clampf(_zoom * (1.1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 0.91), 1.0, 2.6)
			_frame()
		accept_event()
	elif e is InputEventMouseMotion and _drag:
		_idle = 0.0
		_yaw += e.relative.x * 0.011
		accept_event()
