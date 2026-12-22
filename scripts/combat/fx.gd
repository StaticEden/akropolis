class_name Fx
## Code-made combat effects. All nodes free themselves.

static var _soft: Texture2D
static var _arc_mesh := {}

static func _root() -> Node:
	return Game.world if Game.world else Engine.get_main_loop().current_scene

static func soft() -> Texture2D:
	if _soft == null:
		var g := Gradient.new()
		g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.35), Color(1, 1, 1, 0)])
		g.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
		var t := GradientTexture2D.new()
		t.gradient = g; t.fill = GradientTexture2D.FILL_RADIAL
		t.fill_from = Vector2(0.5, 0.5); t.fill_to = Vector2(1.0, 0.5)
		t.width = 64; t.height = 64
		_soft = t
	return _soft

static func glow_mat(c: Color, energy := 2.5, billboard := true) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = Color(c.r * energy, c.g * energy, c.b * energy, c.a)
	m.vertex_color_use_as_albedo = true
	if billboard:
		m.albedo_texture = soft()
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.billboard_keep_scale = true
	return m

static func _add(n: Node3D, at: Vector3, life: float) -> void:
	_root().add_child(n)
	n.global_position = at
	n.get_tree().create_timer(life, false).timeout.connect(n.queue_free)

static var _shaders := {}
static func fx_mat(kind: String, c: Color) -> ShaderMaterial:
	if not _shaders.has(kind): _shaders[kind] = load("res://shaders/fx_%s.gdshader" % kind)
	var m := ShaderMaterial.new(); m.shader = _shaders[kind]
	if c.s > 0.04: c = Color.from_hsv(c.h, minf(1.0, c.s * 1.35 + 0.12), c.v)
	m.set_shader_parameter("color", c)
	return m

static func _anim(n: Node, m: ShaderMaterial, t: float, from := 0.0, to := 1.0) -> void:
	n.create_tween().tween_method(func(x: float): m.set_shader_parameter("t", x), from, to, t)

static func spark_mesh(c: Color, size: float, shape := 0) -> Mesh:
	var q := QuadMesh.new(); q.size = Vector2(size, size) * (1.9 if shape == 0 else 1.0)
	var m := fx_mat("spark", c); m.set_shader_parameter("shape", shape); q.material = m
	return q

static func particles(at: Vector3, c: Color, n := 24, speed := 5.0, size := 0.22, life := 0.6, grav := -4.0, dir := Vector3.UP, spread := 180.0, mesh: Mesh = null, box := 0.1, hold := 0.0) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	var pm := ParticleProcessMaterial.new()
	pm.direction = dir; pm.spread = spread
	pm.initial_velocity_min = speed * 0.4; pm.initial_velocity_max = speed
	pm.gravity = Vector3(0, grav, 0)
	pm.damping_min = 1.0; pm.damping_max = 3.0
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; pm.emission_sphere_radius = box
	pm.scale_min = 0.5; pm.scale_max = 1.2
	var cv := Curve.new(); cv.add_point(Vector2(0, 1)); cv.add_point(Vector2(1, 0))
	var ct := CurveTexture.new(); ct.curve = cv
	pm.scale_curve = ct
	p.process_material = pm
	if mesh == null:
		mesh = spark_mesh(c, size)
	else: pm.angular_velocity_min = -400; pm.angular_velocity_max = 400; pm.angle_max = 360.0
	p.draw_pass_1 = mesh
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.amount = n; p.lifetime = life; p.one_shot = true; p.explosiveness = 0.95
	_add(p, at, life + 0.4 + hold)
	p.emitting = true
	return p

static func light(at: Vector3, c: Color, energy := 4.0, r := 7.0, t := 0.35) -> void:
	var l := OmniLight3D.new()
	l.light_color = c; l.light_energy = energy; l.omni_range = r; l.shadow_enabled = false
	_add(l, at, t + 0.05)
	l.create_tween().tween_property(l, "light_energy", 0.0, t)

static func ring(at: Vector3, c: Color, r: float, t := 0.45, _thick := 0.16) -> void:
	var m := MeshInstance3D.new()
	var pm := PlaneMesh.new(); pm.size = Vector2(2, 2); m.mesh = pm
	var mat := fx_mat("ring", c); m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(m, at + Vector3.UP * 0.08, t * 1.3 + 0.05)
	m.scale = Vector3(r, 1, r)
	_anim(m, mat, t * 1.3)

static func arc_mesh(deg: float) -> ArrayMesh:
	var inner := 0.42 if deg < 300.0 else 0.68
	if _arc_mesh.has(deg): return _arc_mesh[deg]
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 40
	for i in n + 1:
		var u := float(i) / n
		var a := deg_to_rad((u - 0.5) * deg)
		st.set_uv(Vector2(u, 1)); st.add_vertex(Vector3(sin(a), 0, cos(a)))
		st.set_uv(Vector2(u, 0)); st.add_vertex(Vector3(sin(a), 0, cos(a)) * inner)
	for i in n:
		for k in [0, 2, 1, 1, 2, 3]: st.add_index(i * 2 + k)
	_arc_mesh[deg] = st.commit()
	return _arc_mesh[deg]

static func slash(who: Node3D, yaw: float, c: Color, r := 2.4, tilt := 0.4, deg := 200.0, up := 1.15, t := 0.34) -> void:
	var m := MeshInstance3D.new()
	m.mesh = arc_mesh(deg)
	var mat := fx_mat("slash", c); mat.set_shader_parameter("seed", randf() * 50.0); m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(m, who.global_position + Vector3.UP * up, t + 0.05)
	var s := signf(tilt) if tilt != 0.0 else 1.0
	m.basis = Basis(Vector3.UP, yaw) * Basis(Vector3.BACK, tilt) * Basis.from_scale(Vector3(r * s, r, r))
	_anim(m, mat, t, 0.12, 1.0)

static func beam(a: Vector3, b: Vector3, c: Color, w := 0.12, t := 0.25, jag := 0.0) -> void:
	if jag == 0.0 and a.y - b.y > 12.0: b.y -= 5.0   # pillars of light stand in the ground
	var m := MeshInstance3D.new()
	if not _arc_mesh.has("beam"):
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 29:
			for v in 2: st.set_uv(Vector2(i / 28.0, v)); st.add_vertex(Vector3(i / 28.0, v, 0))
		for i in 28:
			for k in [0, 1, 2, 1, 3, 2]: st.add_index(i * 2 + k)
		_arc_mesh["beam"] = st.commit()
	m.mesh = _arc_mesh["beam"]
	var mat := fx_mat("beam", c); m.material_override = mat
	mat.set_shader_parameter("a", a); mat.set_shader_parameter("b", b); mat.set_shader_parameter("width", w * 1.6); mat.set_shader_parameter("jag", jag); mat.set_shader_parameter("seed", randf() * 9.0)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.extra_cull_margin = 120.0
	_add(m, Vector3.ZERO, t + 0.05)
	_anim(m, mat, t)

static func bolt(a: Vector3, target, c: Color, t: float, size := 0.5, mesh: Mesh = null) -> void:
	var n := Node3D.new()
	var m := MeshInstance3D.new()
	if mesh: m.mesh = mesh
	else:
		m.mesh = spark_mesh(c, size * 1.7, 2)
	n.add_child(m)
	var l := OmniLight3D.new(); l.light_color = c; l.light_energy = 3.0; l.omni_range = 5.0
	n.add_child(l)
	_add(n, a, t + 0.8)
	var p := GPUParticles3D.new()
	var pm := ParticleProcessMaterial.new(); pm.gravity = Vector3.ZERO; pm.initial_velocity_max = 0.6; pm.spread = 180; pm.scale_min = 0.4
	p.process_material = pm; p.local_coords = false; p.amount = 40; p.lifetime = 0.4
	p.draw_pass_1 = spark_mesh(c, size * 0.75, 0)
	n.add_child(p)
	var arch := randf_range(0.2, 1.0)
	n.create_tween().tween_method(func(u: float):
		if not is_instance_valid(target): return
		var b: Vector3 = target.center()
		n.global_position = a.lerp(b, u) + Vector3.UP * sin(u * PI) * arch
		m.rotation.y = u * 12.0
		if u >= 1.0: m.visible = false; p.emitting = false; l.visible = false, 0.0, 1.0, t)

static func coin() -> Mesh:
	var c := CylinderMesh.new(); c.top_radius = 0.16; c.bottom_radius = 0.16; c.height = 0.035; c.radial_segments = 16
	var m := StandardMaterial3D.new(); m.albedo_color = Color("ffcf4d"); m.metallic = 1.0; m.roughness = 0.25
	m.emission_enabled = true; m.emission = Color("8a5a10")
	c.material = m
	return c

static func _star_solid(c: Color) -> Mesh:
	var m := star_mesh(0.34); m.surface_set_material(0, _flat_mat(c.lerp(Color.WHITE, 0.2)))
	return m

static func petal_mesh() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)   # a real petal with a notch, slightly cupped
	var pts := [Vector2(0, -0.085), Vector2(0.045, -0.03), Vector2(0.055, 0.025), Vector2(0.03, 0.07), Vector2(0, 0.045), Vector2(-0.03, 0.07), Vector2(-0.055, 0.025), Vector2(-0.045, -0.03)]
	for i in 8:
		for v in [Vector2.ZERO, pts[i], pts[(i + 1) % 8]]:
			st.set_color(Color("ffd9e4") if v == Vector2.ZERO else Color("ff9dbb")); st.add_vertex(Vector3(v.x, v.y, absf(v.x) * 0.5))
	var q := st.commit()
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.vertex_color_use_as_albedo = true; m.cull_mode = BaseMaterial3D.CULL_DISABLED
	q.surface_set_material(0, m)
	return q

static func ability(who, t, a: Dictionary, rad: float) -> void:
	var c: Color = a["color"]
	var at: Vector3 = who.global_position
	var tp: Vector3 = t.center() if t else at + Vector3.UP
	var ground: Vector3 = t.global_position + Vector3.UP * 0.15 if t else at + Vector3.UP * 0.15
	var hand := at + Vector3.UP * 1.3 + Vector3(sin(who.facing), 0, cos(who.facing)) * 0.7
	var time := clampf(at.distance_to(tp) / 32.0, 0.12, 0.6)
	match a["fx"]:
		"slash":
			_later(0.16, func(): if is_instance_valid(who): slash(who, who.facing, c, 3.0, {"attack_1": 0.55, "attack_2": -0.5}.get(a["anim"], 1.25)); puffs(at + Vector3(sin(who.facing), 0.1, cos(who.facing)) * 0.8, 4, 2.0))
			if a["hits"] > 1: _later(0.3, func(): if is_instance_valid(who): slash(who, who.facing, c, 2.8, 1.0))
		"petal":
			_later(0.16, func(): if is_instance_valid(who): slash(who, who.facing, c, 3.2, 0.1, 240.0); slash(who, who.facing, Color.WHITE, 2.5, -0.35, 200.0))
			if rad > 0.0: for i in 5: _later(0.1 + i * 0.07, func(): slash_flat(ground + Vector3.UP * randf_range(0.4, 2.0), randf() * TAU, c, rad * randf_range(0.5, 0.9), 160.0))
			particles(tp, c, 60, 6.0, 0.2, 1.6, -1.5, Vector3.UP, 180, petal_mesh(), 0.8 + rad * 0.4)
		"moon":
			_later(0.12, func(): if is_instance_valid(who): slash(who, who.facing, c, rad, 0.06, 350.0, 0.9, 0.42); slash(who, who.facing + PI, c, rad * 0.75, -0.08, 350.0, 1.4, 0.42))
			ring(at + Vector3.UP * 0.2, c, rad)
		"dawn":
			var f := Vector3(sin(who.facing), 0, cos(who.facing))
			slash(who, who.facing, c, 5.5, 0.18, 210.0, 1.2, 0.5)
			beam(at + Vector3.UP * 1.2 - f * 2.0, tp + f * 9.0, c, 0.5, 0.55)
			for i in 7: _later(0.12 + i * 0.035, func(): var dd := Vector3(randf_range(-1, 1), randf_range(-0.7, 0.7), randf_range(-1, 1)).normalized() * 3.2; beam(tp - dd, tp + dd, Color.WHITE.lerp(c, randf()), 0.07, 0.28))
			particles(tp, c, 60, 10.0, 0.3, 0.8, -3.0)
			particles(tp, c, 40, 4.0, 0.2, 1.6, -1.0, Vector3.UP, 180, petal_mesh(), 1.0)
			light(tp, c, 9.0, 14.0, 0.7)
		"burst":
			if rad == 0.0 and t: at = t.global_position
			ring(at + Vector3.UP * 0.2, c, rad if rad > 0.0 else 2.0)
			particles(at + Vector3.UP * 0.4, c, 40, 9.0, 0.25, 0.5, -8.0, Vector3.UP, 85)
			puffs(at + Vector3.UP * 0.2, 10, 5.0)
			if rad == 0.0: _later(0.14, func(): if is_instance_valid(who): slash(who, who.facing, c, 3.2, 1.45, 220.0))
		"bolt": bolt(hand, t, c, time)
		"fire":
			bolt(hand, t, c, time, 0.9); bolt(hand + Vector3.UP * 0.3, t, Color("ffb35c"), time * 1.1, 0.5)
		"coin":
			for i in 5: bolt(hand + Vector3(randf_range(-0.5, 0.5), randf_range(-0.2, 0.5), 0), t, c, time * randf_range(0.8, 1.3), 0.2, coin())
		"coinrain":
			particles(ground + Vector3.UP * 9.0, c, 90, 3.0, 0.2, 1.0, -30.0, Vector3.DOWN, 20, coin(), rad * 0.8)
			ring(ground, c, rad, 0.7); light(tp + Vector3.UP * 2, c, 5.0, 12.0, 0.8)
		"lightning":
			for i in 3: beam(tp + Vector3(randf_range(-1, 1), 9, randf_range(-1, 1)), tp, c, 0.06 + i * 0.03, 0.3, 0.5)
			particles(tp, c, 24, 7.0, 0.18, 0.4); light(tp, c, 8.0, 10.0, 0.25)
		"note":
			ring(ground, c, maxf(rad, 2.0)); particles(ground + Vector3.UP, c, 40, 8.0, 0.2, 0.7, 3.0, Vector3.UP, 60, null, 1.5)
		"drop":
			var r := maxf(rad, 4.0)
			for i in 3: _later(i * 0.1, func(): ring(ground + Vector3.UP * i * 0.6, [Color("ff5cc8"), Color("5ce8ff"), Color("ffe45c")][i] if a["cls"] == "dancer" else c, r * (1.0 - i * 0.2), 0.6))
			beam(ground + Vector3.UP * 16, ground, c, 1.1, 0.6)
			particles(tp, c, 90, 13.0, 0.34, 0.9, -5.0); light(tp, c, 12.0, 18.0, 0.7)
		"star":
			for i in 2: bolt(hand + Vector3(randf_range(-0.3, 0.3), i * 0.25, 0), t, c, time * (1.0 + i * 0.15), 0.3, _star_solid(c))
		"stars":
			var r := maxf(rad, 4.0)
			for i in 5: _later(i * 0.1, func(): beam(ground + Vector3(randf_range(-r, r) * 0.6, 14, randf_range(-r, r) * 0.6), ground + Vector3(randf_range(-r, r) * 0.6, 0, randf_range(-r, r) * 0.6), c, 0.25, 0.35); star_burst(ground + Vector3(randf_range(-r, r) * 0.5, 0.6, randf_range(-r, r) * 0.5), c, 9, 7.0, 0.24))
			ring(ground, c, r, 0.7); light(tp + Vector3.UP * 2, c, 8.0, 14.0, 0.7)
		"laser":
			var d := (tp - hand).normalized()
			beam(hand, tp + d * 6.0, c, 0.5, 0.55); beam(hand, tp + d * 6.0, Color.WHITE, 0.2, 0.45)
			star_burst(tp, c, 22, 9.0, 0.25); light(tp, c, 9.0, 12.0, 0.5)
		"firering":
			var r := maxf(rad, 3.0)
			for i in 14:
				var an := TAU * i / 14.0
				_later(0.02 * i, func(): particles(ground + Vector3(cos(an), 0.1, sin(an)) * r * 0.75, c, 12, 5.0, 0.55, 0.6, 5.0, Vector3.UP, 25))
			ring(ground, c, r, 0.55); ring(ground + Vector3.UP * 0.5, Color("ffe08a"), r * 0.7, 0.45); light(ground + Vector3.UP * 2, c, 9.0, 13.0, 0.6)
		"transform":
			job_burst(who, c); star_burst(at + Vector3.UP * 1.3, Color("ffe27a"), 40, 9.0, 0.28)
		"buff":
			ring(at + Vector3.UP * 0.15, c, 1.8, 0.6); particles(at + Vector3.UP * 0.2, c, 30, 3.5, 0.18, 0.9, 1.5, Vector3.UP, 25, null, 0.7)
	if a["step"] != "":
		particles(at + Vector3.UP * 0.2, c, 16, 3.0, 0.2, 0.7, 2.0, Vector3.UP, 70, null, 0.6)
		ring(at + Vector3.UP * 0.12, c, 1.6, 0.5)

static func _later(s: float, f: Callable) -> void:
	Engine.get_main_loop().create_timer(s, false).timeout.connect(f)

static func impact(at: Vector3, c: Color, big := false) -> void:
	var cam := _root().get_viewport().get_camera_3d()
	if cam: at = at.move_toward(cam.global_position, 0.7)   # in front of the body it hits
	var sp := MeshInstance3D.new(); sp.mesh = spark_mesh(c, 3.4 if big else 1.7, 0)
	sp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(sp, at, 0.16); sp.scale = Vector3.ONE * 0.35
	var tw := sp.create_tween(); tw.tween_property(sp, "scale", Vector3.ONE, 0.06); tw.tween_property(sp, "scale", Vector3.ONE * 0.2, 0.09)
	for i in (7 if big else 4):   # speed lines flying outward
		var d := Vector3(randf_range(-1, 1), randf_range(-0.4, 1), randf_range(-1, 1)).normalized()
		beam(at + d * 0.5, at + d * (3.4 if big else 1.8), c, 0.045, 0.16)
	particles(at, c, 16 if big else 7, 9.0 if big else 6.0, 0.26, 0.4, -9.0)
	if big: puffs(at + Vector3.DOWN * 0.8, 9, 4.5)
	light(at, c, 5.0 if big else 2.0, 6.0, 0.2)

## Cartoon dust.
static func puffs(at: Vector3, n := 6, speed := 3.0, c := Color("fff6e4")) -> void:
	particles(at, c, n, speed, 0.62, 0.55, 0.6, Vector3.UP, 85, spark_mesh(c, 0.62, 1), 0.3)

static func charge(who: Node3D, c: Color, t: float) -> void:
	var p := particles(who.global_position + Vector3.UP * 0.1, c, int(20 * t) + 12, 2.2, 0.16, 0.8, 2.0, Vector3.UP, 15, null, 0.9, t)
	p.one_shot = false; p.explosiveness = 0.0
	ring(who.global_position + Vector3.UP * 0.1, c, 1.4, t)
	_later(maxf(0.1, t - 0.4), func(): if is_instance_valid(p): p.emitting = false)

static func high(who: Node3D, c: Color) -> void:
	for i in 3: _later(i * 0.12, func(): if is_instance_valid(who): ring(who.global_position + Vector3.UP * (0.4 + i * 0.6), c, 1.6, 0.6))
	particles(who.global_position + Vector3.UP * 1.6, c, 50, 5.0, 0.2, 1.1, 1.0, Vector3.UP, 120, null, 0.4)
	light(who.global_position + Vector3.UP * 1.6, c, 6.0, 8.0, 0.8)

static func poof(at: Vector3, c: Color) -> void:
	puffs(at, 12, 4.0, c.lerp(Color.WHITE, 0.55))
	star_burst(at, c, 6, 4.0, 0.14)

static func job_burst(who: Node3D, c: Color) -> void:
	var at := who.global_position
	beam(at + Vector3.UP * 30, at, Color("ffe9b0"), 1.6, 2.4)
	for i in 5: _later(i * 0.22, func(): ring(at + Vector3.UP * (0.1 + i * 0.5), c.lerp(Color.WHITE, i * 0.15), 4.0 + i, 0.9))
	particles(at + Vector3.UP * 3, c, 160, 5.0, 0.2, 3.0, -1.2, Vector3.UP, 180, petal_mesh(), 3.0)
	particles(at, Color("ffe9b0"), 90, 9.0, 0.3, 1.6, 2.0, Vector3.UP, 30, null, 1.0)
	light(at + Vector3.UP * 2, Color("ffe9b0"), 14.0, 22.0, 2.6)

# ---------- anime set ----------
static func star_mesh(size := 0.3) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 10:
		var a := TAU * i / 10.0; var b := TAU * (i + 1) / 10.0
		var ra := size * (1.0 if i % 2 == 0 else 0.42); var rb := size * (1.0 if i % 2 == 1 else 0.42)
		st.add_vertex(Vector3.ZERO); st.add_vertex(Vector3(sin(a) * ra, cos(a) * ra, 0)); st.add_vertex(Vector3(sin(b) * rb, cos(b) * rb, 0))
	return st.commit()

static func _flat_mat(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = c; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.billboard_keep_scale = true; m.vertex_color_use_as_albedo = true; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m

static func star_burst(at: Vector3, c: Color, n := 14, speed := 7.0, size := 0.2) -> void:
	var m := star_mesh(size); m.surface_set_material(0, _flat_mat(c.lerp(Color.WHITE, 0.25)))
	particles(at, c, n, speed, size, 0.7, -3.0, Vector3.UP, 180, m, 0.3)

static func sparkle(at: Vector3, c: Color, big := false) -> void:
	star_burst(at, c, 26 if big else 12, 6.0, 0.16)
	particles(at, c, 40 if big else 18, 4.0, 0.2, 0.9, 1.0)
	light(at, c, 4.0, 6.0, 0.5)

## After-image: the current pose frozen as a flat coloured silhouette.
static func ghost(model: Node3D, c: Color, life := 0.32) -> void:
	if model == null or not is_instance_valid(model) or DisplayServer.get_name() == "headless": return
	var skel := CharacterModel.find_type(model, "Skeleton3D") as Skeleton3D
	if skel == null: return
	var root := Node3D.new()
	_add(root, model.global_position, life + 0.05)
	var mat := StandardMaterial3D.new(); mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mat.albedo_color = Color(c.r, c.g, c.b, 0.5)
	for m in skel.find_children("*", "MeshInstance3D", true, false):
		if not m.visible or m.mesh == null or not m.skin: continue
		var g := MeshInstance3D.new()
		g.mesh = m.bake_mesh_from_current_skeleton_pose()
		g.material_override = mat; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(g); g.global_transform = m.global_transform
	root.create_tween().tween_property(mat, "albedo_color:a", 0.0, life)

static func strike(at: Vector3, c: Color) -> void:
	for i in 3: beam(at + Vector3(randf_range(-2, 2), 16, randf_range(-2, 2)), at, c, 0.10 + i * 0.05, 0.35, 0.9)
	ring(at + Vector3.UP * 0.2, c, 5.0, 0.4); light(at + Vector3.UP * 2, c, 9.0, 14.0, 0.3)

static func zone_blast(q: Dictionary, c: Color) -> void:
	var at: Vector3 = q["at"] + Vector3.UP * 0.2
	match q["shape"]:
		"circle", "donut":
			ring(at, c, q["size"], 0.45); ring(at + Vector3.UP * 0.4, c.lightened(0.3), q["size"] * 0.7, 0.35)
			particles(at, c, 36, 9.0, 0.35, 0.6, -12.0, Vector3.UP, 50, null, q["size"] * 0.6)
		"cone": slash_flat(at + Vector3.UP * 0.8, q["yaw"], c, q["size"], q["width"])
		"line":
			var f := Vector3(sin(q["yaw"]), 0, cos(q["yaw"]))
			beam(at + Vector3.UP * 0.6, at + Vector3.UP * 0.6 + f * q["size"], c, q["width"] * 0.22, 0.3)

static func slash_flat(at: Vector3, yaw: float, c: Color, r: float, deg: float) -> void:
	var m := MeshInstance3D.new(); m.mesh = arc_mesh(deg)
	var mat := fx_mat("slash", c); mat.set_shader_parameter("seed", randf() * 50.0); m.material_override = mat; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(m, at, 0.45)
	m.rotation.y = yaw; m.scale = Vector3(r, r, r)
	_anim(m, mat, 0.4, 0.1, 1.0)

static func limit(who, at: Vector3, c: Color, r: float, _kind: String) -> void:
	for i in 4: _later(i * 0.09, func(): ring(at + Vector3.UP * (0.2 + i * 0.7), c.lerp(Color.WHITE, i * 0.2), r * (1.1 - i * 0.15), 0.8))
	beam(at + Vector3.UP * 40, at, c.lerp(Color.WHITE, 0.4), 2.6, 0.9)
	for i in 7:
		var a := TAU * i / 7.0
		_later(0.05 * i, func(): slash_flat(at + Vector3.UP * randf_range(0.6, 2.6), a, c.lerp(Color.WHITE, randf() * 0.5), r * 0.9, 150.0))
	star_burst(at + Vector3.UP * 1.5, c, 20, 17.0, 0.26)
	particles(at + Vector3.UP, c, 64, 19.0, 0.30, 0.9, -4.0)
	light(at + Vector3.UP * 3, c, 16.0, 26.0, 1.0)

static func boss_death(b: Node3D) -> void:
	var at := b.global_position
	for i in 6: _later(i * 0.16, func(): if is_instance_valid(b): impact(at + Vector3(randf_range(-2, 2), randf_range(1, 4), randf_range(-2, 2)), Color("ffe9b0"), true); ring(at + Vector3.UP * i * 0.6, Color("ffe9b0"), 3.0 + i * 2.0, 0.8))
	_later(1.0, func(): beam(at + Vector3.UP * 40, at, Color("fff4d0"), 2.2, 1.4); star_burst(at + Vector3.UP * 3, Color("ffe27a"), 60, 14.0, 0.4))

static func class_burst(who: Node3D, c: Color) -> void:
	for i in 3: _later(i * 0.08, func(): if is_instance_valid(who): ring(who.global_position + Vector3.UP * (0.1 + i * 0.8), c, 2.4, 0.5))
	star_burst(who.global_position + Vector3.UP * 1.2, c, 18, 6.0, 0.18)
	light(who.global_position + Vector3.UP * 1.5, c, 7.0, 9.0, 0.6)

static func aura(id: String, c: Color) -> Node3D:
	var r := Node3D.new()
	var p := GPUParticles3D.new(); var pm := ParticleProcessMaterial.new()
	p.local_coords = false; p.process_material = pm; p.position.y = 0.9; p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING; pm.emission_ring_axis = Vector3.UP; pm.emission_ring_radius = 0.75; pm.emission_ring_inner_radius = 0.35; pm.emission_ring_height = 1.7
	pm.direction = Vector3.UP; pm.spread = 35; pm.initial_velocity_min = 0.2; pm.initial_velocity_max = 0.7; pm.gravity = Vector3(0, 0.4, 0); pm.scale_min = 0.5
	pm.angle_max = 360; pm.angular_velocity_min = -120; pm.angular_velocity_max = 120
	var cv := Curve.new(); cv.add_point(Vector2(0, 0)); cv.add_point(Vector2(0.2, 1)); cv.add_point(Vector2(1, 0)); var ct := CurveTexture.new(); ct.curve = cv; pm.scale_curve = ct
	p.amount = 16; p.lifetime = 1.8
	var q := QuadMesh.new(); q.size = Vector2(0.2, 0.2); q.material = fx_mat("spark", c)
	var mesh: Mesh = q
	match id:
		"aura_petals": mesh = petal_mesh(); pm.gravity = Vector3(0.2, -0.5, 0.1); pm.emission_ring_height = 2.4
		"aura_snow": pm.gravity = Vector3(0, -0.6, 0); p.amount = 22
		"aura_coins": mesh = coin(); p.amount = 9; pm.scale_max = 0.8
		"aura_stars": mesh = star_mesh(0.09); mesh.surface_set_material(0, _flat_mat(c)); p.amount = 14
		"aura_notes": mesh = _note_mesh(); mesh.surface_set_material(0, _flat_mat(c)); p.amount = 9; pm.angle_max = 25; pm.angular_velocity_max = 30; pm.angular_velocity_min = -30
		"aura_embers": pm.gravity = Vector3(0, 1.4, 0); p.amount = 26; q.size = Vector2(0.09, 0.09)
		"aura_lightning": p.amount = 10; p.lifetime = 0.5; q.size = Vector2(0.05, 0.6); pm.gravity = Vector3.ZERO
		"aura_power": pm.gravity = Vector3(0, 4.5, 0); p.amount = 34; p.lifetime = 0.9; q.size = Vector2(0.2, 0.55)
		"aura_shadow", "aura_ink": pm.gravity = Vector3(0, 0.9, 0); p.amount = 24; q.size = Vector2(0.42, 0.42); var sm := fx_mat("spark", c); sm.set_shader_parameter("shape", 1); q.material = sm
	p.draw_pass_1 = mesh
	r.add_child(p)
	return r

static func _note_mesh() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 12:
		var a := TAU * i / 12.0; var b := TAU * (i + 1) / 12.0
		st.add_vertex(Vector3.ZERO); st.add_vertex(Vector3(cos(a) * 0.06, sin(a) * 0.045, 0)); st.add_vertex(Vector3(cos(b) * 0.06, sin(b) * 0.045, 0))
	for v in [[0.045, 0], [0.06, 0], [0.06, 0.2], [0.045, 0], [0.06, 0.2], [0.045, 0.2], [0.06, 0.2], [0.12, 0.12], [0.06, 0.14]]: st.add_vertex(Vector3(v[0], v[1], 0))
	return st.commit()
