class_name ModelView
extends SubViewportContainer
## A character (or pet, mount, monster) in its own small studio: warm key, cool rim, dark backdrop.
## Drag to turn, wheel to zoom. `bust()` fixes the framing; `fps` limits how often it is redrawn.

var model: CharacterModel
var prop: Node3D ## pet / mount / monster shown instead of the character
var spin := false
var fps := 0.0 ## 0 = every frame
var pose := "idle"
var _vp: SubViewport
var _pivot: Node3D
var _cam: Camera3D
var _drag := false
var _yaw := 0.32
var _zoom := 1.0
var _lift := 0.0
var _idle := 0.0
var _tick := 0.0
var _fixed := false
var _face := ""
var _shown_weapon := true
var _back: TextureRect

static var _back_tex: GradientTexture2D


func _init(px := Vector2(300, 440), backdrop := true) -> void:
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
	env.background_color = Color(0.10, 0.11, 0.12, 0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	var sky := Sky.new()
	if ResourceLoader.exists("res://assets/textures/env/studio.hdr"): # the studio the characters were tuned in
		var pm := PanoramaSkyMaterial.new()
		pm.panorama = load("res://assets/textures/env/studio.hdr")
		pm.energy_multiplier = 0.35
		sky.sky_material = pm
	else:
		var sm := ProceduralSkyMaterial.new() # a soft box above, dark floor below: gives metal something to reflect
		sm.sky_top_color = Color(0.82, 0.86, 0.94)
		sm.sky_horizon_color = Color(0.30, 0.32, 0.36)
		sm.ground_horizon_color = Color(0.16, 0.15, 0.15)
		sm.ground_bottom_color = Color(0.10, 0.085, 0.075)
		sm.sun_angle_max = 0.0
		sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	env.sky = sky
	env.ambient_light_energy = 0.55
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var we := WorldEnvironment.new()
	we.environment = env
	_vp.add_child(we)
	for l: Array in [[Vector3(-36, 38, 0), Color("ffe9cf"), 1.45, true], [Vector3(-14, -150, 0), Color("a4bce4"), 1.0, false], [Vector3(-8, -52, 0), Color("ffd9b0"), 0.2, false]]:
		var d := DirectionalLight3D.new()
		d.rotation_degrees = l[0]
		d.light_color = l[1]
		d.light_energy = l[2]
		d.shadow_enabled = l[3]
		d.directional_shadow_max_distance = 12
		_vp.add_child(d)
	_pivot = Node3D.new()
	_vp.add_child(_pivot)
	_cam = Camera3D.new()
	_cam.fov = 24
	_vp.add_child(_cam)
	if backdrop:
		if _back_tex == null:
			var g := Gradient.new()
			g.set_color(0, Color("4a4e54"))
			g.set_color(1, Color("131518"))
			g.add_point(0.55, Color("2a2d32"))
			_back_tex = GradientTexture2D.new()
			_back_tex.gradient = g
			_back_tex.fill = GradientTexture2D.FILL_RADIAL
			_back_tex.fill_from = Vector2(0.5, 0.40)
			_back_tex.fill_to = Vector2(0.5, 1.12)
			_back_tex.width = 128
			_back_tex.height = 128
		_back = TextureRect.new()
		_back.texture = _back_tex
		_back.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_back.set_anchors_preset(PRESET_FULL_RECT)
		_back.show_behind_parent = true
		_back.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(_back)


func _ready() -> void:
	if not _fixed:
		_frame()


func yaw() -> float:
	return _yaw


func set_zoom(z: float) -> void:
	_zoom = z
	_frame()


func next_zoom() -> void:
	set_zoom(1.0 if _zoom > 2.2 else (2.8 if _zoom > 1.5 else 1.7))


func reset() -> void:
	_lift = 0.0
	set_zoom(1.0)
	set_yaw(0.32)


func set_yaw(y: float, snap := false) -> void:
	_yaw = y
	_idle = 0.0
	if snap:
		_pivot.rotation.y = y


## Zoom 1 = head to toe, 2.8 = face.
func _frame() -> void:
	var tall := clampf(custom_minimum_size.y / maxf(custom_minimum_size.x, 1.0), 0.8, 2.0)
	var d := 5.35 / _zoom * (1.0 if tall > 1.25 else 1.0 + (1.25 - tall) * 0.1)
	var top := 1.62 * (model.scale.y if model else 1.0)
	var y := lerpf(0.94, top, clampf((_zoom - 1.0) / 1.5, 0.0, 1.0)) + _lift
	_cam.look_at_from_position(Vector3(0, y + 0.10 / _zoom, d), Vector3(0, y, 0))


## Fixed framing: `mid` is the height looked at, `dist` the camera distance, `side` shifts the figure in frame.
func bust(mid := 1.5, dist := 2.1, fov := 22.0, y := 0.3, side := 0.0) -> void:
	_fixed = true
	mouse_filter = MOUSE_FILTER_IGNORE
	_yaw = y
	_pivot.rotation.y = y
	_cam.fov = fov
	var k := model.scale.y if model else 1.0
	_cam.look_at_from_position(Vector3(0, mid * k + 0.03, dist), Vector3(0, mid * k, 0))
	_cam.h_offset = side


func show_character(look: Dictionary, items: Dictionary, cos := {}) -> void:
	if model == null:
		model = CharacterModel.new()
		_pivot.add_child(model)
	model.visible = true
	model.setup(look)
	model.set_equipment(items)
	if model.has_method("set_cosmetics"):
		model.call("set_cosmetics", cos)
	play(pose)
	if _face != "":
		face(_face)
	weapon(_shown_weapon)


## `a` is what Game.appearance() / Game.cos_try() return.
func show_look(a: Dictionary) -> void:
	clear_prop()
	show_character(a.get("look", {}), a.get("equipment", {}), a.get("cosmetics", {}))


func show_player() -> void:
	show_look(Game.appearance())


func play(anim: String) -> void:
	pose = anim
	if model:
		model.play(anim)


func weapon(on: bool) -> void:
	_shown_weapon = on
	if model == null:
		return
	if model.has_method("show_weapon"):
		model.call("show_weapon", on)
	elif model.get("weapon_node") is Node3D and is_instance_valid(model.weapon_node):
		model.weapon_node.visible = on


## An npc as the world shows them.
func show_npc(id: String) -> void:
	var n: Dictionary = DB.NPCS.get(id, {})
	if n.is_empty() or (n.get("look", {}) as Dictionary).is_empty():
		show_player()
		return
	show_character(n.look, Npc.outfit(n))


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
	dress(prop)
	_pivot.add_child(prop)
	var box := AABB()
	var first := true
	for m: MeshInstance3D in prop.find_children("*", "MeshInstance3D", true, false):
		var b := _to_root(m) * m.get_aabb()
		box = b if first else box.merge(b)
		first = false
	var s := maxf(box.size.y, maxf(box.size.x, box.size.z) * 0.72)
	if s > 0.001:
		prop.scale = Vector3.ONE * (1.7 / s)
		prop.position = Vector3(0, 0.95, 0) - box.get_center() * (1.7 / s)
	var ap := prop.find_children("*", "AnimationPlayer", true, false)
	if not ap.is_empty():
		for a in ap[0].get_animation_list():
			if String(a).get_file() == anim:
				ap[0].get_animation(a).loop_mode = Animation.LOOP_LINEAR
				ap[0].play(a)
	return true


## The game converts imported materials at runtime; use the same helper when it exists.
static func dress(n: Node) -> void:
	for p: Array in [["res://scripts/actors/mats.gd", ["dress", "apply", "convert"]], ["res://scripts/actors/toon.gd", ["toonify"]]]:
		if ResourceLoader.exists(p[0]):
			var s: GDScript = load(p[0])
			for m in s.get_script_method_list():
				if m.name in p[1] and (m.args as Array).size() - (m.default_args as Array).size() <= 1:
					s.call(m.name, n)
					return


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


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	if fps > 0.0:
		_tick -= dt
		if _tick <= 0.0:
			_tick = 1.0 / fps
			_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	_idle += dt
	if spin and not _drag and _idle > 6.0:
		_yaw += dt * 0.22
	_pivot.rotation.y = lerp_angle(_pivot.rotation.y, _yaw, 1.0 - exp(-12.0 * dt))


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			_drag = e.pressed
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			_zoom = clampf(_zoom * (1.12 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 0.89), 1.0, 3.4)
			if _zoom <= 1.01:
				_lift = 0.0
			_frame()
		accept_event()
	elif e is InputEventMouseMotion and _drag:
		_idle = 0.0
		_yaw += e.relative.x * 0.011
		if _zoom > 1.2:
			_lift = clampf(_lift + e.relative.y * 0.0025 / _zoom, -1.4, 0.4)
			_frame()
		accept_event()
