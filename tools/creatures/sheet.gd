extends Node
## Contact sheet for creatures, loads the glb directly (no import needed).
## gl res://tools/creatures/sheet.tscn -- m=monsters/cloud_ray c=idle:0.3:20,attack:0.35:90 cols=4 cell=440 out=creatures name=x [ref=1] [zoom=1] [h=0.5] [on=head|chest]
## m may be a list; every model gets every cell. on=<bone> puts a cosmetic on a character. cell = anim:time:yaw[:zoom[:height shift]]
var vp: SubViewport
var cam: Camera3D
func glb(p: String) -> Node3D:
	var d := GLTFDocument.new(); var s := GLTFState.new()
	if d.append_from_file(ProjectSettings.globalize_path("res://assets/models/%s.glb" % p), s) != OK: print("CANNOT LOAD ", p); return Node3D.new()
	var n: Node3D = d.generate_scene(s); Toon.toonify(n); return n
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
	var cw := int(a.get("cell", "440")); vp = SubViewport.new(); vp.size = Vector2i(cw, cw); vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp)
	var we := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(a.get("bg", "9fd0f2")); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("8f8fc8"); e.ambient_light_energy = 0.6; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; we.environment = e; vp.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-42, 30, 0); sun.light_energy = 1.35; sun.light_color = Color("fff3dc"); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 60; vp.add_child(sun)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(200, 200); fl.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("7fae62"); fm.roughness = 1.0; fl.material_override = fm; vp.add_child(fl)
	cam = Camera3D.new(); cam.fov = 26; vp.add_child(cam); cam.make_current()
	var ms := String(a["m"]).split(","); var cs := String(a.get("c", "idle:0.3:25")).split(",", false); var cols := int(a.get("cols", str(mini(4, cs.size() * ms.size())))); var total := cs.size() * ms.size(); var im := Image.create(cw * cols, cw * int(ceil(total / float(cols))), false, Image.FORMAT_RGB8); var k := 0
	for m in ms:
		var piv := Node3D.new(); vp.add_child(piv); var n := glb(m); var bb: AABB; var ap: AnimationPlayer
		if a.has("on"):
			var ch := CharacterModel.new(); piv.add_child(ch); ch.setup({"race": a.get("race", "akropolitan"), "hair": int(a.get("hair", "1")), "skin": "f1c9a5", "hair_color": a.get("hc", "4a7fe0"), "eye_color": "4aa3df", "accent": "e0b040", "build": 0.2}); ch.set_equipment({"body": DB.ITEMS["grove_body"], "legs": DB.ITEMS["grove_legs"], "feet": DB.ITEMS["grove_feet"]} if a.has("dress") else {})
			var sk: Skeleton3D = CharacterModel.find_type(ch, "Skeleton3D"); var at := BoneAttachment3D.new(); at.bone_name = a["on"]; sk.add_child(at); at.add_child(n); n.transform.basis = sk.get_bone_global_rest(sk.find_bone(a["on"])).basis.inverse()
			ap = ch.player_anim; bb = AABB(Vector3(-0.35, 1.25, -0.35), Vector3(0.7, 0.7, 0.7)) if a["on"] == "head" else AABB(Vector3(-0.6, 0.1, -0.6), Vector3(1.2, 1.9, 1.2))
			if a.has("wide"): bb = bb.grow(float(a["wide"]))
		else:
			piv.add_child(n); bb = box(n, Transform3D.IDENTITY); ap = CharacterModel.find_type(n, "AnimationPlayer")
			if a.has("ref"): var ch := CharacterModel.new(); vp.add_child(ch); ch.setup({"race": "akropolitan", "hair": 1, "skin": "f1c9a5", "hair_color": "3a2a20", "eye_color": "4aa3df", "accent": "e0b040", "build": 0.2}); ch.play("idle"); ch.position = Vector3(bb.size.x * 0.5 + 0.7, 0, 0); bb = bb.merge(AABB(Vector3(-0.3, 0, -0.3), Vector3(0.6, 1.8, 0.6)))
		var mid := bb.get_center(); var r := maxf(bb.size.length() * 0.5, 0.1) * float(a.get("fit", "1.0"))
		for c in cs:
			var w := c.split(":"); var z := float(w[3]) if w.size() > 3 else 1.0
			if ap:
				var full := ""
				for x in ap.get_animation_list(): if String(x).get_file() == w[0]: full = x
				if full != "": ap.play(full); ap.seek(float(w[1]), true); ap.pause()
			piv.rotation_degrees.y = float(w[2]) if w.size() > 2 else 20.0
			var d := r / tan(deg_to_rad(13)) / z * 0.92; var tgt := Vector3(0, mid.y + (float(w[4]) if w.size() > 4 else 0.0), 0); cam.position = tgt + Vector3(0, sin(deg_to_rad(float(a.get("el", "10")))), cos(deg_to_rad(float(a.get("el", "10"))))) * d; cam.look_at(tgt)
			for i in 3: await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var g := vp.get_texture().get_image(); g.convert(Image.FORMAT_RGB8); im.blit_rect(g, Rect2i(0, 0, cw, cw), Vector2i((k % cols) * cw, (k / cols) * cw)); k += 1
		piv.queue_free()
	var dir := "res://shots/%s/" % a.get("out", "creatures"); DirAccess.make_dir_recursive_absolute(dir); im.save_png(dir + a.get("name", "sheet") + ".png"); print("SHEET ", dir, a.get("name", "sheet")); get_tree().quit()
