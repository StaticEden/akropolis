extends Node
## Contact sheet for creatures in the real renderer; loads the glb directly (textures must be imported once with gi).
## tools/creatures/sh m=monsters/hunt_boreas,... c=idle:0.3:20,attack:0.35:90 cols=4 cell=440 name=x [ref=1] [day=1|night=1] [el=8] [fit=1]
## every model gets every cell. cell = anim:time:yaw[:zoom[:height shift[:sideways shift]]]
var vp: SubViewport
func glb(p: String) -> Node3D:
	var d := GLTFDocument.new(); var s := GLTFState.new()
	if d.append_from_file("res://assets/models/%s.glb" % p, s) != OK: print("CANNOT LOAD ", p); return Node3D.new()
	var n: Node3D = d.generate_scene(s); Mats.apply(n); return n
func find(n: Node, t: String) -> Node:
	if n.is_class(t): return n
	for c in n.get_children():
		var q := find(c, t)
		if q: return q
	return null
func refh() -> Node3D:
	var d := GLTFDocument.new(); var s := GLTFState.new(); d.append_from_buffer(FileAccess.get_file_as_bytes("res://ref.bin"), "", s); var n: Node3D = d.generate_scene(s); var m := StandardMaterial3D.new(); m.albedo_color = Color("5a5048"); m.roughness = 0.7
	for x in n.find_children("*", "MeshInstance3D", true, false): x.material_override = m
	return n
func sit(h: Node3D) -> void:
	var k: Skeleton3D = find(h, "Skeleton3D")
	for x in [["upper_leg_L", -72.0, 24.0], ["upper_leg_R", -72.0, -24.0], ["lower_leg_L", 70.0, 0.0], ["lower_leg_R", 70.0, 0.0]]:
		var i := k.find_bone(x[0])
		if i >= 0:
			var g := k.get_bone_global_rest(i).basis; k.set_bone_pose_rotation(i, k.get_bone_rest(i).basis.get_rotation_quaternion() * Quaternion((g.inverse() * Vector3.RIGHT).normalized(), deg_to_rad(x[1])) * Quaternion((g.inverse() * Vector3.BACK).normalized(), deg_to_rad(x[2])))
func box(n: Node, x: Transform3D) -> AABB:
	var b := AABB(); var t := x
	if n is Node3D: t = x * n.transform
	if n is MeshInstance3D: b = t * n.mesh.get_aabb()
	for c in n.get_children():
		var q := box(c, t)
		if q.size != Vector3.ZERO: b = q if b.size == Vector3.ZERO else b.merge(q)
	return b
func _ready() -> void:
	var a := {}
	for s in OS.get_cmdline_user_args(): if "=" in s: a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	var day := a.has("day"); var night := a.has("night"); var cw := int(a.get("cell", "440")); var ch := int(a.get("ch", str(cw)))
	vp = SubViewport.new(); vp.size = Vector2i(cw, ch); vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp)
	var we := WorldEnvironment.new(); var e := Environment.new(); var sky := Sky.new(); var pan := PanoramaSkyMaterial.new(); pan.energy_multiplier = 1.0 if day else (0.12 if night else 0.35); pan.panorama = load("res://assets/textures/env/%s.hdr" % ("dusk" if night else "studio")); sky.sky_material = pan; e.sky = sky
	e.background_mode = Environment.BG_COLOR; e.background_color = Color("6f7a80") if day else (Color("0c0d14") if night else Color("1b1c20")); e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; e.ambient_light_energy = 0.55
	e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.ssao_enabled = true; e.ssao_radius = 0.6; e.glow_enabled = true; e.glow_intensity = 0.5; e.glow_bloom = 0.0; e.glow_hdr_threshold = 1.2; we.environment = e; vp.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-38, float(a.get("sun", "-38")), 0); sun.light_energy = 2.6 if day else (0.25 if night else 1.5); sun.light_color = Color("ffe9cc") if not night else Color("90a8d8"); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 60; vp.add_child(sun)
	var rim := DirectionalLight3D.new(); rim.rotation_degrees = Vector3(-20, 155, 0); rim.light_energy = 0.5 if day else (0.3 if night else 1.1); rim.light_color = Color("9fb8e0"); vp.add_child(rim)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(200, 200); fl.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("4a4a26") if day else Color("3a3836"); fm.roughness = 0.9; fl.material_override = fm; vp.add_child(fl)
	var cam := Camera3D.new(); cam.fov = 26; vp.add_child(cam); cam.make_current()
	var ms := String(a["m"]).split(","); var cs := String(a.get("c", "idle:0.3:25")).split(",", false); var total := cs.size() * ms.size(); var cols := int(a.get("cols", str(mini(4, total)))); var im := Image.create(cw * cols, ch * int(ceil(total / float(cols))), false, Image.FORMAT_RGB8); var k := 0
	for m in ms:
		var piv := Node3D.new(); vp.add_child(piv); var n := glb(m); piv.add_child(n); var bb := box(n, Transform3D.IDENTITY); var ap: AnimationPlayer = find(n, "AnimationPlayer"); var hu: Node3D
		if a.has("ref"):
			hu = refh(); vp.add_child(hu); hu.position = Vector3(float(a.get("rx", str(bb.size.x * 0.5 + 0.7))), 0, float(a.get("rz", "0"))); hu.rotation_degrees.y = 20
			if a.has("ride"): var st: Node3D = n.find_child("Seat", true, false); vp.remove_child(hu); piv.add_child(hu); hu.position = Vector3(st.position.x, st.position.y - 0.85, st.position.z); hu.rotation = Vector3.ZERO; sit(hu)
		var mid := bb.get_center(); var r := maxf(bb.size.length() * 0.5, 0.1) * float(a.get("fit", "1.0"))
		for c in cs:
			var w := c.split(":"); var z := float(w[3]) if w.size() > 3 else 1.0
			if ap:
				var full := ""
				for x in ap.get_animation_list(): if String(x).get_file() == w[0]: full = x
				if full != "": ap.play(full); ap.seek(float(w[1]), true); ap.pause()
				else: print("ERROR no action ", w[0])
			piv.rotation_degrees.y = float(w[2]) if w.size() > 2 else 20.0
			var el := deg_to_rad(float(a.get("el", "8"))); var d := r / tan(deg_to_rad(13)) / z * 0.9; var tgt := Vector3(float(w[5]) if w.size() > 5 else 0.0, mid.y + (float(w[4]) if w.size() > 4 else 0.0), 0); cam.position = tgt + Vector3(0, sin(el), cos(el)) * d; cam.position.y = maxf(cam.position.y, 0.05); cam.look_at(tgt)
			for i in 2: await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var g := vp.get_texture().get_image(); g.convert(Image.FORMAT_RGB8); im.blit_rect(g, Rect2i(0, 0, cw, ch), Vector2i((k % cols) * cw, (k / cols) * ch)); k += 1
		piv.queue_free()
		if hu: hu.queue_free()
	DirAccess.make_dir_recursive_absolute("res://shots/"); im.save_jpg("res://shots/%s.jpg" % a.get("name", "sheet"), 0.92); print("SHOT ", a.get("name", "sheet")); get_tree().quit()
