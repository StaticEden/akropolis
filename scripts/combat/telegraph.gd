class_name Telegraph
extends MeshInstance3D
## Ground marker that hugs the terrain. shape: circle, rain, cone, line.
var _t := 0.0
var _total := 1.0
var _mat: ShaderMaterial

static func spawn(parent: Node, at: Vector3, yaw: float, s: Dictionary) -> Telegraph:
	var m := Telegraph.new()
	m.add_to_group("telegraph")
	parent.add_child(m)
	m._build(at, yaw, s)
	return m

func _build(at: Vector3, yaw: float, s: Dictionary) -> void:
	_total = s["cast"]
	global_position = at
	rotation.y = yaw
	var line: bool = s["shape"] == "line"
	var sz: float = s["size"]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 18 if sz < 14.0 else 28
	var b := Basis(Vector3.UP, yaw)
	var vs := []
	for j in n + 1:
		for i in n + 1:
			var u := float(i) / n; var v := float(j) / n
			var l := Vector3(u - 0.5, 0, v) if line else Vector3(u * 2.0 - 1.0, 0, v * 2.0 - 1.0)
			var wp := at + b * Vector3(l.x * (s["width"] if line else sz), 0, l.z * sz)
			var y := at.y
			if Game.world: y = Game.world.ground_height(wp.x, wp.z)
			if absf(y - at.y) > 5.0: y = at.y
			st.add_vertex(Vector3(l.x, y - at.y + 0.12, l.z))
	for j in n:
		for i in n:
			var a := j * (n + 1) + i
			for k in [a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1]: st.add_index(k)
	mesh = st.commit()
	scale = Vector3(s["width"] if line else sz, 1, sz)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/telegraph.gdshader")
	_mat.set_shader_parameter("shape", {"line": 2, "cone": 1, "donut": 3}.get(s["shape"], 0))
	_mat.set_shader_parameter("inner", s.get("inner", 0.0) / sz)
	if s["shape"] == "cone": _mat.set_shader_parameter("half_angle", deg_to_rad(s["width"] * 0.5))
	material_override = _mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-1, -6, -1), Vector3(2, 12, 2))

func _process(dt: float) -> void:
	_t += dt
	_mat.set_shader_parameter("progress", clampf(_t / _total, 0.0, 1.0))
	if _t > _total + 1.0: queue_free()

func finish() -> void:
	var tw := create_tween()
	tw.tween_method(func(f): _mat.set_shader_parameter("flash", f); _mat.set_shader_parameter("color", Color(1.0, 0.4, 0.35, f)), 1.0, 0.0, 0.35)
	tw.tween_callback(queue_free)
