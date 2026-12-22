extends Node3D
## Armourer's mirror: many pictures from one start. gy res://tools/gear3/look3.tscn -- jobs=/tmp/x.json   Gear is read straight from the .glb, no import needed.
## job: {name, w, h, cam:[x,y,z], at:[x,y,z], fov, who:[{sex, race, hair, build, yaw, x, anim, t, gear:{slot: model}, dye:[a,b], keep}]}
class Model extends CharacterModel:
	static var packs := {}
	func _fit(path: String) -> PackedScene:
		if not path.begins_with("gear/"): return super._fit(path)
		var f := ProjectSettings.globalize_path("res://assets/models/%s_%s.glb" % [path, sex])
		if packs.has(f): return packs[f]
		if not FileAccess.file_exists(f): return null
		var d := GLTFDocument.new(); var st := GLTFState.new()
		if d.append_from_file(f, st) != OK: return null
		var n := d.generate_scene(st)
		for c in n.find_children("*", "", true, false): c.owner = n
		var ps := PackedScene.new(); ps.pack(n); n.free(); packs[f] = ps
		return ps
func v(a) -> Vector3: return Vector3(a[0], a[1], a[2])
func _ready() -> void:
	var a := {}
	for s in OS.get_cmdline_user_args(): if "=" in s: a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a["jobs"]))
	var we := WorldEnvironment.new(); var e := Environment.new(); var sky := Sky.new(); var pan := PanoramaSkyMaterial.new(); pan.energy_multiplier = float(a.get("sky", "0.45")); pan.panorama = load("res://assets/textures/env/%s.hdr" % a.get("env", "studio")); sky.sky_material = pan; e.sky = sky
	e.background_mode = Environment.BG_COLOR; e.background_color = Color("23252b"); e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; e.ambient_light_sky_contribution = 1.0; e.ambient_light_energy = float(a.get("amb", "0.6"))
	e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = float(a.get("exp", "1.15")); e.ssao_enabled = true; e.ssao_radius = 0.3; we.environment = e; add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-34, float(a.get("sun", "-38")), 0); sun.light_energy = float(a.get("key", "1.7")); sun.light_color = Color("ffe6c8"); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 12; sun.light_angular_distance = 1.0; add_child(sun)
	var rim := DirectionalLight3D.new(); rim.rotation_degrees = Vector3(-20, 155, 0); rim.light_energy = 1.2; rim.light_color = Color("9fb8e0"); add_child(rim)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60, 60); fl.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("3a3836"); fm.roughness = 0.8; fl.material_override = fm; add_child(fl)
	get_viewport().msaa_3d = Viewport.MSAA_4X
	var c := Camera3D.new(); add_child(c); c.make_current(); DirAccess.make_dir_recursive_absolute("res://shots/armourer")
	for j in J["jobs"]:
		var made := []
		for w in j["who"]:
			var m := Model.new(); add_child(m); made.append(m)
			m.setup({"race": w.get("race", "akropolitan"), "hair": int(w.get("hair", 1)), "skin": "d9a583", "hair_color": w.get("hc", "2a1712"), "eye_color": "6b87a0", "sex": w["sex"], "face": int(w.get("face", 1)), "accent": "e0b040", "build": float(w.get("build", 0.2))})
			var eq := {}
			for s in w["gear"]: eq[s] = {"model": w["gear"][s], "dye": w.get("dye", {}).get(s, []), "keep_hair": bool(w.get("keep", false))}
			m.set_equipment(eq); m.play(w.get("anim", "idle"))
			if m.player_anim: m.player_anim.seek(float(w.get("t", 0.3)), true); m.player_anim.pause()
			m.position.x = float(w.get("x", 0)); m.rotation_degrees.y = float(w.get("yaw", 12))
		c.fov = float(j.get("fov", 28)); c.position = v(j["cam"]); c.look_at(v(j["at"]))
		for i in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [J["dir"], j["name"]])
		for m in made: m.queue_free()
		await get_tree().process_frame
	print("SHOT"); get_tree().quit()
