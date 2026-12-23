extends Node3D
## Character line-up on a lit floor. gv ... res://tests/look.tscn -- who=akropolitan:samurai:1,fennari:hype:2 anim=idle cam=face out=lead name=x
## who = race:gearset:hair[:weapon]; "npc:<id>" also works; "mon:<id>" shows a monster. cam = full | face | back | side
func _ready() -> void:
	var a := {}
	for s in OS.get_cmdline_user_args(): if "=" in s: a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	var we := WorldEnvironment.new(); var e := Environment.new(); var sky := Sky.new(); var pan := PanoramaSkyMaterial.new(); pan.energy_multiplier = float(a.get("sky", "0.35")); pan.panorama = load("res://assets/textures/env/%s.hdr" % a.get("env", "studio")); sky.sky_material = pan; e.sky = sky
	e.background_mode = Environment.BG_COLOR; e.background_color = Color("1b1c20"); e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; e.ambient_light_sky_contribution = 1.0; e.ambient_light_energy = float(a.get("amb", "0.5"))
	e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = float(a.get("exp", "1.0")); e.ssao_enabled = true; e.ssao_radius = 0.4; e.ssil_enabled = true; we.environment = e; add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-34, float(a.get("sun", "-38")), 0); sun.light_energy = float(a.get("key", "1.5")); sun.light_color = Color("ffe6c8"); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 12; sun.light_angular_distance = 1.0; add_child(sun)
	var rim := DirectionalLight3D.new(); rim.rotation_degrees = Vector3(-20, 155, 0); rim.light_energy = 1.1; rim.light_color = Color("9fb8e0"); add_child(rim)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60, 60); fl.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("3a3836"); fm.roughness = 0.8; fl.material_override = fm; add_child(fl)
	get_viewport().msaa_3d = Viewport.MSAA_4X
	var who: PackedStringArray = String(a.get("who", "akropolitan:ragged:1,marmoreal:shadow:2,fennari:hype:3,cindral:ronin:4")).split(",")
	var cam_mode: String = a.get("cam", "full")
	var gap := {"face": 0.52, "full": 1.5, "back": 1.5, "side": 1.5}.get(cam_mode, 1.5) as float
	var skins := {"akropolitan": 0, "marmoreal": 0, "fennari": 0, "cindral": 0}
	var hc := ["2a1c14", "3a2418", "0e0d10", "6a4a2c", "cfc6b4", "5a1c14", "8a8a90", "1c222c"]
	for i in who.size():
		var w := who[i].split(":")
		var n: Node3D
		if w[0] == "mon":
			n = (load("res://assets/models/monsters/%s.glb" % w[1]) as PackedScene).instantiate(); Mats.apply(n); add_child(n)
			var ap: AnimationPlayer = CharacterModel.find_type(n, "AnimationPlayer")
			if ap:
				for x in ap.get_animation_list(): if String(x).get_file() == a.get("anim", "idle"): ap.play(x); ap.seek(float(a.get("t", "0.3")), true)
		else:
			var m := CharacterModel.new(); add_child(m); n = m
			var look := {"race": w[0], "hair": int(w[2]) if w.size() > 2 else 1, "skin": DB.RACES[w[0]]["skin"][0] if w[0] != "npc" else "", "hair_color": String(a["hc"]).split(";")[i % String(a["hc"]).split(";").size()] if a.has("hc") else hc[(i * 3 + 1) % 8], "eye_color": ["6b87a0", "6d8a5a", "a07a40", "7a5a90"][i % 4], "sex": a.get("sex", "mf"[i % 2]), "face": int(String(a.get("preset", "1")).split(";")[i % String(a.get("preset", "1")).split(";").size()]), "mark": int(String(a.get("mark", "0")).split(";")[i % String(a.get("mark", "0")).split(";").size()]), "accent": ["e0b040", "e0b040", "fff0dc", "ff6a1c"][i % 4], "build": float(a.get("build", "0.2"))}
			if w[0] == "npc": look = DB.NPCS[w[1]]["look"]
			m.setup(look)
			var eq := {}
			if w[0] == "npc": eq = Npc.outfit(DB.NPCS[w[1]])
			elif w.size() > 1 and w[1] != "none":
				for s in ["head", "body", "hands", "legs", "feet"]:
					if s == "head" and a.has("nohat"): continue
					if DB.ITEMS.has("%s_%s" % [w[1], s]) and not a.has("raw"): eq[s] = DB.ITEMS["%s_%s" % [w[1], s]]
					else: eq[s] = {"model": "%s_%s" % [w[1], s], "keep_hair": true, "dye": Array(String(a["dye"]).split(";")[i % String(a["dye"]).split(";").size()].split("+")) if a.has("dye") and String(a["dye"]).split(";")[i % String(a["dye"]).split(";").size()] != "-" else []}
			if a.has("tips"): look["hair_tip"] = String(a["tips"]).split(";")[i % String(a["tips"]).split(";").size()]; m.setup(look)
			if w.size() > 3 and DB.ITEMS.has(w[3]): eq["weapon"] = DB.ITEMS[w[3]]
			m.set_equipment(eq)
			if a.has("cos"): var cz: String = String(a["cos"]).split(";")[i % String(a["cos"]).split(";").size()]; m.set_cosmetics({"head": cz.get_slice("+", 0), "back": cz.get_slice("+", 1) if cz.contains("+") else ""})
			var an: PackedStringArray = String(a.get("anim", "idle")).split(";")
			m.play(an[i % an.size()])
			if m.player_anim: m.player_anim.seek(float(a.get("t", "0.3")), true)
			if a.has("face") and m.has_method("set_face"): m.set_face(a["face"])
		n.position.x = (i - (who.size() - 1) * 0.5) * float(a.get("gap", str(gap)))
		n.rotation_degrees.y = float(a.get("yaw", str({"back": 180.0, "side": 90.0}.get(cam_mode, 12.0))))
	var c := Camera3D.new(); add_child(c); c.fov = 28
	if cam_mode == "face": c.position = Vector3(0, float(a.get("eye", "1.64")), float(a.get("dist", "1.9"))); c.look_at(Vector3(0, float(a.get("eye", "1.64")) - 0.02, 0))
	else: c.position = Vector3(0, 1.35, float(a.get("dist", "6.4"))); c.look_at(Vector3(0, float(a.get("h", "0.95")), 0))
	c.make_current()
	for i in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var dir := "res://shots/%s/" % a.get("out", "lead"); DirAccess.make_dir_recursive_absolute(dir)
	get_viewport().get_texture().get_image().save_png(dir + a.get("name", "look") + ".png"); print("SHOT")
	get_tree().quit()
