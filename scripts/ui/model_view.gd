class_name ModelView
extends SubViewportContainer
## Turntable for a CharacterModel in its own small lit world. Drag to rotate, wheel to zoom.

var model: CharacterModel
var spin := true
var _vp: SubViewport
var _pivot: Node3D
var _cam: Camera3D
var _drag := false
var _yaw := 0.35
var _zoom := 1.0
var _idle := 0.0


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
	env.ambient_light_color = Color("a99cc9")
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.15
	var we := WorldEnvironment.new()
	we.environment = env
	_vp.add_child(we)
	for l: Array in [[Vector3(-38, 38, 0), Color("ffe0b0"), 1.7], [Vector3(-12, -128, 0), Color("7fb8e8"), 0.9], [Vector3(-20, 170, 0), Color("ffb27a"), 0.8]]:
		var d := DirectionalLight3D.new()
		d.rotation_degrees = l[0]
		d.light_color = l[1]
		d.light_energy = l[2]
		d.shadow_enabled = l[2] > 1.0
		_vp.add_child(d)
	_pivot = Node3D.new()
	_vp.add_child(_pivot)
	_cam = Camera3D.new()
	_cam.fov = 26
	_vp.add_child(_cam)


func _ready() -> void:
	_frame()


func _frame() -> void:
	var d := 5.0 / _zoom
	var y := lerpf(0.93, 1.42, clampf((_zoom - 1.0) / 1.4, 0.0, 1.0))
	_cam.position = Vector3(0, y + 0.12, d)
	_cam.look_at_from_position(_cam.position, Vector3(0, y, 0))


## Tight framing on head and shoulders.
func portrait() -> void:
	_yaw = 0.3
	_pivot.rotation.y = _yaw
	_cam.fov = 20
	var y := 1.55 * (model.scale.y if model else 1.0)
	_cam.look_at_from_position(Vector3(0, y + 0.05, 2.1), Vector3(0, y, 0))


func show_character(look: Dictionary, items: Dictionary) -> void:
	if model == null:
		model = CharacterModel.new()
		_pivot.add_child(model)
	model.setup(look)
	model.set_equipment(items)
	model.play("idle")


func set_items(items: Dictionary) -> void:
	if model:
		model.set_equipment(items)
		model.play("idle")


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	_idle += dt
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
