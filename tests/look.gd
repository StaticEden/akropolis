extends Node3D
## Character line-up on a lit floor. gv ... res://tests/look.tscn -- who=akropolitan:samurai:1,fennari:hype:2 anim=idle cam=face out=lead name=x
## who = race:gearset:hair[:weapon]; "npc:<id>" also works; "mon:<id>" shows a monster. cam = full | face | back | side
func _ready() -> void:
	var a := {}
	for s in OS.get_cmdline_user_args(): if "=" in s: a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	var we := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color("9fd0f2"); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("8f8fc8"); e.ambient_light_energy = 0.6
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; we.environment = e; add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-38, 32, 0); sun.light_energy = 1.35; sun.light_color = Color("fff3dc"); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 30; add_child(sun)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60, 60); fl.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("d8cfae"); fl.material_override = fm; add_child(fl)
	var who: PackedStringArray = String(a.get("who", "akropolitan:ragged:1,marmoreal:shadow:2,fennari:hype:3,cindral:ronin:4")).split(",")
	var cam_mode: String = a.get("cam", "full")
	var gap := {"face": 0.62, "full": 1.5, "back": 1.5, "side": 1.5}.get(cam_mode, 1.5) as float
	var skins := {"akropolitan": 0, "marmoreal": 0, "fennari": 0, "cindral": 0}
	var hc := ["3a2a20", "f2c14e", "e0559a", "4a7fe0", "e8e4f0", "c8402f", "5fc7a8", "8a55d8"]
	for i in who.size():
		var w := who[i].split(":")
		var n: Node3D
		if w[0] == "mon":
			n = (load("res://assets/models/monsters/%s.glb" % w[1]) as PackedScene).instantiate(); Toon.toonify(n); add_child(n)
			var ap: AnimationPlayer = CharacterModel.find_type(n, "AnimationPlayer")
			if ap:
				for x in ap.get_animation_list(): if String(x).get_file() == a.get("anim", "idle"): ap.play(x); ap.seek(float(a.get("t", "0.3")), true)
		else:
			var m := CharacterModel.new(); add_child(m); n = m
			var look := {"race": w[0], "hair": int(w[2]) if w.size() > 2 else 1, "skin": DB.RACES[w[0]]["skin"][0] if w[0] != "npc" else "", "hair_color": hc[(i * 3 + 1) % 8], "eye_color": ["4aa3df", "7fc75a", "e0a030", "c05ad0"][i % 4], "accent": ["e0b040", "e0b040", "fff0dc", "ff6a1c"][i % 4], "build": float(a.get("build", "0.2"))}
			if w[0] == "npc": look = DB.NPCS[w[1]]["look"]
			m.setup(look)
			var eq := {}
			if w[0] == "npc": eq = Npc.outfit(DB.NPCS[w[1]])
			elif w.size() > 1 and w[1] != "none":
				for s in ["head", "body", "hands", "legs", "feet"]:
					if s == "head" and a.has("nohat"): continue
					if DB.ITEMS.has("%s_%s" % [w[1], s]): eq[s] = DB.ITEMS["%s_%s" % [w[1], s]]
			if w.size() > 3 and DB.ITEMS.has(w[3]): eq["weapon"] = DB.ITEMS[w[3]]
			m.set_equipment(eq)
			m.play(a.get("anim", "idle"))
			if m.player_anim: m.player_anim.seek(float(a.get("t", "0.3")), true)
			if a.has("face") and m.has_method("set_face"): m.set_face(a["face"])
		n.position.x = (i - (who.size() - 1) * 0.5) * float(a.get("gap", str(gap)))
		n.rotation_degrees.y = float(a.get("yaw", str({"back": 180.0, "side": 90.0}.get(cam_mode, 12.0))))
	var c := Camera3D.new(); add_child(c); c.fov = 28
	if cam_mode == "face": c.position = Vector3(0, 1.72, float(a.get("dist", "3.0"))); c.look_at(Vector3(0, 1.66, 0))
	else: c.position = Vector3(0, 1.35, float(a.get("dist", "6.4"))); c.look_at(Vector3(0, float(a.get("h", "0.95")), 0))
	c.make_current()
	for i in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var dir := "res://shots/%s/" % a.get("out", "lead"); DirAccess.make_dir_recursive_absolute(dir)
	get_viewport().get_texture().get_image().save_png(dir + a.get("name", "look") + ".png"); print("SHOT")
	get_tree().quit()
