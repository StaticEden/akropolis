extends Node3D
## Several character pictures in one run (saves start-up time). gl res://tools/designer/shots.tscn -- jobs=/tmp/jobs.txt
## job line: name key=value ...   keys: who=race:set:hair[:weapon],...  cam=face|full|back|side dist gap yaw anim t face build nohat skin h cw (cam yaw) out=<dir>
const HC := ["3a2a20", "f2c14e", "e0559a", "4a7fe0", "e8e4f0", "c8402f", "5fc7a8", "8a55d8"]
var cam: Camera3D
func _ready() -> void:
	var a := {}
	for s in OS.get_cmdline_user_args(): if "=" in s: a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	var we := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color("9fd0f2"); e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; we.environment = e; add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-38, 32, 0); sun.light_energy = float(a.get("sun", "1.15")); sun.light_color = Color("fff3dc"); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 30; add_child(sun)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60, 60); fl.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("b9c79a"); fl.material_override = fm; add_child(fl)
	cam = Camera3D.new(); add_child(cam); cam.fov = 28; cam.make_current()
	for l in FileAccess.get_file_as_string(a.get("jobs", "/tmp/jobs.txt")).split("\n", false):
		await job(l)
	get_tree().quit()
func job(line: String) -> void:
	var p := line.split(" ", false); var a := {}
	for s in p: if "=" in s: a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	var who: PackedStringArray = String(a["who"]).split(","); var mode: String = a.get("cam", "full"); var made := []
	var gap := float(a.get("gap", "0.42" if mode == "face" else "1.3"))
	for i in who.size():
		var w := who[i].split(":"); var m := CharacterModel.new(); add_child(m); made.append(m)
		var look := {"race": w[0], "hair": int(w[2]) if w.size() > 2 else 1, "hair_color": HC[(i * 3 + 1) % 8], "eye_color": ["4aa3df", "7fc75a", "e0a030", "c05ad0"][i % 4], "accent": {"fennari": "fff0dc", "cindral": "ff6a1c"}.get(w[0], "e0b040"), "build": float(a.get("build", "0.2")), "eye_style": int(a.get("eye", str(i % 2)))}
		if w[0] == "npc": look = DB.NPCS[w[1]]["look"]
		else: look["skin"] = DB.RACES[w[0]]["skin"][int(a.get("skin", "0"))]
		m.setup(look); var eq := {}
		if w.size() > 1 and w[0] != "npc" and w[1] != "none":
			for s in ["head", "body", "hands", "legs", "feet"]:
				if s == "head" and a.has("nohat"): continue
				var f := "%s_%s" % [w[1], s]
				if DB.ITEMS.has(f): eq[s] = DB.ITEMS[f]
				elif ResourceLoader.exists("res://assets/models/gear/%s.glb" % f):
					var d := FileAccess.get_file_as_string("res://tools/designer/dyes.json"); var j: Dictionary = JSON.parse_string(d) if d != "" else {}; var c: Array = j.get(w[1], ["ffffff", "ffffff", false]); eq[s] = {"model": f, "dye": [Color(c[0]), Color(c[1])], "rarity": 3, "keep_hair": c[2]}
		if w.size() > 3 and w[3] != "": eq["weapon"] = DB.ITEMS[w[3]] if DB.ITEMS.has(w[3]) else {"model": w[3]}
		m.set_equipment(eq)
		if a.has("cos"): m.set_cosmetics({"head": String(a["cos"]).get_slice("+", 0), "back": String(a["cos"]).get_slice("+", 1), "aura": String(a["cos"]).get_slice("+", 2) if String(a["cos"]).get_slice_count("+") > 2 else ""})
		if a.has("sway"): m.set_process(false)
		m.position.x = (i - (who.size() - 1) * 0.5) * gap; m.rotation_degrees.y = float(a.get("yaw", str({"back": 180.0, "side": 90.0}.get(mode, 12.0))))
		var an := String(a.get("anim", "idle")).split(","); var ts := String(a.get("t", "0.3")).split(",")
		m.play(an[i % an.size()], 1.0, 0.0)
		if m.player_anim: m.player_anim.seek(float(ts[i % ts.size()]), true); m.player_anim.speed_scale = 0.0
		var fc := String(a.get("face", "")).split(",")
		if fc[0] != "": m.set_face(fc[i % fc.size()])
	if mode == "face": cam.position = Vector3(0, 1.72, float(a.get("dist", "2.0"))); cam.look_at(Vector3(0, float(a.get("h", "1.66")), 0))
	else: cam.position = Vector3(0, 1.35, float(a.get("dist", "5.6"))); cam.look_at(Vector3(0, float(a.get("h", "0.95")), 0))
	for i in int(a.get("frames", "5")): await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://shots/characters/" + p[0] + ".png"); print("SHOT ", p[0])
	for m in made: m.queue_free()
	await get_tree().process_frame
