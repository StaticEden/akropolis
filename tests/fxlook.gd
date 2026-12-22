extends Node3D
## See abilities: gl --fixed-fps 30 res://tests/fxlook.tscn -- --playtest cls=samurai lv=20 ab=dawn_draw,wide_moon at=8,14 out=lead
## A flat stage stands in for the world, so it is quick.
var args := {}
func ground_height(_x: float, _z: float) -> float: return 0.0
func zone_at(_p: Vector3) -> String: return "akropolis"
func update_player(_p: Vector3) -> void: pass
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): if "=" in a: args[a.get_slice("=", 0)] = a.get_slice("=", 1)
	Game.bot = true
	var we := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color("5fb4ee"); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("8f8fc8"); e.ambient_light_energy = 0.6
	e.glow_enabled = true; e.glow_bloom = 0.05; e.glow_hdr_threshold = 1.1; we.environment = e; add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-42, 40, 0); sun.light_energy = 1.2; sun.shadow_enabled = true; sun.directional_shadow_max_distance = 40; add_child(sun)
	var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(200, 1, 200); cs.shape = bx; cs.position.y = -0.5; fl.add_child(cs)
	var mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(200, 200); mi.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("7fb85a"); mi.material_override = fm; fl.add_child(mi); add_child(fl)
	var cls: String = args.get("cls", "samurai"); var lv := int(args.get("lv", "20"))
	Game.start_new({"name": "Bot", "race": args.get("race", "akropolitan"), "cls": "vagabond" if cls == "samurai" else cls, "hair": int(args.get("hair", "2"))})
	Game._unlock_starters()
	if cls == "samurai": while Game.char["cls"] != "samurai": Game.add_xp(500)
	Game.char["level"] = lv; Game.world = self
	if args.has("wear"): for w in String(args["wear"]).split(";"): Game.cos_give(w, true); Game.cos_wear(w)
	var p := Player.new(); Game.player = p; add_child(p); p.global_position = Vector3(0, 0.1, 0)
	var ms := []
	for k in [[0.0, 3.4], [2.6, 4.4], [-2.8, 5.0]]:
		var m := Monster.new(); add_child(m); m.setup(args.get("mon", "grove_boar"), lv, Vector3(k[0], 0.1, k[1] * (1.0 if cls in ["samurai", "vagabond", "crackhead", "grill"] else 2.4)), 0.1); m.global_position = m.home
		m.max_hp = 1e7; m.hp = 1e7; ms.append(m)
		if args.has("bossmove"): break
	for i in 20: await get_tree().physics_frame
	var rot := float(args.get("yaw", "2.2"))
	p.set_target(ms[0]); p.facing = 0.0; p.cam_yaw = rot; p.cam_pitch = -0.22; p.cam_dist = float(args.get("dist", "7"))
	for i in 25: await get_tree().process_frame
	var shots := []
	for id in String(args.get("ab", "")).split(",", false):
		p.resource = 100.0; p.mp = p.max_mp; p.gcd_left = 0.0; p.cooldowns.clear(); p.casting = {}; p.steps = ["a", "b", "c"]
		if id == "limit": p.limit = 100.0; p.use_limit()
		elif id.begins_with("boss"):
			var mv: Dictionary = DB.MONSTERS[args["mon"]].get("moves", [DB.MONSTERS[args["mon"]]["special"]])[int(id.substr(4))]; ms[0].state = "chase"; ms[0]._begin_special(mv.duplicate())
		elif id == "dodge": p.velocity = Vector3(5, 0, 2); p.dodge()
		else: p.use_ability_id(id)
		var last := 0
		for t in String(args.get("at", "8,14")).split(","):
			for i in int(t) - last: await get_tree().process_frame
			last = int(t)
			await RenderingServer.frame_post_draw
			shots.append(get_viewport().get_texture().get_image())
		for i in 45: await get_tree().process_frame
	var cols := int(args.get("cols", str(String(args.get("at", "8,14")).split(",").size())))
	var w := 640; var h := 360
	var sheet := Image.create(w * cols, h * ceili(float(shots.size()) / cols), false, Image.FORMAT_RGB8)
	for i in shots.size():
		var im: Image = shots[i]; im.convert(Image.FORMAT_RGB8); im.resize(w, h, Image.INTERPOLATE_LANCZOS)
		sheet.blit_rect(im, Rect2i(0, 0, w, h), Vector2i(i % cols * w, i / cols * h))
	var dir := "res://shots/%s/" % args.get("out", "lead"); DirAccess.make_dir_recursive_absolute(dir)
	sheet.save_png(dir + args.get("name", "fx") + ".png"); print("SHOT")
	get_tree().quit()
