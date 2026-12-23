extends Node
## Look at the game: gv res://tests/shot.tscn -- --playtest shots=city,groves cls=vagabond race=fennari out=lead
## Prints memory so runaway renders are noticed. Views are {name: [pos, look_at]} or "player" shots.
const VIEWS := {
	"city": [Vector3(0, 28.5, 36), Vector3(0, 28, 0)], "plaza": [Vector3(6, 28.5, 22), Vector3(-6, 28, 0)], "temple": [Vector3(14, 30, 10), Vector3(0, 36, -40)],
	"southgate": [Vector3(4, 0, 84), Vector3(0, 0, 130)], "groves": [Vector3(6, 0, 190), Vector3(-10, 0, 240)],
	"ruins": [Vector3(10, 0, 300), Vector3(-6, 0, 340)], "pass": [Vector3(4, 0, -180), Vector3(0, 6, -240)],
	"arena": [Vector3(6, 0, -365), Vector3(0, 3, -400)], "over": [Vector3(120, 95, 150), Vector3(0, 20, 0)]}
var args := {}
func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if "=" in a: args[a.get_slice("=", 0)] = a.get_slice("=", 1)
	RenderingServer.render_loop_enabled = false      # software rendering is slow: only draw the frames we keep
	Game.settings["quality"] = int(args.get("q", "0"))
	var b := Node.new(); b.set_script(load("res://scripts/core/boot.gd")); add_child(b)
	await get_tree().process_frame
	Game.start_new({"name": "Bot", "race": args.get("race", "fennari"), "cls": args.get("cls", "vagabond"), "sex": args.get("sex", "m"), "face": 1, "hair": int(args.get("hair", "16")), "hair_color": Color("2a0f12"), "hair_tip": Color("5a1a1c"), "eye_color": Color("5d7690"), "skin": Color("e6bfa0"), "build": 0.1, "height": 1.0, "mark": 1, "accent": Color("d9a640")})
	while Game.player == null: await get_tree().process_frame
	if args.has("fit"): Game.char["cos"]["owned"].append(args["fit"]); Game.cos_wear(args["fit"])
	if args.has("lv"): Game.char["level"] = int(args["lv"]); Game.player.refresh_stats(true)
	if args.get("lite", "1") == "1":
		var e: Environment = Game.world._env
		e.volumetric_fog_enabled = false; e.ssao_enabled = false; e.glow_enabled = args.get("glow", "0") == "1"
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED; get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
		for l in get_tree().root.find_children("*", "OmniLight3D", true, false): l.visible = args.has("lamps")
		for l in get_tree().root.find_children("*", "GPUParticles3D", true, false): l.visible = args.has("parts")
	if args.get("lite", "1") == "1": Game.world._env.sdfgi_enabled = false; Game.world._env.ssil_enabled = false; Game.world._env.ssr_enabled = false
	print("T loaded ", Time.get_ticks_msec())
	print("MEM ", OS.get_static_memory_usage() / 1048576, " VRAM ", Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576)
	if args.has("hour"): Game.world.set_time_of_day(float(args["hour"]))
	for n in String(args.get("shots", "city")).split(","):
		var v: Array = VIEWS[n]
		var p: Vector3 = v[0]; var l: Vector3 = v[1]
		var gy: float = Game.world.ground_height(p.x, p.z)
		if p.y == 0.0: p.y = gy
		if l.y < 10.0: l.y += Game.world.ground_height(l.x, l.z)
		Game.player.warp(p)
		var d := l - p
		Game.player.cam_yaw = atan2(-d.x, -d.z); Game.player.facing = Game.player.cam_yaw + PI
		Game.player.cam_pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()) - 0.12, -1.0, 0.5)
		Game.player.arm.spring_length = 6.0
		if n == "over":
			var c := Camera3D.new(); add_child(c); c.global_position = v[0]; c.look_at(v[1]); c.far = 2000; c.make_current()
		Game.world._dirty = true
		Game.world._blend(1.0)
		if args.has("crowd"):
			Game.player.cam_pitch = float(args.get("pitch", "-0.10")); Game.player.cam_yaw = float(args.get("yaw", str(Game.player.cam_yaw))); Game.player.facing = Game.player.cam_yaw + float(args.get("turn", "3.14")); Game.player.cam_dist = float(args.get("dist", "4.5"))
			for i in 90: await get_tree().physics_frame
		await _snap(n)
	if args.has("fight"): await _fight()
	get_tree().quit()
## fight=<monster id>: a real fight with HUD: hit, combo, limit cut-in, blast
func _fight() -> void:
	Game.bot = false
	var p = Game.player
	Game.char["level"] = int(args.get("lv", "10")); p.refresh_stats(true)
	for m in get_tree().get_nodes_in_group("monster"):
		if m.id == args["fight"]:
			p.warp(m.global_position + Vector3(0.5, 0, 3.2)); m.max_hp *= 20.0; m.hp = m.max_hp
			for i in 10: await get_tree().process_frame
			p.set_target(m); p.cam_yaw = 0.55; p.cam_pitch = -0.2; p.cam_dist = 5.0
			for i in 30: await get_tree().process_frame
			p.resource = 100.0
			for k in 3: p.gcd_left = 0.0; p.use_slot(k); await _wait_f(9 if k == 2 else 24)
			args["frames"] = "1"; await _snap("fight_hit")
			p.limit = 100.0; p.use_limit(); await _wait_f(22); await _snap("fight_cutin"); await _wait_f(34); await _snap("fight_limit"); return
func _wait_f(n: int) -> void: for i in n: await get_tree().process_frame
func _snap(n: String) -> void:
	print("T settled ", Time.get_ticks_msec()); RenderingServer.render_loop_enabled = true
	for i in int(args.get("frames", "4")): await get_tree().process_frame; print("T frame ", Time.get_ticks_msec())
	await RenderingServer.frame_post_draw
	var dir := "res://shots/%s/" % args.get("out", "lead")
	DirAccess.make_dir_recursive_absolute(dir)
	get_viewport().get_texture().get_image().save_png(dir + n + ".png"); RenderingServer.render_loop_enabled = false
	print("SHOT ", n, " VRAM ", Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
