class_name MarbleStage
extends Node3D
## The lit plinth used behind character creation: stepped marble drum, bronze meander ring, colonnade, dusk sky.

var pivot: Node3D
var model: CharacterModel
var camera: Camera3D
var _burst: ShaderMaterial
var _power := 0.0
var _marble: ShaderMaterial
var _bronze: StandardMaterial3D


func _init() -> void:
	_marble = ShaderMaterial.new()
	_marble.shader = load("res://shaders/ui_stage_marble.gdshader")
	_bronze = StandardMaterial3D.new()
	_bronze.albedo_color = Color("b9803f")
	_bronze.metallic = 0.95
	_bronze.roughness = 0.34


func _ready() -> void:
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/ui_stage_sky.gdshader")
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_128
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.42
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_exposure = 1.0
	env.ssao_enabled = true
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.fog_enabled = true
	env.fog_light_color = Color("d08a68")
	env.fog_density = 0.006
	env.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-32, 42, 0)
	key.light_color = Color("ffe2b8")
	key.light_energy = 1.3
	key.shadow_enabled = true
	key.directional_shadow_max_distance = 30
	add_child(key)
	var rim := DirectionalLight3D.new()
	rim.rotation_degrees = Vector3(-14, 203, 0)
	rim.light_color = Color("ff9f66")
	rim.light_energy = 0.7
	add_child(rim)
	var cool := OmniLight3D.new()
	cool.position = Vector3(-2.6, 2.2, 2.2)
	cool.light_color = Color("8fc6ff")
	cool.light_energy = 0.35
	cool.omni_range = 7
	add_child(cool)

	# stepped drum with rounded edges
	var prof := PackedVector2Array()
	for s: Array in [[1.35, 0.0], [1.62, -0.20], [1.95, -0.42]]:
		var r: float = s[0]
		var y: float = s[1]
		if prof.is_empty():
			prof.append(Vector2(0.001, y))
		for i in 5:
			var a := PI * 0.5 * i / 4.0
			prof.append(Vector2(r - 0.03 + 0.03 * sin(a), y - 0.03 + 0.03 * cos(a)))
		prof.append(Vector2(r, y - 0.20))
	prof.append(Vector2(2.1, -0.62))
	var gold := _marble.duplicate() as ShaderMaterial
	gold.set_shader_parameter("gold_amount", 1.0)
	gold.set_shader_parameter("scale", 1.6)
	_mesh(lathe(prof, 96), gold, Vector3.ZERO)
	_mesh(_meander_ring(1.355, -0.115, 0.085, 40), _bronze, Vector3.ZERO)
	# terrace floor
	_mesh(lathe(PackedVector2Array([Vector2(0.001, -0.62), Vector2(15.9, -0.62), Vector2(16.0, -0.68), Vector2(16.0, -2.5)]), 96), _marble, Vector3.ZERO)
	# half ring of columns, open towards the sun
	var col := column()
	for i in 12:
		var a2 := deg_to_rad(-155.0 + i * 310.0 / 11.0) + PI
		if absf(wrapf(a2 - PI, -PI, PI)) < 0.12:
			continue
		var p := Vector3(sin(a2) * 9.4, -0.62, cos(a2) * 9.4)
		if p.z > 1.0:
			continue
		_mesh(col, _marble, p)
	_mesh(_architrave(9.4, 0.62, deg_to_rad(203), deg_to_rad(268)), _marble, Vector3(0, 4.62, 0))
	_mesh(_architrave(9.4, 0.62, deg_to_rad(92), deg_to_rad(157)), _marble, Vector3(0, 4.62, 0))

	_burst = ShaderMaterial.new()
	_burst.shader = load("res://shaders/ui_burst3d.gdshader")
	var qm := QuadMesh.new()
	qm.size = Vector2(4.6, 4.6)
	_mesh(qm, _burst, Vector3(0, 1.12, -1.75))
	pivot = Node3D.new()
	add_child(pivot)
	model = CharacterModel.new()
	pivot.add_child(model)
	camera = Camera3D.new()
	camera.fov = 30
	add_child(camera)
	camera.make_current()


## Colour burst behind the hero, for a newly picked class.
func burst(c: Color) -> void:
	_power = 1.0
	_burst.set_shader_parameter("tint", c)


func _process(dt: float) -> void:
	_power = lerpf(_power, 0.0, 1.0 - exp(-dt * 4.0))
	_burst.set_shader_parameter("power", _power)


func _mesh(m: Mesh, mat: Material, p: Vector3) -> void:
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = mat
	n.position = p
	add_child(n)


## Surface of revolution; `flutes` > 0 carves grooves between profile heights lo..hi.
static func lathe(prof: PackedVector2Array, seg := 48, flutes := 0, depth := 0.0, lo := 0.0, hi := 0.0) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v in prof:
		for i in seg + 1:
			var a := TAU * i / seg
			var r := v.x
			if flutes > 0 and v.y > lo and v.y < hi:
				r -= depth * absf(sin(a * flutes * 0.5))
			st.set_uv(Vector2(float(i) / seg, v.y))
			st.add_vertex(Vector3(sin(a) * r, v.y, cos(a) * r))
	for j in prof.size() - 1:
		for i in seg:
			var p := j * (seg + 1) + i
			var q := p + seg + 1
			for k: int in [p, p + 1, q, p + 1, q + 1, q]:
				st.add_index(k)
	st.generate_normals()
	return st.commit()


static func column() -> ArrayMesh:
	var p := PackedVector2Array([Vector2(0.001, 5.24), Vector2(0.62, 5.24), Vector2(0.62, 5.06), Vector2(0.60, 5.04), Vector2(0.52, 4.98), Vector2(0.42, 4.86), Vector2(0.37, 4.80), Vector2(0.36, 4.72)])
	for i in 15:
		var t := i / 14.0
		p.append(Vector2(lerpf(0.36, 0.45, t) + sin(t * PI) * 0.015, lerpf(4.70, 0.36, t)))
	p.append_array(PackedVector2Array([Vector2(0.47, 0.32), Vector2(0.55, 0.27), Vector2(0.56, 0.20), Vector2(0.50, 0.16), Vector2(0.60, 0.12), Vector2(0.62, 0.05), Vector2(0.62, 0.0)]))
	return lathe(p, 80, 20, 0.032, 0.40, 4.68)


## Curved beam between two angles.
static func _architrave(r: float, half: float, a0: float, a1: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var sec := [Vector2(-half, 0), Vector2(-half, 0.5), Vector2(-half - 0.12, 0.55), Vector2(-half - 0.12, 0.8), Vector2(half + 0.12, 0.8), Vector2(half + 0.12, 0.55), Vector2(half, 0.5), Vector2(half, 0)]
	var n := 28
	for i in n:
		var b0 := lerpf(a0, a1, float(i) / n)
		var b1 := lerpf(a0, a1, float(i + 1) / n)
		for k in sec.size():
			var s: Vector2 = sec[k]
			var e: Vector2 = sec[(k + 1) % sec.size()]
			var v := [Vector3(sin(b0) * (r + s.x), s.y, cos(b0) * (r + s.x)), Vector3(sin(b1) * (r + s.x), s.y, cos(b1) * (r + s.x)),
				Vector3(sin(b1) * (r + e.x), e.y, cos(b1) * (r + e.x)), Vector3(sin(b0) * (r + e.x), e.y, cos(b0) * (r + e.x))]
			for q: int in [0, 1, 2, 0, 2, 3]:
				st.add_vertex(v[q])
	st.generate_normals()
	return st.commit()


## Raised Greek key wrapped around the top step.
static func _meander_ring(r: float, y: float, h: float, n: int) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var w := 0.014
	var u := TAU / n
	var seg := func(x0: float, y0: float, x1: float, y1: float) -> void: # flat ribbon in (angle, height)
		var ro := r + 0.012
		var q := [Vector2(x0, y0), Vector2(x1, y0), Vector2(x1, y1), Vector2(x0, y1)]
		var o := []
		for p: Vector2 in q:
			o.append(Vector3(sin(p.x) * ro, p.y, cos(p.x) * ro))
		for k: int in [0, 2, 1, 0, 3, 2]:
			st.add_vertex(o[k])
	var aw := w / r
	var b := y - h * 0.5
	for i in n:
		var a := i * u
		seg.call(a, b, a + u, b + w)
		seg.call(a, b, a + aw, b + h)
		seg.call(a, b + h - w, a + u * 0.72, b + h)
		seg.call(a + u * 0.72 - aw, b + h * 0.36, a + u * 0.72, b + h)
		seg.call(a + u * 0.34, b + h * 0.36, a + u * 0.72, b + h * 0.36 + w)
		seg.call(a + u * 0.34, b + h * 0.36, a + u * 0.34 + aw, b + h * 0.66)
	st.generate_normals()
	return st.commit()
