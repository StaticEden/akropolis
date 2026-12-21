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
		var q := QuadMesh.new(); q.size = Vector2(size, size); q.material = glow_mat(c)
		mesh = q
	else: pm.angular_velocity_min = -400; pm.angular_velocity_max = 400; pm.angle_max = 360.0
	p.draw_pass_1 = mesh
	p.amount = n; p.lifetime = life; p.one_shot = true; p.explosiveness = 0.95
	_add(p, at, life + 0.4 + hold)
	p.emitting = true
	return p

static func light(at: Vector3, c: Color, energy := 4.0, r := 7.0, t := 0.35) -> void:
	var l := OmniLight3D.new()
	l.light_color = c; l.light_energy = energy; l.omni_range = r; l.shadow_enabled = false
	_add(l, at, t + 0.05)
	l.create_tween().tween_property(l, "light_energy", 0.0, t)

static func ring(at: Vector3, c: Color, r: float, t := 0.45, thick := 0.16) -> void:
	var m := MeshInstance3D.new()
	var tm := TorusMesh.new(); tm.inner_radius = 1.0 - thick; tm.outer_radius = 1.0; tm.rings = 48; tm.ring_segments = 6
	m.mesh = tm
	var mat := glow_mat(c, 2.0, false); m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(m, at, t + 0.05)
	m.scale = Vector3(0.1, 0.4, 0.1)
	var tw := m.create_tween().set_parallel()
	tw.tween_property(m, "scale", Vector3(r, 0.3, r), t).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tw.tween_property(mat, "albedo_color:a", 0.0, t)

static func arc_mesh(deg: float) -> ArrayMesh:
	if _arc_mesh.has(deg): return _arc_mesh[deg]
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 28
	for i in n + 1:
		var u := float(i) / n
		var a := deg_to_rad((u - 0.5) * deg)
		var w := 0.42 * sin(PI * minf(1.0, u * 1.05)) * u + 0.01
		var al := pow(u, 1.6)
		st.set_color(Color(1, 1, 1, al)); st.add_vertex(Vector3(sin(a), 0, cos(a)))
		st.set_color(Color(1, 1, 1, 0.0)); st.add_vertex(Vector3(sin(a), 0, cos(a)) * (1.0 - w))
	for i in n:
		for k in [0, 2, 1, 1, 2, 3]: st.add_index(i * 2 + k)
	_arc_mesh[deg] = st.commit()
	return _arc_mesh[deg]

static func slash(who: Node3D, yaw: float, c: Color, r := 2.4, tilt := 0.4, deg := 170.0, up := 1.1) -> void:
	var m := MeshInstance3D.new()
	m.mesh = arc_mesh(deg)
	var mat := glow_mat(c, 3.0, false); m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(m, who.global_position + Vector3.UP * up, 0.4)
	var s := signf(tilt) if tilt != 0.0 else 1.0
	m.basis = Basis(Vector3.UP, yaw) * Basis(Vector3.BACK, tilt) * Basis(Vector3.UP, -0.9 * s)
	m.scale = Vector3(r * s, r, r)
	var tw := m.create_tween().set_parallel()
	tw.tween_property(m, "rotation:y", m.rotation.y + 1.5 * s, 0.22).set_ease(Tween.EASE_OUT)
	tw.tween_property(mat, "albedo_color:a", 0.0, 0.28).set_ease(Tween.EASE_IN)

static func beam(a: Vector3, b: Vector3, c: Color, w := 0.12, t := 0.25, jag := 0.0) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	var n := 12
	var side := (b - a).cross(Vector3.UP).normalized()
	for i in n + 1:
		var u := float(i) / n
		var p := (b - a) * u
		if jag > 0.0 and i > 0 and i < n: p += Vector3(randf_range(-jag, jag), randf_range(-jag, jag), randf_range(-jag, jag))
		st.set_color(Color.WHITE)
		st.add_vertex(p + side * w + Vector3.UP * w * 0.5); st.add_vertex(p - side * w - Vector3.UP * w * 0.5)
	var m := MeshInstance3D.new(); m.mesh = st.commit()
	var mat := glow_mat(c, 5.0, false); m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add(m, a, t + 0.05)
	m.create_tween().tween_property(mat, "albedo_color:a", 0.0, t)

static func bolt(a: Vector3, target, c: Color, t: float, size := 0.5, mesh: Mesh = null) -> void:
	var n := Node3D.new()
	var m := MeshInstance3D.new()
	if mesh: m.mesh = mesh
	else:
		var q := QuadMesh.new(); q.size = Vector2(size, size) * 2.4
		var mat := glow_mat(c, 4.0); mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		q.material = mat; m.mesh = q
	n.add_child(m)
	var l := OmniLight3D.new(); l.light_color = c; l.light_energy = 3.0; l.omni_range = 5.0
	n.add_child(l)
	_add(n, a, t + 0.8)
	var p := GPUParticles3D.new()
	var pm := ParticleProcessMaterial.new(); pm.gravity = Vector3.ZERO; pm.initial_velocity_max = 0.6; pm.spread = 180; pm.scale_min = 0.4
	p.process_material = pm; p.local_coords = false; p.amount = 40; p.lifetime = 0.4
	var q2 := QuadMesh.new(); q2.size = Vector2(size, size) * 0.8; q2.material = glow_mat(c, 2.0); p.draw_pass_1 = q2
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

static func petal_mesh() -> Mesh:
	var q := QuadMesh.new(); q.size = Vector2(0.14, 0.09)
	var m := StandardMaterial3D.new(); m.albedo_color = Color("ffb7c5"); m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.emission_enabled = true; m.emission = Color("b04a66"); q.material = m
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
			slash(who, who.facing, c, 2.5, 0.45 if a["anim"] == "attack_1" else -0.45)
			if a["hits"] > 1: slash(who, who.facing, c, 2.2, 0.9)
		"petal":
			slash(who, who.facing, c, 2.8, 0.0, 200.0)
			particles(tp, c, 36, 5.0, 0.2, 1.2, -1.5, Vector3.UP, 180, petal_mesh(), 0.6)
		"moon":
			slash(who, who.facing, c, rad, 0.02, 340.0, 0.9); slash(who, who.facing + PI, c, rad * 0.8, -0.02, 340.0, 1.1)
			ring(at + Vector3.UP * 0.2, c, rad)
		"dawn":
			var f := Vector3(sin(who.facing), 0, cos(who.facing))
			beam(at + Vector3.UP * 1.2 - f, tp + f * 5.0, c, 0.22, 0.6)
			slash(who, who.facing, Color("fff1c9"), 4.6, 0.12, 190.0)
			particles(tp, c, 60, 10.0, 0.3, 0.8, -3.0)
			particles(tp, c, 40, 4.0, 0.2, 1.6, -1.0, Vector3.UP, 180, petal_mesh(), 1.0)
			light(tp, c, 9.0, 14.0, 0.7)
		"burst":
			ring(at + Vector3.UP * 0.2, c, rad if rad > 0.0 else 2.0)
			particles(at + Vector3.UP * 0.4, c, 40, 9.0, 0.25, 0.5, -8.0, Vector3.UP, 85)
			if rad == 0.0: slash(who, who.facing, c, 2.6, 1.3)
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
		"buff":
			ring(at + Vector3.UP * 0.15, c, 1.8, 0.6); particles(at + Vector3.UP * 0.2, c, 30, 3.5, 0.18, 0.9, 1.5, Vector3.UP, 25, null, 0.7)
	if a["step"] != "":
		particles(at + Vector3.UP * 0.2, c, 16, 3.0, 0.2, 0.7, 2.0, Vector3.UP, 70, null, 0.6)
		ring(at + Vector3.UP * 0.12, c, 1.6, 0.5)

static func _later(s: float, f: Callable) -> void:
	Engine.get_main_loop().create_timer(s, false).timeout.connect(f)

static func impact(at: Vector3, c: Color, big := false) -> void:
	particles(at, c, 34 if big else 14, 9.0 if big else 6.0, 0.24, 0.35, -9.0)
	light(at, c, 5.0 if big else 2.0, 6.0, 0.2)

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
	particles(at, c, 30, 4.0, 0.5, 0.7, 0.5)

static func job_burst(who: Node3D, c: Color) -> void:
	var at := who.global_position
	beam(at + Vector3.UP * 30, at, Color("ffe9b0"), 1.6, 2.4)
	for i in 5: _later(i * 0.22, func(): ring(at + Vector3.UP * (0.1 + i * 0.5), c.lerp(Color.WHITE, i * 0.15), 4.0 + i, 0.9))
	particles(at + Vector3.UP * 3, c, 160, 5.0, 0.2, 3.0, -1.2, Vector3.UP, 180, petal_mesh(), 3.0)
	particles(at, Color("ffe9b0"), 90, 9.0, 0.3, 1.6, 2.0, Vector3.UP, 30, null, 1.0)
	light(at + Vector3.UP * 2, Color("ffe9b0"), 14.0, 22.0, 2.6)
